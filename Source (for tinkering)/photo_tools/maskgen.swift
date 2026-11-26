// maskgen poly <photo> <out.png> x y x y ...          white inside the polygon (fractions of width/height, top-left origin)
// maskgen lum <photo> <out.png> thr [x y x y ...]     white where luminance > thr (0..1), optionally only inside the polygon
import AppKit
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[2]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let w = cg.width, h = cg.height
var lum = [UInt8](repeating: 0, count: w * h)
lum.withUnsafeMutableBytes { p in
    let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
}
let mode = a[1]; var thr = 0.0; var vi = 4
if mode == "lum" { thr = Double(a[4])!; vi = 5 }
let v = a.count > vi ? a[vi...].map { Double($0)! } : []
let pts = stride(from: 0, to: v.count - 1, by: 2).map { (v[$0] * Double(w), v[$0 + 1] * Double(h)) }
func inside(_ x: Double, _ y: Double) -> Bool {
    if pts.count < 3 { return true }
    var c = false; var j = pts.count - 1
    for i in 0..<pts.count { let (xi, yi) = pts[i], (xj, yj) = pts[j]
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { c.toggle() }; j = i }
    return c
}
var out = [UInt8](repeating: 0, count: w * h)
for y in 0..<h { for x in 0..<w {
    var on = inside(Double(x) + 0.5, Double(y) + 0.5)
    if mode == "lum" { on = on && Double(lum[y * w + x]) / 255.0 > thr }
    if on { out[y * w + x] = 255 }
} }
let data = CFDataCreate(nil, out, out.count)!
let o = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGBitmapInfo(rawValue: 0), provider: CGDataProvider(data: data)!, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
try! NSBitmapImageRep(cgImage: o).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
