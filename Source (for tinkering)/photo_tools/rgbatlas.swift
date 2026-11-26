// rgbatlas <out.jpg|out.png> <cellpx> <cols> <rows> (<image> <x0> <y0> <x1> <y1>)...
// crops each image (fractions, top-left origin), scales it into its cell, tiles the cells top row first; colour.
import AppKit
let a = CommandLine.arguments
let out = a[1], C = Int(a[2])!, cols = Int(a[3])!, rows = Int(a[4])!
let ctx = CGContext(data: nil, width: cols * C, height: rows * C, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: cols * C, height: rows * C))
ctx.interpolationQuality = .high
var i = 0, k = 5
while k + 4 < a.count {
    let img = NSImage(contentsOfFile: a[k])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    let f = a[(k + 1)...(k + 4)].map { CGFloat(Double($0)!) }
    let W = CGFloat(img.width), H = CGFloat(img.height)
    let crop = img.cropping(to: CGRect(x: f[0] * W, y: f[1] * H, width: (f[2] - f[0]) * W, height: (f[3] - f[1]) * H).integral)!
    let col = i % cols, row = i / cols
    ctx.draw(crop, in: CGRect(x: col * C, y: (rows - 1 - row) * C, width: C, height: C))
    i += 1; k += 5
}
let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
let data = out.hasSuffix(".jpg") ? rep.representation(using: .jpeg, properties: [.compressionFactor: 0.88])! : rep.representation(using: .png, properties: [:])!
try! data.write(to: URL(fileURLWithPath: out))
