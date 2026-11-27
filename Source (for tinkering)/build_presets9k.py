"""Bog Couture: the deck of cards, the party's theme (26 Nov 2026 evening review, worker K). Two new presets on
numbers freed by the cuts: 125 Solitaire Win and 126 House of Cards. The cards are real ones, cut from public-domain
museum scans of a mid-1800s English-pattern deck (bc_cards.png, see cards.py and ARTWORK SOURCES.txt).

Same scene machinery as Vols. 7 and 8 (build_presets6.py): modes() moves to another scene every dozen or so capped
flashes and on every drop; MODEW(n) gives each scene's weight. Run with part of a preset's name to build just that
one; BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k."""
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import COMP_POST
from cards import H_CARDS, H_CARDINK
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE   # the shared drop and the night grade

V7.PRESETS.clear()                    # this file builds only its own presets


# ================================================================= 125 Solitaire Win
# The end of a game of patience on a 90s PC: the cards leave the four foundation piles one at a time and bounce
# down the screen, and because the screen is never cleared each one leaves a trail of copies of itself. Here a card
# leaves on the kick (at most about three a second, faster after a drop), moving in the old PC's little jumps so the
# trail is a stack of separate copies, the trails fade slowly, and the piles hold
# the four kings. Scenes: the green baize; neon (dark faces, the trail edges cycling through the colours); four
# cascades mirrored into a kaleidoscope; and the trails pouring into a turning tunnel.
# kick: a card leaves its pile and the newest card's edge flashes white. snare: every card in the air flips over.
# hats: glints on the trails. drop: cards leave twice as fast and the trails go round the rainbow.
# The last eight launch times are kept in q31, q32, q13, q17, q18, q5, q6 and q8 (q5, q6 and q8 are overwritten
# after the shared engine sets them; nothing in this preset reads their usual values).
SOL_REGS = ["q8", "q6", "q5", "q18", "q17", "q13", "q32", "q31"]          # oldest first

SOL = """float4 bc_sol(float2 p, float L, float H, float neon, float fl)
{
    float age = floor((q11 - L) / 0.035) * 0.035;
    float h1 = bc_hash(float2(L * 7.13, 1.7));
    float h2 = bc_hash(float2(L * 3.71, 9.2));
    float h3 = bc_hash(float2(L * 5.37, 4.4));
    float pile = floor(h1 * 3.999);
    float vx = lerp(-(0.30 + 0.28 * h2), 0.20 + 0.16 * h2, step(0.82, h3));
    float yf = 0.28 - H * 0.5;
    float y0 = -0.20;
    float x = 0.08 + pile * 0.11 + vx * age;
    float y = yf - (yf - y0) * exp(-0.42 * age) * abs(cos(2.85 * age));
    float2 q = (p - float2(x, y)) / H;
    float sq = cos(3.14159 * fl);
    q.x = q.x / max(abs(sq), 0.06);
    float idx = floor(h2 * 2.999) * 4.0 + pile;
    idx = lerp(idx, 12.0 + floor(h1 * 2.999), step(0.86, h3));
    idx = lerp(idx, 15.0, step(sq, 0.0));
    float4 t = bc_card(q, idx);
    float d = bc_cardd(q);
    float cov = step(d, 0.0) * step(0.0, age) * step(age, 7.0) * step(0.001, L);
    float edge = step(-0.03, d);
    float3 face = lerp(t.xyz, float3(0.05, 0.04, 0.05), edge);
    float3 nc = bc_hsv(frac(age * 0.22 + h1), 0.9, 1.0);
    face = lerp(face, lerp(t.xyz * 0.32, nc, edge), neon);
    return float4(max(face, float3(0.09, 0.09, 0.09)), cov);
}
"""


def _sol_stamps():
    code = ""
    for k, reg in enumerate(SOL_REGS):
        code += "    st = bc_sol(cs, %s, H, m1, q19);\n" % reg
        code += "    col = lerp(col, st.xyz, st.w);\n"
    return code


@preset("125 Solitaire Win", nmodes=4, every=14,
        init=["ll=0; la=0; lb=0; lc=0; ld=0; le=0; lf=0; lg=0; lh=0;"],
        frame=["lmin=if(above(drop,0.2),0.17,0.31); lnow=above(time-ll,lmin)*min(1,isbeat+isdrop+above(time-ll,1.0));",
               "ll=if(lnow,time,ll); lh=if(lnow,lg,lh); lg=if(lnow,lf,lg); lf=if(lnow,le,lf); le=if(lnow,ld,le);",
               "ld=if(lnow,lc,ld); lc=if(lnow,lb,lc); lb=if(lnow,la,lb); la=if(lnow,q11+0.0001,la);",
               "q31=la; q32=lb; q13=lc; q17=ld; q18=le; q5=lf; q6=lg; q8=lh;"])
