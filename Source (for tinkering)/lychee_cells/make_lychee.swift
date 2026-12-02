// make_lychee: the pre-rendered 3D for mixer_parts/lychee.py (2 Dec 2026), drawn here once with SceneKit so the presets
// only read pictures (no raymarching on the GPU at the gig). Every cell is stored PREMULTIPLIED, so one texture read
// gives the object, its hard shadow and its glow: the shader puts it over its ground as  ground * (1 - a) + rgb.
//   object  a = 1, rgb its colour        shadow  a = how dark, rgb 0        glow  a = 0, rgb the light it gives off
//
//   lychee_cells/out/hero_<name>.rgba   1024 x 1024   the hero object, product shot, tilted, its hard shadow down-right
//   lychee_cells/out/spikes.rgba        1024 x 1024   neon chrome barbed tribal spikes, radiating, mint glow, light streaks
//   lychee_cells/out/stucco.rgba        1024 x 1024   tileable stucco relief (r the lit relief, g the height, b grit)
//   lychee_cells/out/word_<k>_<f>.rgba  1024 x 256    slogan k, wobble frame f (4 frames: the word turning -14..+14 deg)
//
// The lettering is our own: a stroke alphabet drawn here (GLYPHS: centre lines on a 4 x 6 grid, mitred into polygons,
// blade-pointed or knife-cut ends, thorns), italicised and extruded with a chamfer. No font files. The words come from
// the APPROVED list in SLOGANS.txt (make_sheet.py passes them in).
//
// Run through make_sheet.py (it compiles this, runs it, and packs the cells into the two sheets).
import AppKit
import SceneKit
import Metal

let args = CommandLine.arguments
let OUT = args.count > 1 ? args[1] : "out"
let JOB = args.count > 2 ? args[2] : "all"
try? FileManager.default.createDirectory(atPath: OUT, withIntermediateDirectories: true)
let device = MTLCreateSystemDefaultDevice()!

// ---------------------------------------------------------------- colours (the brief's palette)
func rgb(_ h: UInt32) -> NSColor {
    NSColor(srgbRed: CGFloat((h >> 16) & 255) / 255, green: CGFloat((h >> 8) & 255) / 255, blue: CGFloat(h & 255) / 255, alpha: 1)
}
let PEARL = rgb(0xF4EEF2), PINK = rgb(0xF0B4E4), CREAM = rgb(0xFFF1D2), MINT = rgb(0x7FFFE0), CYAN = rgb(0x3DEFD0)
let TEAL = rgb(0x0E3A36), LIME = rgb(0xD6F23A), ANCHOR = rgb(0x0C1A15)

// ---------------------------------------------------------------- an environment for the chrome: lilac sky, a cream band,
// a mint horizon, dark teal ground, three soft boxes
func envImage() -> CGImage {
    let W = 1024, H = 512
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    let stops: [(CGFloat, UInt32)] = [(0.0, 0xC79AD8), (0.30, 0xF2C2EA), (0.42, 0xFFF3DC), (0.49, 0xA8FFEA), (0.52, 0x3DEFD0),
                                      (0.58, 0x14463F), (1.0, 0x07120E)]
    let cs = CGColorSpace(name: CGColorSpace.sRGB)!
    let g = CGGradient(colorsSpace: cs, colors: stops.map { rgb($0.1).cgColor } as CFArray, locations: stops.map { $0.0 })!
    ctx.drawLinearGradient(g, start: CGPoint(x: 0, y: H), end: CGPoint(x: 0, y: 0), options: [])
    for (x, y, w, h, c) in [(140, 120, 200, 70, 0xFFFFFF), (560, 90, 120, 160, 0xFFE8F6), (820, 200, 160, 40, 0xC8FFF2)] as [(Int, Int, Int, Int, UInt32)] {
        ctx.setFillColor(rgb(c).cgColor)
        ctx.fill(CGRect(x: x, y: H - y - h, width: w, height: h))
    }
    return ctx.makeImage()!
}
let ENV = envImage()

// ---------------------------------------------------------------- render a scene to a premultiplied RGBA buffer
func render(_ scene: SCNScene, _ cam: SCNNode, _ W: Int, _ H: Int) -> [Float] {
    scene.background.contents = NSColor.clear
    let r = SCNRenderer(device: device, options: nil)
    r.scene = scene
    r.pointOfView = cam
    r.autoenablesDefaultLighting = false
    let img = r.snapshot(atTime: 0, with: CGSize(width: W, height: H), antialiasingMode: .multisampling4X)
    let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil)!
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.clear(CGRect(x: 0, y: 0, width: W, height: H))
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
    let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
    var out = [Float](repeating: 0, count: W * H * 4)
    for i in 0..<(W * H * 4) { out[i] = Float(p[i]) / 255 }
    return out
}

func save(_ buf: [Float], _ W: Int, _ H: Int, _ name: String) {
    var b = [UInt8](repeating: 0, count: W * H * 4)
    for i in 0..<(W * H * 4) { b[i] = UInt8(max(0, min(255, (buf[i] * 255).rounded()))) }
    FileManager.default.createFile(atPath: OUT + "/" + name + ".rgba", contents: Data(b))
    // a preview over the lilac stucco colour, for looking at
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
    let bg: [Float] = [0.80, 0.62, 0.80]
    for i in 0..<(W * H) {
        let a = buf[i * 4 + 3]
        for k in 0..<3 { p[i * 4 + k] = UInt8(max(0, min(255, (bg[k] * (1 - a) + buf[i * 4 + k]) * 255))) }
    }
    let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
    try? rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: OUT + "/prev_" + name + ".png"))
}

