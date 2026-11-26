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
            15: "{c}Rave confirmed for the Brown Mountain", 16: "{c}Immersion on in Freshford since 1997", 17: "{c}Man drops penny. Search continues.",
            19: "{g}IN TONIGHT? {w}Put the kettle on and", 20: "{w}press {y}HOLD{w}. We'll do the rest.",
            22: "{m}Errortext is updated whenever the lad", 23: "{m}gets back from the shop."],
        "{r}News {t10}{g}Weather {t21}{y}Sport {t32}{c}Cards")
    for (i, ch) in "ERRORTEXT".enumerated() { art(0, col: 2 + i * 4, row: 1, block[ch]!, ["#": ["c", "y", "g"][i % 3]], scale: 2) }

    // ---- 1-4 P101 news: headline in double height, the story down the left, a picture box (cols 27-39, rows 9-20) drawn live
    let news: [(String, String, [String])] = [
        ("RAVE CONFIRMED FOR", "THE BROWN MOUNTAIN", ["Organisers have confirmed", "tonight's event goes ahead", "despite the weather.", "",
            "Buses leave Callan,", "Thomastown and Gowran at", "nine. \"Sure it's only down", "the road,\" said a driver.", "\"Twenty minutes max.\"", "",
            "Bring a coat."]),
        ("IMMERSION ON IN", "FRESHFORD SINCE 1997", ["The immersion in a house", "outside Freshford has been", "on since 1997, Errortext", "can reveal.", "",
            "\"The water is lovely,\"", "said a neighbour. \"You'd", "make a cup of scald off", "the tap.\"", "",
            "Family to be told", "in stages."]),
        ("MAN DROPS PENNY:", "SEARCH CONTINUES", ["A man at the Brown", "Mountain says he dropped", "his penny shortly after", "ten o'clock last night.", "",
            "\"I dropped my penny,\" he", "told Errortext. \"Did", "anyone see my penny?\"", "",
            "A gull is helping gardai", "with their enquiries."]),
        ("SHEEP BLOCK ROAD", "OUTSIDE INISTIOGE", ["Traffic was held up for", "forty minutes outside", "Inistioge last night when", "a flock of sheep refused",
            "to move off the road.", "", "\"They had right of way,\"", "said a garda. \"Fierce", "mild night for it.\"", "", "No one was injured."])]
    for (i, n) in news.enumerated() {
        var rows: [Int: String] = [1: "{B}{y}{d} NEWS{t35}\(i + 1)/4", 4: "{y}{d}\(n.0)", 6: "{y}{d}\(n.1)",
                                   22: "{y}{f}MORE FOLLOWS{s} {w}when we find the remote"]
        for (j, l) in n.2.enumerated() { rows[9 + j] = (j < 4 ? "{w}" : "{c}") + l }
        pg2(1 + i, rows, "{r}Next {t10}{g}Sport {t21}{y}Weather {t32}{c}Index")
    }

    // ---- 5 P160 weather map: rain, cloud, sun, lightning and the BPM figures (cols 31-33, rows 9-13) are live
    pg2(5, [1: "{B}{y}{d} WEATHER{t35}1/3",
            4: "{t15}{w}TONIGHT", 5: "{t15}{c}Rain with a chance of tea", 6: "{t15}{c}spreading from the west.", 7: "{t15}{c}Heavy bass later.",
            9: "{t15}{w}KILKENNY{t35}{g}BPM", 10: "{t15}{w}CALLAN{t35}{g}BPM", 11: "{t15}{w}THOMASTOWN{t35}{g}BPM",
            12: "{t15}{w}CASTLECOMER{t35}{g}BPM", 13: "{t15}{w}BROWN MOUNTAIN{t35}{g}BPM",
            15: "{t15}{w}OUTLOOK", 16: "{t15}{c}Fierce mild. Further", 17: "{t15}{c}outbreaks of jungle from", 18: "{t15}{c}the Atlantic overnight.",
            20: "{t15}{y}Towns {w}p161  {y}Outlook {w}p162",
            22: "{m}Pollen {w}low  {m}Glowsticks {w}high  {m}Tea {w}yes"],
        "{r}Towns {t10}{g}Outlook {t21}{y}Farm {t32}{c}Index")
    art(5, col: 0, row: 4, eireS, ["#": "g"])

    // ---- 6 P161 towns: BPM (cols 27-29) and the wind bars (cols 33-39) are live
    var towns: [Int: String] = [1: "{B}{y}{d} WEATHER: TOWNS{t35}2/3", 4: "{y}TOWN{t16}SKY{t29}BPM{t33}WIND",
                                21: "{y}I'M SURE THE WIND HAD CUT THE", 22: "{y}BOLLOCKS OFF YOU."]
    let tw: [(String, String)] = [("KILKENNY", "Rain"), ("CALLAN", "Tea"), ("THOMASTOWN", "Fierce mild"), ("CASTLECOMER", "Sideways"),
                                  ("GOWRAN", "Drizzle"), ("GRAIGUENAMANAGH", "Grand"), ("INISTIOGE", "Fog, sheep"), ("FRESHFORD", "Mild"),
                                  ("BALLYRAGGET", "Lasers"), ("URLINGFORD", "Rain"), ("MOONCOIN", "Sun, briefly"), ("PILTOWN", "Tea"),
                                  ("BENNETTSBRIDGE", "Wet"), ("BROWN MOUNTAIN", "Glowsticks")]
    for (i, t) in tw.enumerated() { towns[6 + i] = "{w}\(t.0){t16}{c}\(t.1)" }
    pg2(6, towns, "{r}Map {t10}{g}Outlook {t21}{y}Farm {t32}{c}Index")

    // ---- 7 P162 outlook: icons (rows 5-11, eight columns a day) and BPM (row 13) are live; rows 15-16 cycle the weather lines
    pg2(7, [1: "{B}{y}{d} WEATHER: OUTLOOK{t35}3/3", 4: "{w}  FRI{t10}SAT{t18}SUN{t26}MON{t34}TUE",
            13: "{t5}{g}BPM{t13}BPM{t21}BPM{t29}BPM{t37}BPM",
            18: "{w}SEA AREA CALLAN {c}Choppy. Then grand.", 19: "{w}FARM {c}Silage weather. Get stuck in.",
            21: "{m}FIERCE MILD {w}for the time of year.", 22: "{y}Map {w}p160   {y}Towns {w}p161"],
        "{r}Map {t10}{g}Towns {t21}{y}Farm {t32}{c}Index")

    // ---- 8 P200 sport, latest: the results (rows 6-15) type in live, like the old vidiprinter
    pg2(8, [1: "{G}{k}{d} SPORT: LATEST{t35}1/3", 4: "{y}HURLING {w}County senior, latest scores",
            6: "{w}Callan {c}2-14 {w}Thomastown {c}1-19 {g}FT", 7: "{w}Mooncoin {c}0-21 {w}Piltown {c}3-09 {g}FT",
            8: "{w}Gowran {c}1-12 {w}Bennettsbridge {c}1-12 {g}FT", 9: "{w}Freshford {c}0-17 {w}Urlingford {c}0-16 {g}HT",
            10: "{w}Castlecomer {c}4-04 {w}Ballyragget {c}2-10 {g}FT", 11: "{w}Inistioge {c}1-15 {w}Graiguenamanagh {c}0-20",
            12: "{y}ROAD BOWLING {w}Postponed (rave on road)", 13: "{y}TUG O' WAR {w}Callan 2 Thomastown 1",
            14: "{y}CAMOGIE {w}Mooncoin 3-11 Freshford 2-09", 15: "{y}HANDBALL {w}Lost. Check the hedge.",
            17: "{r}Gowran replay Tuesday, if ref is found", 19: "{g}HUP OUT OF IT {w}- the crowd, all evening",
            21: "{m}Racing from Gowran Park {w}p202"],
        "{r}Table {t10}{g}Racing {t21}{y}Hurling {t32}{c}Index")

    // ---- 9 P201 the table: the form blocks (cols 35-39) are live
    var table: [Int: String] = [1: "{G}{k}{d} SPORT: TABLE{t35}2/3", 4: "{y}SOUNDSYSTEM LEAGUE{t25}{w}P  W PTS FORM",
                                17: "{y}LEADERS {w}play {c}Callan Hi-Fi {w}tonight", 19: "{m}Relegation: whoever unplugs the urn",
                                21: "{g}SURE G'WAN {w}- the league motto"]
    let teams: [(String, String)] = [("Sideways Rain Sound", "9  8  24"), ("The Good Room Posse", "9  7  21"), ("Thomastown Sound", "9  6  18"),
                                     ("Callan Hi-Fi", "9  6  18"), ("Coalface Sound", "9  5  15"), ("The Kettle Collective", "9  4  12"),
                                     ("Mooncoin Dub Club", "9  3   9"), ("Immersion Crew", "9  2   6"), ("Piltown Pressure", "9  1   3"),
                                     ("Gowran Bass Society", "9  0   0")]
    for (i, t) in teams.enumerated() { table[6 + i] = "{w}\(i + 1 < 10 ? " " : "")\(i + 1) {c}\(t.0){t25}{w}\(t.1)" }
    pg2(9, table, "{r}Latest {t10}{g}Racing {t21}{y}Hurling {t32}{c}Index")

    // ---- 10 P202 racing: the race (rows 13-21) and the result (row 22) are live
    pg2(10, [1: "{G}{k}{d} RACING: GOWRAN PARK{t35}3/3", 4: "{y}9.40 {w}The Brown Mountain Handicap", 5: "{c}2m 4f. Soft, getting softer.",
             6: "{w}1 {y}HUP OUT OF IT{t30}{w}2/1 F", 7: "{w}2 {y}SURE G'WAN{t30}{w}5/1", 8: "{w}3 {y}GET STUCK IN{t30}{w}7/2",
             9: "{w}4 {y}TAKE THE GAMBLE{t30}{w}10/1", 10: "{w}5 {y}CLASS{t30}{w}12/1", 11: "{w}6 {y}TRAIN!!!{t30}{w}33/1"],
        "{r}Latest {t10}{g}Table {t21}{y}Cards {t32}{c}Index")

    // ---- 11 P300 TV, KILKENNY ONE: one programme a row so the NOW bar can work down them
    pg2(11, [1: "{M}{w}{d} TV TONIGHT: KILKENNY ONE{t35}1/3",
             4: "{w}6.00{t6}{c}The Bells (hardcore mix)", 5: "{w}6.01{t6}{c}News, Weather and Jungle", 6: "{w}6.30{t6}{c}Live from the Brown Mountain",
             7: "{w}7.00{t6}{c}Farm Diary: Silage Special", 8: "{w}7.30{t6}{c}Spin the Wheel: Spud Night", 9: "{w}8.30{t6}{c}Home and Astray",
             10: "{w}9.00{t6}{c}FILM: The Turf Accountant", 11: "{w}10.40{t6}{c}The Very Late Rave Show", 12: "{w}12.10{t6}{c}Know Your Mink",
             13: "{w}12.40{t6}{c}Sheepdog Trials (highlights)", 14: "{w}1.20{t6}{c}Weather for the Afters", 15: "{w}1.50{t6}{c}Closedown: Anthem (200 BPM)",
             17: "{g}FILM: {w}A man. A mountain. A breakbeat.", 19: "{m}SUBTITLES p888 {w}on most programmes",
             21: "{y}Kilkenny Two {w}p301  {y}Top of the Pots {w}p302"],
        "{r}KK Two {t10}{g}Radio {t21}{y}Charts {t32}{c}Index")

    // ---- 12 P301 KILKENNY TWO and the radio: the meters (cols 33-39, rows 15-18) are live
    pg2(12, [1: "{M}{w}{d} TV TONIGHT: KILKENNY TWO{t35}2/3",
             4: "{w}7.00{t6}{c}Cartoons (the good ones)", 5: "{w}7.30{t6}{c}Top of the Pots", 6: "{w}8.00{t6}{c}Handball: the Replay",
             7: "{w}9.00{t6}{c}Who Wants to Be a Thousandaire", 8: "{w}10.00{t6}{c}The Rave Report", 9: "{w}11.00{t6}{c}Sheepdog Trials (live)",
             10: "{w}12.30{t6}{c}Test card, with music",
             13: "{Y}{k} RADIO TONIGHT", 15: "{w}SPIN 103{t12}{c}Jungle till six", 16: "{w}FM 10MORE{t12}{c}The Gabber Hour",
             17: "{w}KILKENNY FM{t12}{c}Death notices", 18: "{w}CALLAN CB{t12}{c}Yer man, the van",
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
    for (r, t) in [(1, "{Y}{k}{d} TRAVEL: ROADWATCH{t35}1/3"),
                   (4, "{j9}{y}CASTLECOMER"), (10, "{j3}{y}KILKENNY"), (12, "{j16}{y}GOWRAN"), (14, "{j1}{y}CALLAN"), (15, "{j5}{y}THOMASTOWN"),
                   (22, "{j14}{y}MOONCOIN"),
                   (5, "{j24}{w}N78 {c}Tractor."), (6, "{j24}{c}Hold back."), (8, "{j24}{w}N76 {c}Sheep near"), (9, "{j24}{c}Callan. They"),
                   (10, "{j24}{c}have right of"), (11, "{j24}{c}way."), (13, "{j24}{w}M9 {c}Moving well."), (15, "{j24}{w}N10 {c}Caravan."),
                   (16, "{j24}{c}Settle in."), (18, "{j24}{w}BROWN MOUNTAIN"), (19, "{j24}{c}Car park full"), (20, "{j24}{c}since nine."),
                   (23, "{t21}{y}HOW MUCH IS A TAXI?")] {
        line(14, r, t)
    }
    line(14, 24, "{r}Trains {t10}{g}Lost {t21}{y}Buses {t32}{c}Index")

    // ---- 15 P181 departures: status words flip live; rows 13-23 are the sea crossing in one scene
    pg2(15, [1: "{Y}{k}{d} TRAVEL: DEPARTURES{t35}2/3", 4: "{y}TRAINS FROM THOMASTOWN{t28}PLAT",
             5: "{w}21:12 {c}KILKENNY{t29}{w}1 {g}ON TIME", 6: "{w}21:40 {c}BALLYRAGGET{t29}{w}2 {r}{f}DELAYED",
             7: "{w}22:05 {c}MOONCOIN{t29}{w}1 {g}ON TIME", 8: "{w}23:59 {c}THE BROWN MOUNTAIN{t29}{w}3 {y}TRAIN!!!",
             10: "{y}SAIL N RAIL, YEA?", 11: "{w}22:30 {c}THE BOAT{t29}{w}- {g}BOARDING", 12: "{w}06:00 {c}THE BOAT HOME{t29}{w}- {c}MAYBE",
             15: "{y}BUSES", 16: "{w}23:00 {c}CALLAN{t20}{g}20 MINUTES MAX", 17: "{w}23:15 {c}GOWRAN{t20}{y}SURE IT'S ONLY",
             18: "{t20}{y}DOWN THE ROAD", 19: "{w}03:00 {c}HOME{t20}{r}{f}HOW MUCH IS A TAXI?"],
        "{r}Roads {t10}{g}Lost {t21}{y}Boats {t32}{c}Index")

    // ---- 16 P182 lost property: rows 17-22 are left for the sheep
    pg2(16, [1: "{Y}{k}{d} TRAVEL: LOST PROPERTY{t35}3/3", 4: "{w}Handed in at Thomastown station:",
             6: "{c}One penny {w}(claimed by four men)", 7: "{c}A coat {w}(not the one you're thinking)", 8: "{c}Seventeen lighters",
             9: "{c}A hurley {w}(Callan, by the looks)", 10: "{c}One glowstick, still going", 11: "{c}A flask of tea, still warm",
             12: "{c}Somebody's reception", 13: "{c}A sheep {w}(it has since left)",
             15: "{y}DID ANYONE SEE MY PENNY?", 23: "{m}Open 9 till 5. Closed for the rave."],
        "{r}Roads {t10}{g}Trains {t21}{y}Boats {t32}{c}Index")

    // ---- 17-19 P190 horoscopes, four signs a page; the lucky BPM (cols 36-38) is live
    let signs: [(String, String, String, String)] = [
        ("ARIES", "21 MAR-19 APR", "Someone will ask you for a lift home.", "Say nothing."),
        ("TAURUS", "20 APR-20 MAY", "A cup of scald will change your life.", "Or your evening, anyway."),
        ("GEMINI", "21 MAY-20 JUN", "Two of you turn up. Only one of you", "has the tickets."),
        ("CANCER", "21 JUN-22 JUL", "Stick the heating on fer a bit.", "You've earned it."),
        ("LEO", "23 JUL-22 AUG", "All eyes on you on the dancefloor.", "It's the coat."),
        ("VIRGO", "23 AUG-22 SEP", "You will find a penny. It is not", "his penny."),
        ("LIBRA", "23 SEP-22 OCT", "Balance: one tea, one rave, one tea.", "Then bed."),
        ("SCORPIO", "23 OCT-21 NOV", "Revenge is a dish best served at", "200 BPM."),
        ("SAGITTARIUS", "22 NOV-21 DEC", "A long journey. Sure it's only down", "the road. Bring a coat."),
        ("CAPRICORN", "22 DEC-19 JAN", "Hard work pays off. Get stuck in.", "Then get stuck in again."),
        ("AQUARIUS", "20 JAN-18 FEB", "You will lose reception in the", "far field. Embrace it."),
        ("PISCES", "19 FEB-20 MAR", "The salmon says go home at a", "reasonable hour. Don't.")]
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
             18: "{c}Tea and sandwiches after. Raffle.", 20: "{g}SURE LOOK, IT'S GRAND {w}- the dealer",
             22: "{m}Tonight's hand {w}p400"],
        "{r}Deal {t10}{g}Hold {t21}{y}Fold {t32}{c}Index")

    // ---- 22 live strings: copied into place by the shaders
    for (r, t) in [0: "{R}{w}{d}          N E W S F L A S H", 2: "{R}{y}{d}  SCENES AT THE BROWN MOUNTAIN",
                   4: "{y}{d}NOTHING. FOLD.", 6: "{y}{d}A PAIR. HOLD THEM.", 8: "{y}{d}TWO PAIR", 10: "{y}{d}THREE OF A KIND",
                   12: "{y}{d}FULL HOUSE", 14: "{y}{d}ROYAL FLUSH!!!",
                   16: "{y}{d}TEA WITH A CHANCE OF RAIN", 18: "{y}{d}RAIN WITH A CHANCE OF TEA", 20: "{y}{d}FIERCE MILD",
                   22: "{y}{d}STICK THE HEATING ON FER A BIT"] { line(22, r, t) }

    // ---- 23 the font, then more strings
    for (r, t) in [0: "{w}0123456789:/.-%+ ", 1: "{w}ABCDEFGHIJKLMNOPQRSTUVWXYZ'!?&",
                   3: "{g}AND THEY'RE OFF", 4: "{y}{f}PHOTO FINISH", 5: "{w}RESULT: {y}1st",
                   6: "{k}{W}HELD", 7: "{B}{y}NOW", 8: "{g}NEXT",
                   10: "{y}{d}CALLAN", 12: "{c}{d}THOMASTOWN", 14: "{y}{d}GOAL!!!", 16: "{w}{d}NOW ON KILKENNY ONE",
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
