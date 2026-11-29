// Draws the lettering sheets in the same layout as the older ones: 2 columns of 1024 x 256 cells, white on black,
// each line fitted to its cell. Fonts are the Mac's own, picked to parody a look: bubbly 90s children's telly, misty
// Celtic new-age sleeves, handwritten viewers' letters, and engraved or bookish type for the quotes that go with the
// portraits.
//   bc_words5..13   the lines listed below (8 rows each)
//   bc_words14      lines added in the 26 Nov 2026 review
//   bc_slogans      THE APPROVED SLOGANS, read from SLOGANS.txt at the pack root (24 rows, up to 48 lines)
//   bc_words3, bc_words   redraw only the cells listed in `patches` on top of the existing sheet (the rest of those
//                   sheets was drawn by textures3.py and textures.py on Linux)
// The slogans and the patched cells are fitted the way textures.py fitted the Vol. 1-4 sheets (the ink of
// the letters inside 90% x 62% of the cell, centred), so they sit where the old lines sat.
// usage: make_words <textures folder> [SLOGANS.txt]     (default: the SLOGANS.txt two folders above the textures)
import AppKit

let telly = ["Phosphate-Solid", "ChalkboardSE-Bold", "ComicSansMS-Bold"], chalk = ["Chalkduster"], felt = ["MarkerFelt-Wide", "MarkerFelt-Thin"]
let round = ["ArialRoundedMTBold"], osd = ["Menlo-Bold", "Courier-Bold"]
let zap = ["Zapfino"], snell = ["SnellRoundhand-Bold", "SnellRoundhand"], lumi = ["Luminari-Regular"], papy = ["Papyrus"]
let hand = ["BradleyHandITCTT-Bold", "BradleyHand-Bold"], note = ["Noteworthy-Bold"], typer = ["AmericanTypewriter-Bold", "AmericanTypewriter"]
let didot = ["Didot-Bold", "Didot"], bask = ["Baskerville-SemiBoldItalic", "Baskerville-Italic"], baskr = ["Baskerville-SemiBold", "Baskerville"]
let copper = ["Copperplate-Bold", "Copperplate"]
let rock = ["Rockwell-Bold"], impact = ["Impact"], futura = ["Futura-Bold", "Helvetica-Bold"]
let helv = ["Helvetica-Bold"], helvr = ["Helvetica"]