// box blur of one channel (three passes ~ gaussian)
func blur(_ a: [Float], _ W: Int, _ H: Int, _ r: Int) -> [Float] {
    var x = a, t = a
    for _ in 0..<3 {
        for y in 0..<H {
            var s: Float = 0
            for i in -r...r { s += x[y * W + max(0, min(W - 1, i))] }
            for i in 0..<W {
                t[y * W + i] = s / Float(2 * r + 1)
                s += x[y * W + min(W - 1, i + r + 1)] - x[y * W + max(0, i - r)]
            }
        }
        for i in 0..<W {
            var s: Float = 0
            for j in -r...r { s += t[max(0, min(H - 1, j)) * W + i] }
            for j in 0..<H {
                x[j * W + i] = s / Float(2 * r + 1)
                s += t[min(H - 1, j + r + 1) * W + i] - t[max(0, j - r) * W + i]
            }
        }
    }
    return x
}

// glow: the object's own light and a colour, added round it where it is not (a stays as it was)
func addGlow(_ buf: inout [Float], _ W: Int, _ H: Int, _ r: Int, _ col: [Float], _ k: Float, fromColour: Bool = false) {
    var src = [Float](repeating: 0, count: W * H)
    for i in 0..<(W * H) {
        let l = (buf[i * 4] * 0.3 + buf[i * 4 + 1] * 0.55 + buf[i * 4 + 2] * 0.15)
        src[i] = fromColour ? max(0, l - 0.35) * 1.6 * buf[i * 4 + 3] : buf[i * 4 + 3]
    }
    let g1 = blur(src, W, H, r), g2 = blur(src, W, H, r * 3)
    for i in 0..<(W * H) {
        let gl = (g1[i] * 0.65 + g2[i] * 0.55) * k * (1 - buf[i * 4 + 3])
        for c in 0..<3 { buf[i * 4 + c] += col[c] * gl }
    }
}

func newScene() -> SCNScene {
    let s = SCNScene()
    s.lightingEnvironment.contents = ENV
    s.lightingEnvironment.intensity = 0.8
    return s
}
func light(_ s: SCNScene, _ type: SCNLight.LightType, _ c: NSColor, _ i: CGFloat, _ pos: SCNVector3, look: SCNVector3 = SCNVector3(0, 0, 0), shadow: Bool = false) {
    let l = SCNLight()
    l.type = type; l.color = c; l.intensity = i
    if shadow { l.castsShadow = true; l.shadowMode = .deferred; l.shadowSampleCount = 1; l.shadowRadius = 0 }
    let n = SCNNode(); n.light = l; n.position = pos
    n.look(at: look)
    s.rootNode.addChildNode(n)
}
func camera(_ s: SCNScene, _ pos: SCNVector3, _ at: SCNVector3, fov: CGFloat) -> SCNNode {
    let c = SCNCamera(); c.fieldOfView = fov; c.zNear = 0.1; c.zFar = 200
    c.wantsHDR = false
    let n = SCNNode(); n.camera = c; n.position = pos; n.look(at: at)
    s.rootNode.addChildNode(n)
    return n
}
func pbr(_ base: Any, metal: CGFloat, rough: CGFloat, emit: Any? = nil) -> SCNMaterial {
    let m = SCNMaterial()
    m.lightingModel = .physicallyBased
    m.diffuse.contents = base
    m.metalness.contents = metal
    m.roughness.contents = rough
    if let e = emit { m.emission.contents = e }
    m.isDoubleSided = true
    return m
}
// the pearl face: a gradient across the screen (pink, cream, mint) in a surface modifier, so it runs across the whole
// word, not each stroke
func pearlFace() -> SCNMaterial {
    let m = pbr(PEARL, metal: 0.75, rough: 0.28)
    m.shaderModifiers = [.surface: """
float pg = clamp(_surface.position.x * 0.022 - _surface.position.y * 0.05 + 0.5, 0.0, 1.0);
float3 pk = float3(0.93, 0.55, 0.86);
float3 cr = float3(1.0, 0.95, 0.80);
float3 mt = float3(0.50, 1.0, 0.84);
float3 pc = pg < 0.5 ? mix(pk, cr, pg * 2.0) : mix(cr, mt, pg * 2.0 - 1.0);
_surface.diffuse = float4(pc, 1.0); _surface.metalness = 0.6; _surface.roughness = 0.3;
_surface.emission = float4(pc * 0.10, 1.0);
"""]
    return m
}

