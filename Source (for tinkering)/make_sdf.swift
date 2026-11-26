// Redraws cells of the distance-field atlases (textures/bc_sdf_*.png) on the Mac. Those atlases were made by
// textures3.py on Linux; this does the same sums: a 512 px mask per cell, the exact Euclidean distance to its
// edge inside and out, 0.5 + d / (2 * 48) clamped to 0..1, averaged down to the stored 256 px cell. The atlas is
// 4 x 4 cells, top row first. Only the cells named are touched.
//
//   make_sdf placards <SLOGANS.txt> <textures folder>
//        the eight placards in bc_sdf_rave (cells 8-15) from the == PLACARDS == section of SLOGANS.txt
//   make_sdf masks <atlas.png> <first cell> <mask.png> ...
//        cells from white-on-black mask images (any size, square; brighter than half is inside)
//   make_sdf cards <textures folder>
//        makes bc_sdf_cards.png for the deck-of-cards theme: cells 0-3 the four suits (spade, heart, diamond, club,
//        from the Apple Symbols font), 4 a blank playing card (2.5 x 3.5, rounded corners), 5-8 the letters A K Q J
//        (Didot Bold, like an old card's index); cells 9-15 are left empty for later
import AppKit

let CELL = 512, SDF = 256, SPREAD = 48.0

// ---------------------------------------------------------------- raw 8-bit grey in and out (no colour management)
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
// draw into a CELL x CELL grey canvas (y up, 0..CELL), return the mask (top row first)
func drawMask(_ draw: (CGContext) -> Void) -> [Bool] {
    var buf = [UInt8](repeating: 0, count: CELL * CELL)
    buf.withUnsafeMutableBytes { p in
        let g = CGContext(data: p.baseAddress, width: CELL, height: CELL, bitsPerComponent: 8, bytesPerRow: CELL,
                          space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        g.setFillColor(gray: 0, alpha: 1); g.fill(CGRect(x: 0, y: 0, width: CELL, height: CELL))
        draw(g)
    }
    return buf.map { $0 > 127 }
}
func maskFromImage(_ path: String) -> [Bool] {
    let src = NSImage(contentsOfFile: path)!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    return drawMask { g in g.interpolationQuality = .high; g.draw(src, in: CGRect(x: 0, y: 0, width: CELL, height: CELL)) }
}

// ---------------------------------------------------------------- exact Euclidean distance transform
// Felzenszwalb & Huttenlocher: squared distance to the nearest `target` pixel, one dimension at a time.
func dt1(_ f: [Double]) -> [Double] {
    let n = f.count
    var d = [Double](repeating: 0, count: n), v = [Int](repeating: 0, count: n), z = [Double](repeating: 0, count: n + 1)
    var k = 0
    v[0] = 0; z[0] = -.infinity; z[1] = .infinity
    for q in 1..<n {
        var s = ((f[q] + Double(q * q)) - (f[v[k]] + Double(v[k] * v[k]))) / Double(2 * q - 2 * v[k])
        while s <= z[k] { k -= 1; s = ((f[q] + Double(q * q)) - (f[v[k]] + Double(v[k] * v[k]))) / Double(2 * q - 2 * v[k]) }
        k += 1; v[k] = q; z[k] = s; z[k + 1] = .infinity
    }
    k = 0
    for q in 0..<n {
        while z[k + 1] < Double(q) { k += 1 }
        d[q] = Double((q - v[k]) * (q - v[k])) + f[v[k]]
    }
    return d
}
func edt(_ target: [Bool], _ n: Int) -> [Double] {      // distance from every pixel to the nearest target pixel
    let big = 1e12
    var g = target.map { $0 ? 0.0 : big }
    for x in 0..<n { let col = dt1((0..<n).map { g[$0 * n + x] }); for y in 0..<n { g[y * n + x] = col[y] } }
    for y in 0..<n { let row = dt1(Array(g[(y * n)..<(y * n + n)])); for x in 0..<n { g[y * n + x] = row[x] } }
    return g.map { $0.squareRoot() }
}
func sdfCell(_ mask: [Bool]) -> [UInt8] {
    let inside = edt(mask.map { !$0 }, CELL), outside = edt(mask, CELL)
    let f = CELL / SDF
    var out = [UInt8](repeating: 0, count: SDF * SDF)
    for y in 0..<SDF { for x in 0..<SDF {
        var s = 0.0
        for dy in 0..<f { for dx in 0..<f {
            let i = (y * f + dy) * CELL + x * f + dx
            s += min(max(0.5 + (inside[i] - outside[i]) / (2.0 * SPREAD), 0.0), 1.0)
        } }
        out[y * SDF + x] = UInt8(s / Double(f * f) * 255.0 + 0.5)
    } }
    return out
}
func putCells(_ atlas: String, _ cells: [(Int, [Bool])]) {
    var (buf, w, h) = readGray(atlas)
    precondition(w == SDF * 4 && h == SDF * 4, "\(atlas): expected a 4 x 4 atlas of \(SDF) px cells")
    for (i, m) in cells {
        let c = sdfCell(m), ox = (i % 4) * SDF, oy = (i / 4) * SDF
        for y in 0..<SDF { for x in 0..<SDF { buf[(oy + y) * w + ox + x] = c[y * SDF + x] } }
    }
    writeGray(buf, w, h, atlas)
}

// ---------------------------------------------------------------- placards (the board, the stick, two lines cut out)
func placard(_ l1: String, _ l2: String) -> [Bool] {
    drawMask { g in
        let N = CGFloat(CELL)
        func rect(_ x0: CGFloat, _ y0: CGFloat, _ x1: CGFloat, _ y1: CGFloat, r: CGFloat = 0) {     // y down, 0..1, like textures3.py
            g.addPath(CGPath(roundedRect: CGRect(x: x0 * N, y: (1 - y1) * N, width: (x1 - x0) * N, height: (y1 - y0) * N),
                             cornerWidth: r * N, cornerHeight: r * N, transform: nil))
            g.setFillColor(gray: 1, alpha: 1); g.fillPath()
        }
        rect(0.47, 0.60, 0.53, 0.96); rect(0.06, 0.12, 0.94, 0.66, r: 0.02)
        let lines = [l1, l2].filter { !$0.isEmpty }
        var size = 0.15 * N, font = NSFont(name: "Arial-Black", size: size)!
        func ctl(_ s: String) -> CTLine { CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: [.font: font, .foregroundColor: NSColor.black])) }
        for _ in 0..<30 {
            if lines.map({ CTLineGetTypographicBounds(ctl($0), nil, nil, nil) }).max()! <= 0.80 * N { break }
            size *= 0.94; font = NSFont(name: "Arial-Black", size: size)!
        }
        for (i, s) in lines.enumerated() {
            let l = ctl(s), b = CTLineGetBoundsWithOptions(l, .useGlyphPathBounds)
            let yc = (lines.count == 2 ? [0.29, 0.50][i] : 0.39) as CGFloat
            g.textPosition = CGPoint(x: N * 0.5 - b.midX, y: (1 - yc) * N - b.midY)
            CTLineDraw(l, g)
        }
    }
}

