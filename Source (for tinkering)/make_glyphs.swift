// Draws bc_glyphs.png: single characters, one per cell, for numbers and short words that change while a preset
// runs (lotto balls, scoreboards, counters). 8 x 8 cells of 128 px, white on black, top row first:
//   0-9 the digits   10-35 A-Z   36 !  37 ?  38 .  39 :  40 /  41 -  42 %  43 &  44 +  45 =  46 €  47 £
//   48 '  49 ,  50 *  51 #  52 @  53 (  54 )  55 <  56 >  57 heart  58 star  59 note  60-63 arrows left, right, up, down
// usage: make_glyphs <out.png>
import AppKit
let chars = Array("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!?.:/-%&+=€£',*#@()<>♥★♪←→↑↓")
let N = 8, C: CGFloat = 128
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1024, pixelsHigh: 1024, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                           isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
let g = NSGraphicsContext.current!.cgContext
g.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1)); g.fill(CGRect(x: 0, y: 0, width: 1024, height: 1024))
let font = NSFont(name: "ArialRoundedMTBold", size: 104) ?? NSFont.boldSystemFont(ofSize: 104)
for (i, ch) in chars.enumerated() {
    let a = NSAttributedString(string: String(ch), attributes: [.font: font, .foregroundColor: NSColor.white])
    let line = CTLineCreateWithAttributedString(a)
    let b = CTLineGetBoundsWithOptions(line, .useGlyphPathBounds)
    let k = min(1.0, C * 0.86 / max(b.width, 1))            // wide ones (W, @) are squeezed to fit
    let cx = CGFloat(i % N) * C + C / 2, base = 1024 - (CGFloat(i / N) * C + C) + 27
    g.saveGState(); g.translateBy(x: cx, y: base); g.scaleBy(x: k, y: 1)
    g.textPosition = CGPoint(x: -b.midX, y: 0)
    CTLineDraw(line, g)
    g.restoreGState()
}
g.flush()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
