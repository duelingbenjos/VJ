// space_cut: the two sheets of the Mixer's space sources (mixer_parts/space.py), cut from NASA photographs (public domain;
// listed in "ARTWORK SOURCES.txt"). Writes raw RGBA (straight alpha) that space_cells/make_sheet.py wraps into a PNG.
//
//   space_cut neb <photo folder> <out.rgba> [preview folder]   bc_spaceneb: 2048 x 2304, four nebulae and two star sprites
//   space_cut hyp <photo folder> <out.rgba> [preview folder]   bc_spacehyp: 2048 x 2048, planets, galaxies, gas, star sprites
//
// Working in floats, 0..1, in the photographs' own (sRGB) values. Nothing is drawn: every cell is a crop of a photograph,
// cut or keyed (colour keys inside hand-traced polygons, discs fitted to the planets' limbs, stars lifted off their sky
// along their own diffraction spikes).
import AppKit

struct Img {                                   // RGB, interleaved, top row first
    var w: Int, h: Int, p: [Float]
    init(_ w: Int, _ h: Int) { self.w = w; self.h = h; p = [Float](repeating: 0, count: w * h * 3) }
    func px(_ x: Int, _ y: Int) -> (Float, Float, Float) { let i = (y * w + x) * 3; return (p[i], p[i + 1], p[i + 2]) }
}
typealias Ch = [Float]                         // one channel, w * h

func cg(_ path: String) -> CGImage {
    guard let im = NSImage(contentsOfFile: path)?.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    return im
}
// a crop of the photograph (fractions, top-left origin) resampled to w x h; outside the photograph is black
func load(_ path: String, _ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ w: Int, _ h: Int) -> Img {
    let im = cg(path)
    let W = Double(im.width), H = Double(im.height)
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    // the whole photograph placed so that the crop fills the context (CG's origin is bottom left)
    let sx = Double(w) / ((x1 - x0) * W), sy = Double(h) / ((y1 - y0) * H)
    ctx.draw(im, in: CGRect(x: -x0 * W * sx, y: -(1.0 - y1) * H * sy, width: W * sx, height: H * sy))
    var o = Img(w, h)
    for y in 0..<h { for x in 0..<w { for k in 0..<3 { o.p[(y * w + x) * 3 + k] = Float(buf[(y * w + x) * 4 + k]) / 255 } } }
    return o
}
func chan(_ a: Img, _ f: (Float, Float, Float) -> Float) -> Ch {
    var o = Ch(repeating: 0, count: a.w * a.h)
    for i in 0..<(a.w * a.h) { o[i] = f(a.p[i * 3], a.p[i * 3 + 1], a.p[i * 3 + 2]) }
    return o
}
func lum(_ a: Img) -> Ch { chan(a) { r, g, b in 0.30 * r + 0.55 * g + 0.15 * b } }
func ss(_ e0: Float, _ e1: Float, _ x: Float) -> Float { let t = min(max((x - e0) / (e1 - e0), 0), 1); return t * t * (3 - 2 * t) }

