// make_pixinv.swift: the pixel sprites of the Mixer's invader sources (mixer_parts/invaders.py), 30 Nov 2026.
// Writes "Bog Couture/textures/bc_pixinv.png": 256 x 256, greyscale, cells of 16 x 16 pixels (16 x 16 of them), one
// sprite per cell, centred, read in the shader one texel per pixel. 255 = a lit pixel, 120 = a pixel of dark detail
// inside the shape (eyes, stripes), 0 = off.
//
// Row 0, our own sprites, drawn here by hand in the blocky style of the 1978 arcade games (none copied from any game):
//   0-1 the beetle (two frames)   2-3 the jelly   4-5 the horned one   6 the cannon   7 the burst   8-9 the mothership
//   (lights moving)   10-11 the bunker, a portal tomb, 32 x 16 across both cells   12-13 a shot and a bomb (two frames)
// Rows 1-5, two cells a motif (two frames): the pack's own pictures pixelled down from their textures (a cut-out's
// silhouette, its darkest parts kept as dark detail; frame two waddles its bottom rows out a pixel). MOTIFS below,
// in order; the list is printed when it runs. Run:  swiftc -O make_pixinv.swift -o /tmp/mkpix && /tmp/mkpix
import AppKit

let here = URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent().path
let root = FileManager.default.fileExists(atPath: "make_pixinv.swift") ? "." : here
let tex = root + "/../Bog Couture/textures/"
let N = 256
var sheet = [UInt8](repeating: 0, count: N * N)

func put(_ cx: Int, _ cy: Int, _ rows: [String], dx: Int = 0) {
    // ascii sprite into cell (cx, cy), centred; '#' lit, 'o' dark detail
    let h = rows.count, w = rows.map { $0.count }.max()!
    let ox = cx * 16 + (16 - w) / 2 + dx, oy = cy * 16 + (16 - h) / 2
    for (y, r) in rows.enumerated() { for (x, ch) in r.enumerated() {
        let v: UInt8 = ch == "#" ? 255 : (ch == "o" ? 120 : 0)
        if v > 0 { sheet[(oy + y) * N + ox + x] = v } } }
}

// ---------------------------------------------------------------- our own arcade sprites
let beetle0 = ["...##...", "..####..", ".##..##.", "########", "#.####.#", "#.#..#.#", "...##...", "..#..#.."]
let beetle1 = ["...##...", "..####..", ".##..##.", "########", "..####..", ".#.##.#.", "#......#", ".#....#."]
let jelly0 = ["....####....", "..########..", ".##.####.##.", "############", ".#.#.##.#.#.", ".#..#..#..#.", "#..#....#..#", "...#....#..."]
let jelly1 = ["....####....", "..########..", ".##.####.##.", "############", ".#.#.##.#.#.", "..#.#..#.#..", ".#..#..#..#.", "#....##....#"]
let horn0 = ["##......##", "#.#....#.#", "..######..", ".##.##.##.", "##########", "..#.##.#..", ".#......#.", "#........#"]
let horn1 = ["##......##", ".#.#..#.#.", "..######..", ".##.##.##.", "##########", ".#..##..#.", "#.#....#.#", "..#....#.."]
let cannon = ["......#......", ".....###.....", ".....###.....", "..#########..", ".###########.", "#############", "#############", "##.##...##.##"]
let burst = ["#...#..#...#", ".#..#..#..#.", "..#......#..", "##...##...##", "..#......#..", ".#..#..#..#.", "#...#..#...#"]
let ship0 = [".....######.....", "...##########...", "..############..", "#o##o##o##o##o##", "################", "..###..##..###..", "...#........#..."]
let ship1 = [".....######.....", "...##########...", "..############..", ".##o##o##o##o##.", "################", "..###..##..###..", "...#........#..."]
let tomb = ["......####################......", "...##########################...", "..############################..",
            "...##########################...", "....######............######....", "....######............######....",
            "....######............######....", "....######............######....", "....######............######....",
            "....#######..........#######....", "...########..........########...", "..#########..........#########..",
            "..##########........##########.."]
put(0, 0, beetle0); put(1, 0, beetle1); put(2, 0, jelly0); put(3, 0, jelly1); put(4, 0, horn0); put(5, 0, horn1)
put(6, 0, cannon); put(7, 0, burst); put(8, 0, ship0); put(9, 0, ship1)
for (y, r) in tomb.enumerated() { for (x, ch) in r.enumerated() where ch == "#" { sheet[(2 + y) * N + 160 + x] = 255 } }
put(12, 0, ["#", "#", "#", "#", "#"]); put(13, 0, [".#", "#.", ".#", "#.", ".#"])

