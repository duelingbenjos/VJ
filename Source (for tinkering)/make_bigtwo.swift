// Draws bc_bigtwo.png (512 x 512): the Big Two pages for the Mixer's "bigtwo" source (mixer_parts/cardroom.py) and the
// move table bigtwo.py plays out. Lettering as make_bogtext.swift draws the Errortext pages: Monaco 10, antialiasing
// off, one character to a 6 x 10 cell, the eight teletext colours; the header carries the same date (read from
// make_bogtext.swift's HEADER_DATE, so it changes with the other pages).
//
//   (0, 0)     P402, the table: what never changes on it (the live parts are drawn by the shader)
//   (256, 0)   P402 2/2, the result
//   (0, 256)   labels, white, 16 characters (96 px) each, five a row: the shader copies them into place
//   (0, 340)   the digits 0-9 (6 px each), then the four suits (diamonds, clubs, hearts, spades)
//   row 351 and rows 352-511: the move table (bigtwo_games.bin; the layout is in bigtwo.py)
//
// usage: python3 bigtwo.py && swiftc -O make_bigtwo.swift -o /tmp/make_bigtwo && /tmp/make_bigtwo <bc_bigtwo.png>
import AppKit

let src = (FileManager.default.currentDirectoryPath as NSString)
let bogtext = (try? String(contentsOfFile: src.appendingPathComponent("make_bogtext.swift"), encoding: .utf8)) ?? ""
var HEADER_DATE = "Mon 30 Nov"
if let r = bogtext.range(of: "let HEADER_DATE = \"") {
    let rest = bogtext[r.upperBound...]
    if let e = rest.firstIndex(of: "\"") { HEADER_DATE = String(rest[..<e]) }
}

let CW = 6, CH = 10, COLS = 40, AW = 512, AH = 512
let palette: [Character: (UInt8, UInt8, UInt8)] = ["k": (0, 0, 0), "r": (255, 0, 0), "g": (0, 255, 0), "y": (255, 255, 0),
                                                   "b": (0, 0, 255), "m": (255, 0, 255), "c": (0, 255, 255), "w": (255, 255, 255)]
var atlas = [UInt8](repeating: 0, count: AW * AH * 4)
for i in stride(from: 3, to: atlas.count, by: 4) { atlas[i] = 255 }

func put(_ x: Int, _ y: Int, _ col: Character) {
    guard x >= 0, x < AW, y >= 0, y < AH, let c = palette[col] else { return }
    let i = (y * AW + x) * 4
    atlas[i] = c.0; atlas[i + 1] = c.1; atlas[i + 2] = c.2
}

// ---- glyphs, as make_bogtext.swift renders them
let font = NSFont(name: "Monaco", size: 10)!
let scratch = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: CW, pixelsHigh: 16, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
func rawGlyph(_ ch: Character) -> [[Bool]] {
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: scratch)
    let g = NSGraphicsContext.current!.cgContext
    g.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); g.fill(CGRect(x: 0, y: 0, width: CW, height: 16))
    g.setShouldAntialias(false); g.setShouldSmoothFonts(false); g.setAllowsAntialiasing(false)
    g.setShouldSubpixelPositionFonts(false); g.setShouldSubpixelQuantizeFonts(false)
    NSAttributedString(string: String(ch), attributes: [.font: font, .foregroundColor: NSColor.white]).draw(at: CGPoint(x: 0, y: 3))
    g.flush()
    let d = scratch.bitmapData!, bpr = scratch.bytesPerRow
    return (0..<16).map { y in (0..<CW).map { x in d[y * bpr + x * 4] > 127 } }
}
let capTop = rawGlyph("B").firstIndex { $0.contains(true) }! - 1
var cache: [Character: [[Bool]]] = [:]
func glyph(_ ch: Character) -> [[Bool]] {
    if let m = cache[ch] { return m }
    let raw = rawGlyph(ch); let m = Array(raw[capTop..<(capTop + CH)]); cache[ch] = m; return m
}

// a row of a page at (ox, oy), with make_bogtext.swift's markup: {r}..{w} text colour, {R}..{W} background,
// {d} double height, {t12} to column 12
func line(_ ox: Int, _ oy: Int, _ row: Int, _ text: String) {
    var fg: Character = "w", bg: Character = "k", dbl = false, col = 0
    func cell(_ ch: Character) {
        guard col < COLS else { print("row \(row): past column 40: \(text)"); return }
        let m = glyph(ch)
        for y in 0..<(dbl ? CH * 2 : CH) { for x in 0..<CW {
            put(ox + col * CW + x, oy + row * CH + y, m[dbl ? y / 2 : y][x] ? fg : bg)
        } }
        col += 1
    }
    var it = text.makeIterator()
    while let ch = it.next() {
        if ch != "{" { cell(ch); continue }
        var tag = ""
        while let t = it.next(), t != "}" { tag.append(t) }
        if tag == "d" { dbl = true }
        else if tag.hasPrefix("t"), let n = Int(tag.dropFirst()) { while col < n { cell(" ") } }
        else if let c = tag.first, tag.count == 1 { if c.isUppercase { bg = Character(c.lowercased()) } else { fg = c } }
    }
    if bg != "k" { while col < COLS { cell(" ") } }
}

