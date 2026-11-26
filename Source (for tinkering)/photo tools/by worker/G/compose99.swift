// compose99 <raw dir> <out atlas.png> <preview.png>
// Builds bc_n99.png: a ninety-nine composed from three real photographs (all public domain / CC0):
//   cone_a.jpg  wafer cornet held in a hand      (cone and fingers kept, the scoop on top cut away)
//   swirl_b.jpg soft-serve swirl                 (only the swirl above the cone rim)
//   flake_a.jpg a Flake broken in two            (the right-hand piece)
// Atlas: two cells of 512 x 1024, side by side (1024 x 1024 RGB).
//   cell 0: R = picture (0 background, 64..255 the photo's own tones), G = how much is ice cream, B = how much is wafer
//           (what is neither is the hand). The swirl is laid over the cone rim the way the cream spills over it.
//   cell 1: R = the flake piece, in the place where it sits in cell 0's 99 (pushed in at the top left, broken end up);
//           where it meets the ice cream its tones are darkened, so it reads as pushed INTO the cream.
import AppKit
import Vision

let A = CommandLine.arguments
let RAW = A[1], OUTP = A[2], PREV = A[3]
let CW = 512, CH = 1024

func load(_ p: String) -> CGImage { NSImage(contentsOfFile: p)!.cgImage(forProposedRect: nil, context: nil, hints: nil)! }
func rgba(_ cg: CGImage) -> [UInt8] {
    let w = cg.width, h = cg.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func visionMask(_ cg: CGImage) -> [Float] {
    let w = cg.width, h = cg.height
    let req = VNGenerateForegroundInstanceMaskRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try! handler.perform([req])
    let obs = req.results!.first!
    let m = try! obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler)
    CVPixelBufferLockBaseAddress(m, .readOnly)
    let mw = CVPixelBufferGetWidth(m), mh = CVPixelBufferGetHeight(m), mb = CVPixelBufferGetBytesPerRow(m)
    let base = CVPixelBufferGetBaseAddress(m)!
    var out = [Float](repeating: 0, count: w * h)
    for y in 0..<h { let row = base.advanced(by: (y * mh / h) * mb).assumingMemoryBound(to: Float32.self)
        for x in 0..<w { out[y * w + x] = row[x * mw / w] } }
    CVPixelBufferUnlockBaseAddress(m, .readOnly)
    return out
}
func inside(_ pts: [(Double, Double)], _ x: Double, _ y: Double) -> Bool {
    var c = false; var j = pts.count - 1
    for i in 0..<pts.count { let (xi, yi) = pts[i], (xj, yj) = pts[j]
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { c.toggle() }; j = i }
    return c
}
// a part: its tone (0..1, stretched 3rd..97th percentile) and its coverage (0..1), at source size
struct Part { var tone: [Float]; var cov: [Float]; var w: Int; var h: Int }
func makePart(_ cg: CGImage, _ cov: [Float]) -> Part {
    let w = cg.width, h = cg.height, px = rgba(cg)
    var lum = [Float](repeating: 0, count: w * h)
    for i in 0..<(w * h) { lum[i] = (0.2126 * Float(px[i * 4]) + 0.7152 * Float(px[i * 4 + 1]) + 0.0722 * Float(px[i * 4 + 2])) / 255 }
    var vals: [Float] = []
    for i in stride(from: 0, to: w * h, by: 3) where cov[i] > 0.5 { vals.append(lum[i]) }
    vals.sort()
    let lo = vals[vals.count * 3 / 100], hi = vals[vals.count * 97 / 100]
    return Part(tone: lum.map { min(max(($0 - lo) / max(hi - lo, 0.01), 0), 1) }, cov: cov, w: w, h: h)
}
// draw a float plane into the canvas: source anchor (sx, sy) lands on canvas (cx, cy), scaled by s, turned clockwise by deg
func place(_ plane: [Float], _ w: Int, _ h: Int, sx: Double, sy: Double, cx: Double, cy: Double, s: Double, deg: Double) -> [Float] {
    let bytes = plane.map { UInt8(min(max($0, 0), 1) * 255 + 0.5) }
    let img = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, bytes, bytes.count))!,
                      decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
    var out = [UInt8](repeating: 0, count: CW * CH)
    out.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: CW, height: CH, bitsPerComponent: 8, bytesPerRow: CW,
                            space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.interpolationQuality = .high
        ctx.translateBy(x: CGFloat(cx), y: CGFloat(Double(CH) - cy))
        ctx.rotate(by: CGFloat(-deg * .pi / 180))
        ctx.scaleBy(x: CGFloat(s), y: CGFloat(s))
        ctx.translateBy(x: CGFloat(-sx), y: CGFloat(-(Double(h) - sy)))
        ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return out.map { Float($0) / 255 }      // CGContext memory is top row first
}

