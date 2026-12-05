// Draws the rave flyer's sheet (bc_xflyer.png, 2048 x 2048) for the Mixer's "raveflyer" source (mixer_parts/xmas_flyer.py).
// Run by make_flyer.py, which writes the PNG (straight alpha: the type cells keep data under a clear alpha).
// Everything here is drawn or rendered by this file: no photographs, no clip art, no real names.
//
//   y    0- 511, x    0-2047   CHRISTMAS   the chrome type, as data: R face coverage; on the face G, B its bevel
//   y  512-1023, x    0-1023   LAST        normal (x, y; 0.5 = flat); off the face G the extrusion's depth (0 at the
//                                          face, 1 at the back) and B 1 on the black outline; A the whole letter
//                                          (face, extrusion and outline)
//   y  512-1279, x 1024-1535   the mascot: a robot snowman, ray-marched like early-90s CGI chrome (RGBA)
//   clutter cells, 512 x 256 each, RGBA (straight alpha), numbered as CLUTTER below:
//        cells 0-11 at y 1280 + 256 * row (row 0-2), x 512 * col (col 0-3), cell = 4 * row + col
//        cells 12-13 at y 1024, x 0 and 512
//        cells 14-16 at x 1536, y 512, 768, 1024
// usage: flyer_draw <out.rgba>
import AppKit

let SW = 2048, SH = 2048
var sheet = [UInt8](repeating: 0, count: SW * SH * 4)

func put(_ x: Int, _ y: Int, _ r: Double, _ g: Double, _ b: Double, _ a: Double) {
    let i = (y * SW + x) * 4
    sheet[i] = UInt8(max(0, min(255, (r * 255).rounded()))); sheet[i + 1] = UInt8(max(0, min(255, (g * 255).rounded())))
    sheet[i + 2] = UInt8(max(0, min(255, (b * 255).rounded()))); sheet[i + 3] = UInt8(max(0, min(255, (a * 255).rounded())))
}

// ---------------------------------------------------------------- the chrome type
// coverage of one word, fitted into w x h (leaving the right and bottom for the extrusion and the left/top for the outline)
func wordMask(_ txt: String, _ w: Int, _ h: Int) -> [Double] {
    var buf = [UInt8](repeating: 0, count: w * h)
    let font = NSFont(name: "Arial-Black", size: 200)!
    let attrs: [NSAttributedString.Key: Any] = [.font: font, .kern: -6.0, .foregroundColor: NSColor.white]
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: txt, attributes: attrs))
    buf.withUnsafeMutableBytes { p in
        let g = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                          space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        g.setFillColor(gray: 0, alpha: 1); g.fill(CGRect(x: 0, y: 0, width: w, height: h))
        g.setFillColor(gray: 1, alpha: 1)
        let b = CTLineGetBoundsWithOptions(line, .useGlyphPathBounds)
        let slant: CGFloat = 0.22
        let bw = b.width + slant * b.height
        let k = min(0.86 * CGFloat(w) / bw, 0.70 * CGFloat(h) / b.height)
        // centre a little up and left: the extrusion goes down and right
        g.translateBy(x: CGFloat(w) * 0.5 - 0.022 * CGFloat(w) * 0.5, y: CGFloat(h) * 0.5 + 0.03 * CGFloat(h))
        g.concatenate(CGAffineTransform(a: 1, b: 0, c: slant, d: 1, tx: 0, ty: 0))
        g.scaleBy(x: k * 1.04, y: k)
        g.textPosition = CGPoint(x: -b.midX, y: -b.midY)
        CTLineDraw(line, g)
    }
    return buf.map { Double($0) / 255.0 }
}

