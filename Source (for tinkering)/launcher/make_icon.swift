// Draws the launcher icon: the pack's gold triskele (first cell of bc_celtic.png) on a bog-green tile.
// usage: make_icon <bc_celtic.png> <out.png>
import AppKit
import CoreGraphics

let args = CommandLine.arguments
let size = 1024
guard let atlas = NSImage(contentsOfFile: args[1])?.cgImage(forProposedRect: nil, context: nil, hints: nil),
      let cell = atlas.cropping(to: CGRect(x: 0, y: 0, width: atlas.height / 2, height: atlas.height / 2)) else {
    fatalError("cannot read " + args[1])
}
let cs = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0, space: cs,
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
// rounded tile with a vertical gradient
let tile = CGRect(x: 100, y: 100, width: 824, height: 824)
ctx.addPath(CGPath(roundedRect: tile, cornerWidth: 185, cornerHeight: 185, transform: nil))
ctx.clip()
let grad = CGGradient(colorsSpace: cs, colors: [CGColor(red: 0.07, green: 0.30, blue: 0.20, alpha: 1),
                                                 CGColor(red: 0.02, green: 0.10, blue: 0.09, alpha: 1)] as CFArray,
                      locations: [0, 1])!
ctx.drawLinearGradient(grad, start: CGPoint(x: 0, y: 924), end: CGPoint(x: 0, y: 100), options: [])
// the atlas is white-on-black, so use its brightness as a stencil for a flat gold fill
let gray = CGContext(data: nil, width: cell.width, height: cell.height, bitsPerComponent: 8, bytesPerRow: 0,
                     space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
gray.draw(cell, in: CGRect(x: 0, y: 0, width: cell.width, height: cell.height))
let stencil = gray.makeImage()!
let art = tile.insetBy(dx: 70, dy: 70)
ctx.clip(to: art, mask: stencil)
ctx.setFillColor(CGColor(red: 0.96, green: 0.80, blue: 0.30, alpha: 1))
ctx.fill(art)
let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