let sheets: [(String, [(String, [String])])] = [
    ("bc_words5", [("AFTER SCHOOL RAVE", telly), ("DON'T TOUCH THAT DIAL", chalk), ("BACK AFTER THE BELLS", felt), ("ANSWERS ON A POSTCARD", telly),
                   ("COMPETITION TIME!", chalk), ("YOU'VE WON A TRACKSUIT", telly), ("MAMMY, WE'RE ON THE TELLY", felt), ("NORMAL SERVICE WILL NOT RESUME", round),
                   ("WE APOLOGISE FOR THE BASS", round), ("CLOSEDOWN", telly), ("STOP THE LIGHTS!", chalk), ("IRELAND: DOUZE POINTS", telly),
                   ("HELLO TO ALL IN BALLYJAMESDUFF", felt), ("PLAY", osd), ("REWIND", osd), ("THE TURF DEN", telly)]),
    ("bc_words6", [("Rave Away, Rave Away, Rave Away", snell), ("Sail Away, Mammy", zap), ("Theme from Harry's Rave", lumi), ("The Hooded Raver", lumi),
                   ("Caribbean Brew", zap), ("Only Time (and 174 BPM)", snell), ("Watermark Wellies", papy), ("Shepherd Moons, Sheep Below", snell),
                   ("A Day Without Rain? Unlikely", papy), ("", lumi), ("Now That's What I Call Mist", papy), ("In a Lifetime of Bass", snell),
                   ("", lumi), ("Dúlamán Dancefloor", zap), ("Orinoco Floor", snell), ("Macalla Macarena", papy)]),
    ("bc_words7", [("Dear Errortext,", hand), ("I wish to complain about the bass", hand), ("Yours, P. Brennan, Urlingford", hand), ("P.S. More gabber please", note),
                   ("Yer man says turn it up", note), ("Why is there no mink?", hand), ("Is the immersion on?", note), ("Lovely programme altogether", typer),
                   ("First time writer, long time raver", typer), ("Please play the one that goes dum dum dum", hand), ("Sir, the bodhrán was too quiet", typer),
                   ("Enclosed: postal order for 20p", note), ("Keep up the good work, lads", hand), ("Too much rave. Not enough turf.", typer),
                   ("A big hello to all in the hospital", note), ("Signed, A Concerned Mink", hand)]),
    ("bc_words8", [("I have nothing to declare but my BPM", didot), ("We are all in the gutter, but some of us are looking at the lasers", bask),
                   ("I can resist everything except the drop", didot), ("Tread softly because you tread on my rave", bask),
                   ("I will arise and go now, and go to the afters", bask), ("yes I said yes I will Yes", baskr), ("Errors are the portals of discovery", baskr),
                   ("What music they make!", lumi), ("Listen to them, the children of the night", bask), ("i² = j² = k² = ijk = −1", bask),
                   ("Short skirts, strong boots and a subwoofer", didot), ("The Liberator of the Dancefloor", copper), ("A Modest Proposal: more bass", baskr),
                   ("CENTRAL BANK OF THE BROWN MOUNTAIN", copper), ("TWO HUNDRED BPM", copper), ("LEGAL TENDER FOR ALL RAVES", copper)]),
    ("bc_words9", [("ÉIRE", copper), ("200", copper), ("CALLAN POST", rock), ("PAR AVION", round), ("POSTBAG", typer), ("RETURN TO SENDER", impact),
                   ("GUNGE!", telly), ("SOD & CLOD", telly), ("KILKENNY ONE", futura), ("Rave Mashup", hand), ("do not tape over", hand), ("SIDE A", osd),
                   ("REC", osd), ("Greetings from", snell), ("KILKENNY", impact), ("TRACKING", osd)]),
    // Vol. 8: 10 = screens and telly, 11 = home and toys, 12 = parish and place, 13 = the overflow from all three
    ("bc_words10", [("IT COULD BE YOU", round), ("TWO FAT LADIES", felt), ("LEGS ELEVEN", felt), ("FULL HOUSE!", telly),
                    ("EYES DOWN", chalk), ("NEWSFLASH", futura), ("LIVE FROM THE BROWN MOUNTAIN", futura), ("MORE TO FOLLOW AT 174", helv),
                    ("CONNECTING AT 200 BPM", helv), ("UNDER CONSTRUCTION", impact), ("YOU'VE GOT POST", helv), ("Wake.exe is not responding", helv),
                    ("It is now safe to stick the heating on", helv), ("A fatal exception has occurred at the afters", osd),
                    ("DJ YER MAN - IMMERSION ON (CALLAN MIX)", osd), ("BARN CAM 2 - LIVE", osd)]),
    ("bc_words11", [("HAPPY BIRTHDAY MAMMY", helv), ("PAPER JAM", helv), ("TRAMORE '91", felt), ("Bundoran, raining", hand),
                    ("Untitled - Rave Paint", helv), ("Save changes to the afters?", helvr), ("FEED ME SPUDS", osd), ("Maith thú!", hand),
                    ("See me.", hand), ("An-mhaith!", note), ("I must not rave in class", hand), ("ASSORTED BISCUITS", copper),
                    ("THE SECOND LAYER", didot), ("IT'S A SEWING KIT", telly), ("HYPERCOLOUR", futura), ("PURE NEW WOOL", copper)]),
    ("bc_words12", [("OPEN LATE", round), ("CHIPPER", round), ("CURRY CHIPS", round), ("BATTER BURGER", round),
                    ("BALLYGOBACKWARDS 7", helv), ("THE RAVE 200", helv), ("AN LÁR", helv), ("BACK OF BEYOND 12", helv),
                    ("NOWHERE 3", helv), ("THE MERRIES", telly), ("WALTZER", telly), ("MIND THAT CHILD", round),
                    ("99 WITH A FLAKE", felt), ("ONE MORE TUNE", snell), ("END OF THE RAINBOW", lumi), ("MALIN HEAD: GALE 8", osd)]),
    ("bc_words13", [("RAIN. THEN MORE RAIN.", futura), ("RAIN WITH A CHANCE OF TEA", futura), ("UP THE PARISH", chalk), ("FOR 200 POINTS", telly),
                    ("WHAT IS A MINK?", chalk), ("RAVIO fx-200BPM", helv), ("RELAX YOUR EYES", round), ("DO NOT TOUCH THE GLASS", helv),
                    ("GROOVY", telly), ("WILD ATLANTIC RAVE", helv), ("Galway Bay", snell), ("THE TEAPOT", copper),
                    ("THE MINK", copper), ("THE HARP", copper), ("SALT & VINEGAR?", felt), ("ADMIT ONE", rock)]),
    // 14 = lines added in the 26 Nov 2026 review (the mixtape labels, the lotto, the copybook, the fireworks, the teletext name)
    ("bc_words14", [("Muppet Christmas Carol", hand), ("Captain Pugwash", hand), ("Zig and Zag", hand), ("Rave Mashup", hand),
                    ("TAKE THE GAMBLE", round), ("I must not drink tea in class", hand), ("KEEP 'ER LIT", ["Arial-Black"]), ("ERRORTEXT", futura),
                    // 8-11: the SPINAMP playlist (Benji, 26 Nov evening)
                    ("DJ YER MAN - ROLL THE BASS", osd), ("DJ YER MAN - ROLLS AHEAD", osd), ("DJ YER MAN - OOPS I DROPPED THE BASS", osd),
                    ("DJ YER MAN - QUIT PLAYING GAMES WITH MY DONK", osd)])]

