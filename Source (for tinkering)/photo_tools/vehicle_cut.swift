// vehicle_cut: small edits for the vehicle cells (colour PNG, RGBA8, top-left origin in fractions)
//   vehicle_cut grid  <in.png> <out.png>                       10% grid with labels (to read positions), drawn 2x size
//   vehicle_cut poly  <in.png> <out.png> r g b x,y x,y ...     fill a polygon (fractions of the cell) with a colour 0..1
//   vehicle_cut blur  <in.png> <out.png> x0 y0 x1 y1           replace a rect with the mean of its border (paint out a plate / lettering)
//   vehicle_cut text  <out.png> <w> <h> <font> <line> ...      white text lines on black, one per row band of h/nlines
//   vehicle_cut flipx <in.png> <out.png>
import AppKit
let a = CommandLine.arguments
func load(_ p: String) -> (Int, Int, [UInt8]) {
    let cg = NSImage(contentsOfFile: p)!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    let w = cg.width, h = cg.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { q in
        let ctx = CGContext(data: q.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return (w, h, buf)
}
func save(_ w: Int, _ h: Int, _ buf: [UInt8], _ p: String) {
    var b = buf
    let cg = b.withUnsafeMutableBytes { q -> CGImage in
        let ctx = CGContext(data: q.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        return ctx.makeImage()!
    }
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: p))
}
func inside(_ x: Double, _ y: Double, _ pts: [(Double, Double)]) -> Bool {
    var c = false; var j = pts.count - 1
    for i in 0..<pts.count {
        let (xi, yi) = pts[i], (xj, yj) = pts[j]
        if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { c.toggle() }
        j = i
    }
    return c
}
switch a[1] {
case "grid":
    let cg = NSImage(contentsOfFile: a[2])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    let W = cg.width * 2, H = cg.height * 2
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
    NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)
    for i in 0...20 {
        let f = Double(i) / 20.0
        ctx.setStrokeColor(CGColor(red: i % 2 == 0 ? 1 : 0, green: 1, blue: 0, alpha: i % 2 == 0 ? 0.55 : 0.25)); ctx.setLineWidth(1)
        ctx.stroke(CGRect(x: f * Double(W), y: 0, width: 0.01, height: Double(H)))
        ctx.stroke(CGRect(x: 0, y: f * Double(H), width: Double(W), height: 0.01))
        if i % 2 == 0 {
            let s = NSAttributedString(string: String(format: "%.1f", f), attributes: [.font: NSFont.boldSystemFont(ofSize: 14), .foregroundColor: NSColor.yellow])
            s.draw(at: NSPoint(x: f * Double(W) + 2, y: 2)); s.draw(at: NSPoint(x: 2, y: (1 - f) * Double(H) - 16))
        }
    }
    try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
case "poly":
    var (w, h, b) = load(a[2])
    let r = Double(a[4])!, g = Double(a[5])!, bl = Double(a[6])!
    let pts = a[7...].map { s -> (Double, Double) in let p = s.split(separator: ","); return (Double(p[0])!, Double(p[1])!) }
    for y in 0..<h { for x in 0..<w where inside((Double(x) + 0.5) / Double(w), (Double(y) + 0.5) / Double(h), pts) {
        let i = (y * w + x) * 4; b[i] = UInt8(r * 255); b[i + 1] = UInt8(g * 255); b[i + 2] = UInt8(bl * 255) } }
    save(w, h, b, a[3])
case "blur":
    var (w, h, b) = load(a[2])
    let x0 = Int(Double(a[4])! * Double(w)), y0 = Int(Double(a[5])! * Double(h)), x1 = Int(Double(a[6])! * Double(w)), y1 = Int(Double(a[7])! * Double(h))
    var s = [0.0, 0.0, 0.0], n = 0.0
    for y in (y0 - 2)...(y1 + 2) { for x in (x0 - 2)...(x1 + 2) where (x < x0 || x > x1 || y < y0 || y > y1) && x >= 0 && y >= 0 && x < w && y < h {
        let i = (y * w + x) * 4; if b[i] + b[i+1] + b[i+2] > 30 || true { for k in 0..<3 { s[k] += Double(b[i + k]) }; n += 1 } } }
    for y in y0...y1 { for x in x0...x1 { let i = (y * w + x) * 4; for k in 0..<3 { b[i + k] = UInt8(s[k] / n) } } }
    save(w, h, b, a[3])
case "fillh", "fillv":
    var (w, h, b) = load(a[2])
    let x0 = Int(Double(a[4])! * Double(w)), y0 = Int(Double(a[5])! * Double(h)), x1 = Int(Double(a[6])! * Double(w)), y1 = Int(Double(a[7])! * Double(h))
    let o = b
    func px(_ x: Int, _ y: Int, _ k: Int) -> Double { Double(o[(min(max(y, 0), h - 1) * w + min(max(x, 0), w - 1)) * 4 + k]) }
    for y in y0...y1 { for x in x0...x1 { for k in 0..<3 {
        var v: Double
        if a[1] == "fillh" { let t = Double(x - x0 + 2) / Double(x1 - x0 + 4); v = px(x0 - 2, y, k) * (1 - t) + px(x1 + 2, y, k) * t }
        else { let t = Double(y - y0 + 2) / Double(y1 - y0 + 4); v = px(x, y0 - 2, k) * (1 - t) + px(x, y1 + 2, k) * t }
        b[(y * w + x) * 4 + k] = UInt8(max(0, min(255, v))) } } }
    save(w, h, b, a[3])
case "flipx":
    var (w, h, b) = load(a[2]); let o = b
    for y in 0..<h { for x in 0..<w { for k in 0..<4 { b[(y * w + x) * 4 + k] = o[(y * w + (w - 1 - x)) * 4 + k] } } }
    save(w, h, b, a[3])
case "text":
    let W = Int(a[3])!, H = Int(a[4])!, font = a[5], lines = Array(a[6...])
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
    NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)
    let band = Double(H) / Double(lines.count)
    for (i, l) in lines.enumerated() {
        var size = band * 0.78
        var f = NSFont(name: font, size: size) ?? NSFont.boldSystemFont(ofSize: size)
        var s = NSAttributedString(string: l, attributes: [.font: f, .foregroundColor: NSColor.white])
        while s.size().width > Double(W) * 0.96 { size *= 0.95; f = NSFont(name: font, size: size) ?? NSFont.boldSystemFont(ofSize: size)
            s = NSAttributedString(string: l, attributes: [.font: f, .foregroundColor: NSColor.white]) }
        let sz = s.size()
        s.draw(at: NSPoint(x: (Double(W) - sz.width) / 2, y: Double(H) - band * Double(i + 1) + (band - sz.height) / 2))
    }
    try! NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
default: print("?")
}
