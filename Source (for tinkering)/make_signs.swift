// Draws bc_signs.png: a 2x2 atlas of road-sign artwork (1024 px, transparent background).
//   0 top-left      Irish-style speed limit roundel reading 200 over BPM
//   1 top-right     NO MINK roundel: a mink in silhouette under a red X
//   2 bottom-left   the mink on its own, in its own greys, for tinting
// The mink is a real one: pass the cell that trace.swift cut from a public-domain photograph.
//   3 bottom-right  the supplementary plate that goes under a sign: NO MINK
// usage: make_signs <out.png> <traced mink cell.png>
import AppKit

let S: CGFloat = 512
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1024, pixelsHigh: 1024, bitsPerSample: 8, samplesPerPixel: 4,
                           hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
let g = NSGraphicsContext.current!.cgContext
let red = CGColor(red: 0.86, green: 0.06, blue: 0.10, alpha: 1)
let black = CGColor(red: 0.04, green: 0.04, blue: 0.05, alpha: 1)
let white = CGColor(red: 1, green: 1, blue: 1, alpha: 1)

func font(_ names: [String], _ size: CGFloat) -> NSFont {
    for n in names { if let f = NSFont(name: n, size: size) { return f } }
    return NSFont.boldSystemFont(ofSize: size)
}
// text centred on (cx, cy) in the current cell, squeezed horizontally to at most maxW
func text(_ s: String, _ f: NSFont, _ color: NSColor, _ cx: CGFloat, _ cy: CGFloat, _ maxW: CGFloat, kern: CGFloat = 0) {
    let a = NSAttributedString(string: s, attributes: [.font: f, .foregroundColor: color, .kern: kern])
    let sz = a.size()
    let k = min(1, maxW / sz.width)
    g.saveGState()
    g.translateBy(x: cx, y: cy); g.scaleBy(x: k, y: 1)
    a.draw(at: CGPoint(x: -sz.width / 2, y: -sz.height / 2))
    g.restoreGState()
}
// the traced mink cell: 0 is background, 64..255 the animal's own tones
let minkSrc = NSImage(contentsOfFile: CommandLine.arguments[2])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
var minkTone = [UInt8](repeating: 0, count: 512 * 512)
minkTone.withUnsafeMutableBytes { p in
    let c = CGContext(data: p.baseAddress, width: 512, height: 512, bitsPerComponent: 8, bytesPerRow: 512, space: CGColorSpaceCreateDeviceGray(),
                      bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    c.draw(minkSrc, in: CGRect(x: 0, y: 0, width: 512, height: 512))
}
func grayCG(_ buf: [UInt8]) -> CGImage {
    CGImage(width: 512, height: 512, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: 512, space: CGColorSpaceCreateDeviceGray(),
            bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, buf, buf.count)!)!,
            decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
}
let minkMask = grayCG(minkTone.map { UInt8(min(255, Int($0) * 4)) })
// silhouette: fill a colour through the mask.  toned: the animal's own greys through the mask.
func drawMink(_ rect: CGRect, silhouette: CGColor?) {
    g.saveGState(); g.clip(to: rect, mask: minkMask)
    if let c = silhouette { g.setFillColor(c); g.fill(rect) } else { g.draw(grayCG(minkTone.map { UInt8(min(255, 40 + Int($0))) }), in: rect) }
    g.restoreGState()
}
func roundel(_ ring: CGFloat) {
    g.setFillColor(red); g.fillEllipse(in: CGRect(x: S * 0.03, y: S * 0.03, width: S * 0.94, height: S * 0.94))
    g.setFillColor(white); g.fillEllipse(in: CGRect(x: S * (0.03 + ring), y: S * (0.03 + ring), width: S * (0.94 - 2 * ring), height: S * (0.94 - 2 * ring)))
}
func cell(_ col: Int, _ row: Int, _ body: () -> Void) {     // row 0 is the top of the image
    g.saveGState(); g.translateBy(x: CGFloat(col) * S, y: CGFloat(1 - row) * S); g.clip(to: CGRect(x: 0, y: 0, width: S, height: S)); body(); g.restoreGState()
}
let heavy = ["Arial-BoldMT", "Helvetica-Bold"]
cell(0, 0) {
    roundel(0.085)
    text("200", font(heavy, S * 0.36), NSColor(cgColor: black)!, S * 0.5, S * 0.55, S * 0.66, kern: -4)
    text("BPM", font(heavy, S * 0.135), NSColor(cgColor: black)!, S * 0.5, S * 0.285, S * 0.40)
}
cell(1, 0) {
    roundel(0.085)
    drawMink(CGRect(x: S * 0.10, y: S * 0.10, width: S * 0.80, height: S * 0.80), silhouette: black)
    g.setStrokeColor(red); g.setLineWidth(S * 0.075); g.setLineCap(.butt)
    let a = S * 0.5 - S * 0.385 * 0.7071, b = S * 0.5 + S * 0.385 * 0.7071
    g.move(to: CGPoint(x: a, y: a)); g.addLine(to: CGPoint(x: b, y: b))
    g.move(to: CGPoint(x: a, y: b)); g.addLine(to: CGPoint(x: b, y: a)); g.strokePath()
}
cell(0, 1) {
    drawMink(CGRect(x: 0, y: 0, width: S, height: S), silhouette: nil)
}
cell(1, 1) {
    let r = CGRect(x: S * 0.04, y: S * 0.30, width: S * 0.92, height: S * 0.40)
    g.setFillColor(black); g.addPath(CGPath(roundedRect: r, cornerWidth: S * 0.05, cornerHeight: S * 0.05, transform: nil)); g.fillPath()
    g.setFillColor(white); g.addPath(CGPath(roundedRect: r.insetBy(dx: S * 0.018, dy: S * 0.018), cornerWidth: S * 0.035, cornerHeight: S * 0.035, transform: nil)); g.fillPath()
    text("NO MINK", font(heavy, S * 0.24), NSColor(cgColor: black)!, S * 0.5, S * 0.5, S * 0.80, kern: 2)
}
g.flush()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
