using System.Xml.Linq;
using Taskr.Bis3;
using Taskr.Bis3.Tests;

var output = args.Single();
XNamespace sbdh = "http://www.unece.org/cefact/namespaces/StandardBusinessDocumentHeader";

foreach (var (name, invoice) in new[]
{
    ("invoice", TestInvoices.CreateInvoice()),
    ("credit-note", TestInvoices.CreateCreditNote())
})
{
    // Use distinct participants so swapping the receiver for the sender is detectable.
    invoice.Buyer.EndpointId = "7300010000001";

    File.WriteAllBytes(Path.Combine(output, $"{name}-ubl.xml"),
        InvoiceXmlGenerator.Generate(invoice, InvoiceXmlFormat.Ubl));
    var wrappedPath = Path.Combine(output, $"{name}-sbd.xml");
    File.WriteAllBytes(wrappedPath, InvoiceXmlGenerator.Generate(invoice));

    var wrapped = XDocument.Load(wrappedPath, LoadOptions.PreserveWhitespace);
    ReportLocalResults($"{name}, original", wrapped);

    wrapped.Root!.Element(sbdh + "StandardBusinessDocumentHeader")!
        .Element(sbdh + "Receiver")!.Element(sbdh + "Identifier")!.Value =
        $"0088:{invoice.Seller.EndpointId}";
    wrapped.Save(Path.Combine(output, $"{name}-wrong-receiver.xml"), SaveOptions.DisableFormatting);
    ReportLocalResults($"{name}, changed receiver", wrapped);
}

static void ReportLocalResults(string name, XDocument document)
{
    var results = InvoiceXmlValidator.Validate(document);
    Console.WriteLine($"Local validator ({name}): {(results.Count == 0 ? "no findings" : string.Join("; ", results))}");
}
