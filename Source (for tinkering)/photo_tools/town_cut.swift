// town_cut: the cut-outs for the Mixer's Thomastown sources (mixer_parts/thomastown.py), traced from real photographs
// (list each in "ARTWORK SOURCES.txt"). Compile: swiftc -O town_cut.swift -o town_cut
//   town_cut cell <photo> <out.png> <W> <H> <outline>
//        <outline>: polygons in fractions of the photo (top-left origin), "x y x y ...", several joined by ";" and
//        filled even-odd (so a polygon inside another is a hole: the arches of a bridge). The subject is the outline,
//        less the sky (SKY=thr: pixels brighter than thr, 0..1, and greyish, that reach the outline's edge through other
//        sky; SKYBLUE=1: a blue sky, brighter than thr and clearly blue), its colours stretched by its own 2%..98%
//        luminance range and lifted into 74..255 on black (so
//        max(r, g, b) > 0.15 is the silhouette and (v - 0.29) / 0.71 the photograph's colour). Sky shut inside the
//        subject (a window hole, MINHOLE pixels or more, default 600) becomes 64 grey, below anything else inside:
//        an opening.
//        OPEN="x y x y ...; ..." polygons (fractions) whose inside is an opening (a doorway showing the field through).
//        DARK="x0 y0 x1 y1; ..." boxes (fractions) where grass and sky seen through a doorway also become openings.
//        PAINT="x0 y0 x1 y1; ..." boxes painted over with the mean colour round them (a number plate).
//        Fitting: the subject's bounding box scaled into W x H with FIT (default 0.94) of the cell, standing on the
//        bottom (ANCHOR=bottom) or centred; STRETCH=1 fills the cell exactly (the shader puts the shape back).
//   (tile the cells into a sheet with clarke_sheet's "sheet" command)
import AppKit

func load(_ path: String) -> CGImage {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    return cg
}
func rgba(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func rgbImage(_ buf: [UInt8], _ w: Int, _ h: Int) -> CGImage {
    let data = CFDataCreate(nil, buf, buf.count)!
    return CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                   bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue), provider: CGDataProvider(data: data)!,
                   decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
}
func boxes(_ s: String?) -> [[Double]] {
    guard let s = s else { return [] }
    return s.split(separator: ";").map { $0.split(separator: " ").map { Double($0)! } }.filter { $0.count == 4 }
}

