// Draws bc_ttx.png: the Errortext teletext pages (it was Bogtext until the 26 Nov 2026 review), as a 4 x 3 atlas of 240 x 250 pixel pages (960 x 750).
// A page is 40 x 25 characters of 6 x 10 pixels, in the eight teletext colours, with block ("mosaic") graphics
// of 2 x 3 blocks per character. Lettering is Monaco 10 with antialiasing off, one character per cell.
// The shaders sample it with point filtering (sampler_pc_bc_ttx), so every pixel stays a hard-edged block.
//
// Pixel values: 255 = steady, 200 = flashing (the shader blinks any pixel whose brightest channel is about 200).
// Pages: 0 P100 index, 1 P101 news, 2 P160 weather, 3 P200 sport, 4 P300 TV, 5 P500 lotto and markets,
//        6 P112 status red, 7 font sheet (row 0 = "0123456789:/.-%") for numbers the shader draws live,
//        8 and 9 subtitle captions (twelve double-height lines each, on dark grey boxes), 10 song-contest scoreboard.
// The header row of each page leaves gaps for the page number and clock, which the shader fills in.
//
// Markup inside a line, each tag takes no space:  {r}{g}{y}{b}{m}{c}{w}{k} text colour   {R}..{W}{K} background
//   {d} double height from here to the end of the row (leave the next row empty)   {f} flash   {s} steady   {t12} jump to column 12
// usage: make_bogtext <out.png>
import AppKit

let CW = 6, CH = 10, COLS = 40, ROWS = 25, PW = 240, PH = 250, AW = 960, AH = 750
let palette: [Character: (UInt8, UInt8, UInt8)] = ["k": (0, 0, 0), "r": (255, 0, 0), "g": (0, 255, 0), "y": (255, 255, 0),
                                                   "b": (0, 0, 255), "m": (255, 0, 255), "c": (0, 255, 255), "w": (255, 255, 255), "x": (60, 60, 60)]
var atlas = [UInt8](repeating: 0, count: AW * AH * 4)
for i in stride(from: 3, to: atlas.count, by: 4) { atlas[i] = 255 }

func put(_ page: Int, _ x: Int, _ y: Int, _ col: Character, flash: Bool = false) {
    guard x >= 0, x < PW, y >= 0, y < PH, let c = palette[col] else { return }
    let i = ((page / 4) * PH + y) * AW * 4 + ((page % 4) * PW + x) * 4
    let k: Int = flash ? 200 : 255
    atlas[i] = UInt8(Int(c.0) * k / 255); atlas[i + 1] = UInt8(Int(c.1) * k / 255); atlas[i + 2] = UInt8(Int(c.2) * k / 255)
}