// ---------------------------------------------------------------- the cone and the hand (cone_a, 1920 x 2880; polygons drawn on an 800-high view, x 3.6)
let coneImg = load(RAW + "/cone_a.jpg")
let cm = visionMask(coneImg)
let k1 = 3.6
let conePoly: [(Double, Double)] = [(122, 370), (445, 370), (355, 620), (334, 700), (326, 736), (311, 744), (288, 747), (269, 753), (259, 762), (255, 783), (253, 800), (246, 800), (242, 764), (234, 714), (226, 656), (190, 600)].map { ($0.0 * k1, $0.1 * k1) }
var coneCov = [Float](repeating: 0, count: cm.count), handCov = coneCov
for y in 0..<coneImg.height { for x in 0..<coneImg.width {
    let i = y * coneImg.width + x, X = Double(x), Y = Double(y)
    if Y < 372 * k1 { continue }
    if inside(conePoly, X, Y) { coneCov[i] = cm[i] } else if Y > 690 * k1 { handCov[i] = cm[i] * Float(min(max((800 * k1 - Y) / (70 * k1), 0), 1)) }
} }
let coneP = makePart(coneImg, coneCov), handP = makePart(coneImg, handCov)

// ---------------------------------------------------------------- the swirl (swirl_b, 1920 x 2560; x 3.2)
let swImg = load(RAW + "/swirl_b.jpg")
let sm = visionMask(swImg)
let k2 = 3.2
let swPoly: [(Double, Double)] = [(60, 60), (480, 60), (480, 440), (392, 444), (320, 466), (260, 476), (200, 476), (140, 462), (96, 444), (88, 380), (60, 300)].map { ($0.0 * k2, $0.1 * k2) }
var swCov = [Float](repeating: 0, count: sm.count)
for y in 0..<swImg.height { for x in 0..<swImg.width { let i = y * swImg.width + x; if inside(swPoly, Double(x), Double(y)) { swCov[i] = sm[i] } } }
let swP = makePart(swImg, swCov)

// ---------------------------------------------------------------- the flake (flake_a, 1920 x 550, on white): the right-hand piece
let flImg = load(RAW + "/flake_a.jpg")
let fpx = rgba(flImg)
var flCov = [Float](repeating: 0, count: flImg.width * flImg.height)
for y in 0..<flImg.height { for x in 0..<flImg.width where x > 930 {
    let i = y * flImg.width + x
    let r = Float(fpx[i * 4]) / 255, g = Float(fpx[i * 4 + 1]) / 255, b = Float(fpx[i * 4 + 2]) / 255
    let mx = max(r, max(g, b)), mn = min(r, min(g, b))
    let sat = mx > 0 ? (mx - mn) / mx : 0
    flCov[i] = min(max((sat - 0.10) / 0.12, 0), 1) * min(max((0.97 - mx) / 0.06 + (sat - 0.10) / 0.12, 0), 1)
} }
let flP = makePart(flImg, flCov)

