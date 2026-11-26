// crop <in> <out.png> x0 y0 x1 y1 [fill x0 y0 x1 y1 ...]  fractions of width/height, top-left origin;
// optional "fill" rects (fractions of the cropped image) are painted with the colour sampled at the crop's top-left corner
import AppKit
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let W = CGFloat(cg.width), H = CGFloat(cg.height)
let f = a[3...6].map { CGFloat(Double($0)!) }
let r = CGRect(x: f[0] * W, y: f[1] * H, width: (f[2] - f[0]) * W, height: (f[3] - f[1]) * H).integral
var c = cg.cropping(to: r)!
if a.count > 7 && a[7] == "fill" {
    let w = c.width, h = c.height
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(c, in: CGRect(x: 0, y: 0, width: w, height: h))
    let p = ctx.data!.assumingMemoryBound(to: UInt8.self), bpr = ctx.bytesPerRow
    // top-left pixel lives in the last row of the bitmap memory? CGContext memory is top row first.
    let col = CGColor(red: CGFloat(p[0]) / 255, green: CGFloat(p[1]) / 255, blue: CGFloat(p[2]) / 255, alpha: 1)
    _ = bpr
    ctx.setFillColor(col)
    var i = 8
    while i + 3 < a.count {
        let q = a[i...i+3].map { CGFloat(Double($0)!) }
        ctx.fill(CGRect(x: q[0] * CGFloat(w), y: (1 - q[3]) * CGFloat(h), width: (q[2] - q[0]) * CGFloat(w), height: (q[3] - q[1]) * CGFloat(h)))
        i += 4
    }
    c = ctx.makeImage()!
}
try! NSBitmapImageRep(cgImage: c).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