// ---------------------------------------------------------------- the lettering: our own stroke alphabet
// A glyph: its advance (grid units) and strokes. A stroke: points on the 4 x 6 grid (y up), whether it closes, its two
// ends (b blade: drawn out to a point, k knife: cut on the slant, f flat), and the stroke width (default 1.25).
struct Stroke { var p: [CGPoint]; var closed = false; var e0: Character = "f"; var e1: Character = "f"; var w: CGFloat = 1.25 }
struct Thorn { var at: CGPoint; var dir: CGPoint; var len: CGFloat }
let L: CGFloat = 0.62, R: CGFloat = 3.38, B: CGFloat = 0.62, T: CGFloat = 5.38, M: CGFloat = 3.0
func P(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x, y: y) }
func S(_ pts: [CGPoint], _ e0: Character = "f", _ e1: Character = "f", closed: Bool = false, w: CGFloat = 1.25) -> Stroke {
    Stroke(p: pts, closed: closed, e0: e0, e1: e1, w: w)
}
let GLYPHS: [Character: (CGFloat, [Stroke], [Thorn])] = [
    "A": (4, [S([P(L, B), P(L, T - 1.2), P(L + 1.2, T), P(R, T), P(R, B)], "b", "k"), S([P(L, M), P(R, M)])],
          [Thorn(at: P(L + 0.6, T - 0.4), dir: P(-0.8, 0.9), len: 1.3)]),
    "C": (4, [S([P(R + 0.2, T), P(L + 1.1, T), P(L, T - 1.1), P(L, B + 1.1), P(L + 1.1, B), P(R + 0.2, B)], "b", "k")], []),
    "D": (4, [S([P(L, B), P(L, T), P(R - 1.1, T), P(R, T - 1.1), P(R, B + 1.1), P(R - 1.1, B)], closed: true)],
          [Thorn(at: P(L, B + 0.2), dir: P(-0.6, -1), len: 1.1)]),
    "E": (4, [S([P(R + 0.2, T), P(L, T), P(L, B), P(R + 0.2, B)], "b", "b"), S([P(L, M), P(R - 0.4, M)], "f", "b")], []),
    "F": (4, [S([P(R + 0.2, T), P(L, T), P(L, B)], "b", "b"), S([P(L, M), P(R - 0.5, M)], "f", "b")], []),
    "G": (4, [S([P(R + 0.2, T), P(L + 1.1, T), P(L, T - 1.1), P(L, B + 1.1), P(L + 1.1, B), P(R, B), P(R, M), P(2.1, M)], "b", "k")], []),
    "H": (4, [S([P(L, B), P(L, T)], "b", "k"), S([P(R, B), P(R, T)], "b", "k"), S([P(L, M), P(R, M)])], []),
    "I": (1.6, [S([P(0.8, B), P(0.8, T)], "b", "k")], []),
    "K": (4, [S([P(L, B), P(L, T)], "b", "k"), S([P(R + 0.2, T + 0.1), P(L + 0.4, M)], "b", "f"), S([P(L + 1.0, M + 0.2), P(R + 0.2, B - 0.1)], "f", "b")], []),
    "L": (4, [S([P(L, T), P(L, B), P(R + 0.5, B)], "k", "b")], [Thorn(at: P(L, T - 0.8), dir: P(-1, 0.4), len: 1.0)]),
    "M": (5.2, [S([P(L, B), P(L, T), P(2.6, M - 0.2), P(4.58, T), P(4.58, B)], "b", "b")], []),
    "N": (4, [S([P(L, B), P(L, T), P(R, B), P(R, T)], "b", "b")], []),
    "O": (4, [S([P(L + 1.1, T), P(R - 1.1, T), P(R, T - 1.1), P(R, B + 1.1), P(R - 1.1, B), P(L + 1.1, B), P(L, B + 1.1), P(L, T - 1.1)], closed: true)],
          [Thorn(at: P(R - 0.4, T - 0.4), dir: P(0.9, 0.9), len: 1.2)]),
    "P": (4, [S([P(L, B), P(L, T), P(R - 1.0, T), P(R, T - 1.0), P(R, M + 0.8), P(R - 0.8, M), P(L, M)], "b", "f")], []),
    "R": (4, [S([P(L, B), P(L, T), P(R - 1.0, T), P(R, T - 1.0), P(R, M + 0.8), P(R - 0.8, M), P(L, M)], "b", "f"),
              S([P(1.9, M), P(R + 0.2, B)], "f", "b")], []),
    "S": (4, [S([P(R + 0.2, T), P(L + 0.9, T), P(L, T - 0.9), P(L, M + 0.5), P(L + 0.6, M), P(R - 0.6, M), P(R, M - 0.6),
                 P(R, B + 0.9), P(R - 0.9, B), P(L - 0.2, B)], "b", "b")], []),
    "T": (4, [S([P(L - 0.2, T), P(R + 0.2, T)], "b", "b"), S([P(2, T), P(2, B)], "f", "b")], []),
    "U": (4, [S([P(L, T), P(L, B + 1.1), P(L + 1.1, B), P(R - 1.1, B), P(R, B + 1.1), P(R, T)], "k", "k")],
          [Thorn(at: P(R, T - 0.3), dir: P(0.8, 1.0), len: 1.0)]),
    "W": (5.2, [S([P(L, T), P(L + 0.4, B), P(2.6, M + 0.2), P(4.18, B), P(4.58, T)], "b", "b")], []),
    "Y": (4, [S([P(L, T), P(2, M)], "b", "f"), S([P(R, T), P(2, M)], "b", "f"), S([P(2, M + 0.3), P(2, B)], "f", "b")], []),
    "'": (1.4, [S([P(0.8, T), P(0.6, T - 1.6)], "f", "b", w: 0.9)], []),
    ",": (1.4, [S([P(0.7, B + 0.6), P(0.4, B - 0.9)], "f", "b", w: 0.9)], []),
    "!": (1.6, [S([P(0.8, T), P(0.8, B + 1.8)], "k", "b"), S([P(0.8, B + 0.2), P(0.8, B + 0.8)], "f", "f")], []),
    "&": (4, [S([P(R + 0.2, B), P(L, T - 0.9), P(L + 0.9, T), P(R - 0.9, T), P(R - 0.2, T - 0.9), P(L, M - 0.4), P(L, B + 0.8),
                 P(L + 0.8, B), P(R - 0.3, B), P(R + 0.2, M)], "b", "b", w: 1.05)], []),
    " ": (1.6, [], []),
]