// chamfer distance (3-4, in pixels) from every pixel where inside[i] is false to the nearest where it is true
func distTo(_ inside: [Bool], _ w: Int, _ h: Int) -> [Double] {
    let big = 1e9
    var d = inside.map { $0 ? 0.0 : big }
    for y in 0..<h { for x in 0..<w {
        let i = y * w + x; var v = d[i]
        if x > 0 { v = min(v, d[i - 1] + 1) }
        if y > 0 { v = min(v, d[i - w] + 1); if x > 0 { v = min(v, d[i - w - 1] + 1.4142) }; if x < w - 1 { v = min(v, d[i - w + 1] + 1.4142) } }
        d[i] = v } }
    for y in stride(from: h - 1, through: 0, by: -1) { for x in stride(from: w - 1, through: 0, by: -1) {
        let i = y * w + x; var v = d[i]
        if x < w - 1 { v = min(v, d[i + 1] + 1) }
        if y < h - 1 { v = min(v, d[i + w] + 1); if x < w - 1 { v = min(v, d[i + w + 1] + 1.4142) }; if x > 0 { v = min(v, d[i + w - 1] + 1.4142) } }
        d[i] = v } }
    return d
}

func blur(_ a: [Double], _ w: Int, _ h: Int, _ r: Int) -> [Double] {
    var t = a, o = a
    for y in 0..<h { for x in 0..<w { var s = 0.0, n = 0.0
        for k in -r...r { let xx = x + k; if xx >= 0 && xx < w { s += a[y * w + xx]; n += 1 } }
        t[y * w + x] = s / n } }
    for y in 0..<h { for x in 0..<w { var s = 0.0, n = 0.0
        for k in -r...r { let yy = y + k; if yy >= 0 && yy < h { s += t[yy * w + x]; n += 1 } }
        o[y * w + x] = s / n } }
    return o
}

func typeCell(_ txt: String, _ ox: Int, _ oy: Int, _ w: Int, _ h: Int) {
    let cov = wordMask(txt, w, h)
    let inside = cov.map { $0 >= 0.5 }
    let din = distTo(inside.map { !$0 }, w, h)           // inside: distance to the outside
    let B = 15.0
    var ht = [Double](repeating: 0, count: w * h)
    for i in 0..<(w * h) where inside[i] { let t = min(din[i] / B, 1.0); ht[i] = 1.0 - (1.0 - t) * (1.0 - t) }
    ht = blur(blur(ht, w, h, 2), w, h, 1)
    // the extrusion: down and right, D pixels deep
    let D = 34, ex = 1.0, ey = 0.8
    var depth = [Double](repeating: -1, count: w * h)
    for s in stride(from: D, through: 1, by: -1) {
        let dx = Int((Double(s) * ex).rounded()), dy = Int((Double(s) * ey).rounded())
        for y in 0..<h { for x in 0..<w {
            let sx = x - dx, sy = y - dy
            if sx >= 0 && sy >= 0 && inside[sy * w + sx] && !inside[y * w + x] { depth[y * w + x] = Double(s) / Double(D) }
        } }
    }
    let foot = (0..<(w * h)).map { inside[$0] || depth[$0] >= 0 }
    let dout = distTo(foot, w, h)
    let O = 6.0
    for y in 0..<h { for x in 0..<w {
        let i = y * w + x
        var nx = 0.0, ny = 0.0
        if x > 0 && x < w - 1 && y > 0 && y < h - 1 {
            nx = -(ht[i + 1] - ht[i - 1]) * 0.5 * B * 0.9
            ny = -(ht[i + w] - ht[i - w]) * 0.5 * B * 0.9
        }
        let l = sqrt(nx * nx + ny * ny + 1)
        nx /= l; ny /= l
        let a = foot[i] ? 1.0 : max(0, min(1, O + 0.5 - dout[i]))
        if cov[i] > 0.02 {
            put(ox + x, oy + y, cov[i], 0.5 + 0.5 * nx, 0.5 + 0.5 * ny, max(a, cov[i]))
        } else if depth[i] >= 0 {
            put(ox + x, oy + y, 0, depth[i], 0, 1)
        } else {
            put(ox + x, oy + y, 0, 1, 1, a)
        }
    } }
}

typeCell("CHRISTMAS", 0, 0, 2048, 512)
typeCell("LAST", 0, 512, 1024, 512)

