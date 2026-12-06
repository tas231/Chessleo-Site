// Prints the QR code of a text as rows of 0/1 (1 = dark module), error correction M.
// Usage: swift qr_matrix.swift "https://chessleo.de/…"
import CoreImage
import Foundation

let text = CommandLine.arguments[1]
let filter = CIFilter(name: "CIQRCodeGenerator")!
filter.setValue(text.data(using: .utf8), forKey: "inputMessage")
filter.setValue("M", forKey: "inputCorrectionLevel")
let image = filter.outputImage!
let context = CIContext()
let cg = context.createCGImage(image, from: image.extent)!
let w = cg.width, h = cg.height
var pixels = [UInt8](repeating: 0, count: w * h)
let gray = CGContext(data: &pixels, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                     space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
gray.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
for y in 0..<h {
    print((0..<w).map { pixels[y * w + $0] < 128 ? "1" : "0" }.joined())
}
