// cardroom_cut: the cells and sheets for the Mixer's card sources (mixer_parts/cardroom.py), cut from scans of real old
// playing cards and paintings (each listed in "ARTWORK SOURCES.txt"). Nothing is redrawn: cards are cropped and
// straightened by their own edges, hands are lifted out of the paintings by the Mac (Vision).
// Compile: swiftc -O cardroom_cut.swift -o cardroom_cut
//   cardroom_cut bbox <img> <thr>
//        the box round every pixel brighter than thr (0-255) on a dark scan, as fractions x0 y0 x1 y1
//   cardroom_cut cell <img> <out.png> <w> <h> x0 y0 x1 y1
//        crops the image (fractions, top-left origin) and scales it into w x h (stretched: the shader puts the shape
//        back). LIFT=1: only the subject the Mac lifts out of the crop (Vision) is kept, its colours lifted into
//        64..255 and black round it (so max(r, g, b) > 0.15 is its silhouette). OVAL=1: black outside the ellipse
//        that fills the cell (the Cloisters cards are oval). DARK=1: the paper's own black ground kept as it is.
//   cardroom_cut sheet <out.png> <W> <H> (<cell.png> dx dy)...
//        places the cells at their own size at dx, dy (pixels, top-left origin) on black; RGBA, alpha 255
import AppKit
import Vision

let env = ProcessInfo.processInfo.environment
func load(_ path: String) -> CGImage {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    return cg
}
func rgba(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8] {      // drawn scaled into w x h, top row first
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func write(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    var b = buf
    for i in stride(from: 3, to: b.count, by: 4) { b[i] = 255 }
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: w * 4, bitsPerPixel: 32)!
    b.withUnsafeBufferPointer { s in rep.bitmapData!.update(from: s.baseAddress!, count: b.count) }
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
func subjectMask(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8]? {      // 0..255 at w x h
    let req = VNGenerateForegroundInstanceMaskRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    guard (try? handler.perform([req])) != nil, let obs = req.results?.first,
          let pb = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler) else { return nil }
    CVPixelBufferLockBaseAddress(pb, .readOnly); defer { CVPixelBufferUnlockBaseAddress(pb, .readOnly) }
    let mw = CVPixelBufferGetWidth(pb), mh = CVPixelBufferGetHeight(pb), bpr = CVPixelBufferGetBytesPerRow(pb)
    let base = CVPixelBufferGetBaseAddress(pb)!
    var out = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { for x in 0..<w {
        let sx = min(mw - 1, x * mw / w), sy = min(mh - 1, y * mh / h)
        let v = base.advanced(by: sy * bpr).assumingMemoryBound(to: Float32.self)[sx]
        out[y * w + x] = UInt8(max(0, min(255, v * 255)))
    } }
    return out
}

let a = CommandLine.arguments
switch a.count > 1 ? a[1] : "" {
case "bbox":
    let cg = load(a[2]); let thr = Int(a[3])!
    let w = cg.width, h = cg.height, px = rgba(cg, w, h)
    var x0 = w, y0 = h, x1 = 0, y1 = 0
    for y in 0..<h { for x in 0..<w {
        let i = (y * w + x) * 4
        if Int(max(px[i], max(px[i + 1], px[i + 2]))) > thr { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) }
    } }
    print(String(format: "%.4f %.4f %.4f %.4f", Double(x0) / Double(w), Double(y0) / Double(h), Double(x1 + 1) / Double(w), Double(y1 + 1) / Double(h)))
case "cell":
    let cg = load(a[2]); let W = Int(a[4])!, H = Int(a[5])!
    let f = a[6...9].map { CGFloat(Double($0)!) }
    let iw = CGFloat(cg.width), ih = CGFloat(cg.height)
    let crop = cg.cropping(to: CGRect(x: f[0] * iw, y: f[1] * ih, width: (f[2] - f[0]) * iw, height: (f[3] - f[1]) * ih).integral)!
    var px = rgba(crop, W, H)
    if env["LIFT"] == "1" {
        guard let m = subjectMask(crop, W, H) else { fputs("no subject found\n", stderr); exit(1) }
        var lo = 255.0, hi = 0.0
        for i in 0..<(W * H) where m[i] > 127 {
            let l = (Double(px[i * 4]) + Double(px[i * 4 + 1]) + Double(px[i * 4 + 2])) / 3
            lo = min(lo, l); hi = max(hi, l)
        }
        for i in 0..<(W * H) {
            let k = Double(m[i]) / 255
            for c in 0..<3 {
                let v = (Double(px[i * 4 + c]) - lo) / max(hi - lo, 1)
                px[i * 4 + c] = UInt8(max(0, min(255, (64 + 191 * max(0, min(1, v))) * (k > 0.5 ? 1 : 0))))
            }
        }
    }
    if env["OVAL"] == "1" {
        for y in 0..<H { for x in 0..<W {
            let u = (Double(x) + 0.5) / Double(W) * 2 - 1, v = (Double(y) + 0.5) / Double(H) * 2 - 1
            // the Cloisters cards: straight sides, round ends (a stadium), not an ellipse
            let r = Double(W) / Double(H)
            let vy = max(abs(v) - (1 - r), 0) / r
            if u * u + vy * vy > 1 { for c in 0..<3 { px[(y * W + x) * 4 + c] = 0 } }
        } }
    }
    write(px, W, H, a[3])
case "sheet":
    let W = Int(a[3])!, H = Int(a[4])!
    var out = [UInt8](repeating: 0, count: W * H * 4)
    var k = 5
    while k + 2 < a.count {
        let cg = load(a[k]); let dx = Int(a[k + 1])!, dy = Int(a[k + 2])!
        let px = rgba(cg, cg.width, cg.height)
        for y in 0..<cg.height { for x in 0..<cg.width where dx + x < W && dy + y < H {
            for c in 0..<3 { out[((dy + y) * W + dx + x) * 4 + c] = px[(y * cg.width + x) * 4 + c] }
        } }
        k += 3
    }
    write(out, W, H, a[2])
default:
    print("usage: cardroom_cut bbox|cell|sheet ... (see the top of cardroom_cut.swift)")
}
