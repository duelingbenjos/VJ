// montage <out.jpg> <cols> <cellpx> <img> ...   tiles colour previews with an index number on each
import AppKit
let a = CommandLine.arguments
let out = a[1], cols = Int(a[2])!, C = Int(a[3])!, files = Array(a[4...])
let rows = (files.count + cols - 1) / cols
let W = cols * C, H = rows * C
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0,
                    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red: 0.15, green: 0.15, blue: 0.15, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)
for (i, f) in files.enumerated() {
    let col = i % cols, row = i / cols
    let ox = CGFloat(col * C), oy = CGFloat(H - (row + 1) * C)
    if let img = NSImage(contentsOfFile: f), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) {
        let s = min(CGFloat(C - 4) / CGFloat(cg.width), CGFloat(C - 4) / CGFloat(cg.height))
        let dw = CGFloat(cg.width) * s, dh = CGFloat(cg.height) * s
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: ox + (CGFloat(C) - dw) / 2, y: oy + (CGFloat(C) - dh) / 2, width: dw, height: dh))
    }
    let label = (f as NSString).lastPathComponent.replacingOccurrences(of: ".jpg", with: "").replacingOccurrences(of: ".png", with: "")
    let attrs: [NSAttributedString.Key: Any] = [.font: NSFont.boldSystemFont(ofSize: CGFloat(C) / 11),
        .foregroundColor: NSColor.yellow, .backgroundColor: NSColor.black]
    NSAttributedString(string: " \(label) ", attributes: attrs).draw(at: NSPoint(x: ox + 3, y: oy + CGFloat(C) - CGFloat(C) / 8))
}
let cg = ctx.makeImage()!
try! NSBitmapImageRep(cgImage: cg).representation(using: .jpeg, properties: [.compressionFactor: 0.8])!.write(to: URL(fileURLWithPath: out))