// ---- glyphs: each character rendered once into a 6 x 10 mask
let font = NSFont(name: "Monaco", size: 10)!
let scratch = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: CW, pixelsHigh: 16, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
func rawGlyph(_ ch: Character) -> [[Bool]] {       // 16 rows, top first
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
let capTop = rawGlyph("B").firstIndex { $0.contains(true) }! - 1       // capitals start one pixel below the cell top
var cache: [Character: [[Bool]]] = [:]
func glyph(_ ch: Character) -> [[Bool]] {
    if let m = cache[ch] { return m }
    let raw = rawGlyph(ch); let m = Array(raw[capTop..<(capTop + CH)]); cache[ch] = m; return m
}

// ---- text rows with markup
func line(_ page: Int, _ row: Int, _ text: String) {
    var fg: Character = "w", bg: Character = "k", dbl = false, flash = false, col = 0
    func cell(_ ch: Character) {
        guard col < COLS else { print("page \(page) row \(row): past column 40: \(text)"); return }
        let m = glyph(ch)
        for y in 0..<(dbl ? CH * 2 : CH) { for x in 0..<CW {
            let on = m[dbl ? y / 2 : y][x]
            put(page, col * CW + x, row * CH + y, on ? fg : bg, flash: on && flash)
        } }
        col += 1
    }
    var it = text.makeIterator()
    while let ch = it.next() {
        if ch != "{" { cell(ch); continue }
        var tag = ""
        while let t = it.next(), t != "}" { tag.append(t) }
        if tag == "d" { dbl = true } else if tag == "f" { flash = true } else if tag == "s" { flash = false }
        else if tag.hasPrefix("t"), let n = Int(tag.dropFirst()) { while col < n { cell(" ") } }
        else if let c = tag.first, tag.count == 1 { if c.isUppercase { bg = Character(c.lowercased()) } else { fg = c } }
    }
    if bg != "k" { while col < COLS { cell(" ") } }       // a coloured background runs to the end of the row
}

// ---- mosaic art: one character of art = one block (3 px wide; 3, 4 or 3 px tall), '.' leaves the page alone
func art(_ page: Int, col: Int, row: Int, _ lines: [String], _ colours: [Character: Character], scale: Int = 1) {
    let ys = [0, 3, 7], hs = [3, 4, 3]
    for (j, l) in lines.enumerated() { for (i, ch) in l.enumerated() {
        guard let c = colours[ch] else { continue }
        for sy in 0..<scale { for sx in 0..<scale {
            let bx = col * 2 + i * scale + sx, by = row * 3 + j * scale + sy
            for y in 0..<hs[by % 3] { for x in 0..<3 { put(page, bx * 3 + x, (by / 3) * CH + ys[by % 3] + y, c) } }
        } }
    } }
}
func header(_ page: Int) { line(page, 0, "{w}P{t6}{y}ERRORTEXT{t20}{w}Wed 25 Nov{t34}{y}:{t37}/") }
func fastext(_ page: Int) { line(page, 24, "{r}News {t10}{g}Weather {t21}{y}Sport {t32}{c}Acid") }
func page(_ n: Int, _ rows: [Int: String]) { header(n); for (r, t) in rows { line(n, r, t) }; fastext(n) }

// ---- P100 index
let block: [Character: [String]] = ["E": ["###", "#..", "##.", "#..", "###"], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
                                    "O": [".#.", "#.#", "#.#", "#.#", ".#."], "T": ["###", ".#.", ".#.", ".#.", ".#."],
                                    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"]]
page(0, [5: "{y}   THE BROWN MOUNTAIN'S OWN TELETEXT",
         7: "{w}NEWS{t14}{y}101{t19}{w}LOTTO{t34}{y}500", 8: "{w}WEATHER{t14}{y}160{t19}{w}MARKETS{t34}{y}500",
         9: "{w}SPORT{t14}{y}200{t19}{w}TV TONIGHT{t34}{y}300", 10: "{w}ACID{t14}{y}303{t19}{w}SUBTITLES{t34}{y}888",
         12: "{R}{w}{f} NEW! {s}{K}{r} RAVE WARNINGS IN FORCE {y}p160",
         14: "{c}Mammy finds glowsticks in Good Room", 15: "{c}200 BPM limit comes in on the N17", 16: "{c}Council puts up NO MINK signs",
         18: "{g}IN TONIGHT? {w}Put the kettle on and", 19: "{w}press {y}HOLD{w}. We'll do the rest.",
         21: "{m}Errortext is updated whenever the lad", 22: "{m}gets back from the shop."])
for (i, ch) in "ERRORTEXT".enumerated() {
    art(0, col: 2 + i * 4, row: 1, block[ch]!, ["#": ["c", "y", "g"][i % 3]], scale: 2)
}

// ---- P101 news
page(1, [1: "{B}{y}{d} NEWS HEADLINES{t36}1/1",
         4: "{w}GLOWSTICKS FOUND IN GOOD ROOM", 5: "{c}Mammy \"not angry, just disappointed\"",
         7: "{w}200 BPM LIMIT FOR THE N17", 8: "{c}Gabber drivers face penalty points",
         10: "{w}IRON AGE MAN \"WAS AT EVERY RAVE\"", 11: "{c}Carbon dating: he had a great night",
         13: "{w}IMMERSION LEFT ON SINCE 1997", 14: "{c}Family to be told \"in stages\"",
         16: "{w}NO MINK: SIGNS GO UP NATIONWIDE", 17: "{c}Mink say they were never asked",
         19: "{w}ROUND TOWER WAS A SPEAKER STACK", 20: "{c}Monks \"liked it loud\", say experts",
         22: "{y}{f}MORE FOLLOWS{s} {w}when we find the remote"])

// ---- P160 weather: the map is drawn in blocks; rain, lightning and the regional figures are added live by the shader
page(2, [1: "{B}{y}{d} WEATHER{t36}1/1",
         4: "{t15}{w}TONIGHT", 5: "{t15}{c}Sideways rain from the", 6: "{t15}{c}west. Heavy bass later.",
         8: "{t15}{R}{y}{f} STATUS RED: RAVE ",
         10: "{t15}{w}WEST{t21}{g}    BPM gusting", 11: "{t15}{w}EAST{t21}{g}    BPM, grand",
         12: "{t15}{w}NORTH{t21}{g}    BPM, wellies", 13: "{t15}{w}SOUTH{t21}{g}    BPM, mild",
         15: "{t15}{w}OUTLOOK", 16: "{t15}{c}Fierce mild, thank God.", 17: "{t15}{c}Further outbreaks of", 18: "{t15}{c}jungle from the Atlantic.",
         21: "{m}Pollen {w}low  {m}Glowsticks {w}high  {m}Mink {w}no", 22: "{y}Farm forecast {w}p161  {y}Sea area Callan {w}p162"])
let ireland = ["........##....", "......####.##.", "....#########.", "...##########.", "....#########.", ".....########.", "..###########.",
               "#############.", "#############.", ".############.", "#############.", ".############.", "...##########.", "..###########.",
               ".############.", ".############.", "..##########..", "############..", ".###########..", "###########...", ".#########....",
               "####.#####....", ".##.#####.....", "##.####.......", "...##........."]
art(2, col: 0, row: 4, ireland, ["#": "g"], scale: 2)
art(2, col: 1, row: 8, [".##.", "####"], ["#": "w"], scale: 2); art(2, col: 5, row: 14, [".##.", "####"], ["#": "w"], scale: 2)
art(2, col: 9, row: 7, [".#.", "###", ".#."], ["#": "y"], scale: 2)

// ---- P200 sport
page(3, [1: "{G}{k}{d} SPORT{t36}1/3",
         4: "{y}HURLING  {w}Full time", 5: "{w}Gabber Gaels{t16}{c}3-16", 6: "{w}Amen Breaks{t16}{c}2-18", 7: "{g}One in it. Ref escorted from field.",
         9: "{y}TUG O' WAR", 10: "{w}Culchies {c}2  {w}Jackeens {c}1",
         12: "{y}ROAD BOWLING", 13: "{w}Postponed {c}(rave on the road)",
         15: "{y}SOUNDSYSTEM LEAGUE{t27}{w}P  W  Pts", 16: "{w}1 Sideways Rain Sound{t27}{c}8  7   21", 17: "{w}2 The Good Room Posse{t27}{c}8  6   18",
         18: "{w}3 Thomastown Sound{t27}{c}8  5   15", 19: "{w}4 Immersion Crew{t27}{c}8  2    6",
         21: "{m}Tonight: Callan v Thomastown, 11pm"])

// ---- P300 TV
page(4, [1: "{M}{w}{d} TV TONIGHT{t36}1/2",
         4: "{y}KILKENNY ONE", 5: "{w}6.01 {c}The Bells (hardcore mix)", 6: "{w}6.02 {c}News, Weather and Jungle", 7: "{w}7.00 {c}Farm Diary: Silage Special",
         8: "{w}8.00 {c}Spin the Wheel: Spud Night", 9: "{w}9.30 {c}The Very Late Rave Show", 10: "{w}1.50 {c}Closedown. Anthem (200 BPM)",
         12: "{y}KILKENNY TWO", 13: "{w}7.30 {c}Home and Astray", 14: "{w}8.00 {c}Top of the Pots", 15: "{w}9.00 {c}FILM: The Turf Accountant",
         16: "{t5}{g}A man. A mountain. A breakbeat.", 17: "{w}11.30{c}Know Your Mink",
         19: "{m}SUBTITLES p888 {w}on all programmes", 20: "{w}except the ones in Irish."])

// ---- P500 lotto and markets: the six numbers (row 6, double height) and the level bars (rows 21-22) are drawn live
page(5, [1: "{R}{y}{d} KILKENNY LOTTO{t36}1/1",
         4: "{w}TONIGHT'S NUMBERS {c}(all in BPM)",
         9: "{c}Jackpot: {y}one bag of spuds", 10: "{c}No winner. {w}Rolls over: two bags.",
         12: "{C}{k} MARKETS",
         13: "{w}Turf{t16}{g}up 3p", 14: "{w}Silage{t16}{r}down a bit", 15: "{w}Butter{t16}{y}steady since 400 BC",
         16: "{w}Glowsticks{t16}{g}up, way up", 17: "{w}Wellies{t16}{y}unchanged", 18: "{w}Tea{t16}{g}{f}STRONG",
         20: "{m}Sound levels in your area:"])

// ---- P112 status red
header(6)
for r in 1..<24 { line(6, r, "{R} ") }
for (r, t) in [2: "{R}{y}{d}{f}        STATUS RED: RAVE", 5: "{R}{w}   A RAVE WARNING IS IN EFFECT FOR", 6: "{R}{w}   THE FOLLOWING COUNTIES:",
               8: "{R}{y}{d}             ALL OF THEM", 11: "{R}{w}   Heavy bass and sideways rain.", 12: "{R}{w}   Gusts of 200 BPM, 220 on hills.",
               14: "{R}{w}   DO NOT MAKE UNNECESSARY TEA.", 15: "{R}{w}   Secure your wellies.", 16: "{R}{w}   Check on elderly ravers.",
               19: "{R}{y}{f}  THIS IS NOT A DRILL. IT'S A BREAK.", 22: "{R}{w}   Issued by Errortext"] { line(6, r, t) }
fastext(6)

// ---- subtitles: a dark grey box (so the shader can tell box from nothing) with the caption centred in it
let captions = ["[BASS INTENSIFIES]", "[AMEN BREAK]", "[KICK DRUM, RELENTLESS]", "[A WHISTLE, SOMEWHERE]", "[MAMMY SHOUTS IN IRISH]", "[HE'S PLAYING IT AGAIN]",
                "[GABBER IN THE DISTANCE]", "[INAUDIBLE ROARING]", "[SILENCE, BUT MENACING]", "[SHEEP, DISTANT]", "[TEA IS OFFERED]", "[A KETTLE BOILS]",
                "[SNARE ROLL. BRACE.]", "[TENSION]", "[OH NO]", "[HERE IT COMES]", "[THE DROP]", "[SCENES]", "[ABSOLUTE SCENES]", "[THE ROOF: GONE]",
                "# jungle continues #", "[SUB-BASS YOU CAN'T HEAR ON THIS]", "[APPLAUSE FROM ONE MAN]", "[LAUGHS IN CULCHIE]"]
for (i, cap) in captions.enumerated() {
    let start = (COLS - cap.count - 2) / 2
    line(8 + i / 12, (i % 12) * 2, "{t\(start)}{X}{\(["w", "y", "c", "g"][i % 4])}{d} \(cap) {K}")
}

// ---- song-contest scoreboard: the scores (columns 34-36 of each double-height row) are drawn live
line(10, 0, "{B}{y}{d}  RAVEOVISION SONG CONTEST{t33}POINTS")
for (i, n) in ["IRELAND", "NORWAY", "MALTA", "SWEDEN", "ICELAND", "CYPRUS", "FRANCE", "GREECE", "CROATIA", "POLAND"].enumerated() {
    line(10, 3 + i * 2, "{\(i == 0 ? "g" : "w")}{d} \(i + 1 < 10 ? " " : "")\(i + 1) \(n)")
}
line(10, 24, "{c}  Voting by the lads in the chipper")

// ---- font sheet
line(7, 0, "{w}0123456789:/.-%")

let out = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: AW, pixelsHigh: AH, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                           isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: AW * 4, bitsPerPixel: 32)!
atlas.withUnsafeBufferPointer { src in out.bitmapData!.update(from: src.baseAddress!, count: atlas.count) }
try! out.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