// a stroke as convex pieces, one per segment (overlapping solids read as one letter once extruded, and a convex piece
// always triangulates): inside joints drawn out by half the width so corners close, the free ends as asked
func outline(_ s: Stroke) -> [[[CGPoint]]] {
    var p = s.p
    if s.closed { p.append(p[0]) }
    let n = p.count, h = s.w / 2
    var out: [[[CGPoint]]] = []
    for i in 0..<(n - 1) {
        let a = p[i], b = p[i + 1]
        let dx = b.x - a.x, dy = b.y - a.y, l = max(1e-6, hypot(dx, dy))
        let d = P(dx / l, dy / l), nn = P(-d.y, d.x)
        let ea: Character = (i == 0 && !s.closed) ? s.e0 : "j"
        let eb: Character = (i == n - 2 && !s.closed) ? s.e1 : "j"
        let a2 = ea == "j" ? P(a.x - d.x * h, a.y - d.y * h) : a
        let b2 = eb == "j" ? P(b.x + d.x * h, b.y + d.y * h) : b
        var poly: [CGPoint] = []
        // start end (going round: right side of a, tip, left side of a)
        let ra = P(a2.x - nn.x * h, a2.y - nn.y * h), la = P(a2.x + nn.x * h, a2.y + nn.y * h)
        let rb = P(b2.x - nn.x * h, b2.y - nn.y * h), lb = P(b2.x + nn.x * h, b2.y + nn.y * h)
        switch ea {
        case "b": poly += [ra, P(a.x - d.x * s.w * 1.1, a.y - d.y * s.w * 1.1), la]
        case "k": poly += [P(ra.x - d.x * s.w * 0.75, ra.y - d.y * s.w * 0.75), la]
        default: poly += [ra, la]
        }
        switch eb {
        case "b": poly += [lb, P(b.x + d.x * s.w * 1.1, b.y + d.y * s.w * 1.1), rb]
        case "k": poly += [P(lb.x + d.x * s.w * 0.75, lb.y + d.y * s.w * 0.75), rb]
        default: poly += [lb, rb]
        }
        out.append([poly])
    }
    return out
}

func bez(_ loops: [[CGPoint]], shear: CGFloat, ox: CGFloat) -> NSBezierPath {
    let b = NSBezierPath()
    b.windingRule = .evenOdd
    for lp in loops {
        for (i, q) in lp.enumerated() {
            let pt = NSPoint(x: q.x + ox + q.y * shear, y: q.y)
            if i == 0 { b.move(to: pt) } else { b.line(to: pt) }
        }
        b.close()
    }
    b.flatness = 0.05
    return b
}

func wordNode(_ text: String) -> (SCNNode, CGFloat) {
    let node = SCNNode()
    let face = pearlFace()
    let side = pbr(TEAL, metal: 0.7, rough: 0.35, emit: rgb(0x06221E))
    let chamf = pbr(rgb(0xCFFFF4), metal: 1.0, rough: 0.12, emit: rgb(0x1A6E60))
    var x: CGFloat = 0
    for ch in text.uppercased() {
        guard let g = GLYPHS[ch] else { x += 2; continue }
        var parts: [[[CGPoint]]] = g.1.flatMap { outline($0) }
        for t in g.2 {
            let l = max(1e-6, hypot(t.dir.x, t.dir.y)), d = P(t.dir.x / l, t.dir.y / l), nn = P(-d.y, d.x)
            parts.append([[P(t.at.x + nn.x * 0.42, t.at.y + nn.y * 0.42), P(t.at.x + d.x * t.len, t.at.y + d.y * t.len),
                           P(t.at.x - nn.x * 0.42, t.at.y - nn.y * 0.42)]])
        }
        for loops in parts {
            let sh = SCNShape(path: bez(loops, shear: 0.32, ox: x), extrusionDepth: 1.1)
            sh.chamferRadius = 0.22
            sh.chamferMode = .front
            sh.materials = [face, side, side, chamf, chamf]
            node.addChildNode(SCNNode(geometry: sh))
        }
        x += g.0 + 0.55
    }
    return (node, x - 0.55)
}

// ---------------------------------------------------------------- words: 4 frames each, turning
func renderWord(_ k: Int, _ text: String) {
    let W = 1024, H = 256
    for f in 0..<4 {
        let s = newScene()
        let (wn, width) = wordNode(text)
        let pivot = SCNNode()
        wn.position = SCNVector3(-width / 2 - 1.0, -3, 0)
        pivot.addChildNode(wn)
        let yaw = CGFloat([-14.0, -5.0, 5.0, 14.0][f]) * .pi / 180
        pivot.eulerAngles = SCNVector3(-0.30, yaw, -0.05)
        // fit: the word's width and height in a 4:1 frame with room for the glow
        let fov: CGFloat = 12, D: CGFloat = 60
        let vis = 2 * D * tan(fov / 2 * .pi / 180)
        let sc = min(vis * 4 * 0.84 / (width + 2.5), vis * 0.66 / 7.5)
        pivot.scale = SCNVector3(sc, sc, sc)
        s.rootNode.addChildNode(pivot)
        let cam = camera(s, SCNVector3(0, -vis * 0.18, D), SCNVector3(0, 0, 0), fov: fov)
        light(s, .directional, rgb(0xFFF4E8), 380, SCNVector3(-20, 30, 30))
        light(s, .directional, rgb(0x7FFFE0), 420, SCNVector3(25, -20, 10))
        light(s, .ambient, rgb(0x806080), 120, SCNVector3(0, 0, 0))
        var buf = render(s, cam, W, H)
        addGlow(&buf, W, H, 7, [0.24, 0.94, 0.82], 0.55)
        save(buf, W, H, "word_\(k)_\(f)")
    }
}