func page(_ ox: Int, _ rows: [Int: String]) {
    line(ox, 0, 0, "{w}P{t6}{y}ERRORTEXT{t20}{w}\(HEADER_DATE){t34}{y}:{t37}/")
    for (r, t) in rows { line(ox, 0, r, t) }
    line(ox, 0, 24, "{r}Results {t10}{g}Rules {t21}{y}Whist {t32}{c}Index")
}

// ---- P402 1/2, the table. Live: the game number (row 3, columns 36-38), the marker (column 0) and cards (columns
// 8-20, one block a card), count (21-22) and last play (25-39) of each seat (rows 6, 8, 10, 12), what is on the table
// (row 14 from column 14; rows 15-16 the cards, double height), the line under it (row 18) and who is out (row 20).
page(0, [1: "{G}{k}{d} BIG TWO{t35}1/2",
         3: "{c}Table 2, the Brown Mountain{t31}{w}Game",
         5: "{c}{t8}CARDS{t25}LAST",
         6: "{t1}{w}NORTH", 8: "{t1}{w}EAST", 10: "{t1}{w}SOUTH", 12: "{t1}{w}WEST",
         14: "{y}ON THE TABLE",
         20: "{c}OUT",
         22: "{w}One play a beat.{t22}{m}Whist drive {w}p401"])

// ---- P402 2/2, the result. Live: the game number, the four places (rows 6, 9, 12, 15, double height: place at
// column 1, name at 6, title at 17), the cards left (row 19) and the plays (row 20)
page(256, [1: "{G}{k}{d} BIG TWO: RESULT{t35}2/2",
           3: "{c}Table 2, the Brown Mountain{t31}{w}Game",
           19: "{c}Cards left with the last one",
           20: "{c}Plays and passes",
           22: "{w}Next game being dealt."])

// ---- labels
let labels = ["NORTH", "EAST", "SOUTH", "WEST", "PASS",
              "SINGLE", "PAIR", "TRIPLE", "STRAIGHT", "FLUSH", "FULL HOUSE", "FOUR OF A KIND", "STRAIGHT FLUSH",
              "TO PLAY", "LEADS", "IS OUT", "PRESIDENT", "SECRETARY", "-", "SCUM",
              " 3", " 4", " 5", " 6", " 7", " 8", " 9", "10", " J", " Q", " K", " A", " 2",
              "ALL PASS.", "1ST", "2ND", "3RD", "4TH", "TO BEAT IT", "OUT FIRST"]
for (i, t) in labels.enumerated() {
    let ox = (i % 5) * 96, oy = 256 + (i / 5) * 10
    for (k, ch) in t.enumerated() {
        let m = glyph(ch)
        for y in 0..<CH { for x in 0..<CW where m[y][x] { put(ox + k * CW + x, oy + y, "w") } }
    }
}

// ---- digits and suits at (0, 340). Teletext had no suit characters; these are drawn in its cell, 5 x 6 blocks.
for (k, ch) in "0123456789".enumerated() {
    let m = glyph(ch)
    for y in 0..<CH { for x in 0..<CW where m[y][x] { put(k * CW + x, 340 + y, "w") } }
}
let suits = [
    ["..#..", ".###.", "#####", "#####", ".###.", "..#.."],      // diamonds
    [".###.", ".###.", "#####", "#####", "..#..", ".###."],      // clubs
    [".#.#.", "#####", "#####", "#####", ".###.", "..#.."],      // hearts
    ["..#..", ".###.", "#####", "#####", "..#..", ".###."],      // spades
]
for (s, rows) in suits.enumerated() {
    for (y, r) in rows.enumerated() { for (x, ch) in r.enumerated() where ch == "#" { put(60 + s * CW + x, 340 + 2 + y, "w") } }
}

// ---- the move table
guard let data = FileManager.default.contents(atPath: src.appendingPathComponent("bigtwo_games.bin")), data.count == 161 * AW * 4 else {
    print("run python3 bigtwo.py first (bigtwo_games.bin missing or the wrong size)"); exit(1)
}
for (i, b) in [UInt8](data).enumerated() { atlas[351 * AW * 4 + i] = b }

let out = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: AW, pixelsHigh: AH, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                           isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: AW * 4, bitsPerPixel: 32)!
atlas.withUnsafeBufferPointer { s in out.bitmapData!.update(from: s.baseAddress!, count: atlas.count) }
try! out.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
print("wrote \(CommandLine.arguments[1]) (header date \(HEADER_DATE))")
