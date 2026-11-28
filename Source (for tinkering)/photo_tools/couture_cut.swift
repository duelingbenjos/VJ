// couture_cut: the cut-outs for the Mixer's couture sources (mixer_parts/couture.py), from real photographs and prints
// (public domain or CC0 only; list each in "ARTWORK SOURCES.txt"). Compile: swiftc -O couture_cut.swift -o couture_cut
//   couture_cut colour <photo> <out.png>               a colour cell: the subject lifted out by the Mac (Vision), fitted
//                                                      to the cell, colours lifted into 64..255 on black (CELL=512, FIT,
//                                                      MASK, MASKAND as in trace_plus.swift)
//   couture_cut atlas <out.png> <cols> <rows> <cell.png> ...    tiles cells into a sheet (CELL px each; COLOUR=1: RGB)
//   couture_cut rows <cell.png> y ...                  the runs of subject pixels on those rows (to measure a cell)
//   couture_cut fill <cell.png> <out.png> x0 y0 x1 y1  paints a rectangle over (a printed logo) with the paper around it
//   couture_cut pin <cell.png> <ring.png> <pin.png> ys ym xa0 xa1 xb0 xb1
//        splits a brooch into its ring and its pin: the pin is the band xa0..xa1 for rows ys..ym and xb0..xb1 below;
//        the ring keeps the rest, bridged across where it runs in front of the pin
// Grey cells come from trace_plus.swift ("trace_plus subject <photo> <cell.png>").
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