// separable box blur, radius r, n passes (3 passes: close to a gaussian)
func blur(_ c: Ch, _ w: Int, _ h: Int, _ r: Int, _ n: Int = 3) -> Ch {
    if r < 1 { return c }
    var a = c, b = Ch(repeating: 0, count: w * h)
    let inv = 1 / Float(2 * r + 1)
    for _ in 0..<n {
        for y in 0..<h {                                       // rows
            var s: Float = 0
            for x in -r...r { s += a[y * w + min(max(x, 0), w - 1)] }
            for x in 0..<w {
                b[y * w + x] = s * inv
                s += a[y * w + min(x + r + 1, w - 1)] - a[y * w + max(x - r, 0)]
            }
        }
        for x in 0..<w {                                       // columns
            var s: Float = 0
            for y in -r...r { s += b[min(max(y, 0), h - 1) * w + x] }
            for y in 0..<h {
                a[y * w + x] = s * inv
                s += b[min(y + r + 1, h - 1) * w + x] - b[max(y - r, 0) * w + x]
            }
        }
    }
    return a.map { max(0, $0) }
}
func blurImg(_ a: Img, _ r: Int) -> Img {
    var o = a
    for k in 0..<3 {
        let c = blur(chan(a) { r, g, b in [r, g, b][k] }, a.w, a.h, r)
        for i in 0..<(a.w * a.h) { o.p[i * 3 + k] = c[i] }
    }
    return o
}
// min (erode) or max (dilate) over a square of radius r, separable
func morph(_ c: Ch, _ w: Int, _ h: Int, _ r: Int, _ isMax: Bool) -> Ch {
    var t = Ch(repeating: 0, count: w * h), o = t
    for y in 0..<h { for x in 0..<w {
        var m = c[y * w + x]
        for d in max(0, x - r)...min(w - 1, x + r) { let v = c[y * w + d]; m = isMax ? max(m, v) : min(m, v) }
        t[y * w + x] = m
    } }
    for y in 0..<h { for x in 0..<w {
        var m = t[y * w + x]
        for d in max(0, y - r)...min(h - 1, y + r) { let v = t[d * w + x]; m = isMax ? max(m, v) : min(m, v) }
        o[y * w + x] = m
    } }
    return o
}
// a polygon (fractions of the cell, top-left origin) filled white on black, w x h
func poly(_ w: Int, _ h: Int, _ pts: [(Double, Double)]) -> Ch {
    var buf = [UInt8](repeating: 0, count: w * h)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                        bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.setFillColor(gray: 1, alpha: 1)
    ctx.move(to: CGPoint(x: pts[0].0 * Double(w), y: (1 - pts[0].1) * Double(h)))
    for p in pts.dropFirst() { ctx.addLine(to: CGPoint(x: p.0 * Double(w), y: (1 - p.1) * Double(h))) }
    ctx.closePath(); ctx.fillPath()
    return buf.map { Float($0) / 255 }
}
func resample(_ a: Img, _ w: Int, _ h: Int) -> Img {           // box-filtered down (or bilinear up)
    var o = Img(w, h)
    let sx = Float(a.w) / Float(w), sy = Float(a.h) / Float(h)
    for y in 0..<h { for x in 0..<w {
        let xa = Int(Float(x) * sx), xb = max(xa + 1, Int(Float(x + 1) * sx)), ya = Int(Float(y) * sy), yb = max(ya + 1, Int(Float(y + 1) * sy))
        var s: (Float, Float, Float) = (0, 0, 0); var n: Float = 0
        for yy in ya..<min(yb, a.h) { for xx in xa..<min(xb, a.w) { let (r, g, b) = a.px(xx, yy); s.0 += r; s.1 += g; s.2 += b; n += 1 } }
        let i = (y * w + x) * 3; o.p[i] = s.0 / n; o.p[i + 1] = s.1 / n; o.p[i + 2] = s.2 / n
    } }
    return o
}
func resampleCh(_ c: Ch, _ w0: Int, _ h0: Int, _ w: Int, _ h: Int) -> Ch {
    var im = Img(w0, h0); for i in 0..<(w0 * h0) { im.p[i * 3] = c[i] }
    let r = resample(im, w, h); return (0..<(w * h)).map { r.p[$0 * 3] }
}

// ---------------------------------------------------------------- the atlas
struct Atlas {
    var W: Int, H: Int, buf: [UInt8]
    init(_ W: Int, _ H: Int) { self.W = W; self.H = H; buf = [UInt8](repeating: 0, count: W * H * 4) }
    mutating func put(_ im: Img, _ a: Ch?, _ ox: Int, _ oy: Int) {
        for y in 0..<im.h { for x in 0..<im.w {
            let i = ((oy + y) * W + ox + x) * 4, j = y * im.w + x
            for k in 0..<3 { buf[i + k] = UInt8(max(0, min(255, (im.p[j * 3 + k] * 255).rounded()))) }
            buf[i + 3] = UInt8(max(0, min(255, ((a?[j] ?? 1) * 255).rounded())))
        } }
    }
    mutating func putAlpha(_ a: Ch, _ w: Int, _ h: Int, _ ox: Int, _ oy: Int) {
        for y in 0..<h { for x in 0..<w { buf[((oy + y) * W + ox + x) * 4 + 3] = UInt8(max(0, min(255, (a[y * w + x] * 255).rounded()))) } }
    }
}
func preview(_ im: Img, _ path: String) {
    var b = [UInt8](repeating: 255, count: im.w * im.h * 4)
    for i in 0..<(im.w * im.h) { for k in 0..<3 { b[i * 4 + k] = UInt8(max(0, min(255, (im.p[i * 3 + k] * 255).rounded()))) } }
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: im.w, pixelsHigh: im.h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: im.w * 4, bitsPerPixel: 32)!
    b.withUnsafeBufferPointer { s in rep.bitmapData!.update(from: s.baseAddress!, count: b.count) }
    try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.85])!.write(to: URL(fileURLWithPath: path))
}
func gray(_ c: Ch, _ w: Int, _ h: Int) -> Img { var o = Img(w, h); for i in 0..<(w * h) { for k in 0..<3 { o.p[i * 3 + k] = c[i] } }; return o }
func over(_ a: Img, _ m: Ch) -> Img {                   // a preview of a cut-out: the cut on magenta
    var o = a; for i in 0..<(a.w * a.h) { let t = m[i]; o.p[i * 3] = o.p[i * 3] * t + 0.6 * (1 - t); o.p[i * 3 + 1] *= t; o.p[i * 3 + 2] = o.p[i * 3 + 2] * t + 0.5 * (1 - t) }; return o
}

