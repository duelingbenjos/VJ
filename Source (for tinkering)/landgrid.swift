// landgrid <satellite.jpg> <cols> <rows> [mask.png]  prints the island as rows of '#' (land) and '.' (sea), cropped to the land
import AppKit
let a = CommandLine.arguments
let cg = NSImage(contentsOfFile: a[1])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
let W = cg.width, H = cg.height
var px = [UInt8](repeating: 0, count: W * H * 4)
let ctx = CGContext(data: &px, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
// land: greener/browner than the sea (sea is dark blue-green, its blue at least near its green)
var land = [Bool](repeating: false, count: W * H)
for i in 0..<(W * H) {
    let r = Int(px[i * 4]), g = Int(px[i * 4 + 1]), b = Int(px[i * 4 + 2])
    land[i] = (g - b > 14 || r - b > 14) && r + g + b > 70 && r + g + b < 560
}
// keep the biggest connected blob (the island), drop Britain, Man and specks
var lab = [Int32](repeating: 0, count: W * H); var best = 0, bestN = 0, nl: Int32 = 0
for s in 0..<(W * H) where land[s] && lab[s] == 0 {
    nl += 1; var st = [s]; lab[s] = nl; var n = 0
    while let i = st.popLast() { n += 1; let x = i % W, y = i / W
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { let xx = x + dx, yy = y + dy
            if xx >= 0 && xx < W && yy >= 0 && yy < H { let j = yy * W + xx; if land[j] && lab[j] == 0 { lab[j] = nl; st.append(j) } } } }
    if n > bestN { bestN = n; best = Int(nl) }
}
var x0 = W, x1 = 0, y0 = H, y1 = 0
for i in 0..<(W * H) where lab[i] == Int32(best) { let x = i % W, y = i / W; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) }
let cols = Int(a[2])!, rows = Int(a[3])!
// CGContext memory is top row first here (we drew into our own buffer), so y = 0 is the top of the picture
var out: [String] = []
for r in 0..<rows { var line = ""
    for c in 0..<cols {
        let xa = x0 + (x1 - x0) * c / cols, xb = x0 + (x1 - x0) * (c + 1) / cols
        let ya = y0 + (y1 - y0) * r / rows, yb = y0 + (y1 - y0) * (r + 1) / rows
        var n = 0, t = 0
        for y in ya..<max(yb, ya + 1) { for x in xa..<max(xb, xa + 1) { t += 1; if lab[y * W + x] == Int32(best) { n += 1 } } }
        line += n * 100 / max(t, 1) >= 42 ? "#" : "."
    }
    out.append(line)
}
print("bbox \(x0),\(y0) - \(x1),\(y1)  aspect w/h \(Double(x1 - x0) / Double(y1 - y0))")
for l in out { print("\"\(l)\",") }
