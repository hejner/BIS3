# Peppol Billing 3.1.0 smoke test

This optional check uses the [November 2026 OpenPeppol release][release]
(mandatory from February 22, 2027). It generates a synthetic invoice and
credit note with Taskr.Bis3 and checks both raw UBL documents against the
official CEN and Peppol billing rules. It checks the generated envelopes
against the envelope rules, then changes only each envelope's receiver to
the sender's ID. Each modified envelope must fail with fatal `BR-SBDH-1`.

From the repository root, with the .NET 10 SDK and Python 3:

```sh
python3 -m venv /tmp/bis3-peppol-venv
/tmp/bis3-peppol-venv/bin/python -m pip install saxonche==13.1.1
/tmp/bis3-peppol-venv/bin/python tools/peppol-check/check.py
```

The check downloads the published rule files and SchXslt 1.10.1, so it
requires network access. The documents are generated and validated locally
in a temporary directory, not submitted to a Peppol service. Local validator
results are printed for comparison, not asserted. This checks Schematron
rules for two fixtures, not XSD validity or delivery to an access point.

[release]: https://docs.peppol.eu/poacc/billing/3.0/2026-Q4/