func sprite(_ name: String, _ cx: Double, _ cy: Double, _ half: Double, _ size: Int, _ thick: Int, _ cut: Float, _ lines: Int) -> Ch {
    // the star's own light: the crop's brightness above the sky (the sky's level: the crop's 30th percentile), kept only on
    // its core and along its diffraction spikes (the `lines` strongest directions through the middle, found by summing
    // the light along every direction), so the galaxies behind it are left out
    let im0 = cg(photo(name)); let W = Double(im0.width), H = Double(im0.height)
    let N = size * 2
    let im = load(photo(name), (cx - half) / W, (cy - half) / H, (cx + half) / W, (cy + half) / H, N, N)
    var L = chan(im) { r, g, b in max(r, max(g, b)) }
    let sky = L.sorted()[L.count * 3 / 10]
    for i in 0..<L.count { L[i] = max(0, L[i] - sky - cut) }
    var score = [Float](repeating: 0, count: 360)
    for k in 0..<360 {
        let a = Double(k) * Double.pi / 360
        for rr in stride(from: N / 8, to: N / 2 - 4, by: 2) { for sg in [-1.0, 1.0] {
            let x = Int(Double(N) / 2 + sg * Double(rr) * cos(a)), y = Int(Double(N) / 2 + sg * Double(rr) * sin(a))
            score[k] += L[y * N + x]
        } }
    }
    var picks: [Int] = []
    for k in (0..<360).sorted(by: { score[$0] > score[$1] }) where picks.count < lines {
        if picks.allSatisfy({ min(abs($0 - k), 360 - abs($0 - k)) > 40 }) { picks.append(k) }
    }
    print("  \(name) star: spikes at", picks.map { String(format: "%.1f", Double($0) / 2) }.joined(separator: " "), "degrees")
    for y in 0..<N { for x in 0..<N {
        let dx = Double(x) - Double(N) / 2, dy = Double(y) - Double(N) / 2, r = (dx * dx + dy * dy).squareRoot()
        var keep = Float(max(0, min(1, (Double(N) * 0.07 - r) / (Double(N) * 0.03))))
        for k in picks {
            let a = Double(k) * Double.pi / 360
            let d = abs(dx * sin(a) - dy * cos(a))                        // distance from the line through the middle
            keep = max(keep, Float(max(0, min(1, 1.5 - d / (Double(N) * 0.006)))))
        }
        L[y * N + x] *= keep
    } }
    L = blur(L, N, N, thick, 2)
    var s = resampleCh(L, N, N, size, size)
    let mx = s.max() ?? 1
    // fade to nothing at the cell's edge, so the sprite never shows a frame
    for y in 0..<size { for x in 0..<size {
        let dx = (Float(x) + 0.5) / Float(size) * 2 - 1, dy = (Float(y) + 0.5) / Float(size) * 2 - 1
        let e = ss(1.0, 0.80, (dx * dx + dy * dy).squareRoot())
        s[y * size + x] = min(1, powf(max(0, s[y * size + x]) / mx, 0.75) * 1.1) * e
    } }
    return s
}
let args = CommandLine.arguments
let mode = args[1], dir = args[2], out = args[3]
let pv: String? = args.count > 4 ? args[4] : nil
func photo(_ n: String) -> String {
    for e in ["jpg", "png", "JPG"] { let p = dir + "/" + n + "." + e; if FileManager.default.fileExists(atPath: p) { return p } }
    fputs("no photograph \(n) in \(dir)\n", stderr); exit(1)
}

