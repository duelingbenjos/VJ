// Draws bc_tvnews.png: the lettering of the 1990s six o'clock news graphics (the Mixer's "tvnews" source and post,
// mixer_parts/tvnews.py). A 1024 x 384 sheet of 24 rows of 16 pixels, white on black, set in Helvetica Bold with
// antialiasing off at the size it is shown: the shader samples it pixel for pixel on a 480-wide low-res grid, so the
// letters stay as blocky as the character generators of the time.
//   rows 0-7    the headline straps (the same deadpan Kilkenny stories as the teletext; TELETEXT NEWS SOURCES.txt)
//   rows 8-15   the location caption for each headline
//   row 16      the clock digits "0123456789:" in 8-pixel cells
//   row 17      NEWS        row 18  the date (HEADER_DATE in make_bogtext.swift)     row 19  KILKENNY ONE
//   rows 20-23  the ticker, one line 4096 pixels long cut into four rows of 1024 (its length is printed: TICKER_PX in
//               tvnews.py must match it)
// No broadcaster's logo, name or idents: the channel is the pack's own KILKENNY ONE.
// usage: make_tvnews <bc_tvnews.png>
import AppKit

let DATE = "MON 30 NOV"
let HEADLINES = [
    ("INISTIOGE IS COUNTY'S TIDIEST TOWN", "INISTIOGE"),
    ("FESTIVAL OF LIGHT BACK IN CASTLECOMER", "CASTLECOMER"),
    ("STOP/GO ON THE R704 AT LISTERLIN", "LISTERLIN, CO. KILKENNY"),
    ("FREE BEDTIME BOOKS AT LIBRARIES", "KILKENNY"),
    ("BUS ROUTE 4 REINSTATED", "THOMASTOWN"),          // the one invented story, at Benji's request
    ("BALLYHALE BEAT KILMACUD CROKES", "NOWLAN PARK, KILKENNY"),
    ("WATERFORD ROAD WORKS TO CONTINUE", "WATERFORD ROAD, KILKENNY"),
    ("CHRISTMAS MARKET OPENS ON THE PARADE", "THE PARADE, KILKENNY"),
]
let TICKER = "SPORT: SHAMROCKS BALLYHALE 1-18 KILMACUD CROKES 0-13   *   JAMES STEPHENS 5-20 FINGALLIANS 0-12   *   "
    + "CONAHY SHAMROCKS 1-21 TURIN 0-14   *   MART: ABOUT 1,000 HEAD AT KILKENNY, BULLOCKS 98% CLEARED   *   "
    + "WEATHER: RAIN SPREADING FROM THE WEST, LOWS OF 10 TO 13C   *   RIVERS: NORE AT JOHN'S BRIDGE 0.81M   *   "
    + "TRAINS: NEW TIMETABLE FROM 13 DECEMBER   *   CLUB LOTTO: NO JACKPOT WINNER IN CLARA   *   "

let W = 1024, H = 384, RH = 16
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                           isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: W * 4, bitsPerPixel: 32)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
let g = NSGraphicsContext.current!.cgContext
g.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); g.fill(CGRect(x: 0, y: 0, width: W, height: H))
g.setShouldAntialias(false); g.setAllowsAntialiasing(false); g.setShouldSmoothFonts(false)
g.setShouldSubpixelPositionFonts(false); g.setShouldSubpixelQuantizeFonts(false)

let big = NSFont(name: "Helvetica-Bold", size: 13)!, small = NSFont(name: "Helvetica-Bold", size: 11)!
func width(_ s: String, _ f: NSFont) -> CGFloat { NSAttributedString(string: s, attributes: [.font: f]).size().width }
// text in row r (counted from the top) at x, baseline 4 pixels above the row's bottom
func put(_ s: String, row r: Int, x: CGFloat, _ f: NSFont) {
    let y = CGFloat(H - (r + 1) * RH) + 4.0
    NSAttributedString(string: s, attributes: [.font: f, .foregroundColor: NSColor.white]).draw(at: CGPoint(x: x, y: y - 1))
}
for (i, h) in HEADLINES.enumerated() {
    put(h.0, row: i, x: 0, big); put(h.1, row: 8 + i, x: 0, small)
    if width(h.0, big) > 380 { print("headline too long for the strap: \(h.0) \(width(h.0, big))") }
}
for (i, d) in "0123456789:".enumerated() { put(String(d), row: 16, x: CGFloat(i * 8), big) }
put("NEWS", row: 17, x: 0, big); put(DATE, row: 18, x: 0, small); put("KILKENNY ONE", row: 19, x: 0, small)
// the ticker: drawn once into a long strip, then cut into four rows
let tw = Int(width(TICKER, big).rounded(.up))
print("TICKER_PX = \(tw)")
precondition(tw <= 4 * W, "ticker longer than 4096 pixels")
for k in 0..<4 {
    g.saveGState()
    g.clip(to: CGRect(x: 0, y: H - (21 + k) * RH, width: W, height: RH))
    put(TICKER, row: 20 + k, x: CGFloat(-k * W), big)
    g.restoreGState()
}
g.flush()
// hard white or black, nothing between (antialiasing is off, but make sure)
let d = rep.bitmapData!
for i in stride(from: 0, to: W * H * 4, by: 4) {
    let v: UInt8 = d[i] > 127 ? 255 : 0
    d[i] = v; d[i + 1] = v; d[i + 2] = v; d[i + 3] = 255
}
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