let env = ProcessInfo.processInfo.environment
let a = CommandLine.arguments
guard a.count == 7, a[1] == "cell" else { fputs("town_cut cell <photo> <out.png> <W> <H> <outline>\n", stderr); exit(1) }
let img = load(a[2]), w = img.width, h = img.height
let CW = Int(a[4])!, CH = Int(a[5])!
var px = rgba(img, w, h)
let polys: [[(Double, Double)]] = a[6].split(separator: ";").map { part in
    let v = part.split(separator: " ").map { Double($0)! }
    return stride(from: 0, to: v.count - 1, by: 2).map { (v[$0] * Double(w), v[$0 + 1] * Double(h)) }
}
func inPoly(_ pts: [(Double, Double)], _ x: Double, _ y: Double) -> Bool {
    var c = false; var j = pts.count - 1
    for i in 0..<pts.count { let (xi, yi) = pts[i], (xj, yj) = pts[j]
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { c.toggle() }; j = i }
    return c
}
// PAINT: number plates and the like, filled with the mean colour of a ring round the box
for b in boxes(env["PAINT"]) {
    let x0 = Int(b[0] * Double(w)), y0 = Int(b[1] * Double(h)), x1 = Int(b[2] * Double(w)), y1 = Int(b[3] * Double(h))
    var s = [0.0, 0.0, 0.0], n = 0.0
    for y in max(0, y0 - 4)...min(h - 1, y1 + 4) { for x in max(0, x0 - 4)...min(w - 1, x1 + 4) where x < x0 || x > x1 || y < y0 || y > y1 {
        for ch in 0..<3 { s[ch] += Double(px[(y * w + x) * 4 + ch]) }; n += 1 } }
    for y in y0...y1 { for x in x0...x1 { for ch in 0..<3 { px[(y * w + x) * 4 + ch] = UInt8(s[ch] / n) } } }
}
func lum(_ i: Int) -> Double { (0.3 * Double(px[i * 4]) + 0.59 * Double(px[i * 4 + 1]) + 0.11 * Double(px[i * 4 + 2])) / 255.0 }
func sat(_ i: Int) -> Double {
    let r = Double(px[i * 4]), g = Double(px[i * 4 + 1]), b = Double(px[i * 4 + 2])
    return (max(r, max(g, b)) - min(r, min(g, b))) / 255.0
}
// 0 outside, 1 subject, 2 opening
var m = [UInt8](repeating: 0, count: w * h)
for y in 0..<h { for x in 0..<w {
    var on = false
    for p in polys where inPoly(p, Double(x) + 0.5, Double(y) + 0.5) { on.toggle() }
    if on { m[y * w + x] = 1 }
} }
if let st = env["SKY"].flatMap(Double.init) {
    var sky = [Bool](repeating: false, count: w * h)
    let blue = env["SKYBLUE"] == "1"
    for i in 0..<(w * h) where m[i] == 1 {
        let r = Int(px[i * 4]), g = Int(px[i * 4 + 1]), b = Int(px[i * 4 + 2])
        sky[i] = blue ? (lum(i) > st && b > r + 40 && b > g + 8) : (lum(i) > st && sat(i) < 0.16)
    }
    // sky reaching outside the outline is outside; sky shut inside is an opening
    var out = [Bool](repeating: false, count: w * h), stack: [Int] = []
    for i in 0..<(w * h) where sky[i] {
        let x = i % w, y = i / w
        if x == 0 || y == 0 || x == w - 1 || y == h - 1 || m[i - 1] == 0 || m[i + 1] == 0 || m[i - w] == 0 || m[i + w] == 0 { out[i] = true; stack.append(i) }
    }
    while let i = stack.popLast() {
        let x = i % w, y = i / w
        for j in [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1] where j >= 0 && sky[j] && !out[j] {
            out[j] = true; stack.append(j)
        }
    }
    // shut-in sky smaller than MINHOLE pixels (default 600) is pale stone, not a window: it stays subject
    let minHole = Int(env["MINHOLE"] ?? "600")!
    var seen = [Bool](repeating: false, count: w * h)
    for s0 in 0..<(w * h) where sky[s0] && !out[s0] && !seen[s0] {
        var comp = [s0]; seen[s0] = true; var k = 0
        while k < comp.count {
            let i = comp[k]; k += 1; let x = i % w, y = i / w
            for j in [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1] where j >= 0 && sky[j] && !out[j] && !seen[j] {
                seen[j] = true; comp.append(j)
            }
        }
        if comp.count < minHole { for i in comp { sky[i] = false } }
    }
    for i in 0..<(w * h) where sky[i] { m[i] = out[i] ? 0 : 2 }
}
// OPEN: polygons (fractions, ";" between) whose inside is an opening wherever it is subject (a doorway, a window)
if let op = env["OPEN"] {
    let ops: [[(Double, Double)]] = op.split(separator: ";").map { part in
        let v = part.split(separator: " ").map { Double($0)! }
        return stride(from: 0, to: v.count - 1, by: 2).map { (v[$0] * Double(w), v[$0 + 1] * Double(h)) }
    }
    for p in ops {
        let xs = p.map { $0.0 }, ys = p.map { $0.1 }
        for y in max(0, Int(ys.min()!))...min(h - 1, Int(ys.max()!)) { for x in max(0, Int(xs.min()!))...min(w - 1, Int(xs.max()!))
            where m[y * w + x] != 0 && inPoly(p, Double(x) + 0.5, Double(y) + 0.5) { m[y * w + x] = 2 } }
    }
}
for b in boxes(env["DARK"]) {
    for y in Int(b[1] * Double(h))...Int(b[3] * Double(h)) { for x in Int(b[0] * Double(w))...Int(b[2] * Double(w)) {
        let i = y * w + x
        let g = Double(px[i * 4 + 1]), r = Double(px[i * 4]), bl = Double(px[i * 4 + 2])
        if m[i] == 1 && (g > r + 10 && g > bl + 10 || lum(i) > 0.7) { m[i] = 2 }
    } }
}
// a little clean-up: a subject pixel with fewer than 3 subject neighbours goes (specks of sky-coloured stone stay)
var m2 = m
for y in 1..<(h - 1) { for x in 1..<(w - 1) where m[y * w + x] == 1 {
    var n = 0
    for dy in -1...1 { for dx in -1...1 where m[(y + dy) * w + x + dx] != 0 { n += 1 } }
    if n < 4 { m2[y * w + x] = 0 }
} }
m = m2
var hist = [Int](repeating: 0, count: 256), n = 0
for i in 0..<(w * h) where m[i] == 1 { hist[Int(lum(i) * 255)] += 1; n += 1 }
var lo = 0, hi = 255, acc = 0
for v in 0..<256 { acc += hist[v]; if acc < n * 2 / 100 { lo = v }; if acc < n * 98 / 100 { hi = v } }
if hi <= lo { lo = 0; hi = 255 }
var x0 = w, x1 = 0, y0 = h, y1 = 0
for y in 0..<h { for x in 0..<w where m[y * w + x] != 0 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
var lifted = [UInt8](repeating: 0, count: w * h * 4)
for i in 0..<(w * h) {
    for ch in 0..<3 {
        let v = max(0, min(255, (Int(px[i * 4 + ch]) - lo) * 255 / (hi - lo)))
        lifted[i * 4 + ch] = m[i] == 1 ? UInt8(74 + v * 181 / 255) : (m[i] == 2 ? 64 : 0)
    }
    lifted[i * 4 + 3] = 255
}
let box = CGRect(x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1)
let ctx = CGContext(data: nil, width: CW, height: CH, bitsPerComponent: 8, bytesPerRow: CW * 4,
                    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: CW, height: CH))
ctx.interpolationQuality = .high
let crop = rgbImage(lifted, w, h).cropping(to: box)!
var dest: CGRect
if env["STRETCH"] == "1" {
    dest = CGRect(x: 0, y: 0, width: CW, height: CH)
} else {
    let FIT = CGFloat(Double(env["FIT"] ?? "0.94")!)
    let sc = min(CGFloat(CW) * FIT / box.width, CGFloat(CH) * FIT / box.height)
    let dw = box.width * sc, dh = box.height * sc
    let bottom = env["ANCHOR"] == "bottom"
    dest = CGRect(x: (CGFloat(CW) - dw) / 2, y: bottom ? 2 : (CGFloat(CH) - dh) / 2, width: dw, height: dh)
}
ctx.draw(crop, in: dest)
try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
print(a[3], "subject", Int(box.width), "x", Int(box.height), "px of the photo, aspect", String(format: "%.4f", Double(box.width) / Double(box.height)),
      "levels", lo, hi, "drawn at", Int(dest.minX), Int(dest.minY), Int(dest.width), "x", Int(dest.height), "(CG, bottom-left origin)")