// ---------------------------------------------------------------- the mascot: a ray-marched robot snowman
typealias V = SIMD3<Double>
func len(_ v: V) -> Double { (v * v).sum().squareRoot() }
func norm(_ v: V) -> V { v / len(v) }
func dot(_ a: V, _ b: V) -> Double { (a * b).sum() }
func sdSphere(_ p: V, _ c: V, _ r: Double) -> Double { len(p - c) - r }
func sdCapsule(_ p: V, _ a: V, _ b: V, _ r: Double) -> Double {
    let pa = p - a, ba = b - a
    let h = max(0, min(1, dot(pa, ba) / dot(ba, ba)))
    return len(pa - ba * h) - r
}
func sdCylY(_ p: V, _ c: V, _ r: Double, _ hh: Double) -> Double {   // vertical capped cylinder
    let q = p - c
    let dx = (q.x * q.x + q.z * q.z).squareRoot() - r, dy = abs(q.y) - hh
    return min(max(dx, dy), 0) + len(V(max(dx, 0), max(dy, 0), 0))
}
func sdBox(_ p: V, _ c: V, _ b: V, _ r: Double) -> Double {
    let d0 = p - c
    let q = V(abs(d0.x), abs(d0.y), abs(d0.z)) - b
    return len(V(max(q.x, 0), max(q.y, 0), max(q.z, 0))) + min(max(q.x, max(q.y, q.z)), 0) - r
}
// materials: 0 snow-chrome, 1 black chrome (hat, joints), 2 red visor (glows), 3 orange nose, 4 gold, 5 green light
func scene(_ p: V) -> (Double, Int) {
    var d = 1e9, m = 0
    func u(_ dd: Double, _ mm: Int) { if dd < d { d = dd; m = mm } }
    u(sdSphere(p, V(0, 1.25, 0), 0.95), 0)                                  // bottom (y up here)
    u(sdSphere(p, V(0, 2.55, 0), 0.68), 0)                                  // middle
    u(sdBox(p, V(0, 3.48, 0), V(0.40, 0.34, 0.36), 0.12), 0)               // the head: a rounded box (robot)
    u(sdBox(p, V(0, 3.52, 0.43), V(0.36, 0.07, 0.05), 0.03), 2)            // visor
    u(sdCapsule(p, V(0, 3.36, 0.48), V(0, 3.30, 0.82), 0.065), 3)          // carrot nose
    u(sdCylY(p, V(0, 3.98, 0), 0.50, 0.035), 1)                             // hat brim
    u(sdCylY(p, V(0, 4.30, 0), 0.34, 0.30), 1)                              // hat crown
    u(sdCylY(p, V(0, 4.08, 0), 0.355, 0.06), 4)                             // gold band
    u(sdCapsule(p, V(0, 4.6, 0), V(0.12, 5.0, 0), 0.025), 1)                // antenna
    u(sdSphere(p, V(0.12, 5.05, 0), 0.09), 2)
    // headphones: a band over the hat and two cups
    u(sdSphere(p, V(-0.56, 3.48, 0), 0.20), 1); u(sdSphere(p, V(0.56, 3.48, 0), 0.20), 1)
    // arms: segmented robot arms, one up (a raver's hand in the air), one out
    u(sdCapsule(p, V(0.6, 2.75, 0), V(1.25, 3.25, 0.1), 0.085), 1)
    u(sdCapsule(p, V(1.25, 3.25, 0.1), V(1.45, 4.05, 0.15), 0.075), 1)
    u(sdSphere(p, V(1.25, 3.25, 0.1), 0.13), 4); u(sdSphere(p, V(1.47, 4.15, 0.15), 0.16), 0)
    u(sdCapsule(p, V(-0.6, 2.6, 0), V(-1.3, 2.25, 0.25), 0.085), 1)
    u(sdCapsule(p, V(-1.3, 2.25, 0.25), V(-1.55, 1.8, 0.45), 0.075), 1)
    u(sdSphere(p, V(-1.3, 2.25, 0.25), 0.13), 4); u(sdSphere(p, V(-1.58, 1.72, 0.47), 0.15), 0)
    // buttons: lights down the front
    for (i, y) in [2.85, 2.5, 2.15].enumerated() { u(sdSphere(p, V(0, y, 0.66 - 0.06 * Double(i) - (y < 2.3 ? 0.02 : 0)), 0.075), i == 1 ? 5 : 2) }
    u(sdSphere(p, V(-0.22, 1.55, 0.86), 0.08), 5); u(sdSphere(p, V(0.22, 1.55, 0.86), 0.08), 2)
    return (d, m)
}
func env(_ r: V) -> V {   // the 90s render's world: a gradient sky, a hard horizon, a checkered floor
    if r.y > 0 {
        let t = pow(r.y, 0.6)
        return V(0.95, 0.85, 1.0) * (1 - t) + V(0.10, 0.25, 0.85) * t
    }
    let t = -0.9 / min(r.y, -0.02)
    let fx = r.x * t, fz = r.z * t
    let ck = (Int(floor(fx * 1.2)) + Int(floor(fz * 1.2))) & 1
    let fog = min(1, t / 9.0)
    let base = ck == 0 ? V(0.85, 0.15, 0.55) : V(0.15, 0.05, 0.35)
    return base * (1 - fog) + V(0.9, 0.6, 0.9) * fog
}
func shade(_ p: V, _ m: Int, _ rd: V) -> V {
    let e = 0.0015
    let n = norm(V(scene(p + V(e, 0, 0)).0 - scene(p - V(e, 0, 0)).0, scene(p + V(0, e, 0)).0 - scene(p - V(0, e, 0)).0,
                   scene(p + V(0, 0, e)).0 - scene(p - V(0, 0, e)).0))
    let L = norm(V(-0.5, 0.8, 0.6))
    let dif = max(0, dot(n, L))
    let r = rd - n * (2 * dot(rd, n))
    let spec = pow(max(0, dot(r, L)), 40)
    let fres = 0.25 + 0.75 * pow(1 - max(0, -dot(rd, n)), 3)
    var c: V
    switch m {
    case 0: c = V(0.82, 0.88, 1.0) * (0.35 + 0.5 * dif) * 0.6 + env(r) * (0.45 + 0.4 * fres)
    case 1: c = V(0.05, 0.05, 0.1) * dif + env(r) * (0.30 + 0.5 * fres)
    case 2: c = V(1.0, 0.1, 0.15) * (0.75 + 0.25 * dif) + V(1, 0.6, 0.6) * spec
    case 3: c = V(1.0, 0.45, 0.05) * (0.4 + 0.6 * dif) + V(1, 1, 1) * spec * 0.5
    case 4: c = V(1.0, 0.75, 0.2) * (0.3 + 0.4 * dif) + env(r) * V(1.0, 0.8, 0.3) * 0.6
    default: c = V(0.1, 1.0, 0.35) * (0.75 + 0.25 * dif) + V(0.6, 1, 0.7) * spec
    }
    return c + V(1, 1, 1) * spec * (m <= 1 ? 0.9 : 0.3)
}
func mascot(_ ox: Int, _ oy: Int, _ w: Int, _ h: Int) {
    let cam = V(0.9, 3.0, 9.0), look = V(0.0, 2.85, 0)
    let fw = norm(look - cam)
    let rgt = norm(V(-fw.z, 0, fw.x))
    let upv = V(rgt.y * fw.z - rgt.z * fw.y, rgt.z * fw.x - rgt.x * fw.z, rgt.x * fw.y - rgt.y * fw.x)
    let ss = 3
    for y in 0..<h { for x in 0..<w {
        var acc = V(0, 0, 0), cov = 0.0
        for sy in 0..<ss { for sx in 0..<ss {
            let px = (Double(x) + (Double(sx) + 0.5) / Double(ss)) / Double(w) * 2 - 1
            let py = 1 - (Double(y) + (Double(sy) + 0.5) / Double(ss)) / Double(h) * 2
            let rd = norm(fw * 2.4 + rgt * (px * 0.54) + upv * (py * 0.54 * Double(h) / Double(w)))
            var t = 0.0, hit = false, m = 0
            for _ in 0..<160 {
                let (d, mm) = scene(cam + rd * t)
                if d < 0.0008 { hit = true; m = mm; break }
                t += d; if t > 30 { break }
            }
            if hit { acc += shade(cam + rd * t, m, rd); cov += 1 }
        } }
        let n = Double(ss * ss)
        if cov > 0 { let c = acc / cov; put(ox + x, oy + y, c.x, c.y, c.z, cov / n) }
    } }
}
mascot(1024, 512, 512, 768)