// ================================================================= bc_spaceneb: the nebulae
// Each nebula: a crop of the photograph (x0 y0 x1 y1, fractions; its aspect is kept by the shader: NEB_ASPECT in space.py),
// worked at 2048 x 2048:
//   a 1024 cell (pillars top left, cliffs top right, mystic bottom left, lagoon bottom right): RGB the photograph itself,
//   A the dust (the pillars, the cliff, the mountain, the near clouds), keyed by colour (redder than blue, and not bright;
//   for the Lagoon orange and lit) inside a polygon traced round them by hand, holes closed, softened. The shader shows
//   the photograph twice at two depths, the gas (A clear) behind and the dust (A solid) in front, so they part as you fly
//   a 256 cell in the strip under them (x 0, 256, 512, 768; y 2048): the photograph blurred wide, the far glow behind both
// and in the strip's right half (x 1024 and 1280, y 2048, 256 x 256, the same in R, G and B): the two star sprites of
// bc_spacehyp, for the near stars
struct Neb { let name: String; let crop: (Double, Double, Double, Double); let poly: [(Double, Double)]; let key: (Float, Float, Float, Float, Float) -> Float }
let nebs: [Neb] = [
    // 0 the Pillars of Creation (Hubble 2014): brown pillars in teal gas; the key: redder than blue, not bright
    Neb(name: "pillars", crop: (0.0, 0.04, 1.0, 1.0),
        poly: [(0.25, 0.09), (0.50, 0.12), (0.50, 0.24), (0.58, 0.22), (0.66, 0.24), (0.68, 0.36), (0.75, 0.40), (0.76, 0.62),
               (0.73, 0.78), (0.80, 0.86), (0.82, 1.0), (0.20, 1.0), (0.18, 0.80), (0.20, 0.60), (0.22, 0.42), (0.27, 0.25)],
        key: { r, g, b, l, loc in ss(-0.01, 0.07, r - b) * ss(0.75, 0.55, l) }),
    // 1 the Cosmic Cliffs (Webb 2022): the orange cliff under the blue; the key: redder than blue
    Neb(name: "cliffs", crop: (0.0, 0.0, 1.0, 1.0),
        poly: [(0.0, 0.17), (0.08, 0.20), (0.20, 0.27), (0.35, 0.30), (0.50, 0.30), (0.65, 0.33), (0.80, 0.22), (1.0, 0.15), (1.0, 1.0), (0.0, 1.0)],
        key: { r, g, b, l, loc in ss(0.0, 0.10, r - b) }),
    // 2 Mystic Mountain (Hubble 2010): golden-brown pillars in violet gas
    Neb(name: "mystic", crop: (0.02, 0.0, 0.98, 1.0),
        poly: [(0.07, 0.62), (0.22, 0.43), (0.33, 0.38), (0.45, 0.42), (0.55, 0.30), (0.60, 0.18), (0.66, 0.10), (0.72, 0.12),
               (0.68, 0.22), (0.72, 0.40), (0.80, 0.55), (0.92, 0.62), (0.95, 0.75), (0.85, 1.0), (0.08, 1.0), (0.04, 0.80)],
        key: { r, g, b, l, loc in ss(0.0, 0.08, r - b) }),
    // 3 the Lagoon (Hubble 2018): the red-orange clouds on the right and over the top, in front of the teal glow and the
    // dark middle; the key: orange (redder than blue) and lit
    Neb(name: "lagoon", crop: (0.0, 0.05, 1.0, 0.90),
        poly: [(0.30, 0.0), (1.0, 0.0), (1.0, 1.0), (0.42, 1.0), (0.40, 0.60), (0.52, 0.45), (0.50, 0.30), (0.35, 0.22)],
        key: { r, g, b, l, loc in ss(0.04, 0.14, r - b) * ss(0.10, 0.22, l) }),
]

