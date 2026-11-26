// baro <in> <out.png> cx cy r fillr   (fractions of the image width) crops a round dial into a 1024 x 1024 RGB cell,
// black outside the rim, and repaints the middle (radius fillr) in the dial's own colour, so the maker's name and the
// photographed hands are gone and the shader can draw its own needle.
import AppKit
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let cx = Double(a[3])!, cy = Double(a[4])!, rr = Double(a[5])!, fr = Double(a[6])!
// optional wedges to repaint as well: degrees clockwise from up (centre, half width) and radii r0 r1
var wedges: [(Double, Double, Double, Double)] = []
var wi = 7
while wi + 3 < a.count { wedges.append((Double(a[wi])!, Double(a[wi + 1])!, Double(a[wi + 2])!, Double(a[wi + 3])!)); wi += 4 }
let N = 1024
let W = Double(cg.width)
let ctx = CGContext(data: nil, width: N, height: N, bitsPerComponent: 8, bytesPerRow: N * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: N, height: N))
// map the dial's bounding square onto the cell (CG y is up; the image's cy is measured from the top)
let s = Double(N) / (2 * rr * W)
let H = Double(cg.height)
ctx.interpolationQuality = .high
ctx.translateBy(x: CGFloat(Double(N) / 2 - cx * W * s), y: CGFloat(Double(N) / 2 - (H - cy * W) * s))
ctx.scaleBy(x: CGFloat(s), y: CGFloat(s))
ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
// average dial colour in a ring just outside the fill, ignoring the dark lettering
var sr = 0.0, sg = 0.0, sb = 0.0, n = 0.0
for y in 0..<N { for x in 0..<N {
    let dx = (Double(x) + 0.5) / Double(N) - 0.5, dy = (Double(y) + 0.5) / Double(N) - 0.5
    let r = (dx * dx + dy * dy).squareRoot() / 0.5 * rr
    let o = (y * N + x) * 4
    let lum = (Double(p[o]) + Double(p[o + 1]) + Double(p[o + 2])) / 765
    if r > fr * 0.80 && r < fr && lum > 0.55 { sr += Double(p[o]); sg += Double(p[o + 1]); sb += Double(p[o + 2]); n += 1 }
} }
sr /= n; sg /= n; sb /= n
for y in 0..<N { for x in 0..<N {
    let dx = (Double(x) + 0.5) / Double(N) - 0.5, dy = (Double(y) + 0.5) / Double(N) - 0.5
    let r = (dx * dx + dy * dy).squareRoot() / 0.5 * rr
    let o = (y * N + x) * 4
    if r > rr { p[o] = 0; p[o + 1] = 0; p[o + 2] = 0; p[o + 3] = 255; continue }
    var k = min(max((fr - r) / (fr * 0.06), 0), 1)          // soft edge
    var th = atan2(dx, -dy) * 180 / Double.pi; if th < 0 { th += 360 }
    for (wc, wh, r0, r1) in wedges {
        var d = abs(th - wc); if d > 180 { d = 360 - d }
        let kw = min(max((wh - d) / 2.0, 0), 1) * min(max((r1 - r) / 0.006, 0), 1) * min(max((r - r0) / 0.006 + 1, 0), 1)
        k = max(k, kw)
    }
    let shade = 1.04 - 0.10 * (r / fr)                        // a little brighter in the middle, like the photo
    for (c, v) in [(0, sr), (1, sg), (2, sb)] {
        let target = min(v * shade, 255)
        p[o + c] = UInt8(Double(p[o + c]) * (1 - k) + target * k + 0.5)
    }
    p[o + 3] = 255
} }
try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
print("dial colour", Int(sr), Int(sg), Int(sb))