let CW: CGFloat = 1024, CH: CGFloat = 256
for (name, lines) in sheets {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 2048, pixelsHigh: 2048, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let g = NSGraphicsContext.current!.cgContext
    g.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); g.fill(CGRect(x: 0, y: 0, width: 2048, height: 2048))
    for (i, (txt, fonts)) in lines.enumerated() where !txt.isEmpty {     // "" leaves the cell black
        var font = NSFont.boldSystemFont(ofSize: 150), found = false
        for n in fonts { if let f = NSFont(name: n, size: 150) { font = f; found = true; break } }
        if !found { print("\(name): none of \(fonts) installed, using the system font for: \(txt)") }
        let a = NSAttributedString(string: txt, attributes: [.font: font, .foregroundColor: NSColor.white])
        let b = a.boundingRect(with: CGSize(width: 1e5, height: 1e5), options: [.usesLineFragmentOrigin, .usesFontLeading])
        let k = min(CW * 0.94 / b.width, CH * 0.82 / b.height)
        let cx = CGFloat(i % 2) * CW + CW / 2, cy = 2048 - (CGFloat(i / 2) * CH + CH / 2)
        g.saveGState(); g.translateBy(x: cx, y: cy); g.scaleBy(x: k, y: k)
        a.draw(with: CGRect(x: -b.width / 2, y: -b.height / 2 - b.origin.y, width: b.width, height: b.height), options: [.usesLineFragmentOrigin, .usesFontLeading])
        g.restoreGState()
    }
    g.flush()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1] + "/" + name + ".png"))
}