// ---------------------------------------------------------------- placing them
let SH = 100.0
func put(_ p: Part, _ plane: [Float], sx: Double, sy: Double, cx: Double, cy: Double, s: Double, deg: Double = 0) -> [Float] {
    place(plane, p.w, p.h, sx: sx, sy: sy, cx: cx, cy: cy, s: s, deg: deg)
}
let coneA = (sx: 276 * k1, sy: 372 * k1, cx: 256.0, cy: 582 - SH, s: 1.01 / k1)
var cT = put(coneP, coneP.tone, sx: coneA.sx, sy: coneA.sy, cx: coneA.cx, cy: coneA.cy, s: coneA.s)
var cC = put(coneP, coneP.cov, sx: coneA.sx, sy: coneA.sy, cx: coneA.cx, cy: coneA.cy, s: coneA.s)
let hT = [Float](repeating: 0, count: CW * CH)      // the hand is left out: it read as lumps at small sizes
let hC = hT
// The fingers hide the bottom of the cone in the photo, so the tip is continued from the cone's own wafer just above
// (rows Y0-YS..Y0, squeezed into the narrowing tip), tapering to a rounded point at YA.
let Y0 = 795, YS = 110, YA = 976
func extent(_ y: Int) -> (Double, Double) {
    var l = -1, r = -1
    for x in 0..<CW where cC[y * CW + x] > 0.5 { if l < 0 { l = x }; r = x }
    return (Double(l), Double(r))
}
let (l0, r0) = extent(Y0 - 2)
let tipCx = (l0 + r0) / 2, tipHw = (r0 - l0) / 2
var nT = cT, nC = cC
for y in Y0..<CH { for x in 0..<CW { nT[y * CW + x] = 0; nC[y * CW + x] = 0 } }
for y in Y0..<YA {
    let f = Double(YA - y) / Double(YA - Y0)
    let hw = tipHw * (f < 0.12 ? (f / 0.12).squareRoot() * 0.12 : f)
    let ys = Y0 - YS + Int(Double(YS) * Double(y - Y0) / Double(YA - Y0))
    let (ls, rs) = extent(ys)
    let cs = (ls + rs) / 2, hs = (rs - ls) / 2
    for x in 0..<CW {
        let u = (Double(x) - tipCx) / max(hw, 0.5)
        let cov = min(max((1.0 - abs(u)) * hw / 1.2, 0), 1)
        if cov <= 0 { continue }
        let xs = min(max(Int(cs + u * hs * 0.97), 0), CW - 1)
        nT[y * CW + x] = cT[ys * CW + xs] * Float(0.92 - 0.10 * (1 - f))
        nC[y * CW + x] = Float(cov)
    }
}
cT = nT; cC = nC
let swA = (sx: 247 * k2, sy: 440 * k2, cx: 256.0, cy: 584 - SH, s: 0.951 / k2)
let sT = put(swP, swP.tone, sx: swA.sx, sy: swA.sy, cx: swA.cx, cy: swA.cy, s: swA.s)
let sC = put(swP, swP.cov, sx: swA.sx, sy: swA.sy, cx: swA.cx, cy: swA.cy, s: swA.s)
// flake: its intact (right) end, centre (1856, 168), sits inside the swirl; turned 74.3 degrees so the broken end points up and left
let flA = (sx: 1856.0, sy: 168.0, cx: 250.0, cy: 470 - SH, s: 0.287, deg: 74.3)
let fT = put(flP, flP.tone, sx: flA.sx, sy: flA.sy, cx: flA.cx, cy: flA.cy, s: flA.s, deg: flA.deg)
let fC = put(flP, flP.cov, sx: flA.sx, sy: flA.sy, cx: flA.cx, cy: flA.cy, s: flA.s, deg: flA.deg)