// ---------------------------------------------------------------- the clutter (CoreGraphics, 512 x 256 cells)
func cellOrigin(_ k: Int) -> (Int, Int) {
    if k < 12 { return (512 * (k % 4), 1280 + 256 * (k / 4)) }
    if k < 14 { return (512 * (k - 12), 1024) }
    return (1536, 512 + 256 * (k - 14))
}
func cg(_ r: Double, _ g: Double, _ b: Double, _ a: Double = 1) -> CGColor { CGColor(red: r, green: g, blue: b, alpha: a) }
func line(_ s: String, _ font: String, _ size: CGFloat, kern: CGFloat = 0) -> CTLine {
    CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: [.font: NSFont(name: font, size: size)!, .kern: kern]))
}
// text centred at (cx, cy), fitted inside maxW x maxH, slanted; a drop shadow, a thick outline and a gradient face
func flyText(_ g: CGContext, _ s: String, _ font: String, _ cx: CGFloat, _ cy: CGFloat, _ maxW: CGFloat, _ maxH: CGFloat,
             top: CGColor, bot: CGColor, stroke: CGColor, shadow: CGColor?, rot: CGFloat = 0, slant: CGFloat = 0.18, sw: CGFloat = 9) {
    let l = line(s, font, 100)
    let b = CTLineGetBoundsWithOptions(l, .useGlyphPathBounds)
    let k = min(maxW / (b.width + slant * b.height), maxH / b.height)
    func place() {
        g.translateBy(x: cx, y: cy); g.rotate(by: rot)
        g.concatenate(CGAffineTransform(a: 1, b: 0, c: slant, d: 1, tx: 0, ty: 0)); g.scaleBy(x: k, y: k)
        g.textPosition = CGPoint(x: -b.midX, y: -b.midY)
    }
    if let sh = shadow {
        g.saveGState(); g.translateBy(x: 7, y: -7); place(); g.setTextDrawingMode(.fillStroke); g.setFillColor(sh); g.setStrokeColor(sh)
        g.setLineWidth(sw / k); g.setLineJoin(.round); CTLineDraw(l, g); g.restoreGState()
    }
    g.saveGState(); place(); g.setTextDrawingMode(.stroke); g.setStrokeColor(stroke); g.setLineWidth(sw / k); g.setLineJoin(.round)
    CTLineDraw(l, g); g.restoreGState()
    g.saveGState(); place(); g.setTextDrawingMode(.clip); CTLineDraw(l, g)
    let gr = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [top, bot] as CFArray, locations: [0, 1])!
    g.drawLinearGradient(gr, start: CGPoint(x: 0, y: b.maxY), end: CGPoint(x: 0, y: b.minY), options: [.drawsBeforeStartLocation, .drawsAfterEndLocation])
    g.restoreGState()
}
func starburst(_ g: CGContext, _ cx: CGFloat, _ cy: CGFloat, _ rx: CGFloat, _ ry: CGFloat, _ n: Int, fill: CGColor, fill2: CGColor) {
    let p = CGMutablePath()
    for i in 0..<(2 * n) {
        let a = CGFloat(i) * .pi / CGFloat(n) + 0.1
        let r: CGFloat = i % 2 == 0 ? 1.0 : 0.72 + 0.06 * CGFloat((i * 7) % 3)
        let pt = CGPoint(x: cx + cos(a) * rx * r, y: cy + sin(a) * ry * r)
        if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
    }
    p.closeSubpath()
    g.saveGState(); g.addPath(p); g.setFillColor(cg(0, 0, 0)); g.setStrokeColor(cg(0, 0, 0)); g.setLineWidth(14); g.setLineJoin(.round)
    g.drawPath(using: .fillStroke); g.restoreGState()
    g.saveGState(); g.addPath(p); g.clip()
    let gr = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [fill, fill2] as CFArray, locations: [0, 1])!
    g.drawRadialGradient(gr, startCenter: CGPoint(x: cx - rx * 0.2, y: cy + ry * 0.25), startRadius: 0, endCenter: CGPoint(x: cx, y: cy), endRadius: max(rx, ry), options: [])
    g.restoreGState()
}
func sparkle(_ g: CGContext, _ cx: CGFloat, _ cy: CGFloat, _ r: CGFloat, _ col: CGColor) {
    let p = CGMutablePath()
    for i in 0..<8 {
        let a = CGFloat(i) * .pi / 4
        let rr: CGFloat = i % 2 == 0 ? r : r * 0.13
        let pt = CGPoint(x: cx + cos(a) * rr, y: cy + sin(a) * rr)
        if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
    }
    p.closeSubpath()
    g.saveGState(); g.setShadow(offset: .zero, blur: r * 0.5, color: col); g.addPath(p); g.setFillColor(cg(1, 1, 1)); g.fillPath(); g.restoreGState()
}

