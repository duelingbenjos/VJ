// retouch <in.png> <out.png> (rect x0 y0 x1 y1 | cap ax ay bx by halfwidth) ...
// Paints out small things in an 8-bit grey atlas (a maker's name or logo in a photo cut-out): every pixel inside
// the shapes (pixels, top-left origin) is filled from the nearest untouched pixels to its left, right, above and
// below, each weighted by how close it is, so the surface's own shading carries across the hole.
import AppKit

func readGray(_ path: String) -> ([UInt8], Int, Int) {
    let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: path)))!
    let w = rep.pixelsWide, h = rep.pixelsHigh, spp = rep.samplesPerPixel, bpr = rep.bytesPerRow
    precondition(rep.bitsPerSample == 8 && !rep.isPlanar, "\(path): expected 8-bit samples")
    let d = rep.bitmapData!
    var buf = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { for x in 0..<w { buf[y * w + x] = d[y * bpr + x * spp] } }
    return (buf, w, h)
}
func writeGray(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    let img = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, buf, buf.count))!,
                      decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}

let a = CommandLine.arguments
var (buf, w, h) = readGray(a[1])
var hole = [Bool](repeating: false, count: w * h)
var i = 3
while i < a.count {
    if a[i] == "rect" {
        let v = a[(i + 1)...(i + 4)].map { Int($0)! }
        for y in max(0, v[1])..<min(h, v[3]) { for x in max(0, v[0])..<min(w, v[2]) { hole[y * w + x] = true } }
        i += 5
    } else if a[i] == "cap" {
        let v = a[(i + 1)...(i + 5)].map { Double($0)! }
        let (ax, ay, bx, by, hw) = (v[0], v[1], v[2], v[3], v[4])
        let dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy
        for y in 0..<h { for x in 0..<w {
            let t = max(0, min(1, ((Double(x) - ax) * dx + (Double(y) - ay) * dy) / L2))
            let px = ax + t * dx - Double(x), py = ay + t * dy - Double(y)
            if px * px + py * py <= hw * hw { hole[y * w + x] = true }
        } }
        i += 6
    } else { print("unknown shape \(a[i])"); exit(1) }
}
var out = buf
for y in 0..<h { for x in 0..<w where hole[y * w + x] {
    var sum = 0.0, wsum = 0.0
    for (sx, sy) in [(-1, 0), (1, 0), (0, -1), (0, 1)] {
        var cx = x, cy = y, d = 0
        while cx >= 0 && cx < w && cy >= 0 && cy < h && hole[cy * w + cx] { cx += sx; cy += sy; d += 1 }
        if cx >= 0 && cx < w && cy >= 0 && cy < h {
            let k = 1.0 / Double(d * d)
            sum += Double(buf[cy * w + cx]) * k; wsum += k
        }
    }
    if wsum > 0 { out[y * w + x] = UInt8(min(255, max(0, sum / wsum + 0.5))) }
} }
writeGray(out, w, h, a[2])
print("\(a[2]): \(hole.filter { $0 }.count) pixels painted out")