def p125():
    warp = H_HASH + H_HSV + H_ROT + H_CARDS + SOL + """shader_body
{
""" + C0 + MODEW(4) + """    float zf = 1.0 - (0.012 + 0.010 * q1) * m3;
    float2 fc = bc_rot(c, 0.010 * m3) * zf;
    float3 prev = tex2D(sampler_main, fc / aspect.xy + float2(0.5, 0.5)).xyz;
    float rb = step(q30, 3.5) * step(0.0, q24 - 0.5);
    float3 hprev = bc_hsv(frac(dot(prev, float3(0.3, 0.5, 0.2)) * 0.8 + q11 * 0.4), 0.85, max(prev.x, max(prev.y, prev.z)));
    prev = lerp(prev, hprev, rb * 0.06 * (m1 + m3 + 0.4));
    prev = max(prev * (0.9945 - 0.004 * m1) - 0.0021, float3(0.0, 0.0, 0.0));
    float2 cs = lerp(c, (float2(abs(c.x), abs(c.y)) - float2(0.25, 0.14)) * 2.0, m2);
    float H = 0.11;
    float3 col = prev;
    float fi = 0.0;
    for (int i = 0; i < 4; i++)
    {
        float2 pq = (cs - float2(0.08 + fi * 0.11, -0.20)) / H;
        float4 pt = bc_card(pq, fi);
        float pd = bc_cardd(pq);
        float3 pf = lerp(pt.xyz, float3(0.05, 0.04, 0.05), step(-0.03, pd));
        pf = lerp(pf, lerp(pt.xyz * 0.32, bc_hsv(frac(fi * 0.25 + q11 * 0.1), 0.9, 1.0), step(-0.03, pd)), m1);
        col = lerp(col, max(pf, float3(0.09, 0.09, 0.09)), step(pd, 0.0));
        fi += 1.0;
    }
    float4 st;
""" + _sol_stamps() + """    float age = floor((q11 - q31) / 0.035) * 0.035;
    float h1 = bc_hash(float2(q31 * 7.13, 1.7));
    float h2 = bc_hash(float2(q31 * 3.71, 9.2));
    float h3 = bc_hash(float2(q31 * 5.37, 4.4));
    float vx = lerp(-(0.30 + 0.28 * h2), 0.20 + 0.16 * h2, step(0.82, h3));
    float yf = 0.28 - H * 0.5;
    float2 np = float2(0.08 + floor(h1 * 3.999) * 0.11 + vx * age, yf - (yf + 0.20) * exp(-0.42 * age) * abs(cos(2.85 * age)));
    float nd = bc_cardd((cs - np) / H);
    col = lerp(col, float3(1.0, 1.0, 1.0), smoothstep(0.035, 0.0, abs(nd)) * q1 * step(0.0, age) * 0.9);
    ret = col;
}
"""
    comp = H_TAPE + """shader_body
{
""" + TAPE_UV + """    uv = tuv + float2(sin(uv.y * 23.0 + q11 * 3.1), cos(uv.x * 17.0 - q11 * 2.3)) * (0.001 + 0.005 * q1);
""" + C0 + MODEW(4) + COMP_POST.replace("GLOW", "0.35") + """    float mx = max(col.x, max(col.y, col.z));
    float cov = saturate((mx - 0.035) * 14.0);
    float vg = 1.0 - 0.9 * dot(c, c);
    float gr = tex2D(sampler_noise_hq, uv * 3.0).x;
    float3 felt = float3(0.01, 0.10, 0.045) * (0.80 + 0.25 * gr) * (vg + 0.06 * q1);
    float3 neon = float3(0.010, 0.008, 0.030) + float3(0.05, 0.02, 0.10) * smoothstep(0.02, 0.0, abs(frac(c.y * 14.0 + q11 * 0.3) - 0.5) - 0.47) * 0.6;
    float3 casino = float3(0.13, 0.01, 0.03) * (0.75 + 0.30 * gr) * vg;
    float3 tun = lerp(float3(0.02, 0.01, 0.06), float3(0.10, 0.03, 0.16), smoothstep(0.5, 0.0, length(c)));
    float3 bg = felt * m0 + neon * m1 + casino * m2 + tun * m3;
    col = lerp(bg, col * (0.55 + 0.30 * q1), cov);
    col += float3(1.0, 0.95, 0.85) * step(0.9965, bc_hash(floor(uv * float2(320.0, 180.0)) + float2(q28, 0.0))) * q21 * cov * 0.8;
""" + TAPE_POST + """    col += (bc_thash(floor(uv * float2(640.0, 360.0)) + float2(floor(q11 * 24.0) * 7.0, 0.0)) - 0.5) * 0.06;
""" + NIGHT_GRADE + """    col *= 1.0 - 0.9 * dot(c, c);
    ret = col;
}
"""
    return warp, H_HASH + comp


