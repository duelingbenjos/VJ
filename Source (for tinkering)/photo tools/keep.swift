// keep <in> <out.png> x1 y1 x2 y2 ...   (pixels) paint white everywhere outside the polygon
import AppKit
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let v = a[3...].map { Double($0)! }
let pts = stride(from: 0, to: v.count - 1, by: 2).map { (v[$0], v[$0 + 1]) }
let w = cg.width, h = cg.height
let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
func inside(_ x: Double, _ y: Double) -> Bool {
    var c = false; var j = pts.count - 1
    for i in 0..<pts.count { let (xi, yi) = pts[i], (xj, yj) = pts[j]
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { c.toggle() }; j = i }
    return c
}
for y in 0..<h { for x in 0..<w where !inside(Double(x), Double(y)) { let o = (y * w + x) * 4; p[o] = 255; p[o + 1] = 255; p[o + 2] = 255; p[o + 3] = 255 } }
try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
