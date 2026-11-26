// Traces a real image into a pack texture cell, instead of drawing clip art by hand.
//
//   trace face <photo> <out.png>         finds the face, frames head and shoulders, cuts the sitter out
//   trace subject <photo> <out.png>      cuts out the main subject (animal, object) and fits it to the cell
//   trace atlas <out.png> <cols> <rows> <cell.png> ...   tiles finished cells into an atlas
//
// A cell is 512 x 512 greyscale: 0 is background, and the subject's own tones are stretched into 64..255.
// So in a shader, step(0.15, v) is the silhouette and (v - 0.25) / 0.75 is the picture, ready for a print
// treatment (posterise, halftone, two inks). The cut-out uses the system's subject-lifting (Vision).
// Use public-domain or CC0 source images only.
import AppKit
import Vision

let CELL = 512
func load(_ path: String) -> CGImage {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    return cg
}
func gray(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8] {      // draw scaled into w x h, 8-bit grey, top row first
    var buf = [UInt8](repeating: 0, count: w * h)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                            space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func grayImage(_ buf: [UInt8], _ w: Int, _ h: Int) -> CGImage {
    let data = CFDataCreate(nil, buf, buf.count)!
    return CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                   bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: data)!,
                   decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
}
func writePNG(_ cg: CGImage, _ path: String) {
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
// subject mask at the image's own size, 0..255; nil if Vision finds no subject
func subjectMask(_ cg: CGImage) -> [UInt8]? {
    let req = VNGenerateForegroundInstanceMaskRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    guard (try? handler.perform([req])) != nil, let obs = req.results?.first else { return nil }
    // PICK=largest|left|right|top|bottom keeps one instance (e.g. one shoe of a pair); default keeps all
    var inst = obs.allInstances
    let pick = ProcessInfo.processInfo.environment["PICK"] ?? "all"
    if pick != "all" && inst.count > 1 {
        var best: Int? = nil, bestScore = -Double.infinity
        for i in inst {
            guard let m = try? obs.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: handler) else { continue }
            CVPixelBufferLockBaseAddress(m, .readOnly)
            let mw = CVPixelBufferGetWidth(m), mh = CVPixelBufferGetHeight(m), mb = CVPixelBufferGetBytesPerRow(m)
            let mbase = CVPixelBufferGetBaseAddress(m)!
            var area = 0.0, sx = 0.0, sy = 0.0
            for y in stride(from: 0, to: mh, by: 4) { let row = mbase.advanced(by: y * mb).assumingMemoryBound(to: Float32.self)
                for x in stride(from: 0, to: mw, by: 4) where row[x] > 0.5 { area += 1; sx += Double(x) / Double(mw); sy += Double(y) / Double(mh) } }
            CVPixelBufferUnlockBaseAddress(m, .readOnly)
            if area == 0 { continue }
            let cx = sx / area, cy = sy / area
            let score = pick == "left" ? -cx : pick == "right" ? cx : pick == "top" ? -cy : pick == "bottom" ? cy : area
            fputs("instance \(i): area \(Int(area)) centre \(String(format: "%.2f,%.2f", cx, cy))\n", stderr)
            if score > bestScore { bestScore = score; best = i }
        }
        if let b = best { inst = IndexSet(integer: b) }
    }
    guard let pb = try? obs.generateScaledMaskForImage(forInstances: inst, from: handler) else { return nil }
    CVPixelBufferLockBaseAddress(pb, .readOnly); defer { CVPixelBufferUnlockBaseAddress(pb, .readOnly) }
    let w = CVPixelBufferGetWidth(pb), h = CVPixelBufferGetHeight(pb), bpr = CVPixelBufferGetBytesPerRow(pb)
    let base = CVPixelBufferGetBaseAddress(pb)!
    var small = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { let row = base.advanced(by: y * bpr).assumingMemoryBound(to: Float32.self)
        for x in 0..<w { small[y * w + x] = UInt8(max(0, min(255, row[x] * 255))) } }
    return gray(grayImage(small, w, h), cg.width, cg.height)
}

let args = CommandLine.arguments
if args[1] == "atlas" {
    let cols = Int(args[3])!, rows = Int(args[4])!, cells = Array(args[5...])
    var buf = [UInt8](repeating: 0, count: cols * CELL * rows * CELL)
    for (i, path) in cells.enumerated() {
        let c = gray(load(path), CELL, CELL), ox = (i % cols) * CELL, oy = (i / cols) * CELL
        for y in 0..<CELL { for x in 0..<CELL { buf[(oy + y) * cols * CELL + ox + x] = c[y * CELL + x] } }
    }
    writePNG(grayImage(buf, cols * CELL, rows * CELL), args[2]); exit(0)
}