if mode == "neb" {
    var at = Atlas(2048, 2304)
    let N = 2048
    for (k, n) in nebs.enumerated() {
        let im = load(photo(n.name), n.crop.0, n.crop.1, n.crop.2, n.crop.3, N, N)
        let L = lum(im)
        let loc = blur(L, N, N, 40)
        let inside = blur(poly(N, N, n.poly), N, N, 12)
        var dust = Ch(repeating: 0, count: N * N)
        for i in 0..<(N * N) { dust[i] = n.key(im.p[i * 3], im.p[i * 3 + 1], im.p[i * 3 + 2], L[i], loc[i]) * inside[i] }
        // close small holes and specks, soften the edge a little
        dust = morph(morph(dust, N, N, 3, true), N, N, 3, false)
        dust = morph(morph(dust, N, N, 2, false), N, N, 2, true)
        dust = blur(dust, N, N, 2)
        // the four brought to about the same brightness (their mean luma to 0.30, a gain of 0.7 to 1.6), so handing over
        // from one to the next never swings the screen's brightness
        let mean = L.reduce(0, +) / Float(L.count), gain = min(1.6, max(0.7, 0.30 / mean))
        var cell = resample(im, 1024, 1024), far = resample(blurImg(resample(im, 512, 512), 14), 256, 256)
        let maskC = resampleCh(dust, N, N, 1024, 1024)
        cell.p = cell.p.map { min(1, $0 * gain) }; far.p = far.p.map { min(1, $0 * gain) }
        print(String(format: "nebula %d: mean luma %.3f, gain %.2f", k, mean, gain))
        at.put(cell, maskC, (k % 2) * 1024, (k / 2) * 1024)
        at.put(far, nil, k * 256, 2048)
        if let pv = pv { preview(over(cell, maskC), pv + "/neb\(k)_dust.jpg"); preview(far, pv + "/neb\(k)_far.jpg") }
        print("nebula \(k) \(n.name): dust \(Int(100 * maskC.reduce(0, +) / Float(maskC.count)))% of the cell")
    }
    let sw = sprite("jwstar", 950, 728, 300, 256, 2, 0.04, 4), sh = sprite("pillars", 0.105 * 1920, 0.266 * 2002, 120, 256, 3, 0.10, 2)
    at.put(gray(sw, 256, 256), nil, 1024, 2048); at.put(gray(sh, 256, 256), nil, 1280, 2048)
    let d = Data(at.buf); try! d.write(to: URL(fileURLWithPath: out))
}

