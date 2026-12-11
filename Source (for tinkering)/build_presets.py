"""Generate the 'Bog Couture' MilkDrop 2 preset pack (.milk) for projectM.

All drawing happens in the warp/comp pixel shaders (per-pixel mesh motion is left at identity),
written in a conservative HLSL subset so projectM's HLSL->GLSL translator has an easy time.
q-variables shared by every preset (set in per-frame code):
  q1 flash envelope (1 on a kick, decays)   q2 beat counter      q3 smoothed bass
  q4 'travel' (accumulates faster with bass) q5 random 0..1 per beat
  q6 treble (attenuated)                      q7 1 on the frame of a beat   q8 bass_att
  q9 strobe envelope: the hit channel: 1 on every kick, drop and lone snare (10 Dec 2026: no rate cap; it was at
     most 2 a second, for a flash rule Benji lifted: "Remove the flash limit anywhere it exists").
  q10 strobe counter (counts q9 triggers): used for big colour/scene swaps.
  q11 preset-local clock (seconds since this preset loaded + a random offset). Shaders use it instead of
      'time', which keeps growing for the whole night and loses float precision after hours.
  q12 random seed chosen each time the preset loads, so repeats over a long night differ.
  q19 snare envelope (mid-band onset)   q20 snare count      q21 hat envelope (treble onset)   q28 hat count
  q22 energy 0..1: low in a breakdown, 1 when the tune is going   q29 tops 0..1: how present the highs are
  q23 drop envelope: 1 when the tune comes back or a roll lets go, eases off over about 2 s   q24 drop count
  q25 rush 0..1: snare density / riser tension   q26 mid_att   q27 random 0..1, new each snare
  q30 strobes since the last drop (big at load).
Presets that opt in to the 'fx' layer (fx_frame below; same q13-q16 meaning as the Vol. 4 amp layer) also get:
  q13 echo zoom factor per frame   q14 echo spin per frame (radians)   q15 symmetry mode index
  q16 echo decay per frame         q17 phrase counter (+1 every ~8 s, on a rate-capped beat)
  q18 kick-driven rotation in radians: creeps all the time and lurches forward on every beat.
"""
import os
import re

_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# The dev tree keeps the pack in ../pack; the release zip keeps it in "../Bog Couture".
PACK = next((p for p in (os.path.join(_ROOT, "pack"), os.path.join(_ROOT, "Bog Couture")) if os.path.isdir(p)),
            os.path.join(_ROOT, "pack"))
# BOG_OUT=<folder> writes the .milk files somewhere else, e.g. to try new presets before they join the live pack
OUT = os.environ.get("BOG_OUT") or os.path.join(PACK, "presets")
PREFIX = "Bog Couture - "

# Custom textures are declared as "sampler sampler_fw_bc_<name>;" and live in bc_<name>.png.
# The "fw_" is required: MilkDrop and projectM treat ANY two characters followed by "_" at the
# start of a texture name as a filter/wrap prefix and strip them (fw/fc/pw/pc are the real ones,
# fw = bilinear + wrap). A bare "sampler_bc_knot" therefore looks for knot.png, finds nothing and
# silently samples a blank placeholder. With "fw_" in front, the "bc_" survives.

HEADER = """MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=5.000
fGammaAdj=1.000
fDecay=1.000
fVideoEchoZoom=1.000
fVideoEchoAlpha=0.000
nVideoEchoOrientation=0
nWaveMode=0
bAdditiveWaves=0
bWaveDots=0
bWaveThick=0
bModWaveAlphaByVolume=0
bMaximizeWaveColor=0
bTexWrap=1
bDarkenCenter=0
bRedBlueStereo=0
bBrighten=0
bDarken=0
bSolarize=0
bInvert=0
fWaveAlpha=0.001
fWaveScale=0.010
fWaveSmoothing=0.000
fWaveParam=0.000
fModWaveAlphaStart=0.750
fModWaveAlphaEnd=0.950
fWarpAnimSpeed=1.000
fWarpScale=1.000
fZoomExponent=1.000
fShader=0.000
zoom=1.000
rot=0.000
cx=0.500
cy=0.500
dx=0.000
dy=0.000
warp=0.000
sx=1.000
sy=1.000
wave_r=0.000
wave_g=0.000
wave_b=0.000
wave_x=0.500
wave_y=0.500
ob_size=0.000
ob_r=0.000
ob_g=0.000
ob_b=0.000
ob_a=0.000
ib_size=0.000
ib_r=0.000
ib_g=0.000
ib_b=0.000
ib_a=0.000
nMotionVectorsX=12.000
nMotionVectorsY=9.000
mv_dx=0.000
mv_dy=0.000
mv_l=0.000
mv_r=0.000
mv_g=0.000
mv_b=0.000
mv_a=0.000
b1n=0.000
b2n=0.000
b3n=0.000
b1x=1.000
b2x=1.000
b3x=1.000
b1ed=0.250
"""

INIT = ["bthr=1.6; flash=0; bcount=0; sbass=1; lastbeat=time; travel=0; rnd=0.5; strobe=0; laststrobe=0; scount=0; t0=time; seed=rand(1000)*0.001;",
        "sthr=1.6; snare=0; lastsn=time; sncount=0; snrnd=0.5; hthr=1.5; hat=0; lasthat=time; hcount=0;",
        "lgl=0; asm=1; aslow=1; apk=1; lgm=0; msm=1; mslow=1; lgt=0; tsm=1; tslow=1; tpk=1; tops=1; dens=1.5; hi=1; lastfall=time; energy=0.8; drop=0; dcount=0; sdens=0; rush=0; rpk=0; lastdrop=0; dpend=0; sdrop=-100;"]