// ---------------------------------------------------------------- the spikes: barbed tribal blades, neon chrome
// a barb: a thorn off the blade's left side at t, swept back towards the root (its own convex piece)
func barbPath(len: CGFloat, w0: CGFloat, bend: CGFloat, at b: CGFloat) -> NSBezierPath {
    func at(_ t: CGFloat) -> (CGPoint, CGPoint) {
        let x = len * t, y = bend * 4 * t * (1 - t) * len
        let dx = len, dy = bend * 4 * (1 - 2 * t) * len, l = hypot(dx, dy)
        return (P(x, y), P(-dy / l, dx / l))
    }
    let (c, n) = at(b), (c2, n2) = at(b + 0.10)
    let w = w0 * pow(1 - b, 0.8), w2 = w0 * pow(1 - b - 0.10, 0.8)
    let p = NSBezierPath()
    p.move(to: P(c.x + n.x * w * 0.3, c.y + n.y * w * 0.3))
    p.line(to: P(c.x + n.x * (w + len * 0.20) - len * 0.10, c.y + n.y * (w + len * 0.20)))
    p.line(to: P(c2.x + n2.x * w2 * 0.3, c2.y + n2.y * w2 * 0.3))
    p.close()
    return p
}

func bladePath(len: CGFloat, w0: CGFloat, bend: CGFloat, barbs: [CGFloat]) -> NSBezierPath {
    // centre line a quadratic from (0,0) to (len, 0) bowed by bend; width tapering to the point; barbs off the left side
    let N = 40
    var left: [CGPoint] = [], right: [CGPoint] = []
    func at(_ t: CGFloat) -> (CGPoint, CGPoint) {
        let x = len * t, y = bend * 4 * t * (1 - t) * len
        let dx = len, dy = bend * 4 * (1 - 2 * t) * len, l = hypot(dx, dy)
        return (P(x, y), P(-dy / l, dx / l))
    }
    for i in 0...N {
        let t = CGFloat(i) / CGFloat(N)
        let (c, n) = at(t)
        let w = w0 * pow(1 - t, 0.8) * (t < 0.08 ? 0.75 + t * 3 : 1)
        left.append(P(c.x + n.x * w, c.y + n.y * w))
        right.append(P(c.x - n.x * w, c.y - n.y * w))
    }
    var poly: [CGPoint] = left
    poly += right.reversed()
    let p = NSBezierPath()
    for (i, q) in poly.enumerated() { if i == 0 { p.move(to: q) } else { p.line(to: q) } }
    p.close()
    p.flatness = 0.02
    return p
}

func renderSpikes() {
    let W = 1024, H = 1024
    let s = newScene()
    let chrome = pbr(rgb(0xDFFFF6), metal: 1.0, rough: 0.10, emit: rgb(0x1E8C78))
    let side = pbr(rgb(0x2DB7A0), metal: 1.0, rough: 0.2, emit: rgb(0x0E4A40))
    var rnd: UInt64 = 7
    func r01() -> CGFloat { rnd = rnd &* 6364136223846793005 &+ 1442695040888963407; return CGFloat((rnd >> 33) % 10000) / 10000 }
    let n = 13
    for i in 0..<n {
        let a = CGFloat(i) / CGFloat(n) * 2 * .pi + r01() * 0.35
        let len = 3.2 + r01() * 2.4
        let w0 = 0.30 + r01() * 0.16, bend = (r01() - 0.5) * 0.35
        let barbs: [CGFloat] = r01() < 0.6 ? [0.30, 0.60] : [0.45]
        let nd = SCNNode()
        for path in [bladePath(len: len, w0: w0, bend: bend, barbs: [])] + barbs.map({ barbPath(len: len, w0: w0, bend: bend, at: $0) }) {
            let sh = SCNShape(path: path, extrusionDepth: 0.22)
            sh.chamferRadius = 0.06
            sh.chamferMode = .both
            sh.materials = [chrome, chrome, side, chrome, chrome]
            nd.addChildNode(SCNNode(geometry: sh))
        }
        let holder = SCNNode()
        holder.addChildNode(nd)
        nd.position = SCNVector3(0.9 + r01() * 0.6, 0, 0)
        nd.eulerAngles = SCNVector3((r01() - 0.5) * 1.6, (r01() - 0.5) * 0.7, 0)
        holder.eulerAngles = SCNVector3(0, 0, a)
        s.rootNode.addChildNode(holder)
    }
    let cam = camera(s, SCNVector3(0, -2.5, 22), SCNVector3(0, 0, 0), fov: 34)
    light(s, .directional, rgb(0xFFFFFF), 800, SCNVector3(-10, 20, 20))
    light(s, .directional, rgb(0xFF9AE6), 500, SCNVector3(20, -10, 10))
    light(s, .ambient, rgb(0x406060), 200, SCNVector3(0, 0, 0))
    var buf = render(s, cam, W, H)
    // light streaks: a few long thin lines of light out from the middle, glowing (a = 0: light only)
    for i in 0..<9 {
        let a = Double(i) * 0.71 + 0.3
        let r0 = 0.10 + Double(r01()) * 0.10, r1 = 0.32 + Double(r01()) * 0.16
        for k in 0..<1400 {
            let t = Double(k) / 1400
            let rr = r0 + (r1 - r0) * t
            let x = 0.5 + cos(a) * rr, y = 0.5 + sin(a) * rr
            let px = Int(x * Double(W)), py = Int(y * Double(H))
            if px < 1 || py < 1 || px >= W - 1 || py >= H - 1 { continue }
            let fade = Float(sin(t * .pi))
            for (dx, dy, w) in [(0, 0, Float(1)), (1, 0, 0.35), (0, 1, 0.35), (-1, 0, 0.35), (0, -1, 0.35)] {
                let j = ((py + dy) * W + px + dx) * 4
                buf[j] += 0.85 * fade * w * (1 - buf[j + 3]); buf[j + 1] += 1.0 * fade * w * (1 - buf[j + 3]); buf[j + 2] += 0.95 * fade * w * (1 - buf[j + 3])
            }
        }
    }
    addGlow(&buf, W, H, 9, [0.30, 1.0, 0.80], 1.0)
    addGlow(&buf, W, H, 4, [0.55, 1.0, 0.90], 0.6, fromColour: true)
    save(buf, W, H, "spikes")
}