// ---------------------------------------------------------------- the deck of cards
func glyphMask(_ text: String, _ fontName: String, fill: CGFloat) -> [Bool] {
    drawMask { g in
        let N = CGFloat(CELL)
        let font = NSFont(name: fontName, size: N)!
        let l = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: [.font: font, .foregroundColor: NSColor.white]))
        let b = CTLineGetBoundsWithOptions(l, .useGlyphPathBounds)
        let k = fill * N / max(b.width, b.height)
        g.translateBy(x: N * 0.5, y: N * 0.5); g.scaleBy(x: k, y: k); g.translateBy(x: -b.midX, y: -b.midY)
        g.textPosition = .zero
        CTLineDraw(l, g)
    }
}
func blankCard() -> [Bool] {
    drawMask { g in
        let N = CGFloat(CELL), h = 0.80 * N, w = h * 2.5 / 3.5
        g.addPath(CGPath(roundedRect: CGRect(x: (N - w) / 2, y: (N - h) / 2, width: w, height: h), cornerWidth: 0.06 * h, cornerHeight: 0.06 * h, transform: nil))
        g.setFillColor(gray: 1, alpha: 1); g.fillPath()
    }
}

let a = CommandLine.arguments
if a.count >= 3 && a[1] == "cards" {
    let path = a[2] + "/bc_sdf_cards.png"
    writeGray([UInt8](repeating: 0, count: SDF * SDF * 16), SDF * 4, SDF * 4, path)
    var cells: [(Int, [Bool])] = []
    for (i, s) in ["\u{2660}", "\u{2665}", "\u{2666}", "\u{2663}"].enumerated() { cells.append((i, glyphMask(s, "AppleSymbols", fill: 0.72))) }
    cells.append((4, blankCard()))
    for (i, s) in ["A", "K", "Q", "J"].enumerated() { cells.append((5 + i, glyphMask(s, "Didot-Bold", fill: 0.66))) }
    putCells(path, cells)
    print("bc_sdf_cards: suits, blank card, A K Q J")
} else if a.count >= 4 && a[1] == "placards" {
    let lines = try! String(contentsOfFile: a[2], encoding: .utf8).components(separatedBy: .newlines).map { $0.trimmingCharacters(in: .whitespaces) }
    guard let s0 = lines.firstIndex(of: "== PLACARDS =="), let s1 = lines[s0...].firstIndex(of: "== END ==") else {
        print("\(a[2]): no '== PLACARDS ==' ... '== END ==' section"); exit(1)
    }
    let cards = lines[(s0 + 1)..<s1].filter { !$0.isEmpty && !$0.hasPrefix("#") }
    guard cards.count == 8 else { print("\(cards.count) placards: there are exactly 8 slots"); exit(1) }
    let masks = cards.enumerated().map { (i, t) -> (Int, [Bool]) in
        let parts = t.components(separatedBy: "/").map { $0.trimmingCharacters(in: .whitespaces) }
        return (8 + i, placard(parts[0], parts.count > 1 ? parts[1] : ""))
    }
    putCells(a[3] + "/bc_sdf_rave.png", masks)
    print("bc_sdf_rave: placards redrawn: " + cards.joined(separator: " | "))
} else if a.count >= 5 && a[1] == "masks" {
    let first = Int(a[3])!
    putCells(a[2], a[4...].enumerated().map { (first + $0.offset, maskFromImage($0.element)) })
    print("\(a[2]): cells \(first)-\(first + a.count - 5) redrawn")
} else {
    print("usage: make_sdf placards <SLOGANS.txt> <textures folder>  |  make_sdf masks <atlas.png> <first cell> <mask.png> ..."); exit(1)
}