// ---------------------------------------------------------------- the pack's pictures, pixelled down
func loadGrey(_ path: String) -> ([UInt8], Int, Int)? {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return nil }
    let w = cg.width, h = cg.height
    var buf = [UInt8](repeating: 0, count: w * h)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                            space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return (buf, w, h)
}
// a motif: texture, its grid, the cell, how its shape is read (tone: a cut-out, 0 background and 64..255 tones; sdf: a
// distance field, inside above 128), sprite width and height in pixels, mirror (so it faces the other way)
struct Motif { let name: String; let file: String; let cols: Int; let rows: Int; let cell: Int; let mode: String; let w: Int; let h: Int; var flip = false; var dark = 22 }
var MOTIFS: [Motif] = [
    Motif(name: "owl", file: "bc_trace2.png", cols: 4, rows: 3, cell: 9, mode: "tone", w: 14, h: 14),
    Motif(name: "hare", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 9, mode: "sdf", w: 14, h: 14),
    Motif(name: "squirrel", file: "bc_critters.png", cols: 5, rows: 4, cell: 3, mode: "tone", w: 14, h: 14),
    Motif(name: "badger", file: "bc_critters.png", cols: 5, rows: 4, cell: 5, mode: "tone", w: 15, h: 12),
    Motif(name: "mink", file: "bc_critters.png", cols: 5, rows: 4, cell: 11, mode: "tone", w: 14, h: 13),
    Motif(name: "marten", file: "bc_critters.png", cols: 5, rows: 4, cell: 13, mode: "tone", w: 12, h: 15),
    Motif(name: "cow", file: "bc_critters.png", cols: 5, rows: 4, cell: 16, mode: "tone", w: 14, h: 15),
    Motif(name: "ram", file: "bc_critters.png", cols: 5, rows: 4, cell: 17, mode: "tone", w: 15, h: 13),
    Motif(name: "heel", file: "bc_fashion.png", cols: 4, rows: 2, cell: 0, mode: "tone", w: 16, h: 10),
    Motif(name: "handbag", file: "bc_fashion.png", cols: 4, rows: 2, cell: 1, mode: "tone", w: 14, h: 14),
    Motif(name: "lipstick", file: "bc_fashion.png", cols: 4, rows: 2, cell: 5, mode: "tone", w: 12, h: 15),
    Motif(name: "triskele", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 0, mode: "sdf", w: 15, h: 15),
    Motif(name: "spade", file: "bc_sdf_cards.png", cols: 4, rows: 4, cell: 0, mode: "sdf", w: 13, h: 14),
    Motif(name: "heart", file: "bc_sdf_cards.png", cols: 4, rows: 4, cell: 1, mode: "sdf", w: 13, h: 13),
    Motif(name: "diamond", file: "bc_sdf_cards.png", cols: 4, rows: 4, cell: 2, mode: "sdf", w: 11, h: 14),
    Motif(name: "club", file: "bc_sdf_cards.png", cols: 4, rows: 4, cell: 3, mode: "sdf", w: 14, h: 14),
    Motif(name: "stag", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 10, mode: "sdf", w: 14, h: 15),
    Motif(name: "raven", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 8, mode: "sdf", w: 15, h: 14),
    Motif(name: "sheep", file: "bc_trace2.png", cols: 4, rows: 3, cell: 0, mode: "tone", w: 16, h: 11),
    Motif(name: "brigid", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 5, mode: "sdf", w: 15, h: 15),
    Motif(name: "celticcross", file: "bc_sdf_celtic.png", cols: 4, rows: 4, cell: 2, mode: "sdf", w: 12, h: 15),
    Motif(name: "globe", file: "", cols: 1, rows: 1, cell: 0, mode: "globe", w: 16, h: 16),
    Motif(name: "ogham", file: "", cols: 1, rows: 1, cell: 0, mode: "ogham", w: 16, h: 16),
]

