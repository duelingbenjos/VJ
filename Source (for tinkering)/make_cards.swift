// Makes bc_cards.png, the deck of cards (the party's theme), from museum scans of real playing cards.
//
//   make_cards cut <scan> <out.png> x0 y0 x1 y1
//        cuts one card out of a scan of cards laid on white: finds the card (cream paper, darker or yellower
//        than the white ground) inside the rough box (pixels, top-left origin), takes its four corners from the
//        extreme points of that region and warps it straight into a 357 x 500 card, RGBA, rounded corners.
//        CARD_GROW=1.0 (default 1.006) grows or shrinks the corners about the middle, if a cut shows ground or
//        loses the border. CARD_LEVELS="lo hi" (0-255) stretches a faded card: lo goes to black, hi to white;
//        with CARD_MONO=1 the card is made grey first and printed on cream (for a faded black engraving).
//   make_cards atlas <out.png> <card.png> x 16
//        tiles sixteen cut cards into a 4 x 4 atlas of 512 px cells, each card centred with a 6 px margin top and
//        bottom (the layout cards.py expects). A file name ending in "#mirror" has its top half mirrored onto its
//        bottom half first (for a card back whose bottom carries a museum stamp).
// Use public-domain or CC0 scans only (ARTWORK SOURCES.txt lists the ones used).
import AppKit

let CW = 357, CH = 500, CELL = 512