// ---------------------------------------------------------------- heroes: product shots, tilted, hard shadow down-right
func solidTex(_ W: Int, _ H: Int, _ draw: (CGContext) -> Void) -> CGImage {
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    draw(ctx)
    return ctx.makeImage()!
}

func crinkle() -> CGImage {
    // a normal map of cling-film crinkles: random creases
    let W = 512
    return solidTex(W, W) { ctx in
        ctx.setFillColor(NSColor(red: 0.5, green: 0.5, blue: 1, alpha: 1).cgColor)
        ctx.fill(CGRect(x: 0, y: 0, width: W, height: W))
        var rnd: UInt64 = 99
        func r() -> CGFloat { rnd = rnd &* 6364136223846793005 &+ 1442695040888963407; return CGFloat((rnd >> 33) % 10000) / 10000 }
        for _ in 0..<260 {
            let x = r() * CGFloat(W), y = r() * CGFloat(W), a = r() * .pi, l = 20 + r() * 120
            let nx = 0.5 + cos(a + .pi / 2) * 0.35, ny = 0.5 + sin(a + .pi / 2) * 0.35
            ctx.setStrokeColor(NSColor(red: nx, green: ny, blue: 0.85, alpha: 0.7).cgColor)
            ctx.setLineWidth(1 + r() * 3)
            ctx.move(to: CGPoint(x: x, y: y)); ctx.addLine(to: CGPoint(x: x + cos(a) * l, y: y + sin(a) * l)); ctx.strokePath()
        }
    }
}

func barcode() -> CGImage {
    solidTex(400, 220) { ctx in
        ctx.setFillColor(NSColor.white.cgColor); ctx.fill(CGRect(x: 0, y: 0, width: 400, height: 220))
        ctx.setFillColor(NSColor.black.cgColor)
        var x: CGFloat = 30
        var rnd: UInt64 = 5
        while x < 370 {
            rnd = rnd &* 6364136223846793005 &+ 1442695040888963407
            let w = CGFloat(2 + (rnd >> 40) % 7)
            ctx.fill(CGRect(x: x, y: 40, width: w, height: 150))
            x += w + CGFloat(3 + (rnd >> 50) % 6)
        }
    }
}

func limeSticker() -> CGImage {
    solidTex(256, 256) { ctx in
        ctx.setFillColor(LIME.cgColor); ctx.fill(CGRect(x: 0, y: 0, width: 256, height: 256))
        // a starburst of darker lime and a ring: a price-sticker look with no words
        ctx.setFillColor(rgb(0xA8C81E).cgColor)
        for i in 0..<16 {
            let a = CGFloat(i) / 16 * 2 * .pi
            ctx.move(to: CGPoint(x: 128, y: 128))
            ctx.addLine(to: CGPoint(x: 128 + cos(a) * 130, y: 128 + sin(a) * 130))
            ctx.addLine(to: CGPoint(x: 128 + cos(a + 0.18) * 130, y: 128 + sin(a + 0.18) * 130))
            ctx.closePath(); ctx.fillPath()
        }
        ctx.setStrokeColor(rgb(0x2A3A08).cgColor); ctx.setLineWidth(10)
        ctx.strokeEllipse(in: CGRect(x: 40, y: 40, width: 176, height: 176))
        ctx.setFillColor(rgb(0x2A3A08).cgColor)
        ctx.fillEllipse(in: CGRect(x: 104, y: 104, width: 48, height: 48))
    }
}

// a decal laid on the film: a thin bent plane at direction (lat, lon) on a sphere of radius r
func decal(_ img: CGImage, _ w: CGFloat, _ h: CGFloat, _ r: CGFloat, lat: CGFloat, lon: CGFloat, spin: CGFloat) -> SCNNode {
    let pl = SCNPlane(width: w, height: h)
    let m = SCNMaterial(); m.lightingModel = .physicallyBased; m.diffuse.contents = img; m.roughness.contents = 0.35; m.metalness.contents = 0.0
    m.isDoubleSided = true
    pl.materials = [m]
    let n = SCNNode(geometry: pl)
    n.position = SCNVector3(0, 0, r)
    n.eulerAngles = SCNVector3(0, 0, spin)
    let hold = SCNNode(); hold.addChildNode(n)
    hold.eulerAngles = SCNVector3(-lat, lon, 0)
    return hold
}

