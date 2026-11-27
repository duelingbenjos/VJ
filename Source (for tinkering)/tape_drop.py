"""The shared drop: Rewind's tape tear, for any preset's comp shader.

When the drop lands (q30 < 3.5: the first few flashes after it) the picture tears backwards in bands,
tracking noise rolls through, the colour channels slip, and white dropouts spark on the hats.
Outside the drop it adds a light worn-tape texture (tracking band on the snare), so the preset feels taped.

Use in a comp shader:
    comp = H_TAPE + "...shader_body\n{\n" + TAPE_UV + <code sampling sampler_main at tuv instead of uv> + ...
           + TAPE_POST + "    ret = col;\n}\n"
TAPE_UV defines  float2 tuv  (the torn uv) and  float tdr  (1 during the drop tear).
TAPE_POST works on a  float3 col  and needs  tuv.
"""

H_TAPE = """float bc_thash(float2 p)
{
    return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453);
}
"""

TAPE_UV = """    float tdr = step(q30, 3.5);
    float tvl = floor(uv.y * 135.0);
    float ttrk = step(0.93 - 0.35 * tdr, bc_thash(float2(floor(uv.y * 14.0 + q11 * (1.5 + 9.0 * tdr)), q20))) * saturate(0.2 + 0.8 * q19 + tdr);
    float tskew = (bc_thash(float2(tvl, floor(q11 * 30.0))) - 0.5) * 0.07 * ttrk + 0.004 * q1 * sin(uv.y * 40.0) + 0.03 * tdr * sin(uv.y * 9.0 + q11 * 40.0);
    float2 tuv = float2(uv.x + tskew, frac(uv.y - tdr * frac(q11 * 1.7) * 0.5));
"""

TAPE_POST = """    col.x = lerp(col.x, tex2D(sampler_main, tuv + float2(0.004 + 0.008 * ttrk + 0.01 * tdr, 0.0)).x, 0.8);
    float tnz = bc_thash(float2(floor(uv.x * 200.0), tvl) + float2(floor(q11 * 60.0), 0.0));
    col = lerp(col, float3(tnz, tnz, tnz), saturate(ttrk * 0.6) * step(0.5, tnz));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.9985 - 0.006 * saturate(q21) - 0.004 * tdr,bc_thash(float2(floor(uv.x * 30.0 + q11 * 9.0), tvl))) * 0.6);
"""

# Night grade: crush the blacks, pull the brights down, cool the shadows. Works on  float3 col .
NIGHT_GRADE = """    col = max(col - 0.06, 0.0) * 1.06;
    col = col * col * (0.75 + 0.25 * col);
    col = lerp(col, col * float3(0.85, 0.9, 1.1), 0.5);
"""