// ---------------------------------------------------------------- 8-bit grey sheets (slogans, words14, patches)
func pickFont(_ names: [String], _ size: CGFloat) -> NSFont {
    for n in names { if let f = NSFont(name: n, size: size) { return f } }
    print("none of \(names) installed, using the system font"); return NSFont.boldSystemFont(ofSize: size)
}
// one 1024 x 256 cell, top row first. Single lines are fitted by the ink of their letters, several lines (split on
// "\n") by their type height, inside fitW x fitH of the cell.
func cellPixels(_ txt: String, _ fonts: [String], fitW: CGFloat = 0.90, fitH: CGFloat = 0.62, track: CGFloat = 0.03) -> [UInt8] {
    let w = Int(CW), h = Int(CH)
    var buf = [UInt8](repeating: 0, count: w * h)
    if txt.isEmpty { return buf }                  // "" leaves the cell black
    let font = pickFont(fonts, 200)
    let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: NSColor.white, .kern: track * 200]
    let lines = txt.components(separatedBy: "\n").map { CTLineCreateWithAttributedString(NSAttributedString(string: $0, attributes: attrs)) }
    buf.withUnsafeMutableBytes { p in
        let g = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                          space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        g.setFillColor(gray: 0, alpha: 1); g.fill(CGRect(x: 0, y: 0, width: w, height: h))
        g.translateBy(x: CGFloat(w) / 2, y: CGFloat(h) / 2)
        if lines.count == 1 {
            let b = CTLineGetBoundsWithOptions(lines[0], .useGlyphPathBounds)
            let k = min(fitW * CGFloat(w) / b.width, fitH * CGFloat(h) / b.height)
            g.scaleBy(x: k, y: k); g.textPosition = CGPoint(x: -b.midX, y: -b.midY); CTLineDraw(lines[0], g)
        } else {
            let asc = font.ascender, lh = font.ascender - font.descender
            let wmax = lines.map { CTLineGetBoundsWithOptions($0, .useGlyphPathBounds).width }.max()!
            let k = min(fitW * CGFloat(w) / wmax, fitH * CGFloat(h) / (lh * CGFloat(lines.count)))
            g.scaleBy(x: k, y: k)
            let top = lh * CGFloat(lines.count) / 2
            for (i, l) in lines.enumerated() {
                let b = CTLineGetBoundsWithOptions(l, .useGlyphPathBounds)
                g.textPosition = CGPoint(x: -b.midX, y: top - asc - CGFloat(i) * lh + (lh - asc) * 0.35); CTLineDraw(l, g)
            }
        }
    }
    return buf
}
func writeGray(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    let img = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue), provider: CGDataProvider(data: CFDataCreate(nil, buf, buf.count))!,
                      decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
func readGray(_ path: String) -> ([UInt8], Int, Int) {       // first channel of an 8-bit PNG, raw (no colour management)
    let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: path)))!
    let w = rep.pixelsWide, h = rep.pixelsHigh, spp = rep.samplesPerPixel, bpr = rep.bytesPerRow
    precondition(rep.bitsPerSample == 8 && !rep.isPlanar, "\(path): expected 8-bit samples")
    let d = rep.bitmapData!
    var buf = [UInt8](repeating: 0, count: w * h)
    for y in 0..<h { for x in 0..<w { buf[y * w + x] = d[y * bpr + x * spp] } }
    return (buf, w, h)
}
func place(_ sheet: inout [UInt8], _ sw: Int, _ i: Int, _ cell: [UInt8]) {
    let w = Int(CW), h = Int(CH), ox = (i % 2) * w, oy = (i / 2) * h
    for y in 0..<h { for x in 0..<w { sheet[(oy + y) * sw + ox + x] = cell[y * w + x] } }
}
let dir = CommandLine.arguments[1]