# Beat detector tuned for 160-200 BPM jungle / breakcore / gabber: short refractory time,
# threshold that floats above the attenuated bass so rolling subs don't trigger constantly.
FRAME = [
    "wave_a=0; zoom=1; rot=0; warp=0; decay=1;",
    "dt=1/max(fps,10); bgap=time-lastbeat;",
    # projectM divides every level by its own 4-second running average, so 'bass' reads about 1.0 in a quiet
    # breakdown and in a loud drop alike. lgl undoes that (it tracks the log of projectM's long average, using
    # the same update rule: 0.992 per frame at 30 fps), which gives back an absolute bass-band level.
    "lrate=pow(0.7859,dt); lgl=lgl+log(lrate)-log(1-min(bass*(1-lrate),0.9)); alvl=bass_att*exp(lgl);",
    "asm=asm+(alvl-asm)*min(1,dt*4); aslow=aslow+(asm-aslow)*min(1,dt*0.7); apk=max(asm,apk*pow(0.5,dt/15));",
    # the same for the mid and treble bands. tops = how present the highs are against their recent peak:
    # 1 with hats and cymbals going, towards 0 when the tune is filtered down or stripped back.
    "lgm=lgm+log(lrate)-log(1-min(mid*(1-lrate),0.9)); msm=msm+(mid_att*exp(lgm)-msm)*min(1,dt*4); mslow=mslow+(msm-mslow)*min(1,dt*0.7);",
    "lgt=lgt+log(lrate)-log(1-min(treb*(1-lrate),0.9)); tsm=tsm+(treb_att*exp(lgt)-tsm)*min(1,dt*4); tslow=tslow+(tsm-tslow)*min(1,dt*0.7);",
    "tpk=max(tsm,tpk*pow(0.5,dt/15)); tops=tops+(min(tsm/max(tpk,0.0001)*2,1)-tops)*min(1,dt*3);",
    "floorv=max(bass_att*1.22,1.15);",
    # kick: bass onset, ignored when the absolute level is far below the recent peak (hats in a breakdown)
    "isbeat=above(bass,bthr)*above(time-lastbeat,0.13)*above(bass*exp(lgl),apk*0.22);",
    "lastbeat=if(isbeat,time,lastbeat);",
    "bthr=if(isbeat,max(bass*1.08,floorv+0.5),max((bthr-floorv)*pow(0.92,60/max(fps,10))+floorv,floorv));",
    "bcount=bcount+isbeat;",
    "sbass=sbass*0.9+bass*0.1;",
    "travel=travel+(0.15+0.55*min(sbass,2.5))/max(fps,10);",
    "rnd=if(isbeat,rand(1000)*0.001,rnd);",
    # snare = onset in the mid band, hats = onset in the treble band (same floating-threshold scheme as the kick)
    "sfloor=max(mid_att*1.25,1.2); issn=above(mid,sthr)*above(time-lastsn,0.085); lastsn=if(issn,time,lastsn);",
    "sthr=if(issn,max(mid*1.06,sfloor+0.4),max((sthr-sfloor)*pow(0.90,60*dt)+sfloor,sfloor));",
    "snare=max(issn,snare*pow(0.76,60*dt)); sncount=sncount+issn; snrnd=if(issn,rand(1000)*0.001,snrnd);",
    "hfloor=max(treb_att*1.2,1.15); ishat=above(treb,hthr)*above(time-lasthat,0.05); lasthat=if(ishat,time,lasthat);",
    "hthr=if(ishat,max(treb*1.04,hfloor+0.25),max((hthr-hfloor)*pow(0.86,60*dt)+hfloor,hfloor));",
    "hat=max(ishat,hat*pow(0.66,60*dt)); hcount=hcount+ishat;",
    # rush = tension: snare density (0 on a plain backbeat, 1 in a roll) or a sustained wall of mids (riser)
    "sdens=sdens*pow(0.5,dt/0.35)+issn; tens=max(min(max(sdens-0.9,0)/2.2,1),min(max(mid_att-1.5,0)/1.5,1));",
    "rush=rush+(tens-rush)*min(1,dt*6); rpk=max(rush,rpk*pow(0.5,dt));",
    # energy: a latch (it comes up fast, so the rise is part of the drop's own flash, and lets go slowly). It goes low when the level falls to under half of its 1.4 s average with no kicks running
    # (breakdown) and high when the level more than doubles (the tune comes back) or kicks are clearly running.
    "dens=dens*pow(0.5,dt/0.6)+isbeat; isjump=min(1,above(asm,aslow*2.2)+above(msm,mslow*2.5)+above(tsm,tslow*2.5)); isfall=below(asm,aslow*0.45)*below(dens,0.8);",
    "lastfall=if(isfall,time,lastfall); hi=if(isjump,1,if(isfall,0,hi)); hi=if(above(dens,1.6)+above(time-lastfall,12),1,hi); energy=energy+(0.12+0.88*hi-energy)*min(1,dt*if(above(hi,0.5),14,2.5));",
    # drop = the music coming back after a break, at the jump (isjump) that brings it back (11 Dec 2026). dfb/dfm/dft
    # are the three band levels with light smoothing (1/16 s, so the first kick counts), each over its own peak of
    # the last half minute (half-life 30 s): dlev = how loud the music is now against the loud parts of the tune,
    # 0..1. dlref = its recent level: the 5 s average of its 0.6 s peak hold, so kicks and stabs count at their
    # peaks. A drop needs dlev above 1.5 x dlref and 0.4: a fill, a roll or a stop inside a running groove releases
    # into the level the groove already had (no drop), a drop after a breakdown or a build lands far above it. It
    # used to be any band more than doubling against its 1.4 s average, or the first kick after a snare roll let
    # go: most of those fired on fills and rolls in a running groove. A start from silence does not fire (the
    # peaks start there too). At most one every 2.5 s.
    "dfb=dfb+(alvl-dfb)*min(1,dt*16); dfm=dfm+(mid_att*exp(lgm)-dfm)*min(1,dt*16); dft=dft+(treb_att*exp(lgt)-dft)*min(1,dt*16); dpkb=max(dfb,dpkb*pow(0.5,dt/30)); dpkm=max(dfm,dpkm*pow(0.5,dt/30)); dpkt=max(dft,dpkt*pow(0.5,dt/30));",
    # a drop fires the moment it is heard (10 Dec 2026: it used to wait out the 0.5 s after a flash)
    "dlev=(dfb/max(dpkb,0.000001)+dfm/max(dpkm,0.000001)+dft/max(dpkt,0.000001))/3; dlpe=max(dlev,dlpe*pow(0.5,dt/0.6)); dlref=if(above(dlref,0),dlref+(dlpe-dlref)*min(1,dt/5),dlpe); isback=above(dlev,dlref*1.5)*above(dlev,0.4)*isjump; dpend=max(dpend,isback*above(time-lastdrop,2.5)*above(time-t0,1.5));",
    "isdrop=dpend; dpend=if(isdrop,0,dpend);",
    "lastdrop=if(isdrop,time,lastdrop); drop=max(isdrop,drop*pow(0.5,dt/0.8)); dcount=dcount+isdrop;",
    "q19=snare; q20=sncount; q21=hat; q22=energy; q23=drop; q24=dcount; q25=rush; q26=mid_att; q27=snrnd; q28=hcount; q29=tops;",
    # the hit channel: every kick, every drop and (when no kick landed in the last 0.35 s) a snare. No rate cap since
    # 10 Dec 2026 (it was at most one every 0.5 s, for the flash rule Benji lifted).
    "isstrobe=min(1,isbeat+issn*hi*above(bgap,0.35)+isdrop);",
    # Kick envelope (q1): every kick at full strength (it was 55% for a kick inside the old 0.5 s window).
    "flash=max(isbeat,flash*pow(0.80,60/max(fps,10)));",
    "laststrobe=if(isstrobe,time,laststrobe);",
    "strobe=max(isstrobe,strobe*pow(0.70,60/max(fps,10)));",
    "scount=scount+isstrobe; q10=scount; sdrop=if(isdrop,scount,sdrop); q30=scount-sdrop;",
    "q11=time-t0+seed*100; q12=seed;",
    "q1=flash; q2=bcount; q3=sbass; q4=travel; q5=rnd; q6=treb_att; q7=isbeat; q8=bass_att; q9=strobe;",
]

# ----------------------------------------------------------------- shared HLSL helpers

H_ROT = """float2 bc_rot(float2 p, float a)
{
    float c = cos(a);
    float s = sin(a);
    return float2(c*p.x - s*p.y, s*p.x + c*p.y);
}
"""
H_HASH = """float bc_hash(float2 p)
{
    return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453);
}
"""
H_HSV = """float3 bc_hsv(float h, float s, float v)
{
    float3 k = abs(frac(float3(h, h, h) + float3(1.0, 0.6667, 0.3333)) * 6.0 - float3(3.0, 3.0, 3.0)) - float3(1.0, 1.0, 1.0);
    return v * lerp(float3(1.0, 1.0, 1.0), saturate(k), s);
}
"""


def atlas_fn(name, cols, rows):
    return """sampler sampler_fw_bc_%(n)s;
float bc_%(n)s(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / %(c)s.0 + 0.001);
    float col = idx - row * %(c)s.0;
    return tex2D(sampler_fw_bc_%(n)s, float2((col + q.x) / %(c)s.0, (row + q.y) / %(r)s.0)).x * inb;
}
""" % {"n": name, "c": cols, "r": rows}


H_CELTIC = atlas_fn("celtic", 4, 2)
H_FASHION = atlas_fn("fashion", 4, 2)
H_WORDS = atlas_fn("words", 2, 8)

# The approved slogans: SLOGANS.txt at the pack root lists them, make_words.swift draws them into bc_slogans.png
# (2 x 24 cells, the same 1024 x 256 cell as the other lettering sheets). Every slogan preset cycles through the
# first NSLOG cells: write NSLOG in a shader and write_preset puts in the count, so the list can grow to 48.
H_SLOGAN_LIST = atlas_fn("slogans", 2, 24)
# Benji, 26 Nov evening: "too many displayed ... one slogan at a time and stick to it for a good while". So
# bc_slogans() ignores the line a preset asks for and shows one slogan per visit: picked by the preset's random seed
# when it comes on (q12) and moved on only by a drop (q24). Every slot of a multi-slogan preset (stacks, towers,
# marquees) shows that same line. Presets where the list is the point (Errortext P303, Weather Board, Newsroom,
# The Count) use H_SLOGAN_LIST, which shows the line asked for.
H_SLOGANS = H_SLOGAN_LIST.replace("""float bc_slogans(float2 p, float idx)
{
""", """float bc_slogans(float2 p, float idx)
{
    idx = floor(q12 * 9973.0) + 7.0 * q24;
    idx = idx - NSLOG * floor(idx / NSLOG);
""")
assert H_SLOGANS != H_SLOGAN_LIST


def slogan_count():
    lines = [l.strip() for l in open(os.path.join(_ROOT, "SLOGANS.txt"), encoding="utf-8")]
    a = lines.index("== APPROVED SLOGANS ==")
    b = lines.index("== END ==", a)
    n = len([l for l in lines[a + 1:b] if l and not l.startswith("#")])
    assert 1 <= n <= 48, "SLOGANS.txt: %d slogans, the sheet holds 1 to 48" % n
    return n


# Presets taken out of the set in the 26 Nov 2026 review. Their code stays in the builders; a build writes them to
# "Not in this set" at the pack root instead of the presets folder (or to BOG_OUT when that is set).
NOT_IN_SET = {"11 Crann Bethadh Breakdown", "15 Hiace Haute Couture", "109 Counting Sheep",
              # cut in the 26 Nov evening review
              "12 Morrigan Fashion Week", "14 Ladies Day at Newgrange", "21 Iron Age Hair Gel", "23 Bog Finds",
              "58 Children of the Night", "61 The Hooded Raver", "71 Mixtape", "74 Showband Tinsel",
              "75 Ceili Formations", "81 The Bog Den", "82 Bogbag", "86 Bingo Night", "87 The Sunday Pitch",
              "95 Lava Lamp", "96 Plasma Ball", "97 Magic Eye", "98 Pocket Sheep", "99 Dot-Matrix Banner",
              "100 Slide Night", "103 Biscuit Tin",
              # cut after the Denon test (too heavy to render)
              "126 House of Cards",
              # cut 27 Nov: the clean, bright, illustrated ones that didn't work on the night
              "85 Lotto Drum", "91 Dial-Up", "94 Calculator Words", "101 Bog Paint", "104 The Copybook", "106 Wild Atlantic",
              "108 Constellations", "111 Fingerpost", "112 The Merries", "113 Ninety-Nine", "114 Rainbow Road", "125 Solitaire Win",
              # cut 27 Nov, the vicious pass: keep the winners and work on those
              "55 The Joyce Tenner", "56 Wilde Pop", "57 Yeats' Gyres", "62 Harp Strings", "63 Fairy Lights", "64 Spirograph",
              "68 Douze Points", "69 Snake", "70 Defrag", "76 Parish Hall Disco", "83 Ident Ceili", "105 Lighthouse",
              "107 Jellyfish", "110 Neon Chipper", "116 Pick a Card", "117 Weather Board", "120 The Count", "49 Spud Slots",
              # cut 2 Dec (Benji: "the good room")
              "22 The Good Room"}
