// cardcut <sheet> <out.png> x0 y0 x1 y1 [W H]
// Cuts one playing card out of a museum scan of a sheet of cards laid on white: finds the card (cream paper,
// darker or yellower than the white ground) inside the rough box (pixels, top-left origin), takes its four
// corners from the extreme points of that region, and warps the quad into a W x H (default 366 x 512)
// straight-on card, RGBA, rounded corners in the alpha.
import AppKit

let a = CommandLine.arguments
guard a.count >= 7, let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("usage: cardcut <sheet> <out.png> x0 y0 x1 y1 [W H]"); exit(1)
}
let W = cg.width, H = cg.height
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
let px = ctx.data!.assumingMemoryBound(to: UInt8.self)      // top row first
func rgb(_ x: Int, _ y: Int) -> (Double, Double, Double) {
    let o = (y * W + x) * 4; return (Double(px[o]), Double(px[o + 1]), Double(px[o + 2]))
}
let b = a[3...6].map { Int(Double($0)!) }
let bx0 = max(0, b[0]), by0 = max(0, b[1]), bx1 = min(W - 1, b[2]), by1 = min(H - 1, b[3])
let OW = a.count > 8 ? Int(a[7])! : 366, OH = a.count > 8 ? Int(a[8])! : 512
let TH = Double(ProcessInfo.processInfo.environment["CARD_TH"] ?? "22")!
// card pixels inside the box
let bw = bx1 - bx0 + 1, bh = by1 - by0 + 1
var m = [Bool](repeating: false, count: bw * bh)
for y in 0..<bh { for x in 0..<bw {
    let (r, g, bb) = rgb(bx0 + x, by0 + y)
    m[y * bw + x] = (r + g + bb) / 3.0 < 236.0 || (r - bb) > TH
} }
// largest 4-connected component
var lab = [Int](repeating: -1, count: bw * bh); var best = -1, bestN = 0, nl = 0
for s in 0..<(bw * bh) where m[s] && lab[s] < 0 {
    var st = [s]; lab[s] = nl; var n = 0
    while let p = st.popLast() {
        n += 1; let x = p % bw, y = p / bw
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let nx = x + dx, ny = y + dy
            if nx >= 0 && ny >= 0 && nx < bw && ny < bh { let q = ny * bw + nx; if m[q] && lab[q] < 0 { lab[q] = nl; st.append(q) } }
        }
    }
    if n > bestN { bestN = n; best = nl }; nl += 1
}
// fill each row of the component between its leftmost and rightmost pixels (the picture inside may be white)
var tl = (0.0, 0.0), tr = (0.0, 0.0), bl = (0.0, 0.0), br = (0.0, 0.0)
var sTL = Double.infinity, sTR = -Double.infinity, sBL = -Double.infinity, sBR = -Double.infinity
for y in 0..<bh { for x in 0..<bw where lab[y * bw + x] == best {
    let X = Double(x + bx0), Y = Double(y + by0)
    if X + Y < sTL { sTL = X + Y; tl = (X, Y) }
    if X - Y > sTR { sTR = X - Y; tr = (X, Y) }
    if Y - X > sBL { sBL = Y - X; bl = (X, Y) }
    if X + Y > sBR { sBR = X + Y; br = (X, Y) }
} }
// extreme points sit on the rounded corners, a little inside the true corners; push them out along the diagonal
let cx = (tl.0 + tr.0 + bl.0 + br.0) / 4, cy = (tl.1 + tr.1 + bl.1 + br.1) / 4
let grow = Double(ProcessInfo.processInfo.environment["CARD_GROW"] ?? "1.012")!
func g(_ p: (Double, Double)) -> (Double, Double) { (cx + (p.0 - cx) * grow, cy + (p.1 - cy) * grow) }
tl = g(tl); tr = g(tr); bl = g(bl); br = g(br)
print(String(format: "corners tl %.0f,%.0f tr %.0f,%.0f bl %.0f,%.0f br %.0f,%.0f  (%d px)", tl.0, tl.1, tr.0, tr.1, bl.0, bl.1, br.0, br.1, bestN))
func sample(_ x: Double, _ y: Double) -> (Double, Double, Double) {
    let x0 = max(0, min(W - 2, Int(floor(x)))), y0 = max(0, min(H - 2, Int(floor(y))))
    let fx = max(0, min(1, x - Double(x0))), fy = max(0, min(1, y - Double(y0)))
    let p00 = rgb(x0, y0), p10 = rgb(x0 + 1, y0), p01 = rgb(x0, y0 + 1), p11 = rgb(x0 + 1, y0 + 1)
    func l(_ a: Double, _ b: Double, _ t: Double) -> Double { a + (b - a) * t }
    return (l(l(p00.0, p10.0, fx), l(p01.0, p11.0, fx), fy), l(l(p00.1, p10.1, fx), l(p01.1, p11.1, fx), fy), l(l(p00.2, p10.2, fx), l(p01.2, p11.2, fx), fy))
}
var out = [UInt8](repeating: 0, count: OW * OH * 4)
let rad = 0.055 * Double(OH)
let SS = 3
for y in 0..<OH { for x in 0..<OW {
    var acc = (0.0, 0.0, 0.0)
    for sy in 0..<SS { for sx in 0..<SS {
        let u = (Double(x) + (Double(sx) + 0.5) / Double(SS)) / Double(OW), v = (Double(y) + (Double(sy) + 0.5) / Double(SS)) / Double(OH)
        let top = (tl.0 + (tr.0 - tl.0) * u, tl.1 + (tr.1 - tl.1) * u), bot = (bl.0 + (br.0 - bl.0) * u, bl.1 + (br.1 - bl.1) * u)
        let s = sample(top.0 + (bot.0 - top.0) * v, top.1 + (bot.1 - top.1) * v)
        acc = (acc.0 + s.0, acc.1 + s.1, acc.2 + s.2)
    } }
    let n = Double(SS * SS)
    // rounded-corner alpha, anti-aliased
    let qx = max(0, abs(Double(x) + 0.5 - Double(OW) / 2) - (Double(OW) / 2 - rad)), qy = max(0, abs(Double(y) + 0.5 - Double(OH) / 2) - (Double(OH) / 2 - rad))
    let al = max(0, min(1, rad - (qx * qx + qy * qy).squareRoot() + 0.5))
    let o = (y * OW + x) * 4
    out[o] = UInt8(min(255, acc.0 / n * al + 0.5)); out[o + 1] = UInt8(min(255, acc.1 / n * al + 0.5)); out[o + 2] = UInt8(min(255, acc.2 / n * al + 0.5)); out[o + 3] = UInt8(al * 255 + 0.5)
} }
let oc = CGContext(data: &out, width: OW, height: OH, bitsPerComponent: 8, bytesPerRow: OW * 4, space: CGColorSpaceCreateDeviceRGB(),
                   bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
try! NSBitmapImageRep(cgImage: oc.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
