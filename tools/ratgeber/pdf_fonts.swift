// Prints the fonts the PDFs use, one "file<TAB>font" line each (every page's /Resources /Font, incl. XObjects).
// Chrome writes its fonts as Type3 glyph fonts without /BaseFont, so the name comes from /FontDescriptor /FontName.
// Usage: swift pdf_fonts.swift a.pdf [b.pdf …]
import CoreGraphics
import Foundation

var names = Set<String>()

func fonts(in resources: CGPDFDictionaryRef, depth: Int = 0) {
    var fontDict: CGPDFDictionaryRef?
    if CGPDFDictionaryGetDictionary(resources, "Font", &fontDict), let fontDict {
        CGPDFDictionaryApplyBlock(fontDict, { _, object, _ in
            var font: CGPDFDictionaryRef?
            if CGPDFObjectGetValue(object, .dictionary, &font), let font {
                var base: UnsafePointer<CChar>?
                var descriptor: CGPDFDictionaryRef?
                if CGPDFDictionaryGetName(font, "BaseFont", &base), let base {
                    names.insert(String(cString: base))
                } else if CGPDFDictionaryGetDictionary(font, "FontDescriptor", &descriptor), let descriptor,
                          CGPDFDictionaryGetName(descriptor, "FontName", &base), let base {
                    names.insert(String(cString: base))
                } else {
                    names.insert("(unnamed)")
                }
            }
            return true
        }, nil)
    }
    guard depth < 4 else { return }
    var xobjects: CGPDFDictionaryRef?
    if CGPDFDictionaryGetDictionary(resources, "XObject", &xobjects), let xobjects {
        CGPDFDictionaryApplyBlock(xobjects, { _, object, _ in
            var stream: CGPDFStreamRef?
            if CGPDFObjectGetValue(object, .stream, &stream), let stream, let dict = CGPDFStreamGetDictionary(stream) {
                var inner: CGPDFDictionaryRef?
                if CGPDFDictionaryGetDictionary(dict, "Resources", &inner), let inner { fonts(in: inner, depth: depth + 1) }
            }
            return true
        }, nil)
    }
}

for path in CommandLine.arguments.dropFirst() {
    names.removeAll()
    let doc = CGPDFDocument(URL(fileURLWithPath: path) as CFURL)!
    for index in 1...doc.numberOfPages {
        guard let dict = doc.page(at: index)?.dictionary else { continue }
        var resources: CGPDFDictionaryRef?
        if CGPDFDictionaryGetDictionary(dict, "Resources", &resources), let resources { fonts(in: resources) }
    }
    for name in names.sorted() { print("\(path)\t\(name)") }
}
