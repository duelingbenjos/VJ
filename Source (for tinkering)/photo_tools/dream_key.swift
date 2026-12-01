// dream_key: the cells of the dreamy sources' sheet (mixer_parts/dreamy.py, dream_cells/make_sheet.py), keyed out of
// real photographs (listed in "ARTWORK SOURCES.txt"). Compile: swiftc -O dream_key.swift -o dream_key
//   dream_key field <photo> <out.png>    a backlit field of cotton grass: R = the tufts (their whiteness, keyed off the
//                                        dark grass, keeping their own shading), G = the grass's brightness where there
//                                        is no tuft, B = how green it is (the blades)
//   dream_key sky <photo> <out.png>      cumulus against blue sky: R = the cloud's shading (black where there is none),
//                                        G = how much cloud (keyed on red against blue: sky is blue, cloud is grey-white)
//   dream_key lifted <cell.png> <out.png>  a cut-out cell from couture_cut ("colour": lifted 64..255 on black): R = its
//                                        brightness, G = the cut-out, B = how green it is (a stem)
// Every cell is drawn into CELL x CELL (default 1024), stretched; the shader puts the photograph's aspect back.
import AppKit

let CELL = Int(ProcessInfo.processInfo.environment["CELL"] ?? "1024")!
func load(_ path: String) -> CGImage {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    return cg
}
func rgba(_ cg: CGImage, _ w: Int, _ h: Int) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    buf.withUnsafeMutableBytes { p in
        let ctx = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        ctx.interpolationQuality = .high
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return buf
}
func writeRGB(_ buf: [UInt8], _ w: Int, _ h: Int, _ path: String) {
    let data = CFDataCreate(nil, buf, buf.count)!
    let cg = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
                     bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue), provider: CGDataProvider(data: data)!,
                     decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
    try! NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: path))
}
func sstep(_ a: Double, _ b: Double, _ x: Double) -> Double {
    let t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)
}
let a = CommandLine.arguments
guard a.count == 4 else { fputs("dream_key field|sky|lifted <in> <out.png>\n", stderr); exit(1) }
let px = rgba(load(a[2]), CELL, CELL)
var out = [UInt8](repeating: 255, count: CELL * CELL * 4)
for i in 0..<(CELL * CELL) {
    let r = Double(px[i * 4]) / 255, g = Double(px[i * 4 + 1]) / 255, b = Double(px[i * 4 + 2]) / 255
    let lum = 0.30 * r + 0.55 * g + 0.15 * b
    var o = (0.0, 0.0, 0.0)
    switch a[1] {
    case "field":
        let key = sstep(0.36, 0.62, min(r, min(g, b)))
        o = (key * (0.35 + 0.65 * lum), lum * (1 - key), max(0, min(1, (g - 0.5 * (r + b)) * 3)) * (1 - key))
    case "sky":
        let k = sstep(0.50, 0.84, min(r, g) / max(b, 0.02))
        o = (lum * k, k, 0)
    case "lifted":
        let m = max(r, max(g, b)), k = sstep(0.12, 0.20, m)
        let t = max(0, (lum - 0.25) / 0.75)
        o = (t * k, k, max(0, min(1, (g - r) * 4)) * k)
    default:
        fputs("no mode \(a[1])\n", stderr); exit(1)
    }
    out[i * 4] = UInt8(max(0, min(255, o.0 * 255 + 0.5)))
    out[i * 4 + 1] = UInt8(max(0, min(255, o.1 * 255 + 0.5)))
    out[i * 4 + 2] = UInt8(max(0, min(255, o.2 * 255 + 0.5)))
}
writeRGB(out, CELL, CELL, a[3])
