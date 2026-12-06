// Renders every page of a PDF to PNG files: <out-prefix>-1.png, -2.png, …
// Usage: swift pdf_pages.swift file.pdf out-prefix [dpi]
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let doc = CGPDFDocument(URL(fileURLWithPath: args[1]) as CFURL)!
let prefix = args[2]
let dpi = args.count > 3 ? Double(args[3])! : 100
print("pages: \(doc.numberOfPages)")
for index in 1...doc.numberOfPages {
    let page = doc.page(at: index)!
    let box = page.getBoxRect(.mediaBox)
    let scale = dpi / 72
    let w = Int(box.width * scale), h = Int(box.height * scale)
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.scaleBy(x: scale, y: scale)
    ctx.drawPDFPage(page)
    let url = URL(fileURLWithPath: "\(prefix)-\(index).png") as CFURL
    let dest = CGImageDestinationCreateWithURL(url, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, ctx.makeImage()!, nil)
    CGImageDestinationFinalize(dest)
    print("page \(index): \(Int(box.width))x\(Int(box.height)) pt")
}
