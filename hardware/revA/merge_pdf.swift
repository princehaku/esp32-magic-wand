import Foundation
import PDFKit
let a=CommandLine.arguments
let out=PDFDocument()
for path in [a[1],a[2]] {
 let doc=PDFDocument(url:URL(fileURLWithPath:path))!
 for i in 0..<doc.pageCount { out.insert(doc.page(at:i)!,at:out.pageCount) }
}
precondition(out.pageCount == 7,"Expected overview plus six native schematic pages")
precondition(out.write(to:URL(fileURLWithPath:a[3])))
let reopened=PDFDocument(url:URL(fileURLWithPath:a[3]))!
precondition(reopened.pageCount == 7)
print("Verified merged PDF: \(reopened.pageCount) pages")
