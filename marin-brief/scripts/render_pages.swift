// Render each page of a PDF to PNG and print basic facts (page count, title, outline).
// Usage: swift pdf_pages.swift input.pdf outdir
import AppKit
import PDFKit

let args = CommandLine.arguments
guard args.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    print("usage: swift pdf_pages.swift input.pdf outdir"); exit(1)
}
let outDir = args[2]
try? FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)
print("pages:", doc.pageCount)
print("title:", (doc.documentAttributes?[PDFDocumentAttribute.titleAttribute] as? String) ?? "(none)")
if let outline = doc.outlineRoot {
    var names: [String] = []
    for i in 0..<outline.numberOfChildren { names.append(outline.child(at: i)?.label ?? "") }
    print("outline:", names.joined(separator: " | "))
} else { print("outline: (none)") }
for i in 0..<doc.pageCount {
    guard let page = doc.page(at: i) else { continue }
    let box = page.bounds(for: .mediaBox)
    let scale: CGFloat = 1.6
    let size = NSSize(width: box.width * scale, height: box.height * scale)
    let img = NSImage(size: size)
    img.lockFocus()
    NSColor.white.set(); NSRect(origin: .zero, size: size).fill()
    if let ctx = NSGraphicsContext.current?.cgContext {
        ctx.scaleBy(x: scale, y: scale)
        page.draw(with: .mediaBox, to: ctx)
    }
    img.unlockFocus()
    if let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
       let png = rep.representation(using: .png, properties: [:]) {
        try? png.write(to: URL(fileURLWithPath: "\(outDir)/page-\(i + 1).png"))
    }
}
