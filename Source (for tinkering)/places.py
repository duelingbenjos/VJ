"""Places and things cut out of real photographs (26 Nov 2026 evening review: "wherever we have the Stonehenge, or
anything drawn really, can we get traced images?"). Shared by 03 Fairy Fort Fractal, 04 High Cross Gabber Strobe,
06 Runway at Newgrange, 24 Landmarks in Weather, 28 Saint of the Bog, 44 N17 Night Drive and 52 Screensaver at
Newgrange; each of those imports what it needs from here inside its own function. How the photographs were found
and cut out: photo_tools/README.txt.

bc_ph_land.png      4 x 4 cells of 512 px, grey, cut out of public-domain and CC0 photographs ("ARTWORK SOURCES.txt"):
                    0 is outside, the subject's own tones are stretched into 64..255, so step(0.15, v) is the
                    silhouette and (v - 0.25) / 0.75 is the picture. Landmarks stand on the bottom of their cell.
                    0 Poolbeg chimneys          1 St Canice's Cathedral and round tower, Kilkenny
                    2 Kilkenny Castle           3 Hook Head lighthouse
                    4 Kilmogue dolmen, Co. Kilkenny   5 the Spire
                    6 the Cliffs of Moher       7 Muiredach's high cross, Monasterboice
                    8 Newgrange                 9 a standing stone
                    10 lightning                11 the moon
                    12 a Newgrange kerbstone    13, 14 a model on the catwalk, two steps
                    15 a second standing stone
bc_ph_landsdf.png   the same silhouettes as distance fields (4 x 4 cells of 256 px, 0.5 on the edge, spread
                    48 px at 512), made with make_sdf.swift's "masks" mode, so shapes can melt into each other and
                    carry outlines and glows.
bc_ph_placesaint    2 x 2 cells of 1024 px in full colour (twice the usual detail): saints in stained glass, from
                    public-domain and CC0 photographs. 0 St Patrick, 1 St Brigid, 2 St Brigid (Michael Healy, 1916),
                    3 St Columba (Karl Parsons, 1913). Read with bc_saint(p, idx), which returns the colour."""
from build_presets import atlas_fn

H_PHL = atlas_fn("ph_land", 4, 4)
H_PHLSDF = """sampler sampler_fw_bc_ph_landsdf;
float bc_ph_landsdf(float2 p, float idx)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(idx / 4.0 + 0.001);
    float col = idx - row * 4.0;
    return tex2D(sampler_fw_bc_ph_landsdf, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).x * inb;
}
"""
H_SAINT_RGB = """sampler sampler_fw_bc_ph_placesaint;
float3 bc_saint(float2 p, float idx)
{
    float2 q = clamp(p + float2(0.5, 0.5), float2(0.002, 0.002), float2(0.998, 0.998));
    float row = floor(idx / 2.0 + 0.001);
    float col = idx - row * 2.0;
    return tex2D(sampler_fw_bc_ph_placesaint, float2((col + q.x) * 0.5, (row + q.y) * 0.5)).xyz;
}
"""

# the landmarks (cells 0-7), for presets that cycle through them; Newgrange (8) is too long and low to share their scale
NLAND = 8
