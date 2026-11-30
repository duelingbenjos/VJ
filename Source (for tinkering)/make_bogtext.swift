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
//   {j12} jump to column 12 without painting the cells passed over (for labels laid over mosaic art)
// usage: make_bogtext <bc_ttx.png> [<bc_ttx2.png>]   (the second sheet, a page per preset for 86-100, is further down)
import AppKit

// The date in every page header. Benji will set this to the gig's own day and date (up to 14 characters; it sits in columns 20-33, e.g. "Sat 12 Dec").
let HEADER_DATE = "Mon 30 Nov"

let CW = 6, CH = 10, COLS = 40, ROWS = 25, PW = 240, PH = 250
var AW = 960, AH = 750          // the sheet being drawn: bc_ttx first, then bc_ttx2 (960 x 1500)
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
        else if tag.hasPrefix("j"), let n = Int(tag.dropFirst()) { col = n }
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
func header(_ page: Int) { line(page, 0, "{w}P{t6}{y}ERRORTEXT{t20}{w}\(HEADER_DATE){t34}{y}:{t37}/") }
func fastext(_ page: Int) { line(page, 24, "{r}News {t10}{g}Weather {t21}{y}Sport {t32}{c}Acid") }
func page(_ n: Int, _ rows: [Int: String]) { header(n); for (r, t) in rows { line(n, r, t) }; fastext(n) }

