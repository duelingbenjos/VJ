// cells <out.png> <cols> <rows> <spec> ...   builds an RGB atlas of 512 px cells from photographs
//   spec  tone:<file>[:x0,y0,x1,y1]   the main subject cut out (Vision), its tones stretched into 64..255 in all three
//                                      channels, 0 background; the optional box (fractions of the image) keeps only that part
//         rgb:<file>:x0,y0,x1,y1      that part of the photograph in its own colours, scaled to fill the cell
import AppKit
import Vision

let A = CommandLine.arguments
let OUT = A[1], COLS = Int(A[2])!, ROWS = Int(A[3])!, CELL = 512
func load(_ p: String) -> CGImage { NSImage(contentsOfFile: p)!.cgImage(forProposedRect: nil, context: nil, hints: nil)! }
func rgba(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func box(_ s: String) -> CGRect { let v = s.split(separator: ",").map { CGFloat(Double($0)!) }; return CGRect(x: v[0], y: v[1], width: v[2] - v[0], height: v[3] - v[1]) }
var atlas = [UInt8](repeating: 0, count: COLS * CELL * ROWS * CELL * 3)
let AW = COLS * CELL
for (n, spec) in A[4...].enumerated() {
    let parts = spec.split(separator: ":").map(String.init)
    var img = load(parts[1])
    if parts.count > 2 {
        let b = box(parts[2]), W = CGFloat(img.width), H = CGFloat(img.height)
        img = img.cropping(to: CGRect(x: b.minX * W, y: b.minY * H, width: b.width * W, height: b.height * H).integral)!
    }
    let ox = (n % COLS) * CELL, oy = (n / COLS) * CELL
    if parts[0] == "rgb" {
        let px = rgba(img, CELL, CELL)
        for y in 0..<CELL { for x in 0..<CELL { for k in 0..<3 { atlas[((oy + y) * AW + ox + x) * 3 + k] = px[(y * CELL + x) * 4 + k] } } }
        continue
    }
    // tone: Vision subject mask, fitted into the cell with a margin
    let w = img.width, h = img.height
    let req = VNGenerateForegroundInstanceMaskRequest()
    let handler = VNImageRequestHandler(cgImage: img, options: [:])
    try! handler.perform([req])
    var mask = [Float](repeating: 1, count: w * h)
    if let obs = req.results?.first, let m = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler) {
        CVPixelBufferLockBaseAddress(m, .readOnly)
        let mw = CVPixelBufferGetWidth(m), mh = CVPixelBufferGetHeight(m), mb = CVPixelBufferGetBytesPerRow(m), base = CVPixelBufferGetBaseAddress(m)!
        for y in 0..<h { let row = base.advanced(by: (y * mh / h) * mb).assumingMemoryBound(to: Float32.self); for x in 0..<w { mask[y * w + x] = row[x * mw / w] } }
        CVPixelBufferUnlockBaseAddress(m, .readOnly)
    } else { fputs("no subject in \(parts[1])\n", stderr) }
    let px = rgba(img, w, h)
    var lum = [Float](repeating: 0, count: w * h)
    for i in 0..<(w * h) { lum[i] = (0.2126 * Float(px[i * 4]) + 0.7152 * Float(px[i * 4 + 1]) + 0.0722 * Float(px[i * 4 + 2])) / 255 }
    var vals: [Float] = []; var x0 = w, x1 = 0, y0 = h, y1 = 0
    for y in 0..<h { for x in 0..<w where mask[y * w + x] > 0.5 { vals.append(lum[y * w + x]); x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    vals.sort()
    let lo = vals[vals.count * 3 / 100], hi = vals[vals.count * 97 / 100]
    let bw = Double(x1 - x0 + 1), bh = Double(y1 - y0 + 1), s = 0.92 * Double(CELL) / max(bw, bh)
    let cx = Double(x0) + bw / 2, cy = Double(y0) + bh / 2
    for y in 0..<CELL { for x in 0..<CELL {
        // sample the photo (bilinear) at the point that lands here
        let sx = cx + (Double(x) + 0.5 - Double(CELL) / 2) / s, sy = cy + (Double(y) + 0.5 - Double(CELL) / 2) / s
        if sx < 0 || sy < 0 || sx >= Double(w - 1) || sy >= Double(h - 1) { continue }
        let ix = Int(sx), iy = Int(sy), fx = Float(sx - Double(ix)), fy = Float(sy - Double(iy))
        func bil(_ a: [Float]) -> Float {
            let i = iy * w + ix
            return (a[i] * (1 - fx) + a[i + 1] * fx) * (1 - fy) + (a[i + w] * (1 - fx) + a[i + w + 1] * fx) * fy
        }
        let m = bil(mask), t = min(max((bil(lum) - lo) / max(hi - lo, 0.01), 0), 1)
        let v = UInt8(min(max(m, 0), 1) * (64 + t * 191) + 0.5)
        for k in 0..<3 { atlas[((oy + y) * AW + ox + x) * 3 + k] = v }
    } }
}
let img = CGImage(width: AW, height: ROWS * CELL, bitsPerComponent: 8, bitsPerPixel: 24, bytesPerRow: AW * 3, space: CGColorSpaceCreateDeviceRGB(),
                  bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, atlas, atlas.count))!,
                  decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: OUT))
print("wrote", OUT)