// Cells redrawn on top of sheets drawn on Linux (textures.py, textures3.py), as (cell, line, fonts, tracking); "" blanks a cell.
//   bc_words3: 4 and 5 were bog finds, 8 and 11 weather lines; 3, 9 and 15 from the on-screen text audit (29 Nov 2026)
//   bc_words:  the fashion-house lines of 08, reworded or cut in the same audit. Tracking as textures.py had it.
let patches: [(String, [(Int, String, [String], CGFloat)])] = [
    ("bc_words3", [(3, "MIND THE GOOD CUPS", ["Apple-Chancery"], 0.0),
                   (4, "DUG UP IN GOWRAN", ["Baskerville-Bold"], 0.03), (5, "IRON AGE BUTTER · C. 400 BC", ["AvenirNext-DemiBold", "Helvetica-Bold"], 0.03),
                   (8, "FIERCE MILD", ["Arial-Black"], 0.03), (9, "DRY FOR NOW", ["Baskerville-Italic"], 0.03),
                   (11, "I'M SURE THE WIND HAD CUT\nTHE BOLLOCKS OFF YOU", impact, 0.03), (15, "AUTHORISED PERSONS ONLY", ["Arial-Black"], 0.02)]),
    ("bc_words", [(1, "AUTUMN/WINTER", ["HelveticaNeue-Thin"], 0.35), (2, "MADE IN CALLAN", impact, 0.06), (3, "", impact, 0.0),
                  (4, "AUTUMN/WINTER COLLECTION", ["Baskerville"], 0.12), (5, "KILKENNY", ["HelveticaNeue-Medium"], 0.10),
                  (6, "ALTERATIONS WHILE U WAIT", impact, 0.08), (7, "", impact, 0.0), (11, "NEW SEASON IN", ["Baskerville-Italic"], 0.02),
                  (12, "", impact, 0.0), (14, "DRESS CODE: SMART", ["HelveticaNeue-Thin"], 0.18)])]
for (name, cells) in patches {
    var (buf, w, h) = readGray(dir + "/" + name + ".png")
    precondition(w == 2048 && h == 2048, "\(name): unexpected size")
    for (i, t, f, tr) in cells { place(&buf, w, i, cellPixels(t, f, fitH: t.contains("\n") ? 0.80 : 0.62, track: tr)) }
    writeGray(buf, w, h, dir + "/" + name + ".png")
}

// bc_slogans: the approved list from SLOGANS.txt
let sloganFile = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : dir + "/../../SLOGANS.txt"
let lines = try! String(contentsOfFile: sloganFile, encoding: .utf8).components(separatedBy: .newlines).map { $0.trimmingCharacters(in: .whitespaces) }
guard let s0 = lines.firstIndex(of: "== APPROVED SLOGANS =="), let s1 = lines[s0...].firstIndex(of: "== END ==") else {
    print("\(sloganFile): no '== APPROVED SLOGANS ==' ... '== END ==' section"); exit(1)
}
let slogans = lines[(s0 + 1)..<s1].filter { !$0.isEmpty && !$0.hasPrefix("#") }
guard slogans.count >= 1 && slogans.count <= 48 else { print("\(slogans.count) slogans: the sheet holds 1 to 48"); exit(1) }
let sloganFonts: [[String]] = [impact, ["Arial-Black"], ["Futura-CondensedExtraBold"], ["Didot-Bold"], ["HelveticaNeue-CondensedBlack"],
                               ["Rockwell-Bold"], ["Phosphate-Solid"], ["AvenirNext-Heavy"]]
var sl = [UInt8](repeating: 0, count: 2048 * 6144)
for (i, raw) in slogans.enumerated() {
    var t = raw, f = sloganFonts[i % sloganFonts.count]
    if let at = raw.range(of: " @", options: .backwards) {
        t = String(raw[..<at.lowerBound]).trimmingCharacters(in: .whitespaces); f = [String(raw[at.upperBound...])]
    }
    if t.count > 26 && !t.contains("\n") {           // long lines go on two, split at the space nearest the middle
        let sp = t.indices.filter { t[$0] == " " }
        if let m = sp.min(by: { abs(t.distance(from: t.startIndex, to: $0) - t.count / 2) < abs(t.distance(from: t.startIndex, to: $1) - t.count / 2) }) {
            t.replaceSubrange(m...m, with: "\n")
        }
    }
    place(&sl, 2048, i, cellPixels(t.replacingOccurrences(of: "\\n", with: "\n"), f, fitH: t.contains("\n") ? 0.80 : 0.62))
}
writeGray(sl, 2048, 6144, dir + "/bc_slogans.png")
print("bc_slogans: \(slogans.count) slogans")