BENCH = os.path.join(_ROOT, "Not in this set")
H_KNOT = "sampler sampler_fw_bc_knot;\n"

# chromatic aberration + glow, used by most comp shaders
COMP_POST = """    float2 cdir = uv - float2(0.5, 0.5);
    float ab = 0.003 + 0.018 * q1;
    float3 col;
    col.x = tex2D(sampler_main, uv - cdir * ab + float2(0.0013, 0.0007)).x;
    col.y = tex2D(sampler_main, uv).y;
    col.z = tex2D(sampler_main, uv + cdir * ab - float2(0.0011, 0.0009)).z;
    col += GetBlur2(uv) * GLOW * 0.6;
"""


# ---- hand-made print finish, applied to every comp shader --------------------------------
# 'boiling' line wobble at 10 fps (hand-drawn animation), halftone dot screen, slight posterise,
# paper/toner grain at 12 fps, never-pure-black paper.  A few ALU ops + 2 small texture reads.
HM_BOIL = """    float bst = floor(q11 * 10.0);
    float2 uvb = uv + float2(sin(uv.y * 37.0 + bst * 1.7) + 0.5 * sin(uv.y * 91.0 - bst * 2.3), cos(uv.x * 41.0 - bst * 1.3) + 0.5 * cos(uv.x * 87.0 + bst * 2.9)) * 0.0012;
    float sgh = frac(sin(floor(uv.y * 11.0 + q27 * 5.0) * 91.7 + q20 * 13.1) * 43758.5453);
    uvb.x += (sgh - 0.5) * step(0.7, frac(sgh * 7.31)) * q19 * (0.03 + 0.10 * q25);
    float shk = floor(q11 * 60.0);
    uvb += (float2(frac(sin(shk * 12.9898) * 43758.5453), frac(sin(shk * 78.233) * 43758.5453)) - float2(0.5, 0.5)) * 0.02 * max(q25 - 0.5, 0.0) * q22;
    uvb = (uvb - float2(0.5, 0.5)) * (1.0 - 0.10 * q23) + float2(0.5, 0.5);
"""
# What the reaction layer does with each signal (HM_BOIL above moves the picture, HM_REACT below colours it):
#   snare q19   a few horizontal slices of the picture jump sideways for the length of the hit; bigger in a roll
#   rush  q25   camera shake once a roll or riser builds past halfway
#   drop  q23   the picture lunges 10% towards you and colour and brightness surge, easing off over about 2 s
#   energy q22  breakdowns sit at 70% brightness and muted colour, so the drop has somewhere to go
#   tops  q29   colour follows how present the highs are (filter sweeps drain it)
#   hats  q21   nothing here since 1 Dec 2026: the foil flecks (warm-white specks on every hat, Benji's "white dots")
#               are now the Mixer's opt-in "foil" post (mixer_parts/screens.py)
#   strobe q9   the hit channel (every kick, drop and lone snare): a brightness pop
# (The pack's own presets keep this layer; the Mixer Lab has a louder one, mixer.LAB_REACT.)
HM_REACT = """    float rxl = dot(col, float3(0.30, 0.55, 0.15));
    col = lerp(float3(rxl, rxl, rxl), col, (0.60 + 0.40 * q22) * (0.82 + 0.18 * q29) * 1.12 + 0.35 * q23);
    col *= (0.70 + 0.30 * q22) * (1.0 + 0.30 * q9 * q22 + 0.15 * q23);
"""
HM_PRINT = """    float2 hpx = uv * texsize.xy;
    float2 hrt = float2(hpx.x * 0.966 - hpx.y * 0.259, hpx.x * 0.259 + hpx.y * 0.966) / 6.0;
    float2 hcc = frac(hrt) - float2(0.5, 0.5);
    float hlm = dot(col, float3(0.30, 0.55, 0.15));
    float hdot = smoothstep(0.08, -0.08, length(hcc) - 0.62 * sqrt(saturate(hlm)));
    col = lerp(col, col * lerp(0.35, 1.25, hdot), 0.40);
    col = lerp(col, floor(col * 6.0 + float3(0.5, 0.5, 0.5)) / 6.0, 0.45);
    float gst = floor(q11 * 12.0);
    float grn = tex2D(sampler_noise_lq, uv * texsize.xy / 256.0 + float2(gst * 0.37, gst * 0.61)).x;
    col *= 0.90 + 0.14 * grn;
    float dst = step(0.996, tex2D(sampler_noise_lq, uv * 3.1 + float2(gst * 0.13, gst * 0.71)).y);
    col = lerp(col, float3(0.06, 0.05, 0.05), dst * 0.8);
    col = max(col, float3(0.045, 0.035, 0.03));
"""


HM_LIGHT = """    float gst = floor(q11 * 12.0);
    float grn = tex2D(sampler_noise_lq, uv * texsize.xy / 256.0 + float2(gst * 0.37, gst * 0.61)).x;
    col *= 0.92 + 0.12 * grn;
    col = max(col, float3(0.03, 0.025, 0.035));
"""


# Other finishes, by name: (boil, react, tail) in place of HM_BOIL, HM_REACT and HM_PRINT / HM_LIGHT. mixer.py adds
# "lab" (10 Dec 2026: the Mixer Lab's louder reaction layer); the pack's own presets keep "full" and "light".
FINISHES = {}


def handmade(comp, finish="full"):
    boil, react, tail = FINISHES.get(finish, (HM_BOIL, HM_REACT, HM_PRINT if finish == "full" else HM_LIGHT))
    head, body = comp.split("shader_body", 1)
    i = body.index("{") + 1
    body = body[:i] + "\n" + boil + re.sub(r"\buv\b", "uvb", body[i:])
    k = body.rindex("    ret = col;")
    body = body[:k] + react + tail + body[k:]
    return head + "shader_body" + body


def mark(src, name):
    """Declare one unused variable at the top of shader_body. projectM swallows shader errors and falls back
    to a default shader; a test tool that watches the GLSL going to the driver looks for this name."""
    head, body = src.split("shader_body", 1)
    i = body.index("{") + 1
    return head + "shader_body" + body[:i] + "\n    float %s = 0.0;" % name + body[i:]


def shader_lines(prefix, src):
    out = []
    for i, line in enumerate(src.strip("\n").split("\n"), 1):
        out.append("%s_%d=`%s" % (prefix, i, line))
    return "\n".join(out)