// a colour cell: the subject lifted out (Vision, or MASK / MASKAND as in trace_plus), fitted to the cell with a margin,
// its colours stretched by its own luminance range and lifted into 64..255 (so max(r, g, b) > 0.15 is the silhouette
// and (v - 0.25) / 0.75 is the photograph's colour), black around it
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
func writeRGB(_ cg: CGImage, _ path: String) {
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
func colourCell(_ src: String, _ out: String) {
    let img = load(src), w = img.width, h = img.height
    let px = rgba(img, w, h), lum = gray(img, w, h)
    var mask: [UInt8]
    if let mp = ProcessInfo.processInfo.environment["MASK"] { mask = gray(load(mp), w, h) } else {
        mask = subjectMask(img) ?? [UInt8](repeating: 255, count: w * h)
        if let ap = ProcessInfo.processInfo.environment["MASKAND"] {
            let k = gray(load(ap), w, h); for i in 0..<(w * h) { mask[i] = UInt8(Int(mask[i]) * Int(k[i]) / 255) }
        }
    }
    var hist = [Int](repeating: 0, count: 256), n = 0
    for i in 0..<(w * h) where mask[i] > 127 { hist[Int(lum[i])] += 1; n += 1 }
    var lo = 0, hi = 255, acc = 0
    for v in 0..<256 { acc += hist[v]; if acc < n * 3 / 100 { lo = v }; if acc < n * 97 / 100 { hi = v } }
    if hi <= lo { lo = 0; hi = 255 }
    var x0 = w, x1 = 0, y0 = h, y1 = 0
    for y in 0..<h { for x in 0..<w where mask[y * w + x] > 127 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    let box = x1 > x0 && y1 > y0 ? CGRect(x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1) : CGRect(x: 0, y: 0, width: w, height: h)
    var lifted = [UInt8](repeating: 0, count: w * h * 4)
    for i in 0..<(w * h) {
        let m = Int(mask[i])
        for ch in 0..<3 {
            let v = max(0, min(255, (Int(px[i * 4 + ch]) - lo) * 255 / (hi - lo)))
            lifted[i * 4 + ch] = UInt8(m * (64 + v * 191 / 255) / 255)
        }
        lifted[i * 4 + 3] = 255
    }
    let FIT = CGFloat(Double(ProcessInfo.processInfo.environment["FIT"] ?? "0.92")!)
    let scale = min(CGFloat(CELL) * FIT / box.width, CGFloat(CELL) * FIT / box.height)
    let dw = box.width * scale, dh = box.height * scale
    let ctx = CGContext(data: nil, width: CELL, height: CELL, bitsPerComponent: 8, bytesPerRow: CELL * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: CELL, height: CELL))
    ctx.interpolationQuality = .high
    ctx.draw(rgbImage(lifted, w, h).cropping(to: box)!, in: CGRect(x: (CGFloat(CELL) - dw) / 2, y: (CGFloat(CELL) - dh) / 2, width: dw, height: dh))
    writeRGB(ctx.makeImage()!, out)
}
// cells (grey or colour, any size) scaled into CELL x CELL tiles, top row first; RGB when COLOUR=1, else grey
func colourAtlas(_ out: String, _ cols: Int, _ rows: Int, _ cells: [String]) {
    let rgb = ProcessInfo.processInfo.environment["COLOUR"] == "1"
    let ctx = CGContext(data: nil, width: cols * CELL, height: rows * CELL, bitsPerComponent: 8, bytesPerRow: 0,
                        space: rgb ? CGColorSpaceCreateDeviceRGB() : CGColorSpaceCreateDeviceGray(),
                        bitmapInfo: rgb ? CGImageAlphaInfo.noneSkipLast.rawValue : CGImageAlphaInfo.none.rawValue)!
    ctx.setFillColor(CGColor(gray: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: cols * CELL, height: rows * CELL))
    ctx.interpolationQuality = .high
    for (i, path) in cells.enumerated() {
        let col = i % cols, row = i / cols
        ctx.draw(load(path), in: CGRect(x: col * CELL, y: (rows - 1 - row) * CELL, width: CELL, height: CELL))
    }
    writeRGB(ctx.makeImage()!, out)
}
func rawGray(_ path: String) -> ([UInt8], Int, Int) {
    let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: path)))!
    let w = rep.pixelsWide, h = rep.pixelsHigh, spp = rep.samplesPerPixel, bpr = rep.bytesPerRow, d = rep.bitmapData!
    var buf = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { for x in 0..<w { buf[y * w + x] = d[y * bpr + x * spp] } }
    return (buf, w, h)
}
func write(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    let data = CFDataCreate(nil, buf, buf.count)!
    let cg = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                     bitmapInfo: CGBitmapInfo(rawValue: 0), provider: CGDataProvider(data: data)!, decode: nil,
                     shouldInterpolate: false, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
let a = CommandLine.arguments
if a[1] == "colour" { colourCell(a[2], a[3]); exit(0) }
if a[1] == "atlas" { colourAtlas(a[2], Int(a[3])!, Int(a[4])!, Array(a[5...])); exit(0) }
var (c, w, h) = rawGray(a[2])
switch a[1] {
case "rows":
    for ys in a[3...] {
        let y = Int(ys)!; var runs: [String] = []; var x = 0
        while x < w { if c[y * w + x] > 20 { let s = x; while x < w && c[y * w + x] > 20 { x += 1 }; runs.append("\(s)-\(x - 1)") } else { x += 1 } }
        print(y, runs.joined(separator: " "))
    }
case "fill":
    let x0 = Int(a[4])!, y0 = Int(a[5])!, x1 = Int(a[6])!, y1 = Int(a[7])!
    // the four edges smoothed along their length first, so the patch is a soft gradient, not streaks
    let rad = 24
    func edgeAvg(_ x: Int, _ y: Int, _ alongX: Bool) -> Double {
        var s = 0.0, n = 0.0
        for k in -rad...rad {
            let xx = alongX ? min(max(x + k, x0), x1) : x, yy = alongX ? y : min(max(y + k, y0), y1)
            let q = Double(c[yy * w + xx]); if q > 20 { s += q; n += 1 }
        }
        return n > 0 ? s / n : 0
    }
    var e = c
    for x in x0...x1 { e[y0 * w + x] = UInt8(edgeAvg(x, y0, true)); e[y1 * w + x] = UInt8(edgeAvg(x, y1, true)) }
    for y in y0...y1 { e[y * w + x0] = UInt8(edgeAvg(x0, y, false)); e[y * w + x1] = UInt8(edgeAvg(x1, y, false)) }
    c = e
    var o = c
    func v(_ x: Int, _ y: Int) -> Double { Double(c[y * w + x]) }
    for y in (y0 + 1)..<y1 { for x in (x0 + 1)..<x1 {
        let tx = Double(x - x0) / Double(x1 - x0), ty = Double(y - y0) / Double(y1 - y0)
        let hz = v(x0, y) * (1 - tx) + v(x1, y) * tx, vt = v(x, y0) * (1 - ty) + v(x, y1) * ty
        let corners = v(x0, y0) * (1 - tx) * (1 - ty) + v(x1, y0) * tx * (1 - ty) + v(x0, y1) * (1 - tx) * ty + v(x1, y1) * tx * ty
        o[y * w + x] = UInt8(max(0, min(255, hz + vt - corners)))      // a Coons patch from the four edges
    } }
    write(o, w, h, a[3])
case "pin":
    var ring = c, pin = [UInt8](repeating: 0, count: w * h)
    let ys = Int(a[5])!, ym = Int(a[6])!, xa0 = Int(a[7])!, xa1 = Int(a[8])!, xb0 = Int(a[9])!, xb1 = Int(a[10])!
    for y in ys..<h {
        let (l, r) = y < ym ? (xa0, xa1) : (xb0, xb1)
        for x in l...r { pin[y * w + x] = c[y * w + x]; ring[y * w + x] = 0 }
        let vl = Double(c[y * w + l - 2]), vr = Double(c[y * w + r + 2])
        if vl > 20 && vr > 20 {                       // the pin runs on behind the ring here: bridge the ring over it
            for x in l...r { let t = Double(x - l + 2) / Double(r - l + 4); ring[y * w + x] = UInt8(vl * (1 - t) + vr * t); pin[y * w + x] = 0 }
        }
    }
    write(ring, w, h, a[3]); write(pin, w, h, a[4])
default:
    fputs("couture_cut colour|atlas|rows|fill|pin\n", stderr); exit(1)
}