// how near each pixel is to the ice cream (for the shadow where the flake goes in)
var near = [Float](repeating: 0, count: CW * CH)
let R = 14
for y in 0..<CH { for x in 0..<CW where fC[y * CW + x] > 0.05 {
    var best = Float(1)
    for dy in stride(from: -R, through: R, by: 2) { for dx in stride(from: -R, through: R, by: 2) {
        let xx = x + dx, yy = y + dy
        if xx < 0 || yy < 0 || xx >= CW || yy >= CH { continue }
        if sC[yy * CW + xx] > 0.5 { best = min(best, Float((dx * dx + dy * dy)).squareRoot() / Float(R)) }
    } }
    near[y * CW + x] = 1 - min(best, 1)
} }

// ---------------------------------------------------------------- atlas and preview
var atlas = [UInt8](repeating: 0, count: 1024 * 1024 * 3)
var prev = [UInt8](repeating: 0, count: 1024 * 1024 * 3)
func mix(_ a: Float, _ b: Float, _ t: Float) -> Float { a + (b - a) * t }
for y in 0..<CH { for x in 0..<CW {
    let i = y * CW + x
    // cell 0: cone, hand, then the swirl over them
    var alpha = max(cC[i], hC[i]), tone = cC[i] + hC[i] > 0.001 ? (cT[i] * cC[i] + hT[i] * hC[i]) / (cC[i] + hC[i]) : 0
    var wafer = cC[i] / max(alpha, 0.001)
    alpha = mix(alpha, 1, sC[i]); tone = mix(tone, sT[i], sC[i]); wafer = mix(wafer, 0, sC[i])
    let cream = sC[i]
    let o = (y * 1024 + x) * 3
    atlas[o] = UInt8(alpha * (64 + tone * 191) + 0.5)
    atlas[o + 1] = UInt8(cream * 255 + 0.5)
    atlas[o + 2] = UInt8(min(wafer * alpha, 1) * 255 + 0.5)
    // cell 1: the flake, darker where it goes into the cream
    let ft = fT[i] * (1 - 0.55 * near[i] * near[i])
    let o1 = (y * 1024 + x + 512) * 3
    atlas[o1] = UInt8(fC[i] * (64 + ft * 191) + 0.5)
    // preview: flake behind the swirl, in plausible colours
    var r: Float = 0.12, g: Float = 0.12, b: Float = 0.14
    let hand = (r: mix(0.45, 0.95, tone), g: mix(0.28, 0.75, tone), b: mix(0.22, 0.62, tone))
    let waf = (r: mix(0.55, 1.0, tone), g: mix(0.30, 0.78, tone), b: mix(0.10, 0.40, tone))
    let base = max(cC[i], hC[i])
    let w0 = cC[i] / max(base, 0.001)
    r = mix(r, mix(hand.r, waf.r, w0), base); g = mix(g, mix(hand.g, waf.g, w0), base); b = mix(b, mix(hand.b, waf.b, w0), base)
    r = mix(r, mix(0.22, 0.62, ft), fC[i]); g = mix(g, mix(0.10, 0.38, ft), fC[i]); b = mix(b, mix(0.04, 0.20, ft), fC[i])
    r = mix(r, mix(0.80, 1.0, sT[i]), sC[i]); g = mix(g, mix(0.76, 0.99, sT[i]), sC[i]); b = mix(b, mix(0.66, 0.93, sT[i]), sC[i])
    let po = (y * 1024 + x) * 3
    prev[po] = UInt8(r * 255); prev[po + 1] = UInt8(g * 255); prev[po + 2] = UInt8(b * 255)
    let po1 = (y * 1024 + x + 512) * 3
    prev[po1] = atlas[o]; prev[po1 + 1] = atlas[o + 1]; prev[po1 + 2] = max(atlas[o + 2], atlas[o1])
} }
func writeRGB(_ buf: [UInt8], _ path: String) {
    let img = CGImage(width: 1024, height: 1024, bitsPerComponent: 8, bitsPerPixel: 24, bytesPerRow: 1024 * 3, space: CGColorSpaceCreateDeviceRGB(),
                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, buf, buf.count))!,
                      decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
writeRGB(atlas, OUTP)
writeRGB(prev, PREV)
print("wrote", OUTP, PREV)