func sliotar() -> SCNNode {
    let g = SCNNode()
    let leather = pbr(rgb(0xEDE3CF), metal: 0.0, rough: 0.62)
    let ball = SCNNode(geometry: SCNSphere(radius: 1.0)); ball.geometry!.materials = [leather]
    (ball.geometry as! SCNSphere).segmentCount = 96
    g.addChildNode(ball)
    // the raised rim round the ball, and its stitches
    let rim = SCNNode(geometry: SCNTorus(ringRadius: 0.99, pipeRadius: 0.07)); rim.geometry!.materials = [pbr(rgb(0xE4D6BC), metal: 0, rough: 0.55)]
    rim.eulerAngles = SCNVector3(0.35, 0, 0.5)
    let st = pbr(rgb(0x7A1E22), metal: 0, rough: 0.5)
    for i in 0..<64 {
        let a = CGFloat(i) / 64 * 2 * .pi
        let c = SCNNode(geometry: SCNCapsule(capRadius: 0.018, height: 0.11)); c.geometry!.materials = [st]
        c.position = SCNVector3(cos(a) * 1.04, 0.0, sin(a) * 1.04)
        c.eulerAngles = SCNVector3(0, -a, 0.0)
        rim.addChildNode(c)
    }
    rim.geometry = SCNTorus(ringRadius: 0.99, pipeRadius: 0.07); rim.geometry!.materials = [pbr(rgb(0xE4D6BC), metal: 0, rough: 0.55)]
    // the torus lies in xz; turn the stitches' ring to match it
    g.addChildNode(rim)
    // the cling film: a slightly larger, clear, crinkled skin, and its twist
    let film = pbr(NSColor(white: 1, alpha: 0.10), metal: 0.0, rough: 0.05)
    film.transparency = 0.12
    film.normal.contents = crinkle()
    film.normal.intensity = 0.9
    film.transparencyMode = .dualLayer
    film.blendMode = .alpha
    film.writesToDepthBuffer = false
    let wisp = pbr(NSColor(white: 0.92, alpha: 1), metal: 0.0, rough: 0.15)
    wisp.transparency = 0.45
    wisp.normal.contents = crinkle()
    wisp.blendMode = .alpha
    wisp.writesToDepthBuffer = false
    let skin = SCNNode(geometry: SCNSphere(radius: 1.09)); skin.geometry!.materials = [film]
    skin.scale = SCNVector3(1.0, 1.04, 1.0)
    g.addChildNode(skin)
    let twist = SCNNode(geometry: SCNCone(topRadius: 0.05, bottomRadius: 0.30, height: 0.40)); twist.geometry!.materials = [wisp]
    twist.position = SCNVector3(0, 1.17, 0)
    twist.eulerAngles = SCNVector3(0, 0, 0.25)
    g.addChildNode(twist)
    let tuft = SCNNode(geometry: SCNCone(topRadius: 0.26, bottomRadius: 0.04, height: 0.30)); tuft.geometry!.materials = [wisp]
    tuft.position = SCNVector3(-0.06, 1.48, 0)
    tuft.eulerAngles = SCNVector3(0.2, 0, 0.35)
    g.addChildNode(tuft)
    // the barcode on the film and the lime sticker
    g.addChildNode(decal(barcode(), 0.78, 0.43, 1.10, lat: -0.35, lon: 0.55, spin: 0.25))
    g.addChildNode(decal(limeSticker(), 0.52, 0.52, 1.11, lat: 0.30, lon: -0.40, spin: 0))
    return g
}

func orangeCan() -> SCNNode {
    let g = SCNNode()
    let body = SCNCylinder(radius: 0.66, height: 2.2); body.radialSegmentCount = 96
    let label = solidTex(1024, 512) { ctx in
        ctx.setFillColor(rgb(0xFF7A1A).cgColor); ctx.fill(CGRect(x: 0, y: 0, width: 1024, height: 512))
        ctx.setFillColor(rgb(0xFFD23A).cgColor); ctx.fill(CGRect(x: 0, y: 300, width: 1024, height: 40))
        ctx.setFillColor(LIME.cgColor); ctx.fill(CGRect(x: 0, y: 150, width: 1024, height: 22))
        ctx.setFillColor(rgb(0xFFF4E0).cgColor)
        for i in 0..<6 { ctx.fillEllipse(in: CGRect(x: 60 + i * 170, y: 200, width: 80, height: 80)) }
    }
    let side = pbr(label, metal: 0.35, rough: 0.28)
    let top = pbr(rgb(0xC9CCD2), metal: 1.0, rough: 0.22)
    body.materials = [side, top, top]
    g.addChildNode(SCNNode(geometry: body))
    let tab = SCNNode(geometry: SCNBox(width: 0.3, height: 0.02, length: 0.18, chamferRadius: 0.05)); tab.geometry!.materials = [top]
    tab.position = SCNVector3(0.1, 1.11, 0.15)
    g.addChildNode(tab)
    return g
}