// hand-pixelled by eye from the cut-outs (the photographs in bc_critters.png and bc_trace2.png), where pixelling the
// photograph down by rule gave a blob at 16 pixels: '#' lit, 'o' dark detail (eyes, stripes, a dark face)
let HAND: [String: [String]] = [
    "monobloc": ["...##########...", "..############..", "..##o##o##o###..", "..##o##o##o###..", "..############..", "...##########...",
                 "....########....", ".##############.", "################", ".##############.", ".##..........##.", ".##..........##.",
                 ".##..........##.", "##............##"],
    "hurl": [".#.........###..", ".##.......#####.", "..##......##o##.", "...##......###..", "....##..........", ".....##.........",
             "......##........", ".......###......", "........####....", ".......######...", "........######..", ".........#####..",
             "..........###..."],
    "singer": ["..############..", ".##############.", ".##o########o###", ".##.........####", ".##.........####", ".##..........##.",
               ".#o..........##.", "..#..........##.", "..#.........###.", "################", "################", ".o############o."],
    "civic": ["....########....", "...#oooooooo#...", "..#oooooooooo#..", ".##############.", "################", "#o##oooooooo##o#",
              "################", "################", "##o##########o##", "###..........###", "###..........###"],
    "transit": ["..############..", ".#oooooooooooo#.", ".#oooooooooooo#.", ".#oooooooooooo#.", "################", "################",
                "#o##oooooooo##o#", "################", "################", "##o##########o##", "###..........###", "###..........###"],
    "grennan": ["...###......####.....###.......", "..#####....######...#####....##", ".##############################",
                "###############################", "####oo#######oo#######oo#######", "####oo#######oo#######oo#######",
                "####oo#######oo#######oo#######", "###############################", "###############################",
                "###oooo#####oooo######oooo#####", "##oooooo###oooooo####oooooo####", "##oooooo###oooooo####oooooo####",
                "##oooooo###oooooo####oooooo####", "##......###......####......####"],
    "coach": ["..############################..", ".#oooo#oooo#oooo#oooo#oooo#ooo#.", ".#oooo#oooo#oooo#oooo#oooo#ooo##",
              ".#oooo#oooo#oooo#oooo#oooo#ooo##", ".##############################.", ".######ooooooooooooo###########.",
              ".#########ooooooooooooooo######.", ".##############################.", "..####..##############..####....",
              "...##....................##....."],
    "owl": ["..###......###..", ".#####....#####.", ".##############.", "###oo######oo###", "##oooo####oooo##", "##oo#o####o#oo##",
            "###oo##..##oo###", ".######..######.", "..#####..#####..", "...####oo####...", "....###oo###....", ".....######.....",
            "......####......", ".......##......."],
    "badger": ["..##........##..", ".####......####.", ".##ooo####ooo##.", "###ooo####ooo###", "##oooo####oooo##", "##o#oo####oo#o##",
               "##oooo####oooo##", ".#oooo####oooo#.", ".##ooo####ooo##.", "..##oo####oo##..", "...##o####o##...", "....##o##o##....",
               ".....#oooo#.....", "......####......"],
    "mink": ["..##........##..", ".####......####.", ".##############.", "################", "###o#######o####", "####o######o####",
             ".######oo######.", "..#####oo#####..", "...##########...", "....########....", "...##########...", "..############..",
             "..############..", "..###......###..", "..##........##.."],
    "marten": [".##..........##.", "#oo#........#oo#", "#ooo########ooo#", ".##############.", ".##############.", ".##oo######oo##.",
               ".##############.", "..#####oo#####..", "...##########...", "...oo######oo...", "..ooo######ooo..", "..oooo####oooo..",
               "..ooooo##ooooo..", "..oooooooooooo..", "..oo........oo.."],
    "cow": ["#..............#", "##............##", ".##..######..##.", "..############..", "####.######.####", ".####o####o####.",
            "...##########...", "....########....", "....########....", "....###oo###....", "...##########...", "...##oo##oo##...",
            "...##########...", "....########...."],
    "ram": ["..###......###..", ".##.##....##.##.", "#..#.######.#..#", "#..#oooooooo#..#", ".###o#oooo#o###.", "....oooooooo....",
            "...#oooooooo#...", "..##.oooooo.##..", ".###..oooo..###.", "######.oo.######", "################", "################",
            ".##############.", "..##.##..##.##.."],
    "squirrel": [".........####...", "........######..", ".##....###..###.", ".###..###....##.", ".#######.....##.", "#o######....###.",
                 "#########..###..", ".##########.##..", "..##########....", "..###.######....", "..##..#####.....", ".##..######.....",
                 ".#...##..##.....", "....##...##....."],
]
func handSprite(_ rows: [String]) -> [[UInt8]] {
    let h = rows.count, w = rows.map { $0.count }.max()!
    let OW = w > 16 ? 32 : 16
    var out = [[UInt8]](repeating: [UInt8](repeating: 0, count: OW), count: 16)
    let ox = (OW - w) / 2, oy = (16 - h) / 2
    for (y, r) in rows.enumerated() { for (x, ch) in r.enumerated() {
        out[oy + y][ox + x] = ch == "#" ? 255 : (ch == "o" ? 120 : 0) } }
    return out
}
// the globe: a wire sphere, its meridians a step round in frame two
func globe(_ f: Int) -> [[UInt8]] {
    var out = [[UInt8]](repeating: [UInt8](repeating: 0, count: 16), count: 16)
    for y in 0..<16 { for x in 0..<16 {
        let dx = Double(x) - 7.5, dy = Double(y) - 7.5, r = (dx * dx + dy * dy).squareRoot()
        if r > 7.6 { continue }
        var on = r > 6.6
        if abs(dy) < 0.6 || abs(abs(dy) - 4.0) < 0.5 { on = true }
        let half = (max(0, 56.0 - dy * dy)).squareRoot()
        for m in [-0.55, 0.0, 0.55] { let mx = (m + (f == 1 ? 0.27 : 0.0)) * half; if abs(dx - mx) < 0.55 && abs(m + (f == 1 ? 0.27 : 0.0)) < 0.9 { on = true } }
        out[y][x] = on ? 255 : 0 } }
    return out
}
// ogham: a stem cut with strokes, a different letter in frame two
func ogham(_ f: Int) -> [[UInt8]] {
    var out = [[UInt8]](repeating: [UInt8](repeating: 0, count: 16), count: 16)
    for y in 0..<16 { out[y][7] = 255; out[y][8] = 255 }
    let strokes: [(Int, Int, Int)] = f == 0 ? [(3, 2, 7), (5, 2, 7), (7, 2, 7), (11, 9, 14), (13, 9, 14)] : [(2, 9, 14), (4, 9, 14), (8, 3, 13), (10, 3, 13), (12, 3, 13), (14, 2, 7)]
    for (y, a, b) in strokes { for x in a...b { out[y][x] = 255 } }
    return out
}
// later motifs from the other sheets tonight, when their textures exist: (name, file, cols, rows, cell, mode, w, h)
let LATE: [Motif] = [
    Motif(name: "monobloc", file: "bc_homeplace.png", cols: 4, rows: 4, cell: 0, mode: "col", w: 13, h: 15),
    Motif(name: "hurl", file: "bc_homeplace.png", cols: 4, rows: 4, cell: 1, mode: "col", w: 15, h: 15),
    Motif(name: "singer", file: "bc_homeplace.png", cols: 4, rows: 4, cell: 6, mode: "col", w: 15, h: 13),
    Motif(name: "civic", file: "bc_vehicles.png", cols: 4, rows: 3, cell: 0, mode: "col", w: 16, h: 10),
    Motif(name: "transit", file: "bc_vehicles.png", cols: 4, rows: 3, cell: 6, mode: "col", w: 16, h: 12),
]

