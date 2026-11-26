// inks <cell.png> <out.png> <size> <shadow hex> <mid hex> <light hex>
// Prints a traced cell (0 = background, subject tones 64..255) as a three-ink screenprint on black, RGB.
// Tone bands as in trace print: below 0.30 shadow ink, below 0.62 mid ink, above that light ink, with a soft
// step between bands and an anti-aliased silhouette.
import AppKit
let a = CommandLine.arguments
func hex(_ s: String) -> (Double, Double, Double) {
    let v = Int(s, radix: 16)!
    return (Double((v >> 16) & 255) / 255, Double((v >> 8) & 255) / 255, Double(v & 255) / 255)
}
let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: a[1])))!
let W = rep.pixelsWide, H = rep.pixelsHigh, spp = rep.samplesPerPixel, bpr = rep.bytesPerRow, d = rep.bitmapData!
let N = Int(a[3])!
let inks = [hex(a[4]), hex(a[5]), hex(a[6])]
func sample(_ x: Double, _ y: Double) -> Double {      // bilinear, 0..1
    let fx = max(0, min(Double(W - 1), x)), fy = max(0, min(Double(H - 1), y))
    let x0 = Int(fx), y0 = Int(fy), x1 = min(W - 1, x0 + 1), y1 = min(H - 1, y0 + 1)
    let tx = fx - Double(x0), ty = fy - Double(y0)
    func p(_ x: Int, _ y: Int) -> Double { Double(d[y * bpr + x * spp]) / 255 }
    return (p(x0, y0) * (1 - tx) + p(x1, y0) * tx) * (1 - ty) + (p(x0, y1) * (1 - tx) + p(x1, y1) * tx) * ty
}
func ss(_ e0: Double, _ e1: Double, _ x: Double) -> Double { let t = max(0, min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t) }
var out = [UInt8](repeating: 0, count: N * N * 4)
for y in 0..<N { for x in 0..<N {
    let v = sample((Double(x) + 0.5) * Double(W) / Double(N) - 0.5, (Double(y) + 0.5) * Double(H) / Double(N) - 0.5)
    let alpha = ss(0.04, 0.20, v)
    let t = max(0, min(1, (v - 0.25) / 0.75))
    let k1 = ss(0.27, 0.33, t), k2 = ss(0.59, 0.65, t)
    var c = [0.0, 0.0, 0.0]
    let s = inks[0], m = inks[1], l = inks[2]
    c[0] = s.0 + (m.0 - s.0) * k1; c[1] = s.1 + (m.1 - s.1) * k1; c[2] = s.2 + (m.2 - s.2) * k1
    c[0] += (l.0 - c[0]) * k2; c[1] += (l.1 - c[1]) * k2; c[2] += (l.2 - c[2]) * k2
    let o = (y * N + x) * 4
    for i in 0..<3 { out[o + i] = UInt8(max(0, min(255, c[i] * alpha * 255 + 0.5))) }
    out[o + 3] = 255
} }
let ctx = CGContext(data: &out, width: N, height: N, bitsPerComponent: 8, bytesPerRow: N * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