def write_preset(name, warp, comp, frame_extra=(), init_extra=(), finish="full"):
    os.makedirs(OUT, exist_ok=True)
    lines = [HEADER.rstrip("\n")]
    for i, l in enumerate(list(INIT) + list(init_extra), 1):
        lines.append("per_frame_init_%d=%s" % (i, l))
    for i, l in enumerate(list(FRAME) + list(frame_extra), 1):
        lines.append("per_frame_%d=%s" % (i, l))
    warp = re.sub(r"\btime\b", "q11", warp)
    comp = re.sub(r"\btime\b", "q11", handmade(comp, finish))
    if "NSLOG" in warp + comp:
        n = "%d.0" % slogan_count()
        warp, comp = re.sub(r"\bNSLOG\b", n, warp), re.sub(r"\bNSLOG\b", n, comp)
    warp, comp = mark(warp, "bcmark_w"), mark(comp, "bcmark_c")
    lines.append(shader_lines("warp", warp))
    lines.append(shader_lines("comp", comp))
    out = BENCH if name in NOT_IN_SET and not os.environ.get("BOG_OUT") else OUT
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, PREFIX + name + ".milk")
    with open(path, "w", newline="\r\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


# ---- 'fx' layer for Vols 1-3: phrase engine, echo trails, kick punch, text-safe symmetry, colour grade ----
# Modelled on (and q13-q16 compatible with) the amp layer in build_presets4.py, kept here so Vols 1-3 do not
# depend on that file.  Differences: the echo can also move in steps (one jump per kick -> crisp ghost
# copies instead of smear), the symmetry is applied to the picture only so slogans drawn afterwards in the
# comp shader stay readable, and q17/q18 are exported for palette changes and kick-driven spin.
def fx_frame(modes=1, zoom=0.012, spin=0.004, decay=0.90, kick=0.025, kstep=0.0, rstep=0.0, flip=True, phrase=8):
    init = ["phr=0; lastph=time; kmode=0; krot=0; edir=%s; sdir=if(above(rand(2),0),1,-1);"
            % ("if(above(rand(2),0),1,-1)" if flip else "1")]
    fr = ["newph=above(time-lastph,%g)*isstrobe; lastph=if(newph,time,lastph); phr=phr+newph;" % phrase]
    if modes > 1:
        fr.append("kmode=if(newph,kmode+1+rand(%d),kmode); kmode=kmode-%d*floor(kmode/%d);" % (modes - 1, modes, modes))
    if flip:
        fr.append("edir=if(newph,-edir,edir);")
    fr.append("sdir=if(newph*above(rand(10),3),-sdir,sdir);")
    fr.append("q13=pow(1-edir*(%.4f+%.4f*flash),60/max(fps,10))*(1-edir*%.4f*isbeat);" % (zoom, kick, kstep))
    fr.append("q14=sdir*((%.4f+0.004*min(sbass,2.5))*60/max(fps,10)+%.4f*isbeat);" % (spin, rstep))
    fr.append("krot=krot+sdir*(0.25+2.5*flash)/max(fps,10);")
    fr.append("q15=kmode; q16=pow(%.3f,60/max(fps,10)); q17=phr; q18=krot;" % decay)
    return init, fr


def fx_echo(key=None, hue=0.0, beat_tint=None):
    """Warp-shader snippet: 'echo' = last frame, zoomed/spun by q13/q14 and faded by q16 (1 texture read).
    key: only pixels brighter than this echo (keeps dim backgrounds out of the trail).
    hue: channel rotation per frame.  beat_tint: float3 multiplied in on beat frames only (stepped ghosts)."""
    code = """    float2 ecc = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ecs = sin(q14);
    float ecn = cos(q14);
    ecc = float2(ecc.x * ecn - ecc.y * ecs, ecc.x * ecs + ecc.y * ecn) * q13;
    float2 euv = ecc / aspect.xy + float2(0.5, 0.5);
    float3 echo = tex2D(sampler_main, euv).xyz * q16 * step(abs(euv.x - 0.5), 0.5) * step(abs(euv.y - 0.5), 0.5);
"""
    if key is not None:
        code += "    echo *= smoothstep(%.3f, %.3f, max(echo.x, max(echo.y, echo.z)));\n" % (key, key + 0.12)
    if hue:
        code += "    echo = lerp(echo, echo.yzx, %.3f);\n" % hue
    if beat_tint:
        code += "    echo = lerp(echo, echo * %s, q7);\n" % beat_tint
    return code


def kpost(glow, punch=0.05, modes=None, ab="0.003 + 0.018 * q1"):
    """COMP_POST with a zoom punch on the kick and, optionally, phrase-switched symmetry (q15):
    0 normal, 1 left/right mirror, 2 four-way mirror, 3 six-fold rotating kaleidoscope, 4 2x2 mirrored tiles.
    Only the picture fetch is folded; 'uv' is untouched, so overlays drawn later are not mirrored."""
    code = """    float2 kq = (uv - float2(0.5, 0.5)) * aspect.xy;
    kq = kq / (1.0 + %.3f * q1);
""" % punch
    if modes and len(modes) > 1:
        kmv = "%.1f" % modes[0]
        for i, m in enumerate(modes[1:], 1):
            kmv = "lerp(%s, %.1f, step(%.1f, q15))" % (kmv, m, i - 0.5)
        code += "    float kmv = %s;\n" % kmv
        # only the maths for the modes this preset actually uses is emitted
        if 1 in modes or 2 in modes:
            code += """    float km2 = step(1.5, kmv) * step(kmv, 2.5);
    kq.x = lerp(kq.x, abs(kq.x), step(0.5, kmv) * step(kmv, 1.5) + km2);
    kq.y = lerp(kq.y, abs(kq.y), km2);
"""
        if 3 in modes:
            code += """    float kr = length(kq);
    float ka = atan2(kq.y, kq.x);
    float kf = ka - 1.0471976 * floor(ka / 1.0471976);
    kf = abs(kf - 0.5235988) + q4 * 0.15;
    kq = lerp(kq, float2(cos(kf), sin(kf)) * kr, step(2.5, kmv) * step(kmv, 3.5));
"""
        if 4 in modes:
            code += "    kq = lerp(kq, kq * 2.0, step(3.5, kmv));\n"
        code += """    float2 kuv = kq / aspect.xy + float2(0.5, 0.5);
    kuv = float2(1.0, 1.0) - abs(float2(1.0, 1.0) - frac(kuv * 0.5) * 2.0);
"""
    else:
        code += "    float2 kuv = kq / aspect.xy + float2(0.5, 0.5);\n"
    code += """    float2 cdir = kuv - float2(0.5, 0.5);
    float ab = %s;
    float3 col;
    col.x = tex2D(sampler_main, kuv - cdir * ab + float2(0.0013, 0.0007)).x;
    col.y = tex2D(sampler_main, kuv).y;
    col.z = tex2D(sampler_main, kuv + cdir * ab - float2(0.0011, 0.0009)).z;
    col += GetBlur2(kuv) * %.3f;
""" % (ab, glow * 0.6)
    return code


def grade(sat=1.25, gain=1.0):
    """Saturation / gain lift just before the print finish (3 ALU ops)."""
    return """    float gdl = dot(col, float3(0.30, 0.55, 0.15));
    col = saturate(lerp(float3(gdl, gdl, gdl), col, %.2f) * %.2f);
""" % (sat, gain)


PRESETS = []


def preset(name, finish="full", fx=None):
    def deco(fn):
        PRESETS.append((name, fn, finish, fx))
        return fn
    return deco


# ================================================================= 01 Knotwork Wormhole
@preset("01 Knotwork Wormhole", fx=dict(modes=3))
def p01():
    # two-colour banded tunnel that spins with the kick (q18); the colour pair changes every phrase (q17)
    warp = H_KNOT + H_HSV + H_ROT + """shader_body
{
    float2 c = bc_rot((uv - float2(0.5, 0.5)) * aspect.xy, q18 * 0.4);
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x);
    float a2 = atan2(-c.y, -c.x);
    float z = 0.11 / r + q4 * 1.4;
    float tw = z * 0.06;
    float k1 = tex2D(sampler_fw_bc_knot, float2(a * 0.6366198 + tw, z)).x;
    float k2 = tex2D(sampler_fw_bc_knot, float2(a2 * 0.6366198 + tw, z)).x;
    float k = lerp(k1, k2, step(c.x, 0.0));
    float depth = saturate(r * 3.2);
    float par = step(0.5, frac(z));
    float hb = 0.33 + q17 * 0.23;
    float3 cA = bc_hsv(hb, 0.9, 1.0);
    float3 cB = bc_hsv(hb + 0.47, 0.85, 1.0);
    // bring the two inks to the same brightness, so bands passing do not pulse the whole screen
    float3 lw = float3(0.25, 0.60, 0.15);
    float lA = dot(cA, lw);
    float lB = dot(cB, lw);
    cA = saturate(cA * min(1.6, 0.48 / lA));
    cB = saturate(cB * min(1.6, 0.48 / lB));
    float kk = k * k * (3.0 - 2.0 * k);
    float3 tun = lerp(cA, cB, par) * kk;
    tun = lerp(tun, float3(1.0, 0.9, 0.55), smoothstep(0.80, 1.0, k) * 0.6);
    tun *= depth * (0.75 + 0.45 * q9);
    float rp = 0.04 + (1.0 - q9) * 0.6;
    tun += float3(1.0, 0.95, 0.8) * smoothstep(0.035, 0.0, abs(r - rp)) * q9 * 0.9;
    ret = tun;
}
"""
    comp = H_CELTIC + H_ROT + """shader_body
{
""" + kpost(0.55, punch=0.06, modes=(0, 2, 3)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float sz = 0.17 + 0.07 * q1;
    float tri = bc_celtic(bc_rot(c, -time * 1.1 - q2 * 0.5) / sz, 0.0);
    float halo = saturate(1.0 - length(c) / (sz * 0.75));
    col *= 1.0 - halo * 0.85;
    col = lerp(col, float3(1.0, 0.82, 0.35) * (1.0 + 0.9 * q1), tri);
    col *= 1.0 - 0.5 * dot(c, c);
    float m4 = q10 - 4.0 * floor(q10 / 4.0);
    float inv = step(2.5, m4) * q9 * q9;
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, inv);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 02 Flower of Life Pressure
@preset("02 Flower of Life Pressure")
def p02():
    fol = """float bc_fol(float2 p, float r)
{
    float d = 10.0;
    float fi = -2.0;
    for (int i = 0; i < 5; i++)
    {
        float fj = -2.0;
        for (int j = 0; j < 5; j++)
        {
            float2 cc = float2(fi + fj * 0.5, fj * 0.8660254) * r;
            float inside = step(length(cc), 2.0 * r + 0.001);
            float dd = abs(length(p - cc) - r);
            d = min(d, lerp(10.0, dd, inside));
            fj += 1.0;
        }
        fi += 1.0;
    }
    d = min(d, abs(length(p) - 3.0 * r));
    return d;
}
"""
    # hue now walks round the wheel every 4 strobes (was gold <-> blue only, on the raw beat count), richer saturation,
    # and 'pressure' ripples hug the lines (free: reuses the distance already computed)
    warp = H_ROT + H_HSV + fol + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 pc = bc_rot(c * 0.955, 0.012 + 0.01 * sin(time * 0.3)) / aspect.xy + float2(0.5, 0.5);
    float3 prev = tex2D(sampler_main, pc).xyz * (0.84 - 0.08 * q1);
    float r = 0.075 * (1.0 + 0.28 * q1);
    float d = bc_fol(bc_rot(c, time * 0.25 + q2 * 0.2618), r);
    float line1 = smoothstep(0.0030 + 0.002 * q1, 0.0, d);
    float d2 = bc_fol(bc_rot(c, -time * 0.12), r * 2.3);
    float line2 = smoothstep(0.0035, 0.0, d2);
    float hue = 0.12 + 0.19 * floor(q10 / 4.0) + 0.04 * sin(time * 0.5);
    float3 gold = bc_hsv(hue, 0.80, 1.25);
    float3 teal = bc_hsv(hue + 0.42, 0.90, 1.0);
    float rip = (0.5 + 0.5 * cos(d * 420.0 - q4 * 9.0)) * smoothstep(0.035, 0.004, d);
    ret = max(prev, gold * line1 + teal * (line2 * 0.7 + rip * 0.30));
}
"""
    comp = """shader_body
{
""" + kpost(0.45, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.7 * dot(c, c);
    col += float3(1.0, 0.95, 0.85) * q9 * q9 * 0.2;
    float glt = saturate(q6 - 1.25);
    col = lerp(col, col.zxy, glt);
""" + grade(1.3, 1.1) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 03 Fairy Fort Fractal
@preset("03 Fairy Fort Fractal")
def p03():
    warp = H_HSV + H_ROT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float zm = 1.25 + 0.25 * sin(time * 0.07) - 0.12 * q1;
    float2 z = bc_rot(c, time * 0.03) * zm + float2(0.0, -0.08);
    float2 prm = float2(0.86 + 0.05 * sin(time * 0.11), 0.62 + 0.06 * cos(time * 0.09) + 0.03 * q3);
    float acc = 0.0;
    float mn = 10.0;
    for (int i = 0; i < 11; i++)
    {
        z = abs(z) / (dot(z, z) + 0.0004) - prm;
        float l = length(z);
        acc += exp(-l * 3.0);
        mn = min(mn, l);
    }
    float hue = 0.30 + 0.10 * sin(acc * 0.6 + time * 0.1) + 0.45 * step(0.75, frac(q2 / 16.0));
    float3 f = bc_hsv(hue, 0.75, saturate(acc * 0.22)) + float3(1.0, 0.85, 0.5) * exp(-mn * 18.0) * 0.8;
    float3 prev = tex2D(sampler_main, uv).xyz;
    ret = lerp(prev, f, 0.55);
}
"""
    # 26 Nov evening review ("wherever we have the Stonehenge ... can we get traced images?"): the drawn stone circle
    # is replaced by photographs (places.py): the Kilmogue portal tomb in Co. Kilkenny between two real standing
    # stones and two more further off, under the real moon. They stand in silhouette with the moonlight just catching
    # the stone, and the lightning (the capped strobe) lights them up for a moment.
    from places import H_PHL
    comp = H_PHL + """float2 bc_stone(float2 c, float2 at, float sz, float idx, float2 acc)
{
    float v = bc_ph_land((c - at) / sz, idx);
    float s = smoothstep(0.10, 0.18, v);
    return float2(max(acc.x, s), lerp(acc.y, saturate((v - 0.25) / 0.75), s));
}
shader_body
{
""" + COMP_POST.replace("GLOW", "0.5") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float sky = saturate((0.30 - c.y) * 3.0);
    col += float3(0.9, 0.95, 1.0) * q9 * q9 * sky * 0.9;
    float2 mpos = float2(0.30, -0.165);
    float mv = bc_ph_land((c - mpos) / 0.13, 11.0);
    float ms = smoothstep(0.10, 0.18, mv);
    col += float3(0.45, 0.50, 0.60) * smoothstep(0.13, 0.055, length(c - mpos)) * 0.35 * (1.0 - ms);
    col = lerp(col, float3(1.0, 0.97, 0.88) * (0.30 + 0.80 * saturate((mv - 0.25) / 0.75)), ms);
    float2 sk = bc_stone(c, float2(-0.17, 0.171), 0.14, 9.0, float2(0.0, 0.0));
    sk = bc_stone(c * float2(-1.0, 1.0), float2(-0.205, 0.185), 0.12, 15.0, sk);
    sk = bc_stone(c, float2(0.02, 0.066), 0.40, 4.0, sk);
    sk = bc_stone(c, float2(-0.34, 0.115), 0.30, 9.0, sk);
    sk = bc_stone(c * float2(-1.0, 1.0), float2(-0.37, 0.132), 0.26, 15.0, sk);
    float st = sk.x;
    float tone = sk.y;
    float3 lit = float3(0.62, 0.66, 0.78) * tone * tone * (0.24 + 0.95 * q9 * q9) + float3(0.10, 0.08, 0.12) * q1 * tone;
    col = lerp(col, float3(0.005, 0.006, 0.012) + lit, st);
    col = lerp(col, float3(0.02, 0.03, 0.02), step(0.255, c.y));
    col *= 1.0 - 0.8 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 04 High Cross Gabber Strobe
@preset("04 High Cross Gabber Strobe", fx=dict(modes=2, zoom=0.0, kick=0.0, kstep=0.22, spin=0.0, decay=0.978, flip=False))
def p04():
    # was grey stone on grey-green fog. Now bone-white stone with red ghosts: the feedback buffer holds
    # only the symbol, and every kick pushes the earlier symbols one step outward and reddens them
    # (stepped echo -> crisp nested copies, no smear). A red shock ring leaves the centre on each
    # rate-capped strobe. Emerald knotwork ground is laid under it in the comp shader.
    # 26 Nov evening review ("anything drawn really, can we get traced images?"): every other strobe the stamp is a
    # real stone cut out of a photograph (places.py) instead of a symbol: Muiredach's high cross at Monasterboice,
    # the Kilmogue dolmen, a standing stone, the Newgrange entrance stone. The drawn stone circle is gone.
    from places import H_PHL
    warp = H_CELTIC + H_PHL + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo(beat_tint="float3(1.0, 0.42, 0.52)") + """    float hstep = floor(q10 / 2.0);
    float isreal = step(0.5, frac(q10 * 0.5));
    float idx = hstep - 7.0 * floor(hstep / 7.0);
    float m = bc_celtic(c / (0.40 + 0.03 * q19), idx) * (1.0 - isreal);
    float ri = hstep - 4.0 * floor(hstep / 4.0);
    float rc = 7.0 * step(ri, 0.5) + 4.0 * step(0.5, ri) * step(ri, 1.5) + 9.0 * step(1.5, ri) * step(ri, 2.5) + 12.0 * step(2.5, ri);
    float rv = bc_ph_land(c / (0.50 + 0.03 * q19), rc);
    float rs = smoothstep(0.10, 0.18, rv) * isreal;
    float rp = 0.10 + (1.0 - q9) * 0.5;
    float3 col = echo + float3(1.0, 0.15, 0.25) * smoothstep(0.02, 0.0, abs(length(c) - rp)) * q9;
    col = lerp(col, float3(0.96, 0.94, 0.86) * (0.8 + 0.4 * q9), m);
    col = lerp(col, float3(0.96, 0.94, 0.86) * (0.30 + 0.85 * saturate((rv - 0.25) / 0.75)) * (0.8 + 0.4 * q9), rs);
    ret = col;
}
"""
    comp = H_KNOT + """shader_body
{
""" + kpost(0.35, punch=0.09, modes=(0, 4)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float kn = tex2D(sampler_fw_bc_knot, c * 2.4 + float2(time * 0.02, -q4 * 0.05)).x;
    float3 ground = float3(0.05, 0.62, 0.34) * kn + float3(0.95, 0.78, 0.22) * smoothstep(0.80, 1.0, kn) * 0.55;
    col = max(col, ground * (0.50 + 0.50 * smoothstep(0.08, 0.45, length(c))));
    float s = q9 * q9;
    float3 strobe = float3(1.0, 1.0, 1.0) - col;
    col = lerp(col, strobe, step(0.55, q9));
    col += float3(0.9, 1.0, 0.9) * s * 0.15;
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 05 Triskele Heel Vortex
@preset("05 Triskele Heel Vortex", fx=dict(modes=2, zoom=0.0015, kick=0.0, kstep=0.20, rstep=0.30, spin=0.006, decay=0.990, flip=False))
def p05():
    # shared sprite maths: triskele most of the time, a pink stiletto on beats 6-7 of every 8
    sprite = """    float ph = q2 - 8.0 * floor(q2 / 8.0);
    float heel = step(5.5, ph);
    float sz = SIZE;
    float2 sp = bc_rot(c, -time * 2.2) / sz;
    float m = lerp(bc_celtic(sp, 0.0), bc_fashion(sp * 1.15, 0.0), heel);
    float hue = frac(q2 * 0.13);
    float3 tint = lerp(bc_hsv(hue, 0.85, 1.0), float3(1.0, 0.22, 0.62), heel);
"""
    # was a small sprite on black with a faint smear. Now the feedback buffer is stamped once per kick,
    # and each kick throws the earlier stamps one step out and round: a spiral staircase of crisp,
    # differently coloured copies. A 3-arm spiral ground (comp shader) turns underneath.
    warp = H_CELTIC + H_FASHION + H_ROT + H_HSV + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo(beat_tint="float3(0.84, 0.84, 0.84)") + sprite.replace("SIZE", "0.30") + """    ret = max(echo, tint * m * q7);
}
"""
    comp = H_CELTIC + H_FASHION + H_ROT + H_HSV + """shader_body
{
""" + kpost(0.35, punch=0.06, modes=(0, 2)) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + sprite.replace("SIZE", "0.30 + 0.055 * q1") + """    float r = length(c);
    float arms = frac(atan2(c.y, c.x) * 0.4774648 + log(r + 0.02) * 0.9 - q4 * 0.35 + q18 * 0.1);
    float arm = smoothstep(0.0, 0.06, arms) * smoothstep(0.5, 0.44, arms) * smoothstep(0.04, 0.2, r);
    col = max(col, bc_hsv(q10 * 0.13 + 0.55, 0.9, 0.85) * arm);
    col = max(col, bc_hsv(q10 * 0.13 + 0.05, 0.85, 0.20) * (1.0 - arm) * smoothstep(0.04, 0.2, r));
    col *= 1.0 - 0.5 * dot(c, c);
    float halo = smoothstep(sz * 0.52, sz * 0.2, r);
    col *= 1.0 - 0.8 * halo;
    col = lerp(col, tint * (1.0 + 0.25 * q1), m);
    col += float3(1.0, 1.0, 1.0) * q9 * q9 * q9 * 0.12;
    ret = col;
}
"""
    return warp, comp


# ================================================================= 06 Runway at Newgrange
@preset("06 Runway at Newgrange")
def p06():
    # tune-up: hotter sky, neon perspective grid on the (previously black) ground beside the runway,
    # runway colour swaps pink/cyan every second strobe, brighter knotwork, kick punch.
    # 26 Nov evening review ("we need traced images"): Newgrange itself now sits on the horizon (a photograph of the
    # mound and its white quartz wall) with the solstice sun rising behind it, the Celtic medallion turning in the
    # sun; the drawn model and stone circle are replaced by cut-outs of photographs (places.py): models from 1950s-70s
    # Dutch fashion shows, each walk a different one, mirrored every other beat for the next step, and real
    # standing stones beside the runway.
    from places import H_PHL
    warp = H_CELTIC + H_PHL + H_KNOT + H_HASH + H_ROT + H_HSV + """float2 bc_stone(float2 c, float2 at, float sz, float idx, float2 acc)
{
    float v = bc_ph_land((c - at) / sz, idx);
    float s = smoothstep(0.10, 0.18, v);
    return float2(max(acc.x, s), lerp(acc.y, saturate((v - 0.25) / 0.75), s));
}
shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hz = -0.03;
    float3 sky = lerp(float3(0.50, 0.06, 0.42), float3(0.03, 0.01, 0.10), saturate((hz - c.y) * 3.5));
    float2 sunp = c - float2(0.0, -0.140);
    float sund = length(sunp);
    sky += float3(1.0, 0.45, 0.35) * smoothstep(0.34, 0.0, sund) * (0.30 + 0.15 * q1);
    float med = bc_celtic(bc_rot(sunp, time * 0.15) / 0.17, 6.0);
    float disc = smoothstep(0.086, 0.081, sund);
    sky = lerp(sky, lerp(float3(1.0, 0.50, 0.30), float3(1.0, 0.93, 0.78), med) * (0.80 + 0.30 * q1), disc);
    float nv = bc_ph_land((c - float2(0.0, hz - 0.49 * 0.64)) / 0.64, 8.0);
    float nt = saturate((nv - 0.25) / 0.75);
    float3 ngc = lerp(float3(0.06, 0.01, 0.09), float3(0.55, 0.20, 0.42), smoothstep(0.10, 0.45, nt));
    ngc = lerp(ngc, float3(1.0, 0.88, 0.95), smoothstep(0.55, 0.85, nt));
    sky = lerp(sky, ngc * (0.85 + 0.25 * q1), smoothstep(0.10, 0.18, nv));
    float3 col = sky;
    float fy = c.y - hz;
    float isfloor = step(0.0, fy);
    float depth = 0.06 / max(fy, 0.002);
    float fx = c.x * depth;
    float2 fuv = float2(fx * 2.0, depth - time * 0.6);
    float run = step(abs(fx), 0.16);
    float k = tex2D(sampler_fw_bc_knot, fuv).x;
    float grid = saturate(step(frac(fx * 3.0), 0.10) + step(frac(depth * 1.5 - time * 0.9), 0.12));
    float3 floorc = float3(0.07, 0.02, 0.09) + float3(0.75, 0.12, 0.80) * grid;
    float3 runb = lerp(float3(1.0, 0.35, 0.75), float3(0.25, 0.90, 1.0), step(0.5, frac(q10 * 0.25)));
    float3 runc = lerp(float3(0.85, 0.75, 0.85), runb, 0.5 + 0.5 * sin(depth * 2.0 - time * 3.0)) * (0.32 + 0.50 * k);
    float3 fcol = lerp(floorc, runc, run);
    float lamp = step(abs(abs(fx) - 0.175), 0.008) * step(0.6, frac(depth * 3.0 - time * 2.0));
    fcol += float3(1.0, 0.8, 0.95) * lamp * (0.4 + 1.2 * q1);
    fcol *= saturate(fy * 9.0 + 0.15);
    col = lerp(col, fcol, isfloor);
    float m = frac(time * 0.11);
    float ssz = 0.10 + 0.50 * m * m;
    float feet = hz + 0.02 + 0.20 * m * m + 0.04 * ssz;
    float2 mq = (c - float2(0.0, feet - 0.49 * ssz)) / ssz;
    mq.x *= 1.0 - 2.0 * step(0.5, frac(q2 * 0.5));
    float who = 13.0 + step(0.5, frac(floor(time * 0.11) * 0.5));
    float mv = bc_ph_land(mq, who);
    float mtone = saturate((mv - 0.25) / 0.75);
    float fade = smoothstep(0.0, 0.08, m) * smoothstep(1.0, 0.9, m);
    float3 mcol = lerp(float3(0.20, 0.02, 0.18), float3(1.0, 0.92, 0.97), smoothstep(0.15, 0.60, mtone));
    col = lerp(col, mcol * (0.90 + 0.30 * q1), smoothstep(0.10, 0.18, mv) * fade);
    float2 sk = bc_stone(c, float2(-0.30, 0.06 - 0.49 * 0.22), 0.22, 9.0, float2(0.0, 0.0));
    sk = bc_stone(c, float2(-0.43, 0.03 - 0.49 * 0.16), 0.16, 15.0, sk);
    sk = bc_stone(c * float2(-1.0, 1.0), float2(-0.30, 0.06 - 0.49 * 0.22), 0.22, 15.0, sk);
    sk = bc_stone(c * float2(-1.0, 1.0), float2(-0.43, 0.03 - 0.49 * 0.16), 0.16, 9.0, sk);
    col = lerp(col, float3(0.01, 0.0, 0.02) + float3(0.70, 0.16, 0.55) * sk.y * sk.y * (0.30 + 0.60 * q1), sk.x);
    float2 g = c * float2(14.0, 14.0);
    float2 cell = floor(g);
    float2 fp = frac(g) - float2(0.5, 0.5);
    float tf = floor(time * 9.0);
    float fl = step(0.975 - 0.03 * saturate(q6 - 0.9), bc_hash(cell + float2(tf, tf * 1.7)));
    float spark = smoothstep(0.22, 0.0, length(fp)) + smoothstep(0.05, 0.0, abs(fp.x)) * smoothstep(0.5, 0.0, abs(fp.y)) + smoothstep(0.05, 0.0, abs(fp.y)) * smoothstep(0.5, 0.0, abs(fp.x));
    float side = step(0.17, abs(c.x)) * step(c.y, 0.05) * step(-0.2, c.y);
    col += float3(1.0, 1.0, 1.0) * fl * side * spark * 1.6;
    ret = col;
}
"""
    # the caption is NEWGRANGE FASHION WEEK (it used to pick any line of the old fashion-house sheet, which has places
    # outside Kilkenny on it; the approved slogans came out of the picture-led presets in the 26 Nov evening review)
    comp = H_WORDS + """shader_body
{
""" + kpost(0.7, punch=0.04) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ph = q2 - 8.0 * floor(q2 / 8.0);
    float show = step(5.5, ph);
    float2 wq = (c - float2(0.0, -0.215)) / float2(0.80, 0.20);
    float w = bc_words(wq, 10.0);
    col = lerp(col, float3(0.02, 0.0, 0.04), step(abs(c.y + 0.215), 0.034) * show * 0.7);
    col = lerp(col, float3(1.0, 1.0, 1.0), w * show);
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 07 Heel Storm
@preset("07 Heel Storm", fx=dict())
def p07():
    # 26 Nov evening review: "needs less slogans, more visuals". The storm is now three layers deep (small
    # dim items far off, big ones close, each layer falling at its own speed, with drop shadows under the near
    # ones). kick: the near layer swells. snare: a scatter of near items flips to a hot negative for the hit.
    # hats: glints on the near items. drop: the storm twists into a vortex that unwinds over six flashes.
    # No slogans (Benji, later the same evening: slogans only where they are the point).
    warp = H_FASHION + H_KNOT + H_HASH + H_ROT + H_HSV + """shader_body
{
    float2 c = bc_rot((uv - float2(0.5, 0.5)) * aspect.xy, 0.22 * sin(q18 * 0.6));
    float vort = saturate(1.0 - q30 / 6.0) * step(0.5, q24);
    c = bc_rot(c, vort * 0.55 * sin(q11 * 0.9) / (length(c) + 0.18));
    float2 kuv = c * 2.2 + float2(time * 0.05, time * 0.08);
    float k = tex2D(sampler_fw_bc_knot, kuv).x;
    float bph = q17 - 3.0 * floor(q17 / 3.0);
    float3 col = bc_hsv(0.36 + 0.21 * bph + 0.03 * sin(time * 0.2), 0.85, 0.40) * k + float3(0.0, 0.03, 0.02);
    float fl = 0.0;
    for (int L = 0; L < 3; L++)
    {
        float near = fl * 0.5;
        float cs = 0.095 + 0.205 * near * near;
        float2 pc = c + float2(time * (0.02 + 0.03 * near) + fl * 0.37, -q4 * lerp(0.08, 0.26, near) + fl * 0.61);
        float2 id = floor(pc / cs);
        float2 lp = (pc / cs) - id - float2(0.5, 0.5);
        float h = bc_hash(id + float2(fl * 13.0, 0.0));
        float h2 = bc_hash(id + float2(19.1, 7.3 + fl * 5.0));
        float pick = floor(h * 6.0);
        float idx = pick + step(2.5, pick) * 2.0;
        float sz = 0.70 + 0.10 * h2 + 0.22 * q1 * near;
        float spin = (h - 0.5) * 6.0 + time * (h2 - 0.5) * (2.0 + 2.0 * near);
        float2 sp = bc_rot(lp, spin) / sz;
        float edge = step(abs(lp.x), 0.48) * step(abs(lp.y), 0.48);
        float keep = step(lerp(0.55, 0.30, near), h2) * edge;
        float shad = smoothstep(0.40, 0.56, bc_fashion(bc_rot(lp - float2(0.05, 0.07), spin) / sz, idx)) * keep * near;
        col *= 1.0 - 0.55 * shad;
        float rim = smoothstep(0.40, 0.56, bc_fashion(sp * 0.92, idx)) * keep;
        col = lerp(col, float3(0.02, 0.01, 0.03), rim * (0.45 + 0.5 * near));
        float m = bc_fashion(sp, idx) * keep;
        float cover = smoothstep(0.40, 0.56, m);
        float shade = lerp(0.28, 1.30, saturate((m - 0.55) / 0.45));
        float3 tint = lerp(float3(1.0, 0.25, 0.68), float3(1.0, 0.84, 0.30), step(0.62, h));
        tint = lerp(tint, float3(0.97, 0.95, 0.90), step(h, 0.16));
        tint = lerp(tint * float3(0.45, 0.55, 0.75), tint, 0.35 + 0.65 * near);
        float neg = step(0.75, bc_hash(id + float2(q20, 3.0))) * q19 * step(1.5, fl);
        float3 ink = lerp(tint * shade * (0.9 + 0.3 * q9 * near), float3(1.0, 0.95, 0.30) - tint * shade * 0.8, neg);
        col = lerp(col, ink, cover);
        float2 gp = lp - float2(0.12, -0.10) * sz;
        float star = saturate(1.0 - abs(gp.x) * 60.0) * saturate(1.0 - abs(gp.y) * 9.0) + saturate(1.0 - abs(gp.y) * 60.0) * saturate(1.0 - abs(gp.x) * 9.0);
        col += float3(1.0, 1.0, 1.0) * star * q21 * cover * step(0.5, bc_hash(id + float2(q28, 1.0))) * near;
        fl += 1.0;
    }
    ret = col;
}
"""
    comp = """shader_body
{
""" + kpost(0.45, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.45 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 08 Maison du Bog
@preset("08 Maison du Bog")
def p08():
    warp = H_FASHION + H_KNOT + H_ROT + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ph = q10 - 4.0 * floor(q10 / 4.0);
    float3 pA = float3(1.0, 0.30, 0.65);
    float3 pB = float3(0.02, 0.02, 0.02);
    float3 pC = float3(0.08, 0.32, 0.16);
    float3 pD = float3(0.95, 0.78, 0.30);
    float3 bgc = pA * step(ph, 0.5) + pB * step(0.5, ph) * step(ph, 1.5) + pC * step(1.5, ph) * step(ph, 2.5) + pD * step(2.5, ph);
    float3 fgc = pB * step(ph, 0.5) + pA * step(0.5, ph) * step(ph, 1.5) + pD * step(1.5, ph) * step(ph, 2.5) + pC * step(2.5, ph);
    float idx = floor(q5 * 8.0);
    idx = idx - step(2.5, idx) * step(idx, 4.5) * 3.0;
    float sz = 0.33 * (1.0 + 0.12 * q1);
    float m = bc_fashion(bc_rot(c - float2(0.0, -0.045), 0.08 * sin(time * 1.3)) / sz, idx);
    float3 col = lerp(bgc, fgc, m);
    float edge = max(abs(c.x) - 0.42, abs(c.y) - 0.205);
    float frm = step(0.0, edge);
    float k = tex2D(sampler_fw_bc_knot, c * 3.0 + float2(time * 0.1, 0.0)).x;
    col = lerp(col, lerp(fgc, float3(1.0, 1.0, 1.0), 0.3) * (0.3 + 0.8 * k), frm);
    col = lerp(col, float3(0.0, 0.0, 0.0), step(abs(edge + 0.004), 0.003));
    ret = col;
}
"""
    comp = H_WORDS + H_HASH + """shader_body
{
    float glt = saturate((q6 - 1.15) * 2.0);
    float2 u2 = uv;
    float band = floor(uv.y * 28.0 + floor(time * 18.0));
    u2.x += (bc_hash(float2(band, 3.1)) - 0.5) * 0.12 * glt * step(0.6, bc_hash(float2(band, 9.7)));
    float3 col = tex2D(sampler_main, u2).xyz;
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float wsel = floor(q2 / 8.0);
    wsel = wsel - 16.0 * floor(wsel / 16.0);
    float w = bc_words((c - float2(0.0, 0.158)) / float2(0.56, 0.14), wsel);
    float ph = q10 - 4.0 * floor(q10 / 4.0);
    float3 pA = float3(1.0, 0.30, 0.65);
    float3 pB = float3(0.02, 0.02, 0.02);
    float3 pC = float3(0.08, 0.32, 0.16);
    float3 pD = float3(0.95, 0.78, 0.30);
    float3 wc = pB * step(ph, 0.5) + pA * step(0.5, ph) * step(ph, 1.5) + pD * step(1.5, ph) * step(ph, 2.5) + pC * step(2.5, ph);
    col = lerp(col, wc, w);
    col.x = lerp(col.x, tex2D(sampler_main, u2 + float2(0.01 * glt, 0.0)).x, glt);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 09 Handbag Kaleidoscope
@preset("09 Handbag Kaleidoscope", fx=dict(zoom=0.0, kick=0.0, kstep=0.13, rstep=0.5236, spin=0.003, decay=0.990, flip=False))
def p09():
    # was mostly black with the items cut off by the top and bottom edges. Now: inner ring pulled in so
    # it fits, a second ring of bigger items outside it, a mandala ground in the folded space, and the
    # feedback buffer is stamped once per kick, each kick throwing earlier stamps one step out and 30
    # degrees round, so the rings leave crisp interleaved ghosts instead of a smear. 26 Nov 2026: the items are
    # cut out of photographs now (bc_fashion holds them as a three-tone print), drawn solid with the photo's shading.
    # 26 Nov 2026 evening (the party's theme is a deck of cards): every eight flashes the deck deals in. The inner
    # ring becomes real court cards (bc_cards, from a mid-1800s deck) printed in the preset's inks, and the outer ring
    # the four suits; then eight flashes of the fashion items again.
    from build_presets3 import sdf_fn
    from cards import H_CARDS, H_CARDINK
    kal = """    float r = length(c);
    float a = atan2(c.y, c.x) + q18 * 0.25;
    float seg = 1.0471976;
    float a2 = a - seg * floor(a / seg);
    a2 = abs(a2 - seg * 0.5);
    float2 k = float2(cos(a2), sin(a2)) * r;
    float idx = floor(frac(sin(q10 * 12.9898) * 43758.5453) * 8.0);
    idx = idx - step(2.5, idx) * step(idx, 4.5) * 3.0;
    float sz = SIZE;
    float m = bc_fashion(bc_rot(k - float2(0.185, 0.0), time * 0.7) / sz, idx);
    float m2 = bc_fashion(bc_rot(k - float2(0.42, 0.0), -time * 0.5) / (sz * 1.5), 7.0 - idx);
    float t = bc_celtic(bc_rot(k - float2(0.072, 0.0), -time) / 0.08, 1.0);
    float cw = q10 - 3.0 * floor(q10 / 3.0);
    float3 c1 = float3(1.0, 0.22, 0.62) * step(cw, 0.5) + float3(0.15, 0.95, 0.55) * step(0.5, cw) * step(cw, 1.5) + float3(0.55, 0.35, 1.0) * step(1.5, cw);
    float3 c2 = float3(1.0, 0.84, 0.38);
    float3 c3 = c1.zxy;
    float deck = step(0.5, frac(q10 / 16.0 + q12));
    float cidx = floor(frac(sin(q10 * 78.233 + 1.3) * 43758.5453) * 11.99);
    float4 cd = bc_card(bc_rot(k - float2(0.185, 0.0), time * 0.7) / (sz * 1.2), cidx);
    float cm = cd.w * deck;
    float3 cink = bc_cardink(cd.xyz, c1, c3, c2, float3(0.03, 0.02, 0.05), float3(0.90, 0.85, 0.74));
    m = m * (1.0 - deck);
    m2 = lerp(m2, bc_cards(bc_rot(k - float2(0.42, 0.0), -time * 0.5) / (sz * 1.2), floor(frac(q10 * 0.25) * 4.0)), deck);
"""
    warp = H_FASHION + H_CELTIC + H_ROT + H_CARDS + H_CARDINK + sdf_fn("cards") + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo() + kal.replace("SIZE", "0.15") + """    ret = max(echo, (c1 * smoothstep(0.40, 0.56, m) + c3 * smoothstep(0.40, 0.56, m2) + c2 * t + cink * cm) * (0.9 * q7));
}
"""
    comp = H_FASHION + H_CELTIC + H_ROT + H_CARDS + H_CARDINK + sdf_fn("cards") + """shader_body
{
""" + kpost(0.35, punch=0.05) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + kal.replace("SIZE", "0.15 + 0.03 * q1") + """    float chk = abs(step(0.5, frac(k.x * 7.0 - q4 * 0.5)) - step(0.5, frac(a2 * 1.9098593)));
    col = max(col, c3 * (0.09 + 0.20 * chk) * smoothstep(0.10, 0.16, r));
    col *= 1.0 - 0.5 * dot(c, c);
    col = lerp(col, c1 * lerp(0.40, 1.25, saturate((m - 0.55) / 0.45)) * (1.0 + 0.3 * q9), smoothstep(0.40, 0.56, m));
    col = lerp(col, c3 * lerp(0.40, 1.25, saturate((m2 - 0.55) / 0.45)), smoothstep(0.40, 0.56, m2));
    col = lerp(col, cink * (1.0 + 0.25 * q9), cm);
    col = lerp(col, c2, t);
    col += float3(1.0, 0.9, 0.95) * q9 * q9 * 0.12;
    ret = col;
}
"""
    return warp, comp


# ================================================================= 10 Bring Your Own Logo
@preset("10 Bring Your Own Logo", fx=dict(zoom=0.0, kick=0.0, kstep=0.25, rstep=0.0, spin=0.0, decay=0.986, flip=False))
def p10():
    users = """sampler sampler_user1;
sampler sampler_user2;
sampler sampler_user3;
sampler sampler_user4;
float3 bc_user(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    float4 ta = tex2D(sampler_user1, q);
    float3 a = ta.xyz * ta.w * step(idx, 0.5);
    float4 tb = tex2D(sampler_user2, q);
    float3 b = tb.xyz * tb.w * step(0.5, idx) * step(idx, 1.5);
    float4 tc = tex2D(sampler_user3, q);
    float3 c = tc.xyz * tc.w * step(1.5, idx) * step(idx, 2.5);
    float4 td = tex2D(sampler_user4, q);
    float3 d = td.xyz * td.w * step(2.5, idx);
    return (a + b + c + d) * inb;
}
"""
    # was dim and muddy (wallpaper at 16% + a soft smear), and every second wallpaper tile was mirrored
    # so its lettering read backwards. Now the feedback buffer holds only the logo: each kick throws a
    # hot-pink copy of it one step outward (stepped echo, crisp nested logos). The wallpaper moved to
    # the comp shader as a two-ink pattern, unmirrored. No symmetry modes: logos contain lettering.
    # 26 Nov evening review ("replace all those images with the traced images we have"): user1-4.png are now
    # the traced stag, stiletto, Testarossa and hare as three-ink prints, and the wallpaper is finer (3.4 tiles
    # across) because the cut-outs fill their tile where the old ring logos did not. Your own logos still drop in.
    warp = users + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo() + """    float el = max(echo.x, max(echo.y, echo.z));
    echo = lerp(echo, float3(1.0, 0.18, 0.62) * el, q7);
    float idx = q10 - 4.0 * floor(q10 / 4.0);
    float3 logo = bc_user(c / 0.36, idx);
    float lm = saturate(max(logo.x, max(logo.y, logo.z)) * 3.0);
    ret = lerp(echo, logo * (1.0 + 0.30 * q9), lm);
}
"""
    comp = users + """shader_body
{
""" + kpost(0.4, punch=0.08) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float idx = q10 - 4.0 * floor(q10 / 4.0);
    float2 t = c * 3.4 + float2(time * 0.07, q4 * 0.15);
    float2 fl = floor(t);
    float3 tile = bc_user((frac(t) - float2(0.5, 0.5)) * 1.12, idx);
    float tl = max(tile.x, max(tile.y, tile.z));
    float3 duo = lerp(float3(0.18, 0.55, 0.95), float3(0.10, 0.80, 0.72), step(0.5, frac((fl.x + fl.y) * 0.5)));
    col = max(col, float3(0.13, 0.03, 0.20));
    col = max(col, duo * tl * smoothstep(0.17, 0.32, length(c)));
    float m4 = q10 - 4.0 * floor(q10 / 4.0);
    col = lerp(col, float3(1.0, 1.0, 1.0) - col, step(2.5, m4) * step(0.6, q9));
    col *= 1.0 - 0.5 * dot(c, c);
""" + grade(1.3, 1.15) + """    ret = col;
}
"""
    return warp, comp


# ================================================================= 11 Crann Bethadh (breakdown)
@preset("11 Crann Bethadh Breakdown", fx=dict(zoom=0.007, kick=0.010, spin=0.0015, decay=0.93))
def p11():
    # still the calm one, but no longer static: the tree breathes out a slow gold aura (echo that
    # drifts out for one phrase and back in for the next), growth rings travel through the mist,
    # the mist drifts between teal and violet. Kicks still light the roots.
    warp = H_CELTIC + H_HASH + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + fx_echo() + """    float2 nuv = c * 0.9 + float2(time * 0.012, -time * 0.02);
    float mist = tex2D(sampler_noise_hq, nuv).x * tex2D(sampler_noise_hq, nuv * 2.3 + float2(0.3, time * 0.01)).y;
    float3 mc = lerp(float3(0.08, 0.30, 0.20), float3(0.24, 0.10, 0.36), 0.5 + 0.5 * sin(time * 0.13 + c.x * 2.0));
    float3 bg = float3(0.02, 0.05, 0.04) + mc * mist * 2.4;
    float r = length(c);
    float rp = frac(r * 5.0 - time * 0.22);
    float rings = smoothstep(0.0, 0.05, rp) * smoothstep(0.18, 0.07, rp) * smoothstep(0.26, 0.33, r);
    bg += float3(1.0, 0.72, 0.30) * rings * (0.10 + 0.22 * q9);
    float sz = 0.52 * (1.0 + 0.04 * sin(time * 0.8) + 0.05 * q1);
    float tree = bc_celtic(c / sz, 4.0);
    float roots = tree * step(0.05, c.y) * step(r / sz, 0.39);
    float3 gold = float3(1.0, 0.78, 0.35);
    float3 col = lerp(bg, gold * (0.75 + 0.25 * sin(time * 1.3)), tree);
    col += float3(0.4, 1.0, 0.6) * roots * q1 * 0.9;
    float2 cell = floor(c * 22.0);
    float h = bc_hash(cell);
    float2 fp = frac(c * 22.0) - float2(0.5, 0.5) - 0.3 * float2(sin(time + h * 6.28), cos(time * 0.8 + h * 6.28));
    float ff = step(0.86, h) * smoothstep(0.12, 0.0, length(fp)) * (0.5 + 0.5 * sin(time * 3.0 + h * 40.0));
    col += float3(0.8, 1.0, 0.5) * ff;
    ret = max(col, echo * float3(1.0, 0.90, 0.75));
}
"""
    comp = """shader_body
{
""" + kpost(0.9, punch=0.03) + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.6 * dot(c, c);
""" + grade(1.2, 1.0) + """    ret = col;
}
"""
    return warp, comp


def main(only=None):
    paths = []
    for name, fn, finish, fx in PRESETS:
        if only and not any(o in name for o in only):
            continue
        warp, comp = fn()
        fi, fr = fx_frame(**fx) if fx is not None else ([], [])
        paths.append(write_preset(name, warp, comp, frame_extra=fr, init_extra=fi, finish=finish))
    return paths


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)