var img = load(args[2])
if args[1] == "face" {
    let req = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    if let f = req.results?.max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox {
        let W = CGFloat(img.width), H = CGFloat(img.height)
        let fw = f.width * W, fh = f.height * H, cx = f.midX * W, faceTop = (1 - f.maxY) * H
        var side = 2.5 * max(fw, fh)
        side = min(side, min(W, H))
        var x = cx - side / 2, y = faceTop - 0.62 * fh
        x = max(0, min(W - side, x)); y = max(0, min(H - side, y))
        img = img.cropping(to: CGRect(x: x, y: y, width: side, height: side).integral)!
    } else { fputs("no face found in \(args[2]); using the whole image\n", stderr) }
}
let w = img.width, h = img.height
let lum = gray(img, w, h)
// white: the subject is everything not joined to the frame by near-white background (studio shots on white)
func whiteMask(_ lum: [UInt8], _ w: Int, _ h: Int) -> [UInt8] {
    var border: [Int] = []
    for x in 0..<w { border.append(Int(lum[x])); border.append(Int(lum[(h - 1) * w + x])) }
    let thr = max(150, border.sorted()[border.count / 2] - 28)
    var bg = [Bool](repeating: false, count: w * h), stack: [Int] = []
    for x in 0..<w { stack.append(x); stack.append((h - 1) * w + x) }
    for y in 0..<h { stack.append(y * w); stack.append(y * w + w - 1) }
    while let i = stack.popLast() {
        if bg[i] || Int(lum[i]) < thr { continue }
        bg[i] = true
        let x = i % w, y = i / w
        if x > 0 { stack.append(i - 1) }; if x < w - 1 { stack.append(i + 1) }
        if y > 0 { stack.append(i - w) }; if y < h - 1 { stack.append(i + w) }
    }
    return bg.map { $0 ? 0 : 255 }
}
let mask = args[1] == "white" ? whiteMask(lum, w, h) : subjectMask(img) ?? { fputs("no subject found in \(args[2]); keeping everything\n", stderr); return [UInt8](repeating: 255, count: w * h) }()
// stretch the subject's tones between its 3rd and 97th percentiles
var hist = [Int](repeating: 0, count: 256), n = 0
for i in 0..<(w * h) where mask[i] > 127 { hist[Int(lum[i])] += 1; n += 1 }
var lo = 0, hi = 255, acc = 0
for v in 0..<256 { acc += hist[v]; if acc < n * 3 / 100 { lo = v }; if acc < n * 97 / 100 { hi = v } }
if hi <= lo { lo = 0; hi = 255 }
var tone = [UInt8](repeating: 0, count: w * h)
for i in 0..<(w * h) { tone[i] = UInt8(max(0, min(255, (Int(lum[i]) - lo) * 255 / (hi - lo)))) }
// frame: the face crop fills the cell; a subject is fitted to its own bounding box with a margin
var box = CGRect(x: 0, y: 0, width: w, height: h)
if args[1] == "subject" || args[1] == "white" {
    var x0 = w, x1 = 0, y0 = h, y1 = 0
    for y in 0..<h { for x in 0..<w where mask[y * w + x] > 127 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    if x1 > x0 && y1 > y0 { box = CGRect(x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1) }
}
func cell(_ src: [UInt8]) -> [UInt8] {
    let cropped = grayImage(src, w, h).cropping(to: box)!
    let scale = min(CGFloat(CELL) * (args[1] != "face" ? 0.92 : 1.0) / box.width, CGFloat(CELL) * (args[1] != "face" ? 0.92 : 1.0) / box.height)
    let dw = box.width * scale, dh = box.height * scale
    var buf = [UInt8](repeating: 0, count: CELL * CELL)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: CELL, height: CELL, bitsPerComponent: 8, bytesPerRow: CELL,
                            space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cropped, in: CGRect(x: (CGFloat(CELL) - dw) / 2, y: (CGFloat(CELL) - dh) / 2, width: dw, height: dh))
    }
    return buf
}
let t = cell(tone), m = cell(mask)
var out = [UInt8](repeating: 0, count: CELL * CELL)
for i in 0..<(CELL * CELL) { out[i] = UInt8(Int(m[i]) * (64 + Int(t[i]) * 191 / 255) / 255) }
writePNG(grayImage(out, CELL, CELL), args[3])
