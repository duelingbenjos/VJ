// Traces a real image into a pack texture cell, instead of drawing clip art by hand.
//
//   trace face <photo> <out.png>         finds the face, frames head and shoulders, cuts the sitter out
//   trace subject <photo> <out.png>      cuts out the main subject (animal, object) and fits it to the cell
//   trace atlas <out.png> <cols> <rows> <cell.png> ...   tiles finished cells into an atlas
//   trace print <atlas.png> <cols> <first> <cell.png> ...  writes finished cells into an existing white-on-black
//        mask atlas (bc_fashion) as a three-level print: outside 0, inside 0.58 / 0.80 / 1.0 by the photograph's
//        own shade, so presets that threshold at 0.5 still get the whole silhouette and the rest get the picture
//   trace mask <cell.png> <out.png>                       the silhouette of a finished cell, white on black
//
// A cell is 512 x 512 greyscale: 0 is background, and the subject's own tones are stretched into 64..255.
// So in a shader, step(0.15, v) is the silhouette and (v - 0.25) / 0.75 is the picture, ready for a print
// treatment (posterise, halftone, two inks). The cut-out uses the system's subject-lifting (Vision).
// Use public-domain or CC0 source images only.
import AppKit
import Vision

let CELL = Int(ProcessInfo.processInfo.environment["CELL"] ?? "512")!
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
    guard (try? handler.perform([req])) != nil, let obs = req.results?.first,
          let pb = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler) else { return nil }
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

func rawGray(_ path: String) -> ([UInt8], Int, Int) {      // first channel of an 8-bit PNG, no colour management
    let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: path)))!
    let w = rep.pixelsWide, h = rep.pixelsHigh, spp = rep.samplesPerPixel, bpr = rep.bytesPerRow, d = rep.bitmapData!
    var buf = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { for x in 0..<w { buf[y * w + x] = d[y * bpr + x * spp] } }
    return (buf, w, h)
}
func edge(_ v: Double) -> Double { let t = min(max((v - 0.08) / 0.17, 0), 1); return t * t * (3 - 2 * t) }
if args[1] == "print" {
    var (buf, aw, ah) = rawGray(args[2])
    let cols = Int(args[3])!, first = Int(args[4])!
    for (j, path) in args[5...].enumerated() {
        let (c, cw, _) = rawGray(path), i = first + j, ox = (i % cols) * cw, oy = (i / cols) * cw
        for y in 0..<cw { for x in 0..<cw {
            let v = Double(c[y * cw + x]) / 255, t = min(max((v - 0.25) / 0.75, 0), 1)
            let level = t < 0.30 ? 0.58 : (t < 0.62 ? 0.80 : 1.0)
            buf[(oy + y) * aw + ox + x] = UInt8(edge(v) * level * 255 + 0.5)
        } }
    }
    writePNG(grayImage(buf, aw, ah), args[2]); exit(0)
}
if args[1] == "mask" {
    let (c, cw, chh) = rawGray(args[2])
    writePNG(grayImage(c.map { UInt8(edge(Double($0) / 255) * 255 + 0.5) }, cw, chh), args[3]); exit(0)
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
let mask: [UInt8]
if let mp = ProcessInfo.processInfo.environment["MASK"] {          // MASK=<white-on-black png>: use it instead of Vision
    mask = gray(load(mp), w, h)
} else {
    var m = subjectMask(img) ?? { fputs("no subject found in \(args[2]); keeping everything\n", stderr); return [UInt8](repeating: 255, count: w * h) }()
    if let ap = ProcessInfo.processInfo.environment["MASKAND"] {     // MASKAND=<png>: keep Vision's subject only inside it
        let k = gray(load(ap), w, h); for i in 0..<(w * h) { m[i] = UInt8(Int(m[i]) * Int(k[i]) / 255) }
    }
    mask = m
}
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
if args[1] == "subject" {
    var x0 = w, x1 = 0, y0 = h, y1 = 0
    for y in 0..<h { for x in 0..<w where mask[y * w + x] > 127 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    if x1 > x0 && y1 > y0 { box = CGRect(x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1) }
}
let FIT = CGFloat(Double(ProcessInfo.processInfo.environment["FIT"] ?? "0.92")!)
func cell(_ src: [UInt8]) -> [UInt8] {
    let cropped = grayImage(src, w, h).cropping(to: box)!
    let scale = min(CGFloat(CELL) * (args[1] == "subject" ? FIT : 1.0) / box.width, CGFloat(CELL) * (args[1] == "subject" ? FIT : 1.0) / box.height)
    let dw = box.width * scale, dh = box.height * scale
    var buf = [UInt8](repeating: 0, count: CELL * CELL)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: CELL, height: CELL, bitsPerComponent: 8, bytesPerRow: CELL,
                            space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.interpolationQuality = .high
        let bottom = ProcessInfo.processInfo.environment["ANCHOR"] == "bottom"
        ctx.draw(cropped, in: CGRect(x: (CGFloat(CELL) - dw) / 2, y: bottom ? CGFloat(CELL) * 0.01 : (CGFloat(CELL) - dh) / 2, width: dw, height: dh))
    }
    return buf
}
let t = cell(tone), m = cell(mask)
var out = [UInt8](repeating: 0, count: CELL * CELL)
for i in 0..<(CELL * CELL) { out[i] = UInt8(Int(m[i]) * (64 + Int(t[i]) * 191 / 255) / 255) }
writePNG(grayImage(out, CELL, CELL), args[3])
