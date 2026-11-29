// clarke_sheet: the stained-glass cells and sheet for the Mixer's Harry Clarke sources (mixer_parts/clarke.py), from
// photographs of his windows (public domain or CC0 only; list each in "ARTWORK SOURCES.txt").
// Compile: swiftc -O clarke_sheet.swift -o clarke_sheet
//   clarke_sheet cell <photo> <out.png> <w> <h> x0 y0 x1 y1
//        crops the photo (fractions, top-left origin), levels it (its own 1%..99.6% luminance range to 0..255, so
//        the backlit glass is full and Clarke's leads and paint are black) and scales it into w x h (stretched when
//        the crop's shape differs: the shader puts the shape back). MASK=m.png (maskgen poly, the photo's size):
//        black outside the mask, which is also left out of the levels (the wall round a window)
//   clarke_sheet sheet <out.png> <W> <H> (<cell.png> dx dy)...
//        places the cells at their own size at dx, dy (pixels, top-left origin) on black; colour PNG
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
func image(_ buf: [UInt8], _ w: Int, _ h: Int) -> CGImage {
    let data = CFDataCreate(nil, buf, buf.count)!
    return CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                   bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue), provider: CGDataProvider(data: data)!,
                   decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
}
func writePNG(_ cg: CGImage, _ path: String) {
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}

let a = CommandLine.arguments
if a.count > 9 && a[1] == "cell" {
    let src = load(a[2]), w = Int(a[4])!, h = Int(a[5])!
    let f = a[6...9].map { CGFloat(Double($0)!) }
    let W = CGFloat(src.width), H = CGFloat(src.height)
    let crop = src.cropping(to: CGRect(x: f[0] * W, y: f[1] * H, width: (f[2] - f[0]) * W, height: (f[3] - f[1]) * H).integral)!
    var px = rgba(crop, w, h)
    // MASK=m.png (white-on-black, the photo's size, from maskgen poly): black outside it (a wall round the window)
    var mask = [UInt8](repeating: 255, count: w * h)
    if let mp = ProcessInfo.processInfo.environment["MASK"] {
        let m = load(mp), mw = CGFloat(m.width), mh = CGFloat(m.height)
        let mc = rgba(m.cropping(to: CGRect(x: f[0] * mw, y: f[1] * mh, width: (f[2] - f[0]) * mw, height: (f[3] - f[1]) * mh).integral)!, w, h)
        for i in 0..<(w * h) { mask[i] = mc[i * 4] }
    }
    var hist = [Int](repeating: 0, count: 256), n = 0
    for i in 0..<(w * h) where mask[i] > 127 { hist[(Int(px[i * 4]) * 3 + Int(px[i * 4 + 1]) * 6 + Int(px[i * 4 + 2])) / 10] += 1; n += 1 }
    var lo = 0, hi = 255, acc = 0
    for v in 0..<256 { acc += hist[v]; if acc < n / 100 { lo = v }; if acc < n * 996 / 1000 { hi = v } }
    if hi <= lo + 16 { lo = 0; hi = 255 }
    for i in 0..<(w * h) { for ch in 0..<3 { px[i * 4 + ch] = UInt8(max(0, min(255, (Int(px[i * 4 + ch]) - lo) * 255 / (hi - lo))) * Int(mask[i]) / 255) } }
    writePNG(image(px, w, h), a[3])
    print(a[3], "levels", lo, hi)
} else if a.count > 4 && a[1] == "sheet" {
    let W = Int(a[3])!, H = Int(a[4])!
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
    var k = 5
    while k + 2 < a.count {
        let c = load(a[k]), dx = Int(a[k + 1])!, dy = Int(a[k + 2])!
        ctx.draw(c, in: CGRect(x: dx, y: H - dy - c.height, width: c.width, height: c.height))
        k += 3
    }
    writePNG(ctx.makeImage()!, a[2])
} else {
    fputs("usage: clarke_sheet cell <photo> <out.png> <w> <h> x0 y0 x1 y1 | sheet <out.png> W H (<cell.png> dx dy)...\n", stderr); exit(2)
}
