"""Check generated fixtures against OpenPeppol's published Schematron."""
from pathlib import Path
from shutil import copyfileobj
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from saxonche import PySaxonProcessor

RULES = "https://docs.peppol.eu/poacc/billing/3.0/2026-Q4/files"
COMPILER = ("https://repo.maven.apache.org/maven2/name/dmaus/schxslt/"
            "schxslt/1.10.1/schxslt-1.10.1.jar")
SVRL = "{http://purl.oclc.org/dsdl/svrl}"
CASES = {
    "CEN-EN16931-UBL.sch": {"ubl": []},
    "PEPPOL-EN16931-UBL.sch": {"ubl": []},
    "PeppolBIS-Envelope-Rules.sch": {
        "sbd": [],
        "wrong-receiver": [("BR-SBDH-1", "fatal")],
    },
}


def download(url, target):
    with urlopen(url, timeout=30) as source, target.open("wb") as output:
        copyfileobj(source, output)


def main():
    project = Path(__file__).with_name("Fixtures.csproj")
    with TemporaryDirectory(prefix="bis3-peppol-") as directory:
        work = Path(directory)
        subprocess.run(["dotnet", "run", "--project", str(project), "--", directory], check=True)

        archive = work / "schxslt.jar"
        download(COMPILER, archive)
        with ZipFile(archive) as package:
            package.extractall(work)

        with PySaxonProcessor(license=False) as processor:
            xslt = processor.new_xslt30_processor()
            compiler = xslt.compile_stylesheet(
                stylesheet_file=str(work / "xslt/2.0/pipeline-for-svrl.xsl"))
            failures = []
            for rules, cases in CASES.items():
                schema = work / rules
                download(f"{RULES}/{rules}", schema)
                stylesheet = compiler.transform_to_string(source_file=str(schema))
                validator = xslt.compile_stylesheet(stylesheet_text=stylesheet)
                for kind, expected in cases.items():
                    for document in ("invoice", "credit-note"):
                        fixture = work / f"{document}-{kind}.xml"
                        result = validator.transform_to_string(source_file=str(fixture))
                        report = ET.fromstring(result)
                        actual = [(node.get("id"), node.get("flag"))
                                  for node in report.iter(SVRL + "failed-assert")]
                        if actual != expected:
                            failures.append(f"{rules} / {fixture.name}: expected {expected}, got {actual}")
                        else:
                            print(f"PASS {rules} / {fixture.name}: {actual or 'no findings'}")

    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