func renderHero(_ name: String, _ obj: SCNNode, scale: CGFloat) {
    let W = 1024, H = 1024
    let s = newScene()
    let hold = SCNNode(); hold.addChildNode(obj)
    obj.scale = SCNVector3(scale, scale, scale)
    hold.eulerAngles = SCNVector3(0.42, -0.55, -0.22)        // tilted, product shot from a little above
    s.rootNode.addChildNode(hold)
    let cam = camera(s, SCNVector3(0, 0.1, 10.5), SCNVector3(0.25, -0.22, 0), fov: 26)
    light(s, .directional, rgb(0xFFF6EC), 1300, SCNVector3(-6, 8, 7))
    light(s, .directional, rgb(0x7FFFE0), 450, SCNVector3(8, -3, 4))
    light(s, .directional, rgb(0xFFB0E8), 350, SCNVector3(2, -8, -6))
    light(s, .ambient, rgb(0x9C80A0), 220, SCNVector3(0, 0, 0))
    var buf = render(s, cam, W, H)
    // the hard shadow: the silhouette thrown down and right onto the ground, squashed a little, darkest at the contact
    var a = [Float](repeating: 0, count: W * H)
    for i in 0..<(W * H) { a[i] = buf[i * 4 + 3] }
    let dx = 0.085, dy = 0.075, sq = 0.92
    for y in 0..<H {
        for x in 0..<W {
            let i = y * W + x
            let ox = Int((Double(x) - dx * Double(W) - 0.5 * Double(W)) / 1.0 + 0.5 * Double(W))
            let oy = Int((Double(y) - dy * Double(H) - 0.5 * Double(H)) / sq + 0.5 * Double(H))
            if ox < 0 || oy < 0 || ox >= W || oy >= H { continue }
            let sh = a[oy * W + ox] * 0.62
            let ao = buf[i * 4 + 3]
            buf[i * 4 + 3] = ao + sh * (1 - ao)
        }
    }
    // centred on its own bounds (object and shadow), so every hero sits the same in its cell
    var x0 = W, x1 = 0, y0 = H, y1 = 0
    for y in 0..<H { for x in 0..<W where buf[(y * W + x) * 4 + 3] > 0.02 { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y) } }
    let sx = W / 2 - (x0 + x1) / 2, sy = H / 2 - (y0 + y1) / 2
    var moved = [Float](repeating: 0, count: W * H * 4)
    for y in 0..<H { for x in 0..<W {
        let fx = x - sx, fy = y - sy
        if fx < 0 || fy < 0 || fx >= W || fy >= H { continue }
        for c in 0..<4 { moved[(y * W + x) * 4 + c] = buf[(fy * W + fx) * 4 + c] }
    } }
    save(moved, W, H, "hero_" + name)
}

// ---------------------------------------------------------------- the stucco: periodic value noise, lit relief
func renderStucco() {
    let W = 1024, H = 1024
    func hsh(_ x: Int, _ y: Int, _ s: Int) -> Float {
        var h = UInt32(truncatingIfNeeded: x &* 374761393 &+ y &* 668265263 &+ s &* 1442695041)
        h = (h ^ (h >> 13)) &* 1274126177
        return Float(h & 0xFFFF) / 65535
    }
    func vnoise(_ u: Float, _ v: Float, _ per: Int, _ s: Int) -> Float {
        let x = u * Float(per), y = v * Float(per)
        let xi = Int(floor(x)), yi = Int(floor(y))
        let fx = x - floor(x), fy = y - floor(y)
        let sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy)
        func g(_ i: Int, _ j: Int) -> Float { hsh(((i % per) + per) % per, ((j % per) + per) % per, s) }
        let a = g(xi, yi) + (g(xi + 1, yi) - g(xi, yi)) * sx
        let b = g(xi, yi + 1) + (g(xi + 1, yi + 1) - g(xi, yi + 1)) * sx
        return a + (b - a) * sy
    }
    var h = [Float](repeating: 0, count: W * H)
    for y in 0..<H { for x in 0..<W {
        let u = Float(x) / Float(W), v = Float(y) / Float(H)
        var n: Float = 0, amp: Float = 1, per = 16
        for o in 0..<6 { n += vnoise(u, v, per, o) * amp; amp *= 0.62; per *= 2 }
        // trowel swirls: a ridged larger noise
        let r = 1 - abs(vnoise(u, v, 8, 11) * 2 - 1)
        h[y * W + x] = n * 0.55 + pow(r, 6) * 0.25
    } }
    var buf = [Float](repeating: 0, count: W * H * 4)
    for y in 0..<H { for x in 0..<W {
        let i = y * W + x
        let hx = h[y * W + (x + 1) % W] - h[y * W + (x - 1 + W) % W]
        let hy = h[((y + 1) % H) * W + x] - h[((y - 1 + H) % H) * W + x]
        let lit = 0.55 + (-hx * 0.7 + hy * 0.7) * 9.0
        let grit = hsh(x, y, 77) > 0.985 ? Float(1) : 0
        buf[i * 4] = max(0, min(1, lit))
        buf[i * 4 + 1] = max(0, min(1, h[i] / 1.5))
        buf[i * 4 + 2] = grit
        buf[i * 4 + 3] = 1
    } }
    save(buf, W, H, "stucco")
}

// ---------------------------------------------------------------- run
if JOB == "all" || JOB == "spikes" { renderSpikes() }
if JOB == "all" || JOB == "stucco" { renderStucco() }
if JOB == "all" || JOB == "hero" {
    renderHero("sliotar", sliotar(), scale: 1.0)
    renderHero("can", orangeCan(), scale: 0.95)
}
if JOB == "all" || JOB == "words" {
    // the words: the rest of the arguments, one slogan each
    for (k, w) in args.dropFirst(3).enumerated() { renderWord(k, w) }
}