// ================================================================= bc_spacehyp: where hyperspace comes out
// 1024 cells (top-left x, y):
//   (0, 0)       Jupiter (Cassini 2000), the disc inscribed in the cell; A the disc
//   (1024, 0)    Neptune (Voyager 2 1989), the same
//   (0, 1024)    Saturn at equinox (Cassini 2008), 1024 x 512; A the planet and rings, keyed off the black
//   (1024, 1024) the Earth's limb at sunset from the ISS (2010), 1024 x 512; A the planet below the limb
//   (0, 1536)    the dark clouds of Carina (Hubble 2007), 1024 x 512, the gas behind the stars; A two star sprites:
//                left 512 the Webb alignment star (2022, eight spikes), right 512 a Hubble star (four spikes, from the
//                Pillars of Creation photograph)
//   (1024, 1536) NGC 1300 (Hubble 2005), 512 x 256      (1536, 1536) the Sombrero galaxy (Hubble 2003), 512 x 256
//   (1024, 1792) the Orion Nebula (Hubble 2006), 512 x 256  (1536, 1792) the Tarantula Nebula (Webb 2022), 512 x 256
//   the last four: A their light keyed off the sky (the galaxies) or their glow (the nebulae), faded out towards the edge
func disc(_ name: String, _ cx: Double, _ cy: Double, _ r: Double, _ size: Int) -> (Img, Ch) {
    // cx, cy, r in pixels of the photograph (at its downloaded size); the disc inscribed in a size x size cell, 1.5% margin
    let im0 = cg(photo(name)); let W = Double(im0.width), H = Double(im0.height)
    let R = r / 0.97
    let im = load(photo(name), (cx - R) / W, (cy - R) / H, (cx + R) / W, (cy + R) / H, size, size)
    var a = Ch(repeating: 0, count: size * size)
    for y in 0..<size { for x in 0..<size {
        let dx = (Double(x) + 0.5) / Double(size) * 2 - 1, dy = (Double(y) + 0.5) / Double(size) * 2 - 1
        let d = (dx * dx + dy * dy).squareRoot() / 0.97
        a[y * size + x] = Float(max(0, min(1, (1.0 - d) * Double(size) * 0.5 + 0.5)))
    } }
    return (im, a)
}
func keyed(_ im: Img, _ lo: Float, _ hi: Float) -> Ch {                   // the light above the black sky, softened
    let L = blur(lum(im), im.w, im.h, 1, 1)
    return L.map { ss(lo, hi, $0) }
}
if mode == "hyp" {
    var at = Atlas(2048, 2048)
    // Jupiter: the limb is a circle of radius 1110 about (1312, 1194) in the 1920 x 2400 download (the night side runs
    // off the photograph's right edge: black there, as it is)
    let (jup, jupA) = disc("jupiter", 1312, 1194, 1110, 1024)
    at.put(jup, jupA, 0, 0)
    // Neptune: fitted to its lit disc (centroid and area of the disc brighter than 0.12)
    do {
        let nim = load(photo("neptune"), 0, 0, 1, 1, 960, 960)
        let L = lum(nim); var sx = 0.0, sy = 0.0, n = 0.0
        for y in 0..<960 { for x in 0..<960 where L[y * 960 + x] > 0.12 { sx += Double(x); sy += Double(y); n += 1 } }
        let im0 = cg(photo("neptune")); let k = Double(im0.width) / 960
        let cx = (sx / n + 0.5) * k, cy = (sy / n + 0.5) * Double(im0.height) / 960, r = (n / Double.pi).squareRoot() * k
        print(String(format: "neptune: centre %.0f %.0f radius %.0f", cx, cy, r))
        let (nep, nepA) = disc("neptune", cx, cy, r * 1.005, 1024)
        at.put(nep, nepA, 1024, 0)
        if let pv = pv { preview(over(nep, nepA), pv + "/hyp_neptune.jpg") }
    }
    let sat = load(photo("saturn"), 0.05, 0.12, 0.95, 0.88, 1024, 512)
    var satA = keyed(sat, 0.025, 0.09)
    satA = blur(morph(morph(satA, 1024, 512, 2, true), 1024, 512, 2, false), 1024, 512, 1)
    at.put(sat, satA, 0, 1024)
    // the Earth: below the limb (the top of the sunset's band, traced as a line across the photograph) is the planet
    let ear = load(photo("earthsunset"), 0.0, 0.18, 1.0, 0.98, 1024, 512)
    let earA = blur(poly(1024, 512, [(0.0, (0.505 - 0.18) / 0.80), (0.5, (0.630 - 0.18) / 0.80), (1.0, (0.775 - 0.18) / 0.80), (1.0, 1.0), (0.0, 1.0)]), 1024, 512, 2)
    at.put(ear, earA, 1024, 1024)
    let gas = load(photo("carinadark"), 0.0, 0.10, 1.0, 0.86, 1024, 512)
    at.put(gas, nil, 0, 1536)
    // the star sprites: the Webb alignment star at (950, 728) of the 1920 x 1214 download (the caption is far above it)
    let sw = sprite("jwstar", 950, 728, 300, 512, 2, 0.04, 4)
    at.putAlpha(sw, 512, 512, 0, 1536)
    // a Hubble star with its four spikes: the bright star at (0.105, 0.266) of the Pillars photograph (1920 x 2002)
    let sh = sprite("pillars", 0.105 * 1920, 0.266 * 2002, 120, 512, 3, 0.10, 2)
    at.putAlpha(sh, 512, 512, 512, 1536)
    let gals: [(String, (Double, Double, Double, Double), Int, Int)] = [
        ("ngc1300", (0.0, 0.02, 1.0, 0.98), 1024, 1536), ("sombrero", (0.06, 0.20, 0.94, 0.80), 1536, 1536),
        ("orion", (0.0, 0.18, 1.0, 0.68), 1024, 1792), ("tarantula", (0.10, 0.08, 0.90, 0.92), 1536, 1792)]
    for (n, c, ox, oy) in gals {
        let im = load(photo(n), c.0, c.1, c.2, c.3, 512, 256)
        var a = n == "orion" || n == "tarantula" ? blur(lum(im), 512, 256, 3).map { ss(0.03, 0.35, $0) } : keyed(im, 0.04, 0.30)
        for y in 0..<256 { for x in 0..<512 {                   // faded out towards the cell's edge (an ellipse), no frame
            let dx = (Float(x) + 0.5) / 256 - 1, dy = (Float(y) + 0.5) / 128 - 1
            a[y * 512 + x] *= ss(1.0, 0.55, (dx * dx + dy * dy).squareRoot())
        } }
        at.put(im, a, ox, oy)
        if let pv = pv { preview(over(im, a), pv + "/hyp_\(n).jpg") }
    }
    if let pv = pv {
        preview(over(jup, jupA), pv + "/hyp_jupiter.jpg"); preview(over(sat, satA), pv + "/hyp_saturn.jpg")
        preview(over(ear, earA), pv + "/hyp_earth.jpg"); preview(gas, pv + "/hyp_gas.jpg")
        preview(gray(sw, 512, 512), pv + "/hyp_star_webb.jpg"); preview(gray(sh, 512, 512), pv + "/hyp_star_hubble.jpg")
    }
    let d = Data(at.buf); try! d.write(to: URL(fileURLWithPath: out))
}