// ---- P100 index
let block: [Character: [String]] = ["E": ["###", "#..", "##.", "#..", "###"], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
                                    "O": [".#.", "#.#", "#.#", "#.#", ".#."], "T": ["###", ".#.", ".#.", ".#.", ".#."],
                                    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"]]
page(0, [5: "{y}   THE BROWN MOUNTAIN'S OWN TELETEXT",
         7: "{w}NEWS{t14}{y}101{t19}{w}LOTTO{t34}{y}500", 8: "{w}WEATHER{t14}{y}160{t19}{w}MARKETS{t34}{y}500",
         9: "{w}SPORT{t14}{y}200{t19}{w}TV TONIGHT{t34}{y}300", 10: "{w}ACID{t14}{y}303{t19}{w}SUBTITLES{t34}{y}888",
         12: "{R}{w}{f} NEW! {s}{K}{r} TIDY TOWNS: INISTIOGE {y}p101",
         14: "{c}Inistioge named county's tidiest town", 15: "{c}Stop/go on the R704 at Listerlin", 16: "{c}Lights on again in Castlecomer",
         18: "{g}IN TONIGHT? {w}Press {y}HOLD{w}.",
         21: "{m}Errortext is updated whenever the lad", 22: "{m}gets back from the shop."])
for (i, ch) in "ERRORTEXT".enumerated() {
    art(0, col: 2 + i * 4, row: 1, block[ch]!, ["#": ["c", "y", "g"][i % 3]], scale: 2)
}

// ---- P101 news. Every story is a real one from County Kilkenny, Oct-Nov 2026: see TELETEXT NEWS SOURCES.txt.
page(1, [1: "{B}{y}{d} NEWS HEADLINES{t36}1/1",
         4: "{w}INISTIOGE IS COUNTY'S TIDIEST TOWN", 5: "{c}Tidy Towns gold. Tullahought second.",
         7: "{w}CASTLECOMER LIGHTS SWITCHED ON", 8: "{c}About 2,000 on the Square",
         10: "{w}STOP/GO ON THE R704 AT LISTERLIN", 11: "{c}7am to 7pm. Delays should be expected.",
         13: "{w}FREE BEDTIME BOOKS FOR UNDER-FIVES", 14: "{c}At libraries, first two weeks of Dec.",
         16: "{w}WATERFORD ROAD WORKS CONTINUE", 17: "{c}Four to five months more, says council",
         19: "{w}KILFANE HANDBALL CLUB HONOURED", 20: "{c}All-Ireland doubles win in July",
         22: "{y}{f}MORE FOLLOWS{s}"])

// ---- P160 weather: the map is drawn in blocks; rain, lightning and the regional gusts (km/h, columns 22-23) are added live by
// the shader. The words are Met Eireann's forecast of 30 Nov 2026.
page(2, [1: "{B}{y}{d} WEATHER{t36}1/1",
         4: "{t15}{w}TONIGHT", 5: "{t15}{c}Cloudy. Drizzle at first,", 6: "{t15}{c}then rain from the west.",
         8: "{t15}{B}{y} SMALL CRAFT WARNING ",
         10: "{t15}{w}WEST{t24}{g} km/h gusts", 11: "{t15}{w}EAST{t24}{g} km/h gusts",
         12: "{t15}{w}NORTH{t24}{g} km/h gusts", 13: "{t15}{w}SOUTH{t24}{g} km/h gusts",
         15: "{t15}{w}TUESDAY", 16: "{t15}{c}Dull and damp. Rain heavy", 17: "{t15}{c}at times. Drier from the", 18: "{t15}{c}west by evening.",
         21: "{m}Lowest tonight {w}10 to 13C", 22: "{y}Farm forecast {w}p161  {y}Inshore {w}p162"])
let ireland = ["........##....", "......####.##.", "....#########.", "...##########.", "....#########.", ".....########.", "..###########.",
               "#############.", "#############.", ".############.", "#############.", ".############.", "...##########.", "..###########.",
               ".############.", ".############.", "..##########..", "############..", ".###########..", "###########...", ".#########....",
               "####.#####....", ".##.#####.....", "##.####.......", "...##........."]
art(2, col: 0, row: 4, ireland, ["#": "g"], scale: 2)
art(2, col: 1, row: 8, [".##.", "####"], ["#": "w"], scale: 2); art(2, col: 5, row: 14, [".##.", "####"], ["#": "w"], scale: 2)
art(2, col: 9, row: 7, [".#.", "###", ".#."], ["#": "y"], scale: 2)

// ---- P200 sport (Kilkenny GAA and the Kilkenny & District League, 2026)
page(3, [1: "{G}{k}{d} SPORT{t36}1/3",
         4: "{y}HURLING  {w}County senior final", 5: "{w}Shamrocks Ballyhale{t22}{c}2-24", 6: "{w}Tullaroan{t22}{c}0-08", 7: "{g}A 22nd senior title for Ballyhale.",
         9: "{y}LEINSTER CLUB SEMI-FINAL", 10: "{w}Ballyhale {c}1-18 {w}Kilmacud Crokes {c}0-13",
         12: "{y}PREMIER JUNIOR FINAL", 13: "{w}Conahy Shamrocks {c}0-16 {w}Graignamanagh {c}0-11",
         15: "{y}DSL PREMIER 2025/26{t27}{w}P  W  Pts", 16: "{w}1 Evergreen FC{t27}{c}18 18  54", 17: "{w}2 Fort Rangers FC{t27}{c}18 14  44",
         18: "{w}3 Freebooters AFC{t27}{c}18 11  35", 19: "{w}4 Lions AFC{t27}{c}18  8  24",
         21: "{m}Racing from Gowran Park {w}p202"])

// ---- P300 TV
page(4, [1: "{M}{w}{d} TV TONIGHT{t36}1/2",
         4: "{y}KILKENNY ONE", 5: "{w}6.00 {c}News and Weather", 6: "{w}6.30 {c}Farm Diary", 7: "{w}7.00 {c}The Mart Report",
         8: "{w}8.00 {c}Hurling: the County Finals", 9: "{w}9.30 {c}The Late Show", 10: "{w}1.50 {c}Closedown",
         12: "{y}KILKENNY TWO", 13: "{w}7.30 {c}Soap (Australian)", 14: "{w}8.00 {c}The Charts", 15: "{w}9.00 {c}FILM: The Turf Accountant",
         16: "{t5}{g}(1979) A bookie in Callan.", 17: "{w}11.30{c}Engineering Announcements",
         19: "{m}SUBTITLES p888 {w}on all programmes", 20: "{w}except the ones in Irish."])

// ---- P500 lotto and markets: the six numbers (row 6, double height, 1 to 32) and the level bars (rows 21-22) are drawn live.
// The lotto lines are Clara GAA's draw of 24 Nov 2026; the mart is Kilkenny Mart's Thursday sale (Irish Examiner, 4 Nov 2026).
page(5, [1: "{R}{y}{d} CLUB LOTTO{t36}1/1",
         4: "{w}THIS WEEK'S DRAW {c}(numbers 1 to 32)",
         9: "{c}Clara GAA: {w}no jackpot winner.", 10: "{c}Next week's jackpot {y}1,600 euro.",
         12: "{C}{k} KILKENNY MART",
         13: "{w}On offer{t16}{g}about 1,000 head", 14: "{w}Bullocks{t16}{g}98% cleared", 15: "{w}Heifers{t16}{g}96% cleared",
         16: "{w}Light cattle{t16}{y}2.90-3.30 euro/kg", 17: "{w}Better types{t16}{y}3.30-3.60 euro/kg", 18: "{w}Plain cattle{t16}{r}harder to sell",
         20: "{m}Signal strength in your area:"])

// ---- P112 the warnings page (it was STATUS RED: RAVE). Met Eireann's marine warning of 28-29 Nov 2026, on blue.
header(6)
for r in 1..<24 { line(6, r, "{B} ") }
for (r, t) in [2: "{B}{y}{d}     STATUS YELLOW: SMALL CRAFT", 5: "{B}{w}   A SMALL CRAFT WARNING IS IN EFFECT", 6: "{B}{w}   ON THE FOLLOWING COASTS:",
               8: "{B}{y}{d}       ALL COASTS OF IRELAND", 11: "{B}{w}   South to southwest winds will reach", 12: "{B}{w}   force 6 or higher.",
               14: "{B}{w}   From midnight Monday 30 November", 15: "{B}{w}   until 8am Tuesday 1 December.", 17: "{B}{w}   No warnings are in force on land.",
               22: "{B}{w}   Source: Met Eireann"] { line(6, r, t) }
fastext(6)

// ---- subtitles: a dark grey box (so the shader can tell box from nothing) with the caption centred in it
let captions = ["[BASS]", "[AMEN BREAK]", "[KICK DRUM, RELENTLESS]", "[A WHISTLE, SOMEWHERE]", "[MAMMY SHOUTS IN IRISH]", "[HE'S PLAYING IT AGAIN]",
                "[GABBER IN THE DISTANCE]", "[INAUDIBLE ROARING]", "[SILENCE]", "[SHEEP, DISTANT]", "[TEA IS OFFERED]", "[A KETTLE BOILS]",
                "[SNARE ROLL. BRACE.]", "[TENSION]", "[OH NO]", "[HERE IT COMES]", "[THE DROP]", "[SCENES]", "[ABSOLUTE SCENES]", "[CHEERING]",
                "# jungle continues #", "[SUB-BASS YOU CAN'T HEAR ON THIS]", "[APPLAUSE FROM ONE MAN]", "[LAUGHTER AT THE BACK]"]
for (i, cap) in captions.enumerated() {
    let start = (COLS - cap.count - 2) / 2
    line(8 + i / 12, (i % 12) * 2, "{t\(start)}{X}{\(["w", "y", "c", "g"][i % 4])}{d} \(cap) {K}")
}

// ---- song-contest scoreboard: the scores (columns 34-36 of each double-height row) are drawn live
line(10, 0, "{B}{y}{d}  SONG CONTEST{t33}POINTS")
for (i, n) in ["IRELAND", "NORWAY", "MALTA", "SWEDEN", "ICELAND", "CYPRUS", "FRANCE", "GREECE", "CROATIA", "POLAND"].enumerated() {
    line(10, 3 + i * 2, "{\(i == 0 ? "g" : "w")}{d} \(i + 1 < 10 ? " " : "")\(i + 1) \(n)")
}
line(10, 24, "{c}  Voting by the lads in the chipper")

// ---- font sheet
line(7, 0, "{w}0123456789:/.-%")

// ================================================================= bc_ttx2.png: a page per preset (presets 86-100, 26 Nov 2026 evening)
// Benji: "Errortext all of those are absolutely lit. Each page deserves its own preset complete with progressions."
// A 4 x 7 atlas (960 x 1750) of the same 240 x 250 pages. The shaders (build_presets9e.py) add what moves: the page
// number and clock in the header, the cursor and highlights, lines typing in, BPM figures, the weather, the race,
// the cards, the trains. Areas they draw into are left empty here.
//   0 P100 index            1-4 P101 news 1/4-4/4      5 P160 weather map       6 P161 weather, towns
//   7 P162 weather outlook  8 P200 sport, latest       9 P201 sport, table      10 P202 racing, Gowran Park
//   11 P300 TV KILKENNY ONE 12 P301 KILKENNY TWO, radio 13 P302 Top of the Pots   14 P180 travel map
//   15 P181 departures      16 P182 lost property      17-19 P190 horoscopes     20 P400 tonight's hand
//   21 P401 whist drive     22 live strings (NEWSFLASH, poker hands, weather lines)
//   23 font row 0 "0123456789:/.-%+ ", row 1 "ABCDEFGHIJKLMNOPQRSTUVWXYZ'!?&", then more live strings
//   24 Ireland at full page height (44 x 75 blocks), the big weather map
// The two Ireland maps are the land in a NASA MODIS picture (Ireland, 26 July 2017, public domain), cut to blocks by
// counting land pixels in each block (Source (for tinkering)/landgrid.swift).
func drawPages2() {
    let eireS = ["..................#..........", ".................###.........", "..............###########....",
                 ".............######.######...", "............##############...", "............##############...",
                 "............###############..", "...........#################.", "..........#################..",
                 "..........#############.####.", ".............##########.#####", "............###.#############",
                 "...........##################", "...........##################", "..##########################.",
                 "...#######################...", "...#######################...", "..#######################....",
                 "..######################.....", ".....###################.....", "....####################.....",
                 "...######################....", "...######################....", "..#######################....",
                 "..#######################....", "....#####################....", ".....####################....",
                 ".........################....", ".......##################....", "......####################...",
                 "......####################...", "......####################...", "......###################....",
                 ".....####################....", "....#####################....", "....#.###################....",
                 "....#####################....", "...#####################.....", "....####################.....",
                 "....####################.....", "#####################.##.....", "##.###############...........",
                 "..###############............", ".###############.............", "###############..............",
                 ".###########.................", "...#########.................", "..##.######..................",
                 "....#####....................", "....#.#......................"]
    let eireB = ["...........................#................", "...........................##...............", "........................#.#####.............",
                 ".....................#.##.#####..#####......", "....................#########.#########.....", "...................#########..#########.....",
                 "..................#####################.....", "...................####################.....", "..................######################....",
                 "..................#######################...", ".................#########################..", ".................#########################..",
                 "...............##########################...", "...............####################..###....", "................###################.#######.",
                 "....................##############..########", "...................################.########", "..................#####.##################.#",
                 ".................###########################", "................############################", ".....##.##.......##########################.",
                 "...########.###############################.", "...#####################################....", "...#####################################....",
                 "....####################################....", ".....##################################.....", "...###################################......",
                 "....################################........", "....#################################.......", ".......##############################.......",
                 ".......##############################.......", ".....################################.......", ".....################################.......",
                 ".....################################.......", "....#####.############################......", "...###################################......",
                 "....######.###########################......", "...#.#################################......", ".....#################################......",
                 ".....#..#.############################......", "........####.#################.#######......", ".............#########################......",
                 "............###########################.....", "..........###############.#############.....", "..........#############################.....",
                 ".........##############################.....", ".........##############################.....", ".........##############################.....",
                 ".........##############################.....", ".........#############################......", "........##############################......",
                 ".......###############################......", "......################################......", ".....#...#############################......",
                 ".......##############################.......", "......###############################.......", ".....###############################........",
                 ".....###############################........", ".....###############################........", "..##.###############################........",
                 ".###################################........", "###############################.............", "#....#####################..................",
                 "....#####################...................", "..#######################...................", "..######################....................",
                 ".######################.....................", ".#################.###......................", "..###.############..........................",
                 ".....##############.........................", "....####.#########..........................", "...##..##########...........................",
                 "......########..............................", ".......#####................................", "......#....................................."]
    func pg2(_ n: Int, _ rows: [Int: String], _ fast: String) { header(n); for (r, t) in rows { line(n, r, t) }; line(n, 24, fast) }

    // ---- 0 P100 index
    pg2(0, [5: "{y}   THE BROWN MOUNTAIN'S OWN TELETEXT",
            7: "{w}NEWS{t14}{y}101{t19}{w}TRAVEL{t34}{y}180", 8: "{w}WEATHER{t14}{y}160{t19}{w}HOROSCOPES{t34}{y}190",
            9: "{w}SPORT{t14}{y}200{t19}{w}TONIGHT'S HAND{t34}{y}400", 10: "{w}RACING{t14}{y}202{t19}{w}WHIST DRIVE{t34}{y}401",
            11: "{w}TV TONIGHT{t14}{y}300{t19}{w}THE CHARTS{t34}{y}302",
            13: "{R}{w}{f} NEW! {s}{K}{g} TONIGHT'S HAND IS ON {y}p400",
            15: "{c}Inistioge named county's tidiest town", 16: "{c}Route 4 bus reinstated", 17: "{c}Stop/go on the R704 at Listerlin",
            19: "{g}IN TONIGHT? {w}Press {y}HOLD{w}.",
            22: "{m}Errortext is updated whenever the lad", 23: "{m}gets back from the shop."],
        "{r}News {t10}{g}Weather {t21}{y}Sport {t32}{c}Cards")
    for (i, ch) in "ERRORTEXT".enumerated() { art(0, col: 2 + i * 4, row: 1, block[ch]!, ["#": ["c", "y", "g"][i % 3]], scale: 2) }

    // ---- 1-4 P101 news: headline in double height, the story down the left, a picture box (cols 27-39, rows 9-20) drawn live
    // Real stories from County Kilkenny, Oct-Nov 2026 (TELETEXT NEWS SOURCES.txt). Story lines are 26 characters at most.
    let news: [(String, String, [String])] = [
        ("INISTIOGE NAMED", "COUNTY'S TIDIEST TOWN", ["Inistioge took a gold", "medal in this year's Tidy", "Towns and is the tidiest", "town in the county.", "",
            "Tullahought also took gold", "and came second, with the", "South East Pollinator", "Award. Kilkenny City was", "third.", "",
            "Dunnamaggin won the", "Endeavour Award."]),
        ("FESTIVAL OF LIGHT", "BACK IN CASTLECOMER", ["The Castlecomer Festival", "of Light was held on", "Thursday evening, the", "first since 2023.", "",
            "About 2,000 people lined", "the Square. Santa", "switched on the lights.", "",
            "Craft stalls and the Male", "Voice Choir followed at", "the Avalon House Hotel."]),
        ("STOP/GO ON THE R704", "AT LISTERLIN", ["Stop/go traffic management", "is in place on the R704 at", "Listerlin today for", "emergency repair works.", "",
            "The works are at the", "junction with the L74912,", "from 7am to 7pm.", "",
            "Delays should be expected."]),
        // The one invented story, at Benji's request: Expressway Route 4 was withdrawn from 24 May 2026 (NTA determination report).
        ("ROUTE 4 BUS", "REINSTATED", ["Bus Eireann's Route 4,", "Waterford to Dublin via", "Carlow, has been", "reinstated.", "",
            "The service was withdrawn", "on 24 May. It stops at", "Mullinavat, Ballyhale,", "Thomastown, Gowran and", "Paulstown.", "",
            "Times are as before."])]
    for (i, n) in news.enumerated() {
        var rows: [Int: String] = [1: "{B}{y}{d} NEWS{t35}\(i + 1)/4", 4: "{y}{d}\(n.0)", 6: "{y}{d}\(n.1)",
                                   22: "{y}{f}MORE FOLLOWS{s}"]
        for (j, l) in n.2.enumerated() { rows[9 + j] = (j < 4 ? "{w}" : "{c}") + l }
        pg2(1 + i, rows, "{r}Next {t10}{g}Sport {t21}{y}Weather {t32}{c}Index")
    }

    // ---- 5 P160 weather map: rain, cloud, sun, lightning and the temperatures (cols 31-33, rows 9-13) are live.
    // The words on 5-7 are Met Eireann's forecasts of 30 Nov 2026 (Leinster and national).
    pg2(5, [1: "{B}{y}{d} WEATHER{t35}1/3",
            4: "{t15}{w}TONIGHT", 5: "{t15}{c}Cloudy. Drizzle at first,", 6: "{t15}{c}then rain from the west.", 7: "{t15}{c}Milder than last night.",
            9: "{t15}{w}KILKENNY{t34}{g}C", 10: "{t15}{w}CALLAN{t34}{g}C", 11: "{t15}{w}THOMASTOWN{t34}{g}C",
            12: "{t15}{w}CASTLECOMER{t34}{g}C", 13: "{t15}{w}BROWN MOUNTAIN{t34}{g}C",
            15: "{t15}{w}TUESDAY", 16: "{t15}{c}Dull and damp. Rain heavy", 17: "{t15}{c}at times. Drier from the", 18: "{t15}{c}west by evening.",
            20: "{t15}{y}Towns {w}p161  {y}Outlook {w}p162",
            22: "{m}Small craft warning {w}on all coasts"],
        "{r}Towns {t10}{g}Outlook {t21}{y}Farm {t32}{c}Index")
    art(5, col: 0, row: 4, eireS, ["#": "g"])

    // ---- 6 P161 towns: the temperature (cols 29-31) and the wind bars (cols 33-39) are live
    var towns: [Int: String] = [1: "{B}{y}{d} WEATHER: TOWNS{t35}2/3", 4: "{y}TOWN{t16}SKY{t28}TEMP{t33}WIND",
                                21: "{y}Southerly winds, moderate and gusty,", 22: "{y}easing this evening."]
    let tw: [(String, String)] = [("KILKENNY", "Drizzle"), ("CALLAN", "Cloudy"), ("THOMASTOWN", "Drizzle"), ("CASTLECOMER", "Hill fog"),
                                  ("GOWRAN", "Cloudy"), ("GRAIGUENAMANAGH", "Mist"), ("INISTIOGE", "Mist"), ("FRESHFORD", "Drizzle"),
                                  ("BALLYRAGGET", "Cloudy"), ("URLINGFORD", "Rain later"), ("MOONCOIN", "Drizzle"), ("PILTOWN", "Cloudy"),
                                  ("BENNETTSBRIDGE", "Drizzle"), ("BROWN MOUNTAIN", "Hill fog")]
    for (i, t) in tw.enumerated() { towns[6 + i] = "{w}\(t.0){t16}{c}\(t.1)" }
    pg2(6, towns, "{r}Map {t10}{g}Outlook {t21}{y}Farm {t32}{c}Index")

    // ---- 7 P162 outlook: icons (rows 5-11, eight columns a day) and the temperatures (row 13) are live; rows 15-16 cycle the weather lines
    pg2(7, [1: "{B}{y}{d} WEATHER: OUTLOOK{t35}3/3", 4: "{w}  TUE{t10}WED{t18}THU{t26}FRI{t34}SAT",
            13: "{t4}{g}C{t12}C{t20}C{t28}C{t36}C",
            18: "{w}SEA AREAS {c}Small craft warning.", 19: "{w}FARM {c}Frost possible Wednesday night.",
            21: "{m}OUTLOOK {w}More settled from midweek.", 22: "{y}Map {w}p160   {y}Towns {w}p161"],
        "{r}Map {t10}{g}Towns {t21}{y}Farm {t32}{c}Index")

    // ---- 8 P200 sport, latest: the results (rows 6-15) type in live, like the old vidiprinter
    // Kilkenny GAA results, 21-29 Nov 2026 (kilkennygaa.ie/fixtures-results), and the county final of 25 Oct.
    pg2(8, [1: "{G}{k}{d} SPORT: LATEST{t35}1/3", 4: "{y}HURLING {w}Leinster club semi-finals",
            6: "{w}Ballyhale {c}1-18 {w}Kilmacud Crokes {c}0-13 {g}FT", 7: "{w}James Stephens {c}5-20 {w}Fingallians {c}0-12 {g}FT",
            8: "{w}Conahy Shamrocks {c}1-21 {w}Turin {c}0-14 {g}FT", 9: "{y}U21 HURLING {w}County semi-finals",
            10: "{w}John Lockes {c}0-20 {w}Bennettsbridge {c}0-10 {g}FT", 11: "{w}James Stephens {c}4-15 {w}Erins Own {c}1-24 {g}FT",
            12: "{w}Graigue B'callan {c}1-12 {w}Dicksboro {c}0-18 {g}FT", 13: "{y}SHC FINAL {w}Ballyhale 2-24 Tullaroan 0-08",
            14: "{y}HANDBALL {w}Kilfane honoured by council", 15: "{y}NOWLAN PARK {w}2027 league fixtures out",
            19: "{g}Home team first. {w}Kilkenny GAA.",
            21: "{m}Racing from Gowran Park {w}p202"],
        "{r}Table {t10}{g}Racing {t21}{y}Hurling {t32}{c}Index")

    // ---- 9 P201 the table: the form blocks (cols 35-39) are live
    // Kilkenny & District League Premier Division, 2025/26, final table (finalwhistle.ie). The form blocks are live.
    var table: [Int: String] = [1: "{G}{k}{d} SPORT: TABLE{t35}2/3", 4: "{y}DSL PREMIER 2025/26{t25}{w}P  W  PTS FORM",
                                17: "{y}CHAMPIONS {w}Evergreen FC, 18 wins from 18", 19: "{m}New season table to follow."]
    let teams: [(String, String)] = [("Evergreen FC", "18 18  54"), ("Fort Rangers FC", "18 14  44"), ("Freebooters AFC", "18 11  35"),
                                     ("Lions AFC", "18  8  24"), ("Bridge United", "18  6  23"), ("Newpark AFC", "18  7  22"),
                                     ("Thomastown United", "18  7  22"), ("Evergreen", "18  5  16"), ("Callan United AFC", "18  3  13"),
                                     ("Deen Celtic AFC", "18  1   7")]
    for (i, t) in teams.enumerated() { table[6 + i] = "{w}\(i + 1 < 10 ? " " : "")\(i + 1) {c}\(t.0){t25}{w}\(t.1)" }
    pg2(9, table, "{r}Latest {t10}{g}Racing {t21}{y}Hurling {t32}{c}Index")

    // ---- 10 P202 racing: the race (rows 13-21) and the result (row 22) are live
    // Gowran Park, Saturday 7 Nov 2026, the 2.55 (sportinglife.com results): the first six in the betting of the eight runners.
    pg2(10, [1: "{G}{k}{d} RACING: GOWRAN PARK{t35}3/3", 4: "{y}2.55 {w}Novice Handicap Hurdle", 5: "{c}2m 20y. Good to yielding. 8 ran.",
             6: "{w}1 {y}COCOFRED{t30}{w}11/4 F", 7: "{w}2 {y}BELL EX TOO{t30}{w}10/3", 8: "{w}3 {y}PAPAGEI{t30}{w}7/2",
             9: "{w}4 {y}FACILE OCEAN{t30}{w}5/1", 10: "{w}5 {y}FIREBRAND{t30}{w}6/1", 11: "{w}6 {y}FIGERO{t30}{w}16/1"],
        "{r}Latest {t10}{g}Table {t21}{y}Cards {t32}{c}Index")

    // ---- 11 P300 TV, KILKENNY ONE: one programme a row so the NOW bar can work down them
    pg2(11, [1: "{M}{w}{d} TV TONIGHT: KILKENNY ONE{t35}1/3",
             4: "{w}6.00{t6}{c}The Angelus", 5: "{w}6.01{t6}{c}News and Weather", 6: "{w}6.30{t6}{c}Live from the Brown Mountain",
             7: "{w}7.00{t6}{c}Farm Diary", 8: "{w}7.30{t6}{c}The Mart Report", 9: "{w}8.30{t6}{c}Soap (Australian)",
             10: "{w}9.00{t6}{c}FILM: The Turf Accountant", 11: "{w}10.40{t6}{c}The Late Show", 12: "{w}12.10{t6}{c}Hurling: the County Finals",
             13: "{w}12.40{t6}{c}Sheepdog Trials (highlights)", 14: "{w}1.20{t6}{c}Weather", 15: "{w}1.50{t6}{c}Closedown",
             17: "{g}FILM: {w}(1979) A bookie in Callan.", 19: "{m}SUBTITLES p888 {w}on most programmes",
             21: "{y}Kilkenny Two {w}p301  {y}Top of the Pots {w}p302"],
        "{r}KK Two {t10}{g}Radio {t21}{y}Charts {t32}{c}Index")

    // ---- 12 P301 KILKENNY TWO and the radio: the meters (cols 33-39, rows 15-18) are live. The radio is KCLR 96FM's
    // own Saturday and Thursday evening schedule (kclr96fm.com/schedule, read 30 Nov 2026).
    pg2(12, [1: "{M}{w}{d} TV TONIGHT: KILKENNY TWO{t35}2/3",
             4: "{w}7.00{t6}{c}Cartoons", 5: "{w}7.30{t6}{c}The Charts", 6: "{w}8.00{t6}{c}Handball: the Replay",
             7: "{w}9.00{t6}{c}Bingo (live from Callan)", 8: "{w}10.00{t6}{c}Engineering Announcements", 9: "{w}11.00{t6}{c}Sheepdog Trials (live)",
             10: "{w}12.30{t6}{c}Test card, with music",
             13: "{Y}{k} RADIO: KCLR 96FM", 15: "{w}SAT 6pm{t12}{c}Saturday Night", 16: "{w}SAT 8pm{t12}{c}Transmission",
             17: "{w}SAT 10pm{t12}{c}Late Night", 18: "{w}THU 7pm{t12}{c}The Farm Show",
             21: "{y}ADVERTISEMENT {w}SALE ON IN GUINEYS"],
        "{r}KK One {t10}{g}Radio {t21}{y}Charts {t32}{c}Index")

    // ---- 13 P302 Top of the Pots: last week (cols 4-5), the arrows (col 7) and the bars (cols 31-39) are live
    var pots: [Int: String] = [1: "{M}{w}{d} TOP OF THE POTS{t35}3/3", 4: "{y}TW LW{t9}TITLE",
                               17: "{y}NUMBER ONE {w}DJ Yer Man, third week.", 18: "{w}Class.",
                               20: "{y}NEW AT 4 {w}MC Coalface", 22: "{m}Charts compiled in the chipper"]
    let chart = ["IMMERSION ON", "HUP OUT OF IT", "20 MINUTES MAX", "ANY BRIQUETTES GOIN?", "CUP OF SCALD", "SAIL N RAIL, YEA?",
                 "FIERCE MILD", "WHERE THE FUCK AM I?", "LOVELY DAY", "MUM, I'M AT A RAVE"]
    for (i, t) in chart.enumerated() { pots[6 + i] = "{w}\(i + 1 < 10 ? " " : "")\(i + 1){t9}{c}\(t)" }
    pg2(13, pots, "{r}KK One {t10}{g}KK Two {t21}{y}Radio {t32}{c}Index")

    // ---- 14 P180 travel: County Kilkenny; the roads, the traffic and the towns are live
    let kk: [(Int, Int)] = [(11, 13), (10, 14), (9, 15), (7, 15), (5, 16), (3, 16), (2, 17), (1, 17), (1, 18), (1, 18), (1, 19), (2, 19), (2, 20),
                            (3, 20), (3, 20), (3, 21), (4, 21), (4, 20), (5, 19), (5, 18), (5, 18), (5, 17), (5, 17), (6, 16), (6, 16), (7, 16),
                            (8, 16), (9, 17), (10, 17), (12, 16)]
    let county = kk.map { r in String((0..<22).map { $0 >= r.0 && $0 <= r.1 ? "#" : "." }) }
    header(14)
    art(14, col: 0, row: 3, county, ["#": "g"], scale: 2)
    // Kilkenny County Council road notices, Nov 2026, and the Christmas market on The Parade (TELETEXT NEWS SOURCES.txt)
    for (r, t) in [(1, "{Y}{k}{d} TRAVEL: ROADWATCH{t35}1/3"),
                   (4, "{j9}{y}CASTLECOMER"), (10, "{j3}{y}KILKENNY"), (12, "{j16}{y}GOWRAN"), (14, "{j1}{y}CALLAN"), (15, "{j5}{y}THOMASTOWN"),
                   (22, "{j14}{y}MOONCOIN"),
                   (4, "{j24}{w}R704 {c}Stop/go at"), (5, "{j24}{c}Listerlin till"), (6, "{j24}{c}7pm. Delays."),
                   (8, "{j24}{w}R693 {c}Closed for"), (9, "{j24}{c}3 days before"), (10, "{j24}{c}4 Jan. Grid"), (11, "{j24}{c}works."),
                   (13, "{j24}{w}WATERFORD RD"), (14, "{j24}{c}Roundabout works"), (15, "{j24}{c}for 4-5 months."),
                   (17, "{j24}{w}THE PARADE"), (18, "{j24}{c}Christmas market"), (19, "{j24}{c}to 23 Dec. Park"), (20, "{j24}{c}at Market Yard."),
                   (23, "{t24}{y}Buses p181")] {
        line(14, r, t)
    }
    line(14, 24, "{r}Trains {t10}{g}Market {t21}{y}Buses {t32}{c}Index")

    // ---- 15 P181 departures: status words flip live; rows 13-23 are the sea crossing in one scene
    // Irish Rail Heuston-Waterford timetable (valid from 14.12.2025, Mon-Sat), its consultation for 13 Dec 2026, and the
    // TFI Local Link 881 and 882 timetables (from The Parade). The statuses are live.
    pg2(15, [1: "{Y}{k}{d} TRAVEL: DEPARTURES{t35}2/3", 4: "{y}TRAINS FROM THOMASTOWN{t29}STATUS",
             5: "{w}18:39 {c}WATERFORD{t29}{g}ON TIME", 6: "{w}18:55 {c}DUBLIN HEUSTON{t29}{g}ON TIME",
             7: "{w}19:26 {c}WATERFORD{t29}{g}ON TIME", 8: "{w}20:32 {c}WATERFORD{t29}{g}ON TIME",
             10: "{y}FROM 13 DECEMBER", 11: "{c}New timetable. The 16:40 from", 12: "{c}Heuston changes time at Thomastown.",
             15: "{y}BUSES FROM THE PARADE",
             16: "{w}18:00 {c}882 NEW ROSS{t24}{g}via Thomastown", 17: "{w}18:18 {c}881 GRAIGUENAMANAGH",
             18: "{t11}{g}via Gowran", 19: "{t6}{c}Last buses of the day."],
        "{r}Roads {t10}{g}Market {t21}{y}Buses {t32}{c}Index")

    // ---- 16 P182 the Christmas market (it was lost property): rows 17-22 are left for the sheep
    pg2(16, [1: "{Y}{k}{d} TRAVEL: THE PARADE{t35}3/3", 4: "{w}Kilkenny Christmas Market, The Parade",
             6: "{c}28 November to 23 December", 7: "{c}Saturdays{t14}{w}11am to 8pm", 8: "{c}Sundays{t14}{w}11am to 6pm",
             9: "{c}Mon 21 Dec{t14}{w}11am to 6pm", 10: "{c}Tue 22 Dec{t14}{w}11am to 7pm", 11: "{c}Wed 23 Dec{t14}{w}11am to 6pm",
             13: "{c}Parking: Market Yard and County Hall",
             15: "{y}MEDIEVAL MILE RUN FRIDAY 4 DEC", 23: "{m}Walkers welcome. Finish on The Parade."],
        "{r}Roads {t10}{g}Trains {t21}{y}Buses {t32}{c}Index")

    // ---- 17-19 P190 horoscopes, four signs a page; the lucky BPM (cols 36-38) is live
    let signs: [(String, String, String, String)] = [
        ("ARIES", "21 MAR-19 APR", "Someone will ask you for a lift home.", "Say nothing."),
        ("TAURUS", "20 APR-20 MAY", "A cup of scald will change your life.", "Or your evening, anyway."),
        ("GEMINI", "21 MAY-20 JUN", "Two of you turn up. Only one of you", "has the tickets."),
        ("CANCER", "21 JUN-22 JUL", "Stick the heating on fer a bit.", ""),
        ("LEO", "23 JUL-22 AUG", "All eyes on you on the dancefloor.", "It's the coat."),
        ("VIRGO", "23 AUG-22 SEP", "You will find a penny. It is not", "his penny."),
        ("LIBRA", "23 SEP-22 OCT", "One tea. Then bed.", ""),
        ("SCORPIO", "23 OCT-21 NOV", "Someone owes you a tenner.", "Leave it."),
        ("SAGITTARIUS", "22 NOV-21 DEC", "You'll be offered a lift. Sure it's", "only down the road."),
        ("CAPRICORN", "22 DEC-19 JAN", "You will be asked to stack chairs.", ""),
        ("AQUARIUS", "20 JAN-18 FEB", "You will lose reception in the", "far field. Walk back up."),
        ("PISCES", "19 FEB-20 MAR", "Your lift is going at two.", "")]
    for k in 0..<3 {
        var rows: [Int: String] = [1: "{M}{y}{d} HOROSCOPES{t35}\(k + 1)/3"]
        for j in 0..<4 {
            let s = signs[k * 4 + j], r = 4 + j * 5
            rows[r] = "{y}{d}\(s.0){t13}{w}\(s.1)"
            rows[r + 2] = "{c}\(s.2)"
            rows[r + 3] = "{c}\(s.3){t26}{w}Lucky BPM"
        }
        pg2(17 + k, rows, "{r}Next {t10}{g}Cards {t21}{y}Sport {t32}{c}Index")
    }

    // ---- 20 P400 tonight's hand: the five cards (rows 6-13), HELD (row 15), the hand (rows 17-18) and the pot are live
    pg2(20, [1: "{R}{w}{d} TONIGHT'S HAND{t35}1/2", 4: "{w}DEALER: {c}yer man {w}from Gowran",
             20: "{w}POT: {y}    {w}bags of spuds", 21: "{c}TAKE THE GAMBLE?{t20}{g}IT COULD BE YOU",
             22: "{m}Whist drive results {w}p401"],
        "{r}Deal {t10}{g}Hold {t21}{y}Fold {t32}{c}Index")

    // ---- 21 P401 whist drive
    pg2(21, [1: "{R}{w}{d} WHIST DRIVE RESULTS{t35}2/2", 4: "{y}CALLAN PARISH HALL, FRIDAY",
             6: "{w}1st{t6}{c}Table 4{t16}{w}212  {c}a ham", 7: "{w}2nd{t6}{c}Table 9{t16}{w}198  {c}a box of biscuits",
             8: "{w}3rd{t6}{c}Table 2{t16}{w}190  {c}a naggin", 9: "{w}Last{t6}{c}Table 6{t16}{w} 41  {c}a lecture",
             11: "{y}TWENTY-FIVE: THE RULES", 12: "{w}The five of trumps is the best card,", 13: "{w}then the jack, then the ace of hearts.",
             14: "{w}If you can follow suit, you must.", 15: "{w}If you don't, you reneged.", 16: "{w}If you reneged, leave the hall.",
             18: "{c}Tea and sandwiches after. Raffle.",
             22: "{m}Tonight's hand {w}p400"],
        "{r}Deal {t10}{g}Hold {t21}{y}Fold {t32}{c}Index")

    // ---- 22 live strings: copied into place by the shaders
    for (r, t) in [0: "{R}{w}{d}          N E W S F L A S H", 2: "{R}{y}{d}   LIGHTS ON IN CASTLECOMER",
                   4: "{y}{d}NOTHING. FOLD.", 6: "{y}{d}A PAIR. HOLD THEM.", 8: "{y}{d}TWO PAIR", 10: "{y}{d}THREE OF A KIND",
                   12: "{y}{d}FULL HOUSE", 14: "{y}{d}ROYAL FLUSH!!!",
                   16: "{y}{d}MILDER THAN PREVIOUS NIGHTS", 18: "{y}{d}RAIN HEAVIEST IN THE WEST", 20: "{y}{d}DRY FOR MOST, CLEAR SPELLS",
                   22: "{y}{d}CHILLY AND CRISP"] { line(22, r, t) }

    // ---- 23 the font, then more strings
    for (r, t) in [0: "{w}0123456789:/.-%+ ", 1: "{w}ABCDEFGHIJKLMNOPQRSTUVWXYZ'!?&",
                   3: "{g}AND THEY'RE OFF", 4: "{y}{f}PHOTO FINISH", 5: "{w}RESULT: {y}1st",
                   6: "{k}{W}HELD", 7: "{B}{y}NOW", 8: "{g}NEXT",
                   10: "{y}{d}BALLYHALE", 12: "{c}{d}TULLAROAN", 14: "{y}{d}GOAL!!!", 16: "{w}{d}NOW ON KILKENNY ONE",
                   18: "{g}{d}HOROSCOPES", 20: "{r}{d}LIVE"] { line(23, r, t) }

    // ---- 24 the big map
    art(24, col: 0, row: 0, eireB, ["#": "g"])
}

func writeAtlas(_ path: String) {
    let out = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: AW, pixelsHigh: AH, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: AW * 4, bitsPerPixel: 32)!
    atlas.withUnsafeBufferPointer { src in out.bitmapData!.update(from: src.baseAddress!, count: atlas.count) }
    try! out.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
writeAtlas(CommandLine.arguments[1])
if CommandLine.arguments.count > 2 {
    AW = 960; AH = 1750
    atlas = [UInt8](repeating: 0, count: AW * AH * 4)
    for i in stride(from: 3, to: atlas.count, by: 4) { atlas[i] = 255 }
    drawPages2()
    writeAtlas(CommandLine.arguments[2])
}
