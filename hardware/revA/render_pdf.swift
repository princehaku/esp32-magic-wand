import AppKit
import PDFKit
let a = CommandLine.arguments
let input = URL(fileURLWithPath:a[1])
let output = URL(fileURLWithPath:a[2], isDirectory:true)
let pdf = PDFDocument(url: input)!
try FileManager.default.createDirectory(at:output,withIntermediateDirectories:true)
print("PDF pages: \(pdf.pageCount)")
for index in [0,1,2,3,4,5] {
 let page = pdf.page(at:index)!
 let bounds = page.bounds(for:.mediaBox)
 let image=NSImage(size:NSSize(width:bounds.width*1.5,height:bounds.height*1.5))
 image.lockFocus()
 let context=NSGraphicsContext.current!.cgContext
 context.setFillColor(NSColor.white.cgColor)
 context.fill(CGRect(origin:.zero,size:image.size))
 context.scaleBy(x:1.5,y:1.5)
 page.draw(with:.mediaBox,to:context)
 image.unlockFocus()
 let rep=NSBitmapImageRep(data:image.tiffRepresentation!)!
 let data=rep.representation(using:.png,properties:[:])!
 let path=output.appendingPathComponent("schematic-page-\(index+1).png")
 try data.write(to:path)
 print(path.path)
}
