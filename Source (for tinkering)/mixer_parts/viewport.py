"""Mixer source: the view out of a starship's side window at warp (3 Dec 2026, Benji: "I want TNG style stars. I want
amazing weird shapes flying past the viewport. geometric configurations.").

  SOURCES
    viewport   The style of it only: no ship, no panels, nothing from the show. The stars are stretched into streaks
               sliding PAST the window, sideways, in four depths (the near ones long and fast, the far ones short and
               slow), fanning a little from a vanishing point off the side of the screen; white-blue and gold heads with
               tinted tails, over deep violet, blue and teal gas (never white dots on black: the room will be lit).
               Through the window, geometry flies past from far to near, turning as it goes:
                 - a big near shape every other bar (about a quarter to a third of the frame wide) and smaller ones
                   between, so a new one comes in on every bar; near ones cross in two bars, the middle ones in four
                 - a FORMATION of one light shape (six of them in a ring, a helix, a grid, a spiral arm, a triangular
                   prism, an octahedron's corners, two linked rings; five in a chevron) that snaps together on bar 1 of
                   the phrase, drifts across with the phrase, tilts to a new attitude every four bars and scatters on
                   the phrase's last two beats
               The shapes change family every phrase (and on each drop): 0 the Platonic and Archimedean solids,
               1 Kepler's star polyhedra and his nested solids (Mysterium Cosmographicum), 2 the 4D polytopes turning
               in 4D (tesseract, 16-cell, 24-cell), 3 torus knots and Hopf tori, 4 impossible objects (a tribar and a
               four-bar that only close from one angle, so they break and re-form as they pass), 5 fractal
               megastructures (the Menger sponge, the Sierpinski tetrahedron), 6 crystal lattices and geodesic shells.
               kick: the streaks lengthen and the warp lurches on; snare: the near shapes turn a sharp quarter-turn
               (every fourth snare the formation flips over); hats: stars glint and edges sparkle; energy: the streaks
               shorten in a breakdown; drop: you drop out of warp (the streaks shrink to points over 0.3 s), the new
               formation gathers right there, big, then you jump back in (1.1-1.6 s after the drop).
    viewportlite  the same window with the streaks and the formation only, no big shapes passing: about half the GPU
               time, for combinations tight on the cost budget (viewport costs about what tesseract does)

HOW IT IS DRAWN (for cost: the budget is 9.0 a combination, and tesseract and gimbal are the heaviest parts). Nothing is
raymarched. A shape is its vertices, turned (3D by a quaternion: org_qrand / org_qrot from originals.py; 4D
by the tesseract's four plane turns, pic_t4r from pictures.py) and projected, and its edges drawn as glowing lines
(distance to a segment in 2D). Every shape made of edges or rings is a row of numbers in the geometry sheet,
textures/bc_vpgeo.png (256 x 32, read point by point; made by ../viewport_geo.py, which lists the rows and checks the
edge sets), so the shader has one loop for edges and one for rings, whatever the shape; the icosahedron, the
dodecahedron and both stellated dodecahedra are the same corners joined two ways. Rings (Hopf fibres, great circles,
Kepler's spheres) are ellipses: the pixel is taken into the circle's plane and the distance scaled back by the
gradient. The Menger sponge, the Sierpinski tetrahedron and the impossible beams are faces, in code. Each pixel draws at
most five shapes (two formation members, two middle and one near), each only inside its bounding circle, the sheet's
edges stored outside in so a loop stops at the first that cannot reach the pixel, and an edge's costly part only near
it; most pixels draw none. The formations use the light shapes (at most 24 edges); 60-edge icosidodecahedra only pass in the
middle distance, 96-edge 24-cells only near (smaller, they run together). Anything the same for every pixel is kept cheap (the formation's
tilt is two eased angles, not slerped quaternions: those cost a millisecond a frame, worked out at every pixel).
COMPILE TIME: see "the multiplications" at the end of this file (every `*` here becomes mul() where a side is a
scalar: with projectM's translated multiplications the first frame took 7-20 s, now about 1 s).

THE PART CONTRACT (mixer.py) holds, with the lit room's exception the brief asked for (as the space sources): the gas fills
the frame in deep, saturated colour (cheap in brightness), not black. The kick, snare and hats move small things (streak
lengths, a turn, glints); the whole picture's brightness changes only slowly (the drop's stop and restart are ramps of
0.3 and 0.5 s, the shapes come and go off the screen's edges or fade over beats). Beat clock (bt_*): only in our app.
"""
from mixer import _indent

PHI = "1.618034"

