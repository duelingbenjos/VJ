// band <in> <out.png> ax ay bx by halfwidth   (pixels) paint white everywhere outside the capsule around segment A-B
import AppKit
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let v = a[3...7].map { Double($0)! }
let (ax, ay, bx, by, hw) = (v[0], v[1], v[2], v[3], v[4])
let w = cg.width, h = cg.height
let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
let dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy
for y in 0..<h { for x in 0..<w {
    let t = max(0, min(1, ((Double(x) - ax) * dx + (Double(y) - ay) * dy) / L2))
    let px = ax + t * dx - Double(x), py = ay + t * dy - Double(y)
    if px * px + py * py > hw * hw { let o = (y * w + x) * 4; p[o] = 255; p[o + 1] = 255; p[o + 2] = 255; p[o + 3] = 255 }
} }
try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
