// Lettering for the telly variants of the 26 Nov 2026 evening review (presets 103, 116-121, build_presets9f.py):
// bc_tvwords (tape deck, magic show, weather, news and count lines) and bc_tvtowns (sixteen towns of County
// Kilkenny, and the Brown Mountain). Same layout as make_words.swift: 2 columns of 1024 x 256 cells, white on black,
// each line fitted to its cell.
// usage: swiftc -O make_tvwords.swift -o /tmp/make_tvwords && /tmp/make_tvwords "../Bog Couture/textures"
import AppKit

let osd = ["Menlo-Bold", "Courier-Bold"], futura = ["Futura-Bold", "Helvetica-Bold"], helv = ["Helvetica-Bold"]
let impact = ["Impact"], didot = ["Didot-Bold", "Didot"], bask = ["Baskerville-SemiBoldItalic", "Baskerville-Italic"]
let snell = ["SnellRoundhand-Bold", "SnellRoundhand"], telly = ["Phosphate-Solid", "ChalkboardSE-Bold"], copper = ["Copperplate-Bold", "Copperplate"]

let sheets: [(String, [(String, [String])])] = [
    ("bc_tvwords", [("PAUSE", osd), ("FF", osd), ("SLOW", osd), ("Wild Kilkenny", snell),
                    ("PICK A CARD", didot), ("IS THIS YOUR CARD?", didot), ("TOWN FORECASTS", futura), ("JET STREAM", futura),
                    ("LIGHTNING", futura), ("MARKETS", helv), ("ELECTED", impact), ("QUOTA", helv),
                    ("COUNT", helv), ("Broom Bridge, 16 October 1843", bask), ("THE COUNT", telly), ("LIVE", helv)]),
    ("bc_tvtowns", [("CALLAN", futura), ("THOMASTOWN", futura), ("GOWRAN", futura), ("CASTLECOMER", futura),
                    ("GRAIGUENAMANAGH", futura), ("INISTIOGE", futura), ("BENNETTSBRIDGE", futura), ("FRESHFORD", futura),
                    ("URLINGFORD", futura), ("MOONCOIN", futura), ("PILTOWN", futura), ("KILKENNY", futura),
                    ("BROWN MOUNTAIN", futura), ("BALLYRAGGET", futura), ("KELLS", futura), ("JOHNSTOWN", futura)])]

let CW: CGFloat = 1024, CH: CGFloat = 256
for (name, lines) in sheets {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 2048, pixelsHigh: 2048, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                               isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let g = NSGraphicsContext.current!.cgContext
    g.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); g.fill(CGRect(x: 0, y: 0, width: 2048, height: 2048))
    for (i, (txt, fonts)) in lines.enumerated() {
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
    print(name)
}