func pixelDown(_ m: Motif) -> [[UInt8]]? {
    let OW = m.w > 16 ? 32 : 16
    guard let (buf, W, H) = loadGrey(tex + m.file) else { return nil }
    let cw = W / m.cols, ch = H / m.rows
    let x0 = (m.cell % m.cols) * cw, y0 = (m.cell / m.cols) * ch
    let thr: UInt8 = m.mode == "sdf" ? 128 : (m.mode == "col" ? 40 : 30)
    var bx0 = cw, by0 = ch, bx1 = 0, by1 = 0
    for y in 0..<ch { for x in 0..<cw where buf[(y0 + y) * W + x0 + x] > thr {
        bx0 = min(bx0, x); bx1 = max(bx1, x); by0 = min(by0, y); by1 = max(by1, y) } }
    if bx1 <= bx0 { return nil }
    let bw = Double(bx1 - bx0 + 1), bh = Double(by1 - by0 + 1)
    let sc = max(bw / Double(m.w), bh / Double(m.h))
    let tw = max(1, Int((bw / sc).rounded())), th = max(1, Int((bh / sc).rounded()))
    var out = [[UInt8]](repeating: [UInt8](repeating: 0, count: OW), count: 16)
    var tones = [Double](repeating: -1, count: OW * 16)
    let ox = (OW - tw) / 2, oy = (16 - th) / 2
    for ty in 0..<th { for tx in 0..<tw {
        var cov = 0.0, tone = 0.0, n = 0.0
        let sx0 = Double(bx0) + Double(tx) * sc, sy0 = Double(by0) + Double(ty) * sc
        var yy = sy0; while yy < sy0 + sc { var xx = sx0; while xx < sx0 + sc {
            let xi = min(cw - 1, Int(xx)), yi = min(ch - 1, Int(yy))
            let v = buf[(y0 + yi) * W + x0 + xi]; n += 1
            if v > thr { cov += 1; tone += Double(v) }
            xx += max(1.0, sc / 6.0) }; yy += max(1.0, sc / 6.0) }
        if cov / n > 0.42 {
            let t = m.mode == "sdf" ? 1.0 : ((tone / cov) - 64.0) / 191.0
            if m.mode == "col" && t < 0.0 { }
            let px = m.flip ? OW - 1 - (ox + tx) : ox + tx
            out[oy + ty][px] = 255
            tones[(oy + ty) * OW + px] = t
        } } }
    // dark detail: the darkest fifth of the shape's own pixels (eyes, stripes, a shadowed face), never on the outline,
    // so the silhouette stays whole; a distance field has none
    if m.mode != "sdf" {
        let inside = tones.filter { $0 >= 0 }.sorted()
        if inside.count > 8 {
            let cut = inside[inside.count * m.dark / 100]
            for y in 1..<15 { for x in 1..<(OW - 1) where tones[y * OW + x] >= 0 && tones[y * OW + x] <= cut {
                if out[y - 1][x] > 0 && out[y + 1][x] > 0 && out[y][x - 1] > 0 && out[y][x + 1] > 0 { out[y][x] = 120 } } }
        }
    }
    return out
}
func waddle(_ a: [[UInt8]]) -> [[UInt8]] {
    // frame two: the bottom quarter of the shape steps out a pixel each side (legs), the top row in a pixel
    let OW = a[0].count
    var top = 16, bot = -1
    for y in 0..<16 where a[y].contains(where: { $0 > 0 }) { top = min(top, y); bot = max(bot, y) }
    var b = a
    if bot < 0 { return b }
    let cut = bot - max(1, (bot - top + 1) / 4) + 1
    for y in cut...bot {
        b[y] = [UInt8](repeating: 0, count: OW)
        for x in 0..<OW where a[y][x] > 0 { let nx = x < OW / 2 ? x - 1 : x + 1; if nx >= 0 && nx < OW { b[y][nx] = a[y][x] } }
    }
    return b
}
var slot = 0
for m in MOTIFS + LATE {
    var a: [[UInt8]], b: [[UInt8]]
    if m.mode == "globe" { a = globe(0); b = globe(1) }
    else if m.mode == "ogham" { a = ogham(0); b = ogham(1) }
    else if let hs = HAND[m.name] { a = handSprite(hs); b = waddle(a) }
    else { guard let pa = pixelDown(m) else { print("skip (no texture or empty):", m.name); continue }; a = pa; b = waddle(a) }
    let cx = (slot % 8) * 2, cy = 1 + slot / 8
    for y in 0..<16 { for x in 0..<16 {
        sheet[(cy * 16 + y) * N + cx * 16 + x] = a[y][x]
        sheet[(cy * 16 + y) * N + (cx + 1) * 16 + x] = b[y][x] } }
    print(slot, m.name)
    slot += 1
}
print("motifs:", slot)
// the parish's bunker: Grennan Castle (bc_town.png cell 0), 32 x 16 into row 0 cells 14-15; the parish's mothership: the
// route 4 coach (bc_vehicles.png cell 8), 32 wide into row 6 cells 0-1 (frame two, wheels stepping, cells 2-3)
func put32(_ a: [[UInt8]], _ cx: Int, _ cy: Int) {
    for y in 0..<16 { for x in 0..<32 { sheet[(cy * 16 + y) * N + cx * 16 + x] = a[y][x] } }
}
put32(handSprite(HAND["grennan"]!), 14, 0)
let coach = handSprite(HAND["coach"]!)
var coach2 = coach
for x in 0..<32 { coach2[12][x] = 0 }
for x in [3, 6, 25, 28] { coach2[12][x] = 255 }
put32(coach, 0, 6); put32(coach2, 2, 6)
print("grennan bunker, coach mothership (hand-pixelled from bc_town / bc_vehicles)")
let data = CFDataCreate(nil, sheet, sheet.count)!
let cg = CGImage(width: N, height: N, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: N, space: CGColorSpaceCreateDeviceGray(),
                 bitmapInfo: CGBitmapInfo(rawValue: 0), provider: CGDataProvider(data: data)!, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: tex + "bc_pixinv.png"))
print("wrote", tex + "bc_pixinv.png")