func loadRGBA(_ path: String) -> ([UInt8], Int, Int) {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("cannot read \(path)"); exit(1)
    }
    let w = cg.width, h = cg.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return (buf, w, h)
}
func writeRGBA(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    var b = buf
    let ctx = CGContext(data: &b, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}

func cut(_ a: [String]) {
    let (px, W, H) = loadRGBA(a[2])
    func rgb(_ x: Int, _ y: Int) -> (Double, Double, Double) { let o = (y * W + x) * 4; return (Double(px[o]), Double(px[o + 1]), Double(px[o + 2])) }
    let b = a[4...7].map { Int(Double($0)!) }
    let bx0 = max(0, b[0]), by0 = max(0, b[1]), bx1 = min(W - 1, b[2]), by1 = min(H - 1, b[3])
    let bw = bx1 - bx0 + 1, bh = by1 - by0 + 1
    var m = [Bool](repeating: false, count: bw * bh)
    for y in 0..<bh { for x in 0..<bw { let (r, g, bb) = rgb(bx0 + x, by0 + y); m[y * bw + x] = (r + g + bb) / 3.0 < 236.0 || (r - bb) > 22 } }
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
    var tl = (0.0, 0.0), tr = (0.0, 0.0), bl = (0.0, 0.0), br = (0.0, 0.0)
    var sTL = Double.infinity, sTR = -Double.infinity, sBL = -Double.infinity, sBR = -Double.infinity
    for y in 0..<bh { for x in 0..<bw where lab[y * bw + x] == best {
        let X = Double(x + bx0), Y = Double(y + by0)
        if X + Y < sTL { sTL = X + Y; tl = (X, Y) }
        if X - Y > sTR { sTR = X - Y; tr = (X, Y) }
        if Y - X > sBL { sBL = Y - X; bl = (X, Y) }
        if X + Y > sBR { sBR = X + Y; br = (X, Y) }
    } }
    let cx = (tl.0 + tr.0 + bl.0 + br.0) / 4, cy = (tl.1 + tr.1 + bl.1 + br.1) / 4
    let grow = Double(ProcessInfo.processInfo.environment["CARD_GROW"] ?? "1.006")!
    func g(_ p: (Double, Double)) -> (Double, Double) { (cx + (p.0 - cx) * grow, cy + (p.1 - cy) * grow) }
    tl = g(tl); tr = g(tr); bl = g(bl); br = g(br)
    print(String(format: "%@: corners %.0f,%.0f  %.0f,%.0f  %.0f,%.0f  %.0f,%.0f", (a[3] as NSString).lastPathComponent, tl.0, tl.1, tr.0, tr.1, bl.0, bl.1, br.0, br.1))
    func sample(_ x: Double, _ y: Double) -> (Double, Double, Double) {
        let x0 = max(0, min(W - 2, Int(floor(x)))), y0 = max(0, min(H - 2, Int(floor(y))))
        let fx = max(0, min(1, x - Double(x0))), fy = max(0, min(1, y - Double(y0)))
        let p00 = rgb(x0, y0), p10 = rgb(x0 + 1, y0), p01 = rgb(x0, y0 + 1), p11 = rgb(x0 + 1, y0 + 1)
        func l(_ a: Double, _ b: Double, _ t: Double) -> Double { a + (b - a) * t }
        return (l(l(p00.0, p10.0, fx), l(p01.0, p11.0, fx), fy), l(l(p00.1, p10.1, fx), l(p01.1, p11.1, fx), fy), l(l(p00.2, p10.2, fx), l(p01.2, p11.2, fx), fy))
    }
    var out = [UInt8](repeating: 0, count: CW * CH * 4)
    let lv = (ProcessInfo.processInfo.environment["CARD_LEVELS"] ?? "0 255").split(separator: " ").map { Double($0)! }
    func lev(_ v: Double) -> Double { max(0, min(255, (v - lv[0]) / (lv[1] - lv[0]) * 255)) }
    let rad = 0.075 * Double(CH), SS = 3
    for y in 0..<CH { for x in 0..<CW {
        var acc = (0.0, 0.0, 0.0)
        for sy in 0..<SS { for sx in 0..<SS {
            let u = (Double(x) + (Double(sx) + 0.5) / Double(SS)) / Double(CW), v = (Double(y) + (Double(sy) + 0.5) / Double(SS)) / Double(CH)
            let top = (tl.0 + (tr.0 - tl.0) * u, tl.1 + (tr.1 - tl.1) * u), bot = (bl.0 + (br.0 - bl.0) * u, bl.1 + (br.1 - bl.1) * u)
            let s = sample(top.0 + (bot.0 - top.0) * v, top.1 + (bot.1 - top.1) * v)
            acc = (acc.0 + s.0, acc.1 + s.1, acc.2 + s.2)
        } }
        let n = Double(SS * SS)
        if ProcessInfo.processInfo.environment["CARD_MONO"] != nil {        // a faded black engraving: grey, stretched, on cream
            let g = lev((0.30 * acc.0 + 0.59 * acc.1 + 0.11 * acc.2) / n) * n
            acc = (g * 0.97, g * 0.93, g * 0.84)
        } else { acc = (lev(acc.0 / n) * n, lev(acc.1 / n) * n, lev(acc.2 / n) * n) }
        let qx = max(0, abs(Double(x) + 0.5 - Double(CW) / 2) - (Double(CW) / 2 - rad)), qy = max(0, abs(Double(y) + 0.5 - Double(CH) / 2) - (Double(CH) / 2 - rad))
        let al = max(0, min(1, rad - (qx * qx + qy * qy).squareRoot() + 0.5))
        let o = (y * CW + x) * 4
        out[o] = UInt8(max(0, min(255, acc.0 / n * al + 0.5))); out[o + 1] = UInt8(max(0, min(255, acc.1 / n * al + 0.5)))
        out[o + 2] = UInt8(max(0, min(255, acc.2 / n * al + 0.5))); out[o + 3] = UInt8(al * 255 + 0.5)
    } }
    writeRGBA(out, CW, CH, a[3])
}

func atlas(_ a: [String]) {
    let files = Array(a[3...])
    guard files.count == 16 else { print("atlas needs 16 cards, got \(files.count)"); exit(1) }
    let N = CELL * 4
    var out = [UInt8](repeating: 0, count: N * N * 4)
    for (i, f) in files.enumerated() {
        let mirror = f.hasSuffix("#mirror")
        let path = mirror ? String(f.dropLast(7)) : f
        var (px, w, h) = loadRGBA(path)
        precondition(w == CW && h == CH, "\(path): expected \(CW) x \(CH)")
        if mirror { for y in (h / 2)..<h { for x in 0..<w { for k in 0..<4 { px[(y * w + x) * 4 + k] = px[((h - 1 - y) * w + x) * 4 + k] } } } }
        let ox = (i % 4) * CELL + (CELL - CW) / 2, oy = (i / 4) * CELL + (CELL - CH) / 2
        for y in 0..<h { for x in 0..<w { for k in 0..<4 { out[((oy + y) * N + ox + x) * 4 + k] = px[(y * w + x) * 4 + k] } } }
    }
    writeRGBA(out, N, N, a[2])
    print("\((a[2] as NSString).lastPathComponent): 16 cards")
}

let a = CommandLine.arguments
if a.count >= 8 && a[1] == "cut" { cut(a) }
else if a.count >= 3 && a[1] == "atlas" { atlas(a) }
else { print("usage: make_cards cut <scan> <out.png> x0 y0 x1 y1  |  make_cards atlas <out.png> <card.png> x 16"); exit(1) }