let yellow = cg(1.0, 0.95, 0.2), orange = cg(1.0, 0.45, 0.0), red = cg(0.95, 0.05, 0.1), white = cg(1, 1, 1), black = cg(0, 0, 0)
let cyan = cg(0.2, 0.95, 1.0), blue = cg(0.1, 0.2, 0.9), magenta = cg(1.0, 0.1, 0.7), purple = cg(0.35, 0.0, 0.6), green = cg(0.2, 1.0, 0.3)
let lime = cg(0.75, 1.0, 0.1), dgreen = cg(0.0, 0.45, 0.15), pink = cg(1.0, 0.6, 0.85), gold = cg(1.0, 0.8, 0.25), brown = cg(0.55, 0.25, 0.0)

// the clutter: made-up flyer words, and the headline act 2PENG (Benji, 5 Dec: the only act on the flyer)
let CLUTTER: [(CGContext) -> Void] = [
    { g in starburst(g, 256, 128, 230, 120, 14, fill: yellow, fill2: orange)          // 0 LIVE PA
           flyText(g, "LIVE PA", "Impact", 256, 128, 330, 120, top: red, bot: cg(0.6, 0, 0.1), stroke: white, shadow: nil, rot: 0.12, sw: 10) },
    { g in starburst(g, 256, 128, 200, 120, 11, fill: cyan, fill2: blue)              // 1 MC
           flyText(g, "MC", "Arial-Black", 256, 128, 190, 130, top: yellow, bot: orange, stroke: black, shadow: nil, rot: -0.1) },
    { g in                                                                              // 2 ALL NIGHT LONG: a slanted banner
        let p = CGMutablePath(); p.addLines(between: [CGPoint(x: 40, y: 50), CGPoint(x: 500, y: 70), CGPoint(x: 472, y: 200), CGPoint(x: 12, y: 180)]); p.closeSubpath()
        g.saveGState(); g.addPath(p); g.setStrokeColor(black); g.setLineWidth(12); g.strokePath(); g.addPath(p); g.clip()
        let gr = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [magenta, purple] as CFArray, locations: [0, 1])!
        g.drawLinearGradient(gr, start: CGPoint(x: 0, y: 200), end: CGPoint(x: 0, y: 50), options: []); g.restoreGState()
        flyText(g, "ALL NIGHT LONG", "Impact", 256, 125, 420, 100, top: white, bot: pink, stroke: black, shadow: nil, rot: 0.04, sw: 8) },
    { g in                                                                              // 3 XMAS FM 101.4: a radio badge
        let r = CGRect(x: 30, y: 40, width: 452, height: 176)
        g.saveGState(); g.addPath(CGPath(roundedRect: r, cornerWidth: 40, cornerHeight: 40, transform: nil)); g.setFillColor(cg(0.02, 0.02, 0.08))
        g.setStrokeColor(lime); g.setLineWidth(10); g.drawPath(using: .fillStroke); g.restoreGState()
        for i in 0..<3 { g.saveGState(); g.setStrokeColor(lime); g.setLineWidth(7)
            g.addArc(center: CGPoint(x: 86, y: 128), radius: CGFloat(16 + 18 * i), startAngle: -0.8, endAngle: 0.8, clockwise: false); g.strokePath(); g.restoreGState() }
        g.saveGState(); g.setFillColor(lime); g.fillEllipse(in: CGRect(x: 72, y: 114, width: 28, height: 28)); g.restoreGState()
        flyText(g, "XMAS FM", "Arial-Black", 300, 156, 290, 62, top: lime, bot: green, stroke: black, shadow: nil, sw: 4)
        flyText(g, "101.4", "Arial-Black", 300, 88, 250, 66, top: white, bot: cyan, stroke: black, shadow: nil, sw: 4) },
    { g in                                                                              // 4 BREAKING BEAT
        g.saveGState(); g.setFillColor(red); g.setStrokeColor(white); g.setLineWidth(8)
        g.addRect(CGRect(x: 20, y: 60, width: 472, height: 136)); g.drawPath(using: .fillStroke); g.restoreGState()
        g.saveGState(); g.setFillColor(yellow); g.fill(CGRect(x: 20, y: 40, width: 472, height: 14)); g.restoreGState()
        flyText(g, "BREAKING BEAT", "Impact", 256, 128, 440, 100, top: white, bot: cg(1, 0.85, 0.85), stroke: black, shadow: nil, slant: 0.0, sw: 6) },
    // 5 and 9: the headline act, 2PENG (the only act named; the shader keeps one of these two on the flyer always)
    { g in flyText(g, "2PENG", "Arial-Black", 256, 128, 470, 190, top: yellow, bot: orange, stroke: black, shadow: red, sw: 11) },
    { g in flyText(g, "2PENG IN THE MIX", "Impact", 256, 128, 480, 120, top: white, bot: cyan, stroke: black, shadow: blue) },
    { g in flyText(g, "JUNGLE MASSIVE", "Impact", 256, 128, 480, 130, top: lime, bot: dgreen, stroke: black, shadow: magenta) },
    { g in flyText(g, "STRICTLY JUNGLE", "Impact", 256, 128, 480, 130, top: gold, bot: brown, stroke: black, shadow: purple) },
    { g in starburst(g, 256, 128, 236, 124, 15, fill: pink, fill2: magenta)
           flyText(g, "2PENG", "Arial-Black", 256, 128, 330, 130, top: white, bot: cyan, stroke: black, shadow: nil, rot: 0.1, sw: 9) },
    { g in flyText(g, "BREAKS + BASS", "Arial-Black", 256, 128, 470, 120, top: lime, bot: green, stroke: black, shadow: orange) },
    { g in starburst(g, 256, 128, 236, 118, 16, fill: green, fill2: dgreen)            // 11 LASERS + LIGHTS
           flyText(g, "LASERS", "Impact", 256, 148, 260, 70, top: white, bot: lime, stroke: black, shadow: nil, rot: 0.08, sw: 6)
           flyText(g, "+ LIGHTS", "Impact", 256, 92, 220, 52, top: yellow, bot: orange, stroke: black, shadow: nil, rot: 0.08, sw: 5) },
    { g in flyText(g, "9PM - 6AM", "Impact", 256, 128, 440, 120, top: white, bot: magenta, stroke: black, shadow: purple) },           // 12
    { g in sparkle(g, 150, 150, 110, cyan); sparkle(g, 360, 90, 70, magenta); sparkle(g, 420, 190, 40, yellow) },                    // 13 airbrush stars
    { g in starburst(g, 256, 128, 220, 118, 13, fill: magenta, fill2: purple)          // 14 + SPECIAL GUESTS
           flyText(g, "+ SPECIAL", "Impact", 256, 152, 280, 64, top: white, bot: pink, stroke: black, shadow: nil, rot: -0.08, sw: 6)
           flyText(g, "GUESTS", "Impact", 256, 94, 260, 64, top: yellow, bot: gold, stroke: black, shadow: nil, rot: -0.08, sw: 6) },
    { g in flyText(g, "ALL NIGHT LONG", "Futura-CondensedExtraBold", 256, 128, 480, 110, top: cyan, bot: blue, stroke: white, shadow: magenta) },   // 15
    { g in flyText(g, "XMAS FM 101.4", "Impact", 256, 128, 480, 110, top: yellow, bot: red, stroke: black, shadow: blue) },                         // 16
]

for (k, draw) in CLUTTER.enumerated() {
    let w = 512, h = 256
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let g = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                          space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        draw(g)
    }
    let (ox, oy) = cellOrigin(k)
    for y in 0..<h { for x in 0..<w {
        let i = (y * w + x) * 4
        let a = Double(buf[i + 3]) / 255.0
        if a > 0 { put(ox + x, oy + y, Double(buf[i]) / 255.0 / a, Double(buf[i + 1]) / 255.0 / a, Double(buf[i + 2]) / 255.0 / a, a) }
    } }
}

try! Data(sheet).write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
print("flyer sheet: \(CLUTTER.count) clutter cells")
