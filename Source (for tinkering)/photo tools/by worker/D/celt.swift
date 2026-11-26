// celt ink <image> <out.png> x0 y0 x1 y1 [lo hi]   line art to a 512 px mask: crop (fractions, top-left origin), grey,
//      ink (dark) becomes white: darkness below lo -> 0, above hi -> 1; fitted into the cell with a 4% margin, black elsewhere
// celt blank <out.png>                              an empty (black) 512 px cell
import AppKit
let CELL = 512
func writeGray(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    let img = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, buf, buf.count))!,
                      decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
let a = CommandLine.arguments
if a[1] == "blank" { writeGray([UInt8](repeating: 0, count: CELL * CELL), CELL, CELL, a[2]); exit(0) }
if a[1] == "patch" {     // celt patch <in> <out.png> x0 y0 x1 y1 dx dy : copy the rect shifted by (dx, dy) over it (fractions)
    let src = NSImage(contentsOfFile: a[2])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    let w = src.width, h = src.height
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(src, in: CGRect(x: 0, y: 0, width: w, height: h))
    let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
    let v = a[4...9].map { Double($0)! }
    let x0 = Int(v[0] * Double(w)), y0 = Int(v[1] * Double(h)), x1 = Int(v[2] * Double(w)), y1 = Int(v[3] * Double(h))
    let dx = Int(v[4] * Double(w)), dy = Int(v[5] * Double(h))
    for y in y0..<y1 { for x in x0..<x1 {
        let o = (y * w + x) * 4, s = ((y + dy) * w + x + dx) * 4
        // feather the edges of the patch over 6 px
        let e = Double(min(min(x - x0, x1 - 1 - x), min(y - y0, y1 - 1 - y)))
        let t = min(e / 6.0, 1.0)
        for c in 0..<4 { p[o + c] = UInt8(Double(p[o + c]) * (1 - t) + Double(p[s + c]) * t) }
    } }
    try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
    exit(0)
}
guard let img = NSImage(contentsOfFile: a[2]), let cg0 = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("cannot read"); exit(1) }
let f = a[4...7].map { CGFloat(Double($0)!) }
let lo = a.count > 8 ? Double(a[8])! : 0.35, hi = a.count > 9 ? Double(a[9])! : 0.65
let W = CGFloat(cg0.width), H = CGFloat(cg0.height)
let cg = cg0.cropping(to: CGRect(x: f[0] * W, y: f[1] * H, width: (f[2] - f[0]) * W, height: (f[3] - f[1]) * H).integral)!
let s = CGFloat(CELL) * 0.92 / max(CGFloat(cg.width), CGFloat(cg.height))
let dw = CGFloat(cg.width) * s, dh = CGFloat(cg.height) * s
var buf = [UInt8](repeating: 255, count: CELL * CELL)
buf.withUnsafeMutableBytes { p in
    let ctx = CGContext(data: p.baseAddress, width: CELL, height: CELL, bitsPerComponent: 8, bytesPerRow: CELL,
                        space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: CELL, height: CELL))
    ctx.interpolationQuality = .high
    ctx.draw(cg, in: CGRect(x: (CGFloat(CELL) - dw) / 2, y: (CGFloat(CELL) - dh) / 2, width: dw, height: dh))
}
let out = buf.map { v -> UInt8 in
    let dark = 1.0 - Double(v) / 255.0
    let t = min(max((dark - lo) / (hi - lo), 0.0), 1.0)
    return UInt8(t * 255.0 + 0.5)
}
writeGray(out, CELL, CELL, a[3])