NEEDS = {
    # vp_ring: a circle (centre C, axes U and V: its radius) in camera space drawn into q: float3(distance, depth, -).
    # The pixel is taken into the circle's own plane (2x2 inverse) and the distance scaled back by the gradient; the
    # second bound keeps an edge-on circle from becoming an endless line
    "vp_geo": """float3 vp_ring(float2 q, float3 C, float3 U, float3 V, float pk)
{
    float w = 1.0 / (1.0 + C.z * pk);
    float2 e = q - C.xy * w;
    float2 a = U.xy * w;
    float2 b = V.xy * w;
    float det = a.x * b.y - a.y * b.x;
    det = det < 0.0 ? min(det, -0.0004) : max(det, 0.0004);
    float x = (b.y * e.x - b.x * e.y) / det;
    float y = (a.x * e.y - a.y * e.x) / det;
    float rr = max(length(float2(x, y)), 0.0001);
    float2 gr = float2(b.y * x - a.y * y, a.x * y - b.x * x) / (det * rr);
    float d = max(abs(rr - 1.0) / max(length(gr), 0.0001), length(e) - sqrt(dot(a, a) + dot(b, b)));
    return float3(d, C.z + (U.z * x + V.z * y) / rr, rr);
}
float4 vp_qmul(float4 a, float4 b)
{
    return float4(a.w * b.xyz + b.w * a.xyz + cross(a.xyz, b.xyz), a.w * b.w - dot(a.xyz, b.xyz));
}
""",
    # vp_shape: one shape of kind k drawn into q (object units: the shape's radius is about 1): float4(light, fill),
    # premultiplied. The edges and rings come from the geometry sheet (bc_vpgeo.png, made by viewport_geo.py: row k, its
    # kinds listed there), so the shader has one loop for edges and one for rings, whatever the shape (written as
    # formulas, one block a shape, the shader was four times the size). Only the faces are code: the impossible beams
    # (17, 18), the Menger sponge (19), the Sierpinski tetrahedron (20). X, Y, Z: the shape's axes in camera space (x right,
    # y down, z away); an4: its turn in 4D (the tesseract's pic_t4r); pk: perspective; ew: line width; cA, cB: its inks.
    # Edges: core and glow, the back ones dimmer, a few flaring on each hat; knots keep only the nearest strand (the front
    # one wins a crossing: an over-and-under knot); the edges and rings are stored outside in, so the loops stop at the
    # first that cannot reach the pixel. iz is 0, read from q9 so the driver cannot unroll the loops.
    "vp_shape": """sampler sampler_pc_bc_vpgeo;
float4 vp_shape(float2 q, float k, float3 X, float3 Y, float3 Z, float4 an4, float pk, float ew, float3 cA, float3 cB)
{
    int iz = int(min(q9, 0.0));
    float4 o = float4(0.0, 0.0, 0.0, 0.0);
    float rv = (k + 0.5) / 32.0;
    float4 fl = tex2D(sampler_pc_bc_vpgeo, float2(254.5 / 256.0, rv));
    float4 nn = tex2D(sampler_pc_bc_vpgeo, float2(255.5 / 256.0, rv)) * 255.0;
    float md = floor(fl.x * 3.984 + 0.5);
    float kb = fl.y * 2.5 - 1.25;
    float f4 = step(0.5, fl.z);
    float mm = step(0.5, fl.w);
    cA *= kb;
    cB *= kb;
    float4 A0 = float4(1.0, 0.0, 0.0, 0.0);
    float4 A1 = float4(0.0, 1.0, 0.0, 0.0);
    float4 A2 = float4(0.0, 0.0, 1.0, 0.0);
    float4 A3 = float4(0.0, 0.0, 0.0, 1.0);
    if (f4 > 0.5)
    {
        A0 = pic_t4r(A0, an4);
        A1 = pic_t4r(A1, an4);
        A2 = pic_t4r(A2, an4);
        A3 = pic_t4r(A3, an4);
    }
    float3 M0 = X * A0.x + Y * A0.y + Z * A0.z;
    float3 M1 = X * A1.x + Y * A1.y + Z * A1.z;
    float3 M2 = X * A2.x + Y * A2.y + Z * A2.z;
    float3 M3 = X * A3.x + Y * A3.y + Z * A3.z;
    float4 MW = float4(A0.w, A1.w, A2.w, A3.w) * f4;
    float qr = length(q);
    float gl = ew * 5.5;
    float pr = 1.0 + 1.4 * pk;
    float4 h4 = float4(1.25, 1.25, 1.25, 1.25);
    float bs = 9.0;
    float3 bl = float3(0.0, 0.0, 0.0);
    float fe = 0.0;
    for (int e = 0; e < 96 + iz; e++)
    {
        if (fe > nn.x - 0.5)
        {
            break;
        }
        float4 a4 = tex2D(sampler_pc_bc_vpgeo, float2((fe * 2.0 + 0.5) / 256.0, rv)) * 2.5 - h4;
        float4 b4 = tex2D(sampler_pc_bc_vpgeo, float2((fe * 2.0 + 1.5) / 256.0, rv)) * 2.5 - h4;
        float4 xa = float4(a4.xyz, a4.w * f4);
        float4 xb = float4(b4.xyz, b4.w * f4);
        if (max(length(xa), length(xb)) * pr + gl < qr)
        {
            break;
        }
        float3 pa = (M0 * xa.x + M1 * xa.y + M2 * xa.z + M3 * xa.w) / (1.0 + f4 * (0.444 - 0.444 * dot(MW, xa)));
        float3 pb = (M0 * xb.x + M1 * xb.y + M2 * xb.z + M3 * xb.w) / (1.0 + f4 * (0.444 - 0.444 * dot(MW, xb)));
        float2 p2 = pa.xy / (1.0 + pa.z * pk);
        float2 ba = pb.xy / (1.0 + pb.z * pk) - p2;
        float2 qa = q - p2;
        float2 qm = qa - ba * 0.5;
        float bb = length(ba) * 0.5 + max(gl, 0.26);
        if (dot(qm, qm) < bb * bb)
        {
            float h = saturate(dot(qa, ba) / max(dot(ba, ba), 0.000001));
            float d = length(qa - ba * h);
            float z = pa.z + (pb.z - pa.z) * h;
            float4 dv = abs(xb - xa);
            float3 e4 = dv.x >= max(dv.y, max(dv.z, dv.w)) ? float3(0.15, 0.85, 1.0) : (dv.y >= max(dv.z, dv.w) ? float3(1.0, 0.25, 0.70) : (dv.z >= dv.w ? float3(1.0, 0.80, 0.20) : float3(0.62, 0.55, 1.0)));
            float3 ec = lerp(lerp(lerp(cA, cB, saturate(a4.w)), e4 * kb, step(0.5, md)), bc_hsv(a4.w + an4.w * 0.05, 0.75, kb), step(1.5, md));
            float sk = 1.0;
            if (q21 > 0.05)
            {
                sk = 1.0 + 1.8 * q21 * step(0.82, frac(dot(a4 + b4, float4(3.1, 7.7, 5.3, 2.9)) * 9.1 + q28 * 0.618));
            }
            float g = saturate(1.0 - d / gl);
            float3 lt = ec * lerp(b4.w, 1.0, f4) * (smoothstep(ew, ew * 0.3, d) * sk + 0.28 * g * g) * max(0.62 - 0.38 * z, 0.18);
            o.rgb += lt * (1.0 - mm);
            o.a += saturate(1.0 - d * 4.0) * 0.08;
            float sc = d + ew * 1.2 * (z + 1.0);
            if (sc < bs)
            {
                bs = sc;
                bl = lt;
            }
        }
        fe += 1.0;
    }
    o.rgb += bl * mm;
    float fr = 0.0;
    for (int r = 0; r < 16 + iz; r++)
    {
        if (fr > nn.y - 0.5)
        {
            break;
        }
        float tx = (nn.x * 2.0 + fr * 3.0 + 0.5) / 256.0;
        float4 c4 = tex2D(sampler_pc_bc_vpgeo, float2(tx, rv)) * 2.5 - h4;
        float4 u4 = tex2D(sampler_pc_bc_vpgeo, float2(tx + 0.00390625, rv)) * 2.5 - h4;
        float4 v4 = tex2D(sampler_pc_bc_vpgeo, float2(tx + 0.0078125, rv)) * 2.5 - h4;
        if ((length(c4.xyz) + max(length(u4.xyz), length(v4.xyz))) * pr + gl < qr)
        {
            break;
        }
        float3 dz = vp_ring(q, X * c4.x + Y * c4.y + Z * c4.z, X * u4.x + Y * u4.y + Z * u4.z, X * v4.x + Y * v4.y + Z * v4.z, pk);
        float3 ec = lerp(lerp(cA, cB, saturate(c4.w)), bc_hsv(c4.w + an4.w * 0.05, 0.80, kb), step(1.5, md));
        float g = saturate(1.0 - dz.x / gl);
        o.rgb += ec * u4.w * (smoothstep(ew, ew * 0.3, dz.x) + 0.28 * g * g) * max(0.62 - 0.38 * dz.y, 0.18);
        o.a += saturate(1.0 - dz.x * 2.5) * 0.06;
        fr += 1.0;
    }
    if (k > 16.5 && k < 18.5)
    {
        float four = step(17.5, k);
        float hw = 0.13;
        float nb = 3.0 + four;
        float3 S0 = four > 0.5 ? X * -1.0667 + Y * -0.4667 + Z * -0.0667 : X * -1.25 + Y * -0.75 + Z * -0.25;
        float3 S = S0;
        float fp = 0.0;
        for (int bi = 0; bi < 5 + iz; bi++)
        {
            if (fp > nb + 0.5)
            {
                break;
            }
            float fb = fp > nb - 0.5 ? 0.0 : fp;
            S = fp > nb - 0.5 ? S0 : S;
            float3 D = fb < 0.5 ? X : (fb < 1.5 ? Y : (fb < 2.5 ? Z * (1.0 - four) - X * four : Z));
            float3 E1 = fb > 0.5 && fb < 1.5 ? Z : (fb > 1.5 && (four < 0.5 || fb > 2.5) ? X : Y);
            float3 E2 = fb > 0.5 && fb < 1.5 ? X : (fb > 1.5 && (four < 0.5 || fb > 2.5) ? Y : Z);
            float bl2 = four > 0.5 ? (fb < 0.5 ? 1.6 : 0.8) : 1.5;
            float a0 = fp < 0.5 ? 0.5 * bl2 : -hw;
            float a1 = fp > nb - 0.5 ? 0.5 * bl2 : bl2 + hw;
            float3 ec = lerp(cA, cB, fb * 0.33);
            float4 pc = float4(0.0, 0.0, 0.0, 0.0);
            float fs = 0.0;
            for (int f = 0; f < 2 + iz; f++)
            {
                float3 E = fs < 0.5 ? E1 : E2;
                float3 Oe = fs < 0.5 ? E2 : E1;
                float3 n = E * (E.z > 0.0 ? -1.0 : 1.0);
                float2 Dh = D.xy * ((a1 - a0) * 0.5);
                float2 Oh = Oe.xy * hw;
                float2 w2 = q - (S.xy + D.xy * ((a0 + a1) * 0.5) + n.xy * hw);
                float det = Dh.x * Oh.y - Dh.y * Oh.x;
                det = det < 0.0 ? min(det, -0.0005) : max(det, 0.0005);
                float fu = (Oh.y * w2.x - Oh.x * w2.y) / det;
                float fv = (Dh.x * w2.y - Dh.y * w2.x) / det;
                float inf = step(max(abs(fu), abs(fv)), 1.0);
                float lt = saturate(dot(n, float3(-0.45, -0.75, -0.48)));
                float rim = min((1.0 - abs(fu)) * length(Dh), (1.0 - abs(fv)) * length(Oh));
                pc.rgb = lerp(pc.rgb, lerp(cB * 0.18, ec * 0.78, lt * lt) + ec * smoothstep(ew, ew * 0.3, rim), inf * 0.92);
                pc.a = lerp(pc.a, 1.0, inf * 0.92);
                fs += 1.0;
            }
            o.rgb = o.rgb * (1.0 - pc.a) + pc.rgb;
            o.a = o.a + pc.a * (1.0 - o.a);
            S = S + D * bl2;
            fp += 1.0;
        }
    }
    else if (abs(k - 19.0) < 0.5)
    {
        float3 P = X * 0.57735;
        float3 Q = Y * 0.57735;
        float3 R = Z * 0.57735;
        for (int g = 0; g < 3 + iz; g++)
        {
            float2 w2 = q - P.xy * (P.z > 0.0 ? -1.0 : 1.0);
            float det = Q.x * R.y - Q.y * R.x;
            det = det < 0.0 ? min(det, -0.002) : max(det, 0.002);
            float fu = (R.y * w2.x - R.x * w2.y) / det;
            float fv = (Q.x * w2.y - Q.y * w2.x) / det;
            if (max(abs(fu), abs(fv)) < 1.0)
            {
                float2 f = float2(fu, fv) * 0.5 + float2(0.5, 0.5);
                float rim = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
                float hole = 0.0;
                float sz = 1.0;
                for (int l = 0; l < 3 + iz; l++)
                {
                    f = f * 3.0;
                    float2 ci = floor(f);
                    f = f - ci;
                    sz = sz / 3.0;
                    float cm = step(abs(ci.x - 1.0), 0.1) * step(abs(ci.y - 1.0), 0.1) * (1.0 - hole);
                    rim = lerp(rim, min(rim, min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)) * sz), cm);
                    hole = max(hole, cm);
                }
                float sh = saturate(abs(P.z) * 1.732);
                float al = lerp(0.62, 0.10, hole);
                o.rgb += lerp(cB * 0.22, cA * 0.55, sh) * al + cA * smoothstep(ew * 0.6, ew * 0.18, rim) * (0.55 + 0.45 * sh);
                o.a += al;
            }
            float3 T = P;
            P = Q;
            Q = R;
            R = T;
        }
    }
    else if (abs(k - 20.0) < 0.5)
    {
        float3 T0 = (X + Y + Z) * 0.57735;
        float3 T1 = (X - Y - Z) * 0.57735;
        float3 T2 = (Y - X - Z) * 0.57735;
        float3 T3 = (Z - X - Y) * 0.57735;
        for (int i = 0; i < 4 + iz; i++)
        {
            if (T0.z > 0.0)
            {
                float2 v0 = T2.xy - T1.xy;
                float2 v1 = T3.xy - T1.xy;
                float2 v2 = q - T1.xy;
                float den = v0.x * v1.y - v1.x * v0.y;
                den = den < 0.0 ? min(den, -0.002) : max(den, 0.002);
                float l1 = (v2.x * v1.y - v1.x * v2.y) / den;
                float l2 = (v0.x * v2.y - v2.x * v0.y) / den;
                float3 bb = float3(1.0 - l1 - l2, l1, l2);
                if (min(bb.x, min(bb.y, bb.z)) > 0.0)
                {
                    float rim = min(bb.x, min(bb.y, bb.z));
                    float hole = 0.0;
                    float sz = 1.0;
                    for (int l = 0; l < 4 + iz; l++)
                    {
                        float3 big = step(float3(0.5, 0.5, 0.5), bb);
                        float none = (1.0 - hole) * step(big.x + big.y + big.z, 0.5);
                        rim = lerp(rim, min(rim, (0.5 - max(bb.x, max(bb.y, bb.z))) * sz), none);
                        hole = max(hole, none);
                        bb = bb * 2.0 - big;
                        sz = sz * 0.5;
                    }
                    float sh = saturate(T0.z * 1.732);
                    float al = lerp(0.62, 0.10, hole);
                    o.rgb += lerp(cB * 0.22, cA * 0.55, sh) * al + cA * smoothstep(ew * 0.75, ew * 0.22, rim) * (0.55 + 0.45 * sh);
                    o.a += al;
                }
            }
            float3 T = T0;
            T0 = T1;
            T1 = T2;
            T2 = T3;
            T3 = T;
        }
    }
    else
    {
        o.a = min(o.a, 0.45);
        o.rgb += (cB * 0.10 + cA * 0.04) * o.a;
    }
    return o;
}
""",
    # the formations: vp_slot(i, cfg) the place of member i (about -1..1), vp_count(cfg) how many there are:
    # 0 a ring of six, 1 a helix of six, 2 a grid of three by two, 3 a spiral arm, 4 a triangular prism,
    # 5 the six corners of an octahedron, 6 two linked rings of three, 7 a chevron of five
    "vp_form": """float3 vp_slot(float i, float cfg)
{
    float3 p = float3(0.0, 0.0, 0.0);
    if (cfg < 0.5)
    {
        p = float3(cos(i * 1.0471976), sin(i * 1.0471976), 0.0) * 0.9;
    }
    else if (cfg < 1.5)
    {
        p = float3((i * 0.2 - 0.5) * 2.0, 0.5 * cos(i * 1.4), 0.5 * sin(i * 1.4));
    }
    else if (cfg < 2.5)
    {
        p = float3((i - 3.0 * floor(i / 3.0) - 1.0) * 0.72, (floor(i / 3.0) - 0.5) * 0.72, 0.0);
    }
    else if (cfg < 3.5)
    {
        float r = 0.28 + i * 0.13;
        p = float3(r * cos(i * 0.95 + 0.4), r * sin(i * 0.95 + 0.4), (i - 2.5) * 0.05);
    }
    else if (cfg < 4.5)
    {
        float a = (i - 3.0 * floor(i / 3.0)) * 2.0943951 + 0.5;
        p = float3(cos(a) * 0.6, sin(a) * 0.6, step(2.5, i) - 0.5);
    }
    else if (cfg < 5.5)
    {
        float s = step(0.5, frac(i * 0.5)) * 2.0 - 1.0;
        float g = floor(i * 0.5);
        p = (g < 0.5 ? float3(s, 0.0, 0.0) : (g < 1.5 ? float3(0.0, s, 0.0) : float3(0.0, 0.0, s))) * 0.75;
    }
    else if (cfg < 6.5)
    {
        float a = (i - 3.0 * step(2.5, i)) * 2.0943951 + 0.3;
        p = i < 2.5 ? float3(-0.28 + 0.5 * cos(a), 0.5 * sin(a), 0.0) : float3(0.28 + 0.5 * cos(a), 0.0, 0.5 * sin(a));
    }
    else
    {
        float j = floor((i + 1.0) * 0.5);
        p = float3(0.5 - j * 0.42, (step(0.5, frac(i * 0.5)) * 2.0 - 1.0) * j * 0.34, -j * 0.05);
    }
    return p;
}
float vp_count(float cfg)
{
    return cfg > 6.5 ? 5.0 : 6.0;
}
float vp_kind(float fam, float h, float big)
{
    float k = 0.0;
    float i = floor(h * (big > 0.5 ? 4.0 : 3.0));
    if (fam < 0.5)
    {
        k = big < 0.5 ? (i < 0.5 ? 0.0 : (i < 1.5 ? 2.0 : 3.0)) : (i < 0.5 ? 6.0 : (i < 1.5 ? 4.0 : (i < 2.5 ? (big > 1.5 ? 13.0 : 14.0) : 1.0)));
    }
    else if (fam < 1.5)
    {
        k = big < 0.5 ? 1.0 : (i < 0.5 ? 5.0 : (i < 1.5 ? 7.0 : (i < 2.5 && big > 1.5 ? 22.0 : 1.0)));
    }
    else if (fam < 2.5)
    {
        k = big < 0.5 ? (i < 1.5 ? 25.0 : 9.0) : (i < 0.5 ? 8.0 : (i < 1.5 ? 9.0 : (i < 2.5 ? (big > 1.5 ? 10.0 : 8.0) : 25.0)));
    }
    else if (fam < 3.5)
    {
        k = big < 0.5 ? (i < 1.5 ? 23.0 : 24.0) : (i < 1.5 ? 11.0 : (big > 1.5 ? 15.0 : 16.0));
    }
    else if (fam < 4.5)
    {
        k = big < 0.5 ? 17.0 : (i < 1.5 ? 17.0 : 18.0);
    }
    else if (fam < 5.5)
    {
        k = i < 1.5 ? 20.0 : 19.0;
    }
    else
    {
        k = big < 0.5 ? (i < 0.5 ? 13.0 : 3.0) : (i < 1.5 ? 21.0 : (i < 2.5 ? 12.0 : 13.0));
    }
    return k;
}
float3 vp_ink(float fam, float v)
{
    float3 a = fam < 0.5 ? float3(0.20, 0.90, 1.0) : (fam < 1.5 ? float3(1.0, 0.78, 0.25) : (fam < 2.5 ? float3(0.15, 0.85, 1.0) : (fam < 3.5 ? float3(1.0, 0.35, 0.80) : (fam < 4.5 ? float3(1.0, 0.55, 0.15) : (fam < 5.5 ? float3(0.55, 1.0, 0.30) : float3(0.55, 0.85, 1.0))))));
    float3 b = fam < 0.5 ? float3(1.0, 0.30, 0.80) : (fam < 1.5 ? float3(1.0, 0.30, 0.35) : (fam < 2.5 ? float3(1.0, 0.25, 0.70) : (fam < 3.5 ? float3(0.30, 0.95, 0.80) : (fam < 4.5 ? float3(0.20, 1.0, 0.80) : (fam < 5.5 ? float3(0.72, 0.42, 1.0) : float3(1.0, 0.50, 0.78))))));
    return lerp(a, b, v);
}
""",
    # the warp streaks: one depth of stars in rows fanning out from the vanishing point (an, the angle; lr, the log of
    # the distance from it), each row at its own speed, a star in some cells; a streak is a head with a tail behind it
    # (ln long, in log units: 0 is a point), wv wide in rows. White-blue or gold heads, tails tinted; hats glint a few
    "vp_stars": """float3 vp_warp(float an, float lr, float rows, float cl, float tr, float sd, float ln, float wv, float3 tint)
{
    float gy = an * rows + sd * 3.1;
    float iy = floor(gy);
    float h1 = bc_hash(float2(iy, sd));
    float gx = (lr - tr * (0.75 + 0.5 * h1)) / cl + h1 * 31.0;
    float ix = floor(gx);
    float h2 = bc_hash(float2(ix + sd * 7.0, iy));
    float h3 = frac(h2 * 23.71 + h1 * 3.17);
    float ay = frac(gy) - 0.5 - (h3 - 0.5) * 0.5;
    float ax = (frac(gx) - 0.92) * cl * rows;
    float lr2 = ln * rows * (0.55 + 0.45 * h3);
    float t = saturate(-ax / max(lr2, 0.0001));
    float al = ax > 0.0 ? exp(-ax * ax / (wv * wv)) : max((1.0 - t) * (1.0 - t), exp(-ax * ax / (wv * wv)));
    float v = exp(-ay * ay / (wv * wv)) * al * step(sd < 1.5 ? 0.62 : (sd < 2.5 ? 0.52 : 0.42), h2);
    float3 hc = h3 < 0.45 ? float3(0.80, 0.90, 1.0) : (h3 < 0.75 ? float3(1.0, 1.0, 1.0) : float3(1.0, 0.82, 0.50));
    float tw = 1.0 + 1.4 * q21 * step(0.86, frac(h2 * 91.7 + q28 * 0.618));
    return lerp(hc, tint, t) * v * (0.55 + 0.45 * h3) * tw;
}
float vp_wf(float ts)
{
    return 1.0 - smoothstep(0.0, 0.3, ts) + smoothstep(1.1, 1.6, ts);
}
float vp_lag(float ts)
{
    float x = ts - 1.1;
    return ts < 0.3 ? ts * ts / 0.6 : (ts < 1.1 ? ts - 0.15 : (ts < 1.6 ? 0.95 + x - x * x : 1.2));
}
""",
}
NEED_DEPS = {"vp_shape": ["vp_geo", "pic_hamilton", "hsv"], "vp_stars": ["hash"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= viewport
# The clocks. ts: seconds since the drop (mx_since on q23, which halves every 0.8 s; 80 before the first). wf: the warp's
# speed, 1 at warp, 0 out of it (0.3 s to stop after the drop, stopped until 1.1 s, back at speed by 1.6 s); trv: how
# far the stars have come (the seconds, less what the drops took away: vp_lag is the integral of 1 - wf, 1.2 s a drop,
# so it never jumps), plus a lurch on each kick. hb: bars, counted on from the app's beats and put on the bar lines
# (bt_beats - bt_barpos is the beat this bar began on); phr: phrases the same way. fam: the shape family, a new one each
# phrase and two on from it each drop (0.25 s after the drop, once the shapes have gone). pp: bars into the phrase.
src("viewport", "Viewport", "out of a starship's side window at warp: coloured star streaks sliding past in depths, geometry flying past in formation; a new family each phrase, the drop drops you out of warp",
    "new (space): the side-window warp; Platonic, Archimedean and Kepler solids, Kepler's nested solids, 4D polytopes, knots, Hopf tori, impossible objects, fractals, lattices",
    ["vp_shape", "vp_form", "vp_stars", "org_quat", "mx_since", "mx_kicks", "hash", "rot", "hsv"],
    """int iz = int(min(q9, 0.0));
float dir = step(0.5, frac(q12 * 7.0)) * 2.0 - 1.0;
float ts = mx_since(q23, 0.8664);
float wf = vp_wf(ts);
float trv = q11 - vp_lag(ts) - 1.2 * (q24 - 1.0) + 0.08 * mx_kicks();
float o4 = floor(bt_beats - bt_barpos + 0.5);
float hb = (bt_beats - (o4 - 4.0 * floor(o4 * 0.25))) * 0.25;
float a64 = o4 - 4.0 * bt_bars;
a64 = a64 - 64.0 * floor(a64 / 64.0);
float phr = floor((bt_beats - a64) / 64.0 + 0.001);
float pp = bt_phrasepos;
float fb = phr + 2.0 * (q24 - step(ts, 0.25)) + floor(q12 * 7.0);
float fam = fb - 7.0 * floor(fb / 7.0);
float famp = fb + 6.0 - 7.0 * floor((fb + 6.0) / 7.0);
float2 vpt = float2(-dir * 2.6, -0.02 + 0.05 * sin(q11 * 0.05 + q12 * 9.0));
float2 vd = c - vpt;
float r = length(vd);
float an = atan2(vd.y, vd.x * dir);
float lr = log(r);
float2 gp = float2(lr - trv * 0.006, an);
float n1 = tex2D(sampler_noise_hq, gp * float2(0.45, 0.9) + float2(0.13, q12)).x;
float n2 = tex2D(sampler_noise_hq, gp * float2(0.9, 3.2) + float2(0.71, 0.37)).y;
float gh = q11 * 0.004 + q12;
float3 ga = lerp(float3(0.11, 0.03, 0.27), float3(0.04, 0.05, 0.27), 0.5 + 0.5 * sin(gh * 6.2832));
float3 gb = lerp(float3(0.0, 0.10, 0.17), float3(0.20, 0.02, 0.20), 0.5 + 0.5 * sin(gh * 6.2832 + 2.1));
float3 o = lerp(ga, gb, smoothstep(0.35, 0.75, n1)) * (0.70 + 0.55 * n2);
o += float3(0.16, 0.08, 0.30) * smoothstep(0.55, 0.85, n2 * 0.6 + n1 * 0.4) * 0.5;
float sl = (0.35 + 0.65 * q22) * (1.0 + 0.8 * q1) * (wf + 0.35 * smoothstep(1.1, 1.35, ts) * (1.0 - smoothstep(1.35, 1.9, ts)));
float3 st = vp_warp(an, lr, 230.0, 0.14, trv * 0.07, 1.0, 0.05 * sl, 0.16, float3(0.45, 0.35, 1.0)) * 0.38;
st += vp_warp(an, lr, 110.0, 0.24, trv * 0.15, 2.0, 0.09 * sl, 0.13, float3(0.25, 0.75, 1.0)) * 0.50;
st += vp_warp(an, lr, 52.0, 0.42, trv * 0.32, 3.0, 0.16 * sl, 0.11, float3(0.55, 0.65, 1.0)) * (0.70 + 0.2 * q1);
st += vp_warp(an, lr, 24.0, 0.80, trv * 0.65, 4.0, 0.30 * sl, 0.09, float3(1.0, 0.55, 0.80)) * (0.85 + 0.2 * q1);
o += st;
float esc = step(ts, 2.0) * (ts < 0.25 ? smoothstep(0.0, 0.25, ts) : 1.0 - smoothstep(0.25, 0.75, ts));
float ecl = smoothstep(0.0, 0.4, ts) * (1.0 - smoothstep(1.1, 2.2, ts));
float fsc = max(esc, max(1.0 - smoothstep(0.0, 0.3, pp), smoothstep(15.6, 16.0, pp)));
float cfh = bc_hash(float2(fb, 7.7 + q12));
float cfg = floor(cfh * 8.0);
float mk = vp_kind(fam, frac(cfh * 13.37), 0.0);
float nm = vp_count(cfg);
float mr = 0.11;
float fz = 2.3 * (1.0 - 0.45 * ecl);
float3 fcn = float3(dir * (-0.26 + 0.52 * pp / 16.0) * (1.0 - ecl) * fz, (0.03 * sin(q11 * 0.3)) * fz, fz);
float nq = floor(hb * 0.25) + floor(q12 * 40.0);
float2 tla = frac(float2(0.6180340, 0.7548777) * (nq - 1.0) + float2(0.13, 0.41)) - float2(0.5, 0.5);
float2 tlb = frac(float2(0.6180340, 0.7548777) * nq + float2(0.13, 0.41)) - float2(0.5, 0.5);
float2 tl = lerp(tla, tlb, smoothstep(0.0, 0.5, frac(hb * 0.25) * 4.0)) * 1.1;
float4 qf = vp_qmul(float4(0.0, 0.0, sin(q11 * 0.05), cos(q11 * 0.05)), vp_qmul(float4(sin(tl.x), 0.0, 0.0, cos(tl.x)), float4(0.0, sin(tl.y), 0.0, cos(tl.y))));
float3 bx = org_qrot(qf, float3(1.0, 0.0, 0.0));
float3 by = org_qrot(qf, float3(0.0, 1.0, 0.0));
float3 bz = org_qrot(qf, float3(0.0, 0.0, 1.0));
float fla = 3.14159 * (floor(q20 * 0.25) - q19 * (1.0 - step(0.2, frac(q20 * 0.25))));
float3 byf = by * cos(fla) + bz * sin(fla);
bz = bz * cos(fla) - by * sin(fla);
by = byf;
float b1 = 9.0;
float b2 = 9.0;
float i1 = -1.0;
float i2 = -1.0;
float3 p1 = fcn;
float3 p2 = fcn;
if (length(c - fcn.xy / fcn.z) < (0.75 * (1.0 + 2.5 * fsc) + 0.3) / fz)
{
    float fi = 0.0;
    for (int i = 0; i < 6 + iz; i++)
    {
        if (fi < nm)
        {
            float3 sp = vp_slot(fi, cfg) * 0.55 * (1.0 + 2.5 * fsc);
            if (fsc > 0.001)
            {
                sp += (frac(float3(0.6180340, 0.7548777, 0.5698403) * (fi + 1.0) + float3(0.31, 0.17, 0.23)) - float3(0.5, 0.5, 0.35)) * (1.6 * fsc);
            }
            float3 pm = fcn + bx * sp.x + by * sp.y + bz * sp.z;
            pm.z = max(pm.z, 0.7);
            float iw = 1.0 / pm.z;
            float dd = length(c - pm.xy * iw) / (mr * iw);
            if (dd < 1.45)
            {
                if (dd < b1)
                {
                    b2 = b1;
                    i2 = i1;
                    p2 = p1;
                    b1 = dd;
                    i1 = fi;
                    p1 = pm;
                }
                else if (dd < b2)
                {
                    b2 = dd;
                    i2 = fi;
                    p2 = pm;
                }
            }
        }
        fi += 1.0;
    }
}
float hvis = 1.0 - smoothstep(0.0, 0.2, ts) + smoothstep(1.1, 1.6, ts);
float snr = 1.5708 * mx_snares();
float fk = 1.0;
for (int k = 0; k < 5 + iz; k++)
{
    float2 ctr = float2(9.0, 9.0);
    float rs = 0.01;
    float kd = 0.0;
    float vis = 0.0;
    float pk = 0.15;
    float ews = 0.0026;
    float4 qr = qf;
    float3 sa = by;
    float sang = 0.0;
    float sn = 0.0;
    float wob = 0.0;
    float hh = 0.0;
    float fm = fam;
    if (fk < 2.5)
    {
        float mi = fk < 1.5 ? i2 : i1;
        float3 pm = fk < 1.5 ? p2 : p1;
        if (mi > -0.5)
        {
            ctr = pm.xy / pm.z;
            rs = mr / pm.z;
            kd = mk;
            vis = 0.8 * (1.0 - 0.85 * fsc);
            hh = frac(mi * 0.618);
            sang = q11 * 0.7 + mi * 0.9 + 4.0 * fsc;
            pk = 0.10;
            ews = 0.0026;
            wob = 0.8 * fsc;
        }
    }
    else
    {
        float hl = fk > 4.5 ? 2.0 : 4.0;
        float hx = (hb - (fk > 4.5 ? 0.0 : (fk < 3.5 ? 1.0 : 3.0))) / hl;
        float hid = floor(hx);
        float hu = hx - hid;
        hh = bc_hash(float2(hid * 1.37 + fk * 5.1, 3.3 + q12 * 17.0));
        float kap = fk > 4.5 ? 0.052 : 0.027;
        float rho = (fk > 4.5 ? 1.97183 : 2.03144) * exp((fk > 4.5 ? 0.51965 : 0.45699) * hu);
        float th = (hh - 0.5) * (fk > 4.5 ? 0.08 : 0.15);
        ctr = vpt + float2(dir * cos(th), sin(th)) * rho;
        rs = kap * rho;
        vis = hvis;
        sang = hu * hl * 1.1;
        sn = snr;
        pk = fk > 4.5 ? 0.14 : 0.12;
        ews = fk > 4.5 ? 0.0042 : 0.0032;
        wob = hid;
        fm = hu * hl > pp + 0.01 ? famp : fam;
    }
    float2 dq = c - ctr;
    if (vis > 0.004 && length(dq) < rs * 1.2 + ews * 5.5)
    {
        if (fk > 2.5)
        {
            kd = vp_kind(fm, frac(hh * 7.31), fk > 4.5 ? 2.0 : 1.0);
            qr = org_qrand(wob * 3.1 + fk * 11.0 + floor(q12 * 50.0));
            sa = normalize(frac(float3(0.6180340, 0.7548777, 0.5698403) * (wob + fk * 3.0) + float3(0.11, 0.37, 0.71)) - float3(0.5, 0.5, 0.5) + float3(0.0, 0.001, 0.0));
            float hu = sang / (fk > 4.5 ? 2.2 : 4.4);
            wob = (hu - 0.5) * 1.4 + 0.35 * sin(hu * 12.566);
        }
        float4 qq = vp_qmul(float4(sa * sin(sang * 0.5), cos(sang * 0.5)), qr);
        float3 X = org_qrot(qq, float3(1.0, 0.0, 0.0));
        float3 Y = org_qrot(qq, float3(0.0, 1.0, 0.0));
        float3 Z = org_qrot(qq, float3(0.0, 0.0, 1.0));
        if (kd > 16.5 && kd < 18.5)
        {
            X = float3(-0.8165, 0.0, 0.57735);
            Y = float3(0.40825, -0.70711, 0.57735);
            Z = float3(0.40825, 0.70711, 0.57735);
            float cw = cos(wob);
            float sw = sin(wob);
            X = float3(X.x * cw + X.z * sw, X.y, X.z * cw - X.x * sw);
            Y = float3(Y.x * cw + Y.z * sw, Y.y, Y.z * cw - Y.x * sw);
            Z = float3(Z.x * cw + Z.z * sw, Z.y, Z.z * cw - Z.x * sw);
            float zr = sn + sang * 0.3;
            X.xy = bc_rot(X.xy, zr);
            Y.xy = bc_rot(Y.xy, zr);
            Z.xy = bc_rot(Z.xy, zr);
            pk = 0.0;
        }
        else if (abs(kd - 11.0) < 0.5 || abs(kd - 15.5) < 1.0 || abs(kd - 23.5) < 1.0)
        {
            float tl = 0.55 + 0.30 * sin(sang * 0.6 + hh * 6.0);
            X = float3(cos(sang), sin(sang) * cos(tl), sin(sang) * sin(tl));
            Y = float3(-sin(sang), cos(sang) * cos(tl), cos(sang) * sin(tl));
            Z = float3(0.0, -sin(tl), cos(tl));
            X.xy = bc_rot(X.xy, sn);
            Y.xy = bc_rot(Y.xy, sn);
            Z.xy = bc_rot(Z.xy, sn);
        }
        else
        {
            X.xz = bc_rot(X.xz, sn);
            Y.xz = bc_rot(Y.xz, sn);
            Z.xz = bc_rot(Z.xz, sn);
        }
        float4 an4 = float4(q11 * 0.37 + hh * 6.0 + mx_kicks() * 0.3, q11 * 0.29 + 1.7, q11 * 0.23 + hh * 3.0, q11 * 0.19 + 0.8);
        float3 ca = vp_ink(fm, hh * 0.3);
        float3 cb = vp_ink(fm, 0.7 + hh * 0.3);
        float4 sh = vp_shape(dq / rs, kd, X, Y, Z, an4, pk, ews / rs, ca, cb);
        sh *= vis;
        o = o * (1.0 - saturate(sh.a)) + sh.rgb;
    }
    fk += 1.0;
}
s = o;
""")


# ================================================================= the multiplications
# projectM's shader translator (hlslparser, Flag_AlternateNanPropagation) writes every `a * b` as a call to its mult()
# function, which tests each component for 0 (MilkDrop's 0 x infinity = 0); the Mac's driver compiles each of those
# branches, at the first frame, and with a few hundred multiplications in loops this source took 7-20 s to show its
# first frame (3 Dec, on the rig; tesseract 0.9 s). mul(a, b), HLSL's own, comes out as a plain multiplication when a
# side is a scalar (as a dot product when both are vectors). So this part's code is written with `*` and turned into
# mul() here where a side is a scalar (the types read from the declarations); a vector times a vector keeps its `*`.
# Offline (the warp shader dumped from the app, compiled and drawn once): 7.5 s with mult(), 0.4 s with plain products.
import re

_TOK = re.compile(r"\s*(?:(\d+\.\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?|\d+(?:[eE][-+]?\d+)?)|([A-Za-z_]\w*)|"
                  r"(&&|\|\||<=|>=|==|!=|\+=|-=|\*=|/=|\+\+|--|[-+*/<>=!?:,.(){};\[\]]))")
SCALAR = ("float", "int", "bool")
_SAME = {"abs", "floor", "frac", "saturate", "sin", "cos", "tan", "exp", "exp2", "log", "log2", "sqrt", "normalize",
         "max", "min", "clamp", "lerp", "smoothstep", "step", "pow", "atan2", "asin", "acos", "sign", "fmod", "ceil",
         "round", "reflect"}
_RET = {"length": "float", "dot": "float", "distance": "float", "cross": "float3", "tex2D": "float4",
        "tex2Dlod": "float4", "mul": None, "int": "int", "float": "float", "float2": "float2", "float3": "float3",
        "float4": "float4", "any": "bool", "all": "bool"}


def _vec(t):
    return t not in SCALAR


class _P:
    def __init__(self, toks, sym, fns):
        self.t, self.i, self.sym, self.fns = toks, 0, sym, fns

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if want is not None and tok != want:
            raise SyntaxError("want %r got %r at %d in %s" % (want, tok, self.i, " ".join(self.t)))
        self.i += 1
        return tok

    def expr(self):
        return self.ternary()

    def ternary(self):
        a = self.binary(0)
        if self.peek() == "?":
            self.take()
            b = self.expr()
            self.take(":")
            c = self.expr()
            ty = b[1] if _vec(b[1]) else c[1]
            return ("%s ? %s : %s" % (a[0], b[0], c[0]), ty)
        return a

    LEVELS = [("||",), ("&&",), ("<", ">", "<=", ">=", "==", "!="), ("+", "-"), ("*", "/")]

    def binary(self, lv):
        if lv == len(self.LEVELS):
            return self.unary()
        a = self.binary(lv + 1)
        while self.peek() in self.LEVELS[lv]:
            op = self.take()
            b = self.binary(lv + 1)
            if lv <= 2:
                a = ("%s %s %s" % (a[0], op, b[0]), "bool")
            elif op == "*" and "int" not in (a[1], b[1]) and not (_vec(a[1]) and _vec(b[1])):
                a = ("mul(%s, %s)" % (a[0], b[0]), a[1] if _vec(a[1]) else b[1])
            else:
                a = ("%s %s %s" % (a[0], op, b[0]), a[1] if _vec(a[1]) else b[1])
        return a

    def unary(self):
        if self.peek() in ("-", "!"):
            op = self.take()
            a = self.unary()
            return (op + a[0], "bool" if op == "!" else a[1])
        return self.postfix()

    def postfix(self):
        tok = self.take()
        if tok == "(":
            a = self.expr()
            self.take(")")
            node = ("(%s)" % a[0], a[1])
        elif re.match(r"[\d.]", tok):
            node = (tok, "float")
        elif self.peek() == "(":
            self.take("(")
            args = []
            while self.peek() != ")":
                args.append(self.expr())
                if self.peek() == ",":
                    self.take()
            self.take(")")
            if tok in _SAME:
                ty = next((x[1] for x in args if _vec(x[1])), args[0][1] if args else "float")
            elif tok in self.fns:
                ty = self.fns[tok]
            elif tok in _RET and _RET[tok]:
                ty = _RET[tok]
            else:
                raise SyntaxError("unknown function %s" % tok)
            node = ("%s(%s)" % (tok, ", ".join(x[0] for x in args)), ty)
        else:
            if tok not in self.sym:
                raise SyntaxError("unknown name %s in %s" % (tok, " ".join(self.t)))
            node = (tok, self.sym[tok])
        while self.peek() in (".", "++", "--"):
            if self.peek() == ".":
                self.take()
                sw = self.take()
                node = ("%s.%s" % (node[0], sw), "float" if len(sw) == 1 else "float%d" % len(sw))
            else:
                node = (node[0] + self.take(), node[1])
        return node


def _toks(s):
    out, i = [], 0
    while i < len(s):
        if s[i:].strip() == "":
            break
        m = _TOK.match(s, i)
        if not m:
            raise SyntaxError("cannot read %r" % s[i:])
        out.append(m.group(1) or m.group(2) or m.group(3))
        i = m.end()
    return out


_DECL = re.compile(r"^(\s*)(float[234]?|int|bool)\s+(\w+)\s*(=\s*(.*))?;\s*$")
_FN = re.compile(r"^(float[234]?|int|bool|void)\s+(\w+)\s*\((.*)\)\s*$")
_ASSIGN = re.compile(r"^(\s*)([\w.]+)\s*(=|\+=|-=|\*=|/=)\s*(.*);\s*$")
_IF = re.compile(r"^(\s*)(if|else if)\s*\((.*)\)\s*$")
_RETURN = re.compile(r"^(\s*)return\s+(.*);\s*$")


def _mul_rewrite(code, sym, fns):
    """code: HLSL, one statement a line (the mixer's rule). sym: names already known {name: type}; fns: functions
    {name: return type}, both updated as declarations are met. Returns the code with scalar products as mul()."""
    out = []
    local = dict(sym)
    for line in code.split("\n"):
        st = line.strip()
        if not st or st.startswith("//") or st in ("{", "}", "else", "break;") or st.startswith("sampler ") or st.startswith("for ("):
            out.append(line)
            continue
        m = _FN.match(st)
        if m:
            fns[m.group(2)] = m.group(1)
            local = dict(sym)
            for a in m.group(3).split(","):
                if a.strip():
                    ty, nm = a.split()
                    local[nm] = ty
            out.append(line)
            continue

        def ex(s):
            p = _P(_toks(s), local, fns)
            r = p.expr()
            if p.i != len(p.t):
                raise SyntaxError("left over in %r" % s)
            return r[0]
        m = _DECL.match(line)
        if m:
            local[m.group(3)] = m.group(2)
            out.append(line if not m.group(4) else "%s%s %s = %s;" % (m.group(1), m.group(2), m.group(3), ex(m.group(5))))
            continue
        m = _IF.match(line)
        if m:
            out.append("%s%s (%s)" % (m.group(1), m.group(2), ex(m.group(3))))
            continue
        m = _RETURN.match(line)
        if m:
            out.append("%sreturn %s;" % (m.group(1), ex(m.group(2))))
            continue
        m = _ASSIGN.match(line)
        if m:
            out.append("%s%s %s %s;" % (m.group(1), m.group(2), m.group(3), ex(m.group(4))))
            continue
        raise SyntaxError("cannot read the line %r" % line)
    sym.update({k: v for k, v in local.items() if k not in sym})
    return "\n".join(out)


_SYM = {"c": "float2", "s": "float3", "sampler_pc_bc_vpgeo": "sampler", "sampler_noise_hq": "sampler"}
_SYM.update({"q%d" % _i: "float" for _i in range(1, 33)})
_SYM.update({_n: "float" for _n in ("bt_bpm bt_phase bt_beat bt_bar bt_barpos bt_phrasepos bt_beats bt_bars bt_lock "
                                    "bt_beatpulse bt_barpulse bt_phrasepulse").split()})
_FNS = {"bc_rot": "float2", "bc_hash": "float", "bc_hsv": "float3", "org_qrot": "float3", "org_qrand": "float4",
        "org_slerp": "float4", "pic_t4r": "float4", "mx_kicks": "float", "mx_snares": "float", "mx_since": "float"}
for _k in ("vp_geo", "vp_shape", "vp_form", "vp_stars"):
    NEEDS[_k] = _mul_rewrite(NEEDS[_k], _SYM, _FNS)
SOURCES["viewport"]["code"] = _mul_rewrite(SOURCES["viewport"]["code"], _SYM, _FNS)

# The same window without the big shapes passing (the near and middle ones): the streaks, the gas and the formation only.
# About half the GPU time of viewport (3 Dec, offline bench: like hyperspace), for combinations that are tight on the budget.
_LOOP = "for (int k = 0; k < 5 + iz; k++)"
assert SOURCES["viewport"]["code"].count(_LOOP) == 1
SOURCES["viewportlite"] = dict(SOURCES["viewport"], label="Viewport, light",
                               about="the side-window warp streaks and the formation of geometry, without the big shapes passing (half the GPU time)",
                               code=SOURCES["viewport"]["code"].replace(_LOOP, "for (int k = 0; k < 2 + iz; k++)"))
