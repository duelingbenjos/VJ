// draw <ops.json> <out.png>: a small CoreGraphics renderer for the sky sheets. ops.json:
//   {"w": W, "h": H, "bg": [r,g,b], "ops": [ {...}, ... ]}   (colours 0..1, y down, pixels)
// ops:  {"op":"line","p":[x1,y1,x2,y2,...],"w":width,"c":[r,g,b],"a":alpha,"glow":blur,"cap":"round"}
//       {"op":"dot","x":x,"y":y,"r":radius,"c":[r,g,b],"a":alpha,"glow":blur}
//       {"op":"rect","x":x,"y":y,"w":w,"h":h,"c":[r,g,b],"a":alpha}
//       {"op":"text","x":x,"y":y,"s":size,"font":"Name","c":[r,g,b],"a":alpha,"glow":blur,"gc":[r,g,b]}  (x,y = left baseline)
//       {"op":"image","path":p,"dst":[x,y,w,h],"src":[x,y,w,h] (optional, pixels of the source, y down),"a":alpha,
//        "blend":"normal|screen|multiply|lighten"}
//       {"op":"poly","p":[x,y,...],"c":[r,g,b],"a":alpha}  (filled)
import AppKit

let a = CommandLine.arguments
let j = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: a[1]))) as! [String: Any]
let W = (j["w"] as! NSNumber).intValue, H = (j["h"] as! NSNumber).intValue
let cs = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: cs,
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.translateBy(x: 0, y: CGFloat(H)); ctx.scaleBy(x: 1, y: -1)       // y down
ctx.interpolationQuality = .high
func col(_ o: [String: Any], _ k: String = "c", _ al: String = "a") -> CGColor {
    let c = (o[k] as? [NSNumber])?.map { CGFloat($0.doubleValue) } ?? [1, 1, 1]
    let a = CGFloat((o[al] as? NSNumber)?.doubleValue ?? 1)
    return CGColor(colorSpace: cs, components: [c[0], c[1], c[2], a])!
}
func num(_ o: [String: Any], _ k: String, _ d: Double) -> CGFloat { CGFloat((o[k] as? NSNumber)?.doubleValue ?? d) }
if let bg = j["bg"] as? [NSNumber] {
    ctx.setFillColor(CGColor(colorSpace: cs, components: [CGFloat(bg[0].doubleValue), CGFloat(bg[1].doubleValue), CGFloat(bg[2].doubleValue), 1])!)
    ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
}
var cache: [String: CGImage] = [:]
for o in j["ops"] as! [[String: Any]] {
    let op = o["op"] as! String
    ctx.saveGState()
    let glow = num(o, "glow", 0)
    if glow > 0 { ctx.setShadow(offset: .zero, blur: glow, color: col(o, o["gc"] != nil ? "gc" : "c")) }
    switch op {
    case "line":
        let p = (o["p"] as! [NSNumber]).map { CGFloat($0.doubleValue) }
        ctx.setStrokeColor(col(o)); ctx.setLineWidth(num(o, "w", 1))
        ctx.setLineCap((o["cap"] as? String) == "butt" ? .butt : .round); ctx.setLineJoin(.round)
        ctx.beginPath(); ctx.move(to: CGPoint(x: p[0], y: p[1]))
        var i = 2; while i + 1 < p.count { ctx.addLine(to: CGPoint(x: p[i], y: p[i + 1])); i += 2 }
        ctx.strokePath()
    case "dot":
        let r = num(o, "r", 1)
        ctx.setFillColor(col(o)); ctx.fillEllipse(in: CGRect(x: num(o, "x", 0) - r, y: num(o, "y", 0) - r, width: 2 * r, height: 2 * r))
    case "rect":
        ctx.setFillColor(col(o)); ctx.fill(CGRect(x: num(o, "x", 0), y: num(o, "y", 0), width: num(o, "w", 0), height: num(o, "h", 0)))
    case "poly":
        let p = (o["p"] as! [NSNumber]).map { CGFloat($0.doubleValue) }
        ctx.setFillColor(col(o)); ctx.beginPath(); ctx.move(to: CGPoint(x: p[0], y: p[1]))
        var i = 2; while i + 1 < p.count { ctx.addLine(to: CGPoint(x: p[i], y: p[i + 1])); i += 2 }
        ctx.closePath(); ctx.fillPath()
    case "text":
        let font = NSFont(name: (o["font"] as? String) ?? "Helvetica-Bold", size: num(o, "s", 20)) ?? NSFont.boldSystemFont(ofSize: num(o, "s", 20))
        let s = NSAttributedString(string: o["t"] as! String, attributes: [.font: font, .foregroundColor: NSColor(cgColor: col(o))!])
        let line = CTLineCreateWithAttributedString(s)
        ctx.textMatrix = CGAffineTransform(scaleX: 1, y: -1)
        ctx.textPosition = CGPoint(x: num(o, "x", 0), y: num(o, "y", 0))
        CTLineDraw(line, ctx)
    case "image":
        let path = o["path"] as! String
        if cache[path] == nil {
            guard let im = NSImage(contentsOfFile: path), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else { fputs("cannot read \(path)\n", stderr); exit(1) }
            cache[path] = cg
        }
        var img = cache[path]!
        if let s = (o["src"] as? [NSNumber])?.map({ CGFloat($0.doubleValue) }) { img = img.cropping(to: CGRect(x: s[0], y: s[1], width: s[2], height: s[3]))! }
        let d = (o["dst"] as! [NSNumber]).map { CGFloat($0.doubleValue) }
        ctx.setAlpha(num(o, "a", 1))
        switch (o["blend"] as? String) ?? "normal" {
        case "screen": ctx.setBlendMode(.screen)
        case "multiply": ctx.setBlendMode(.multiply)
        case "lighten": ctx.setBlendMode(.lighten)
        case "plus": ctx.setBlendMode(.plusLighter)
        default: break
        }
        // draw upright in the y-down context
        ctx.translateBy(x: d[0], y: d[1] + d[3]); ctx.scaleBy(x: 1, y: -1)
        ctx.draw(img, in: CGRect(x: 0, y: 0, width: d[2], height: d[3]))
    default:
        fputs("unknown op \(op)\n", stderr); exit(1)
    }
    ctx.restoreGState()
}
// flatten onto black (no alpha in the sheets)
let out = ctx.makeImage()!
let flat = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
flat.setFillColor(CGColor(colorSpace: cs, components: [0, 0, 0, 1])!); flat.fill(CGRect(x: 0, y: 0, width: W, height: H))
flat.draw(out, in: CGRect(x: 0, y: 0, width: W, height: H))
let rep = NSBitmapImageRep(cgImage: flat.makeImage()!)
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
print("wrote \(a[2]) \(W)x\(H)")
