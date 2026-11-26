// fill <polys.json> <out.png>: R = County Kilkenny, G = the rest of Ireland (antialiased coverage), 1024 x 1024, top row = north
import AppKit
let a = CommandLine.arguments
let j = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: a[1]))) as! [String: [[[Double]]]]
let N = 1024
func layer(_ rings: [[[Double]]]) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: N * N)
    buf.withUnsafeMutableBytes { p in
        let g = CGContext(data: p.baseAddress, width: N, height: N, bitsPerComponent: 8, bytesPerRow: N, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        g.setFillColor(gray: 1, alpha: 1)
        for r in rings {
            g.beginPath()
            for (i, pt) in r.enumerated() { let q = CGPoint(x: pt[0], y: Double(N) - pt[1]); if i == 0 { g.move(to: q) } else { g.addLine(to: q) } }
            g.closePath(); g.fillPath()
        }
    }
    return buf
}
let kk = layer(j["kk"]!), ot = layer(j["other"]!)
var rgb = [UInt8](repeating: 0, count: N * N * 3)
for i in 0..<(N * N) { rgb[i * 3] = kk[i]; rgb[i * 3 + 1] = max(ot[i], kk[i]) }
let img = CGImage(width: N, height: N, bitsPerComponent: 8, bitsPerPixel: 24, bytesPerRow: N * 3, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, rgb, rgb.count))!, decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
print("wrote", a[2])