# ================================================================= 126 House of Cards
# A house of real cards on the card table: five storeys, forty cards (thirty leaning in pairs, seen a little from the
# side so each pair reads as a tent, ten laid flat across them). It goes up a card at a time on the kicks and snares, through the breakdown; on the drop it comes down, the
# cards tumbling off the table, and the dealer starts again. If no drop comes, the finished house stands about
# fifteen seconds and falls anyway. Scenes: the table under its lamp; neon, the cards' edges lit by storey with a
# reflection in the black glass; four houses meeting point to point, a kaleidoscope; close on the storey going up.
# kick: the house trembles and the lamp swells. snare: places a card. hats: dust in the lamp light.
# drop: the house falls. q31 = cards placed (eased), q32 = seconds since the fall began (-1 standing), q17 = the
# height the close-up camera follows (the storey being built).
HOUSE = """float4 bc_hc(float2 p, float i, float2 home, float an0, float flt, float P, float tc, float ox, float tr, float3 nc, float neon)
{
    float f = saturate(P - i);
    float e = 1.0 - (1.0 - f) * (1.0 - f) * (1.0 - f);
    float hh = bc_hash(float2(i * 1.37, 4.1));
    float hv = bc_hash(float2(i * 2.11, 8.3));
    float2 deal = float2(0.68, 0.42);
    float2 pos = lerp(deal, home, e) + float2(0.0, -0.16 * sin(3.14159 * e));
    float a = an0 + (1.0 - e) * (5.0 + 4.0 * hh) + tr * (hh - 0.5) * 0.06;
    float ta = max(tc - 0.22 * abs(home.x - ox) - 0.10 * hv, 0.0) * step(0.0, tc);
    pos += float2((home.x - ox) * 1.1 + (hh - 0.5) * 0.4, -0.10) * ta + float2(0.0, 1.5) * ta * ta;
    a += (hv - 0.5) * 9.0 * ta;
    float2 q = bc_rot(p - pos, -a) / 0.085;
    q = lerp(float2(q.x / 0.52, q.y), float2(q.x / 0.17, q.y), flt);
    float idx = lerp(floor(hv * 14.99), 15.0, max(flt, step(0.82, hh)));
    float4 t = bc_card(q, idx);
    float d = bc_cardd(q);
    float cov = smoothstep(0.02, -0.02, d) * step(0.0005, f);
    float3 col = lerp(t.xyz, lerp(t.xyz * 0.22, nc, smoothstep(-0.06, -0.01, d)), neon);
    return float4(col, cov);
}
float4 bc_house(float2 p, float P, float tc, float ox, float tr, float neon)
{
    float4 acc = float4(0.0, 0.0, 0.0, 0.0);
    float S = 0.074;
    float H = 0.085;
    float sn = 0.4350;
    float cs = 0.9004;
    float LV = H * cs + 0.011;
    float fn = 0.0;
    float si = 0.0;
    for (int n = 0; n < 5; n++)
    {
        float nf = 5.0 - fn;
        float yb = 0.235 - fn * LV;
        float fk = 0.0;
        for (int k = 0; k < 5; k++)
        {
            float okf = step(fk, nf - 0.5);
            float xk = (fk - (nf - 1.0) * 0.5) * S;
            float3 nc = bc_hsv(frac(fn * 0.19 + fk * 0.04 + q11 * 0.05 + q24 * 0.37), 0.85, 1.0);
            float4 l = bc_hc(p, si + fk * 2.0, float2(xk - H * sn * 0.5, yb - H * cs * 0.5), 0.4500, 0.0, P, tc, ox, tr, nc, neon);
            float4 r = bc_hc(p, si + fk * 2.0 + 1.0, float2(xk + H * sn * 0.5, yb - H * cs * 0.5), -0.4500, 0.0, P, tc, ox, tr, nc, neon);
            float okl = step(fk, nf - 1.5);
            float4 fl = bc_hc(p, si + nf * 2.0 + fk, float2(xk + S * 0.5, yb - H * cs - 0.0045), 1.5708, 1.0, P, tc, ox, tr, nc.zxy, neon);
            acc = lerp(acc, float4(l.xyz, 1.0), l.w * okf);
            acc = lerp(acc, float4(r.xyz, 1.0), r.w * okf);
            acc = lerp(acc, float4(fl.xyz, 1.0), fl.w * okl);
            fk += 1.0;
        }
        si += 3.0 * nf - 1.0;
        fn += 1.0;
    }
    return acc;
}
"""


@preset("126 House of Cards", nmodes=4, every=12,
        init=["hp=8+int(rand(18)); hps=hp; hc=0; hct=0; hl=0; hfull=time; hox=0; hcam=0.1;"],
        frame=["hadd=above(time-hl,0.15)*min(1,isbeat+issn+above(time-hl,0.7))*below(hp,39.5)*below(hc,0.5);",
               "hp=hp+hadd; hl=if(hadd,time,hl); hfull=if(below(hp,39.5),time,hfull);",
               "hgo=below(hc,0.5)*min(1,isdrop*above(hp,5)+above(time-hfull,15));",
               "hct=if(hgo,time,hct); hox=if(hgo,(rand(1000)*0.001-0.5)*0.3,hox); hc=if(hgo,1,hc);",
               "hend=above(hc,0.5)*above(time-hct,2.0); hc=if(hend,0,hc); hp=if(hend,0,hp);",
               "hps=if(hend,0,hps+(hp-hps)*min(1,dt*7));",
               "hlv=above(hp,13.5)+above(hp,24.5)+above(hp,32.5)+above(hp,37.5); hcam=hcam+(0.235-(hlv+0.6)*0.0875-hcam)*min(1,dt*1.5);",
               "q31=hps; q32=if(above(hc,0.5),time-hct,-1); q13=hox; q17=hcam;"])
def p126():
    warp = H_HASH + H_HSV + H_ROT + H_CARDS + HOUSE + """shader_body
{
""" + C0 + MODEW(4) + """    float rr = length(c) + 0.0001;
    float ka = atan2(c.y, c.x) + q11 * 0.05;
    float ks = floor(ka / 1.5707963);
    float ka2 = ka - 1.5707963 * (ks + 0.5);
    float2 kc = float2(cos(ka2), sin(ka2)) * rr;
    float2 pk = float2(kc.y, kc.x * 0.95 - 0.165);
    float2 pz = c * 0.55 + float2(0.02 * sin(q11 * 0.21), q17 + 0.012 * sin(q11 * 0.13));
    float2 hp = c * (m0 + m1) + pk * m2 + pz * m3;
    float tr = q1 * (0.6 + 1.6 * q25);
    float4 h = bc_house(hp, q31, q32, q13, tr, m1);
    float2 lp = c - float2(0.0, -0.33);
    float lamp = smoothstep(0.62, 0.0, length(lp * float2(0.8, 1.2)));
    float gr = tex2D(sampler_noise_hq, uv * 2.5).x;
    float3 room = float3(0.045, 0.030, 0.022) + float3(0.55, 0.40, 0.20) * lamp * lamp * (0.55 + 0.12 * q1);
    float tbl = step(0.235, c.y);
    float3 felt = float3(0.04, 0.30, 0.13) * (0.75 + 0.25 * gr) * (0.55 + 0.75 * lamp);
    float3 bg0 = lerp(room, felt, tbl);
    float dust = step(0.997, bc_hash(floor(c * 260.0) + float2(floor(q11 * 6.0), q28))) * lamp * (0.4 + 0.8 * q21);
    bg0 += float3(1.0, 0.9, 0.7) * dust * (1.0 - tbl);
    float3 bg1 = float3(0.012, 0.008, 0.025) + float3(0.10, 0.02, 0.14) * smoothstep(0.5, 0.0, abs(c.y - 0.235)) * 0.5;
    float3 bg2 = lerp(float3(0.20, 0.02, 0.05), float3(0.02, 0.10, 0.06), smoothstep(0.05, 0.40, rr)) * (0.8 + 0.2 * gr);
    float3 bg3 = room * 0.9;
    float3 col = bg0 * m0 + bg1 * m1 + bg2 * m2 + bg3 * m3;
    float3 face = h.xyz * lerp(0.70 + 0.45 * lamp * m0 + 0.35 * (1.0 - m0), 1.0, m1);
    col = lerp(col, face, h.w);
    ret = col;
}
"""
    comp = """shader_body
{
    uv = (uv - float2(0.5, 0.5)) / (1.0 + 0.03 * q1) + float2(0.5, 0.5);
""" + COMP_POST.replace("GLOW", "0.45") + C0 + MODEW(4) + """    float glass = step(0.235, c.y) * m1;
    float2 ruv = float2(uv.x, (0.47 - c.y) / aspect.y + 0.5);
    col += tex2D(sampler_main, ruv).xyz * glass * 0.40 * smoothstep(0.50, 0.235, c.y);
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)
