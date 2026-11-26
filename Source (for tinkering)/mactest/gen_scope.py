import sys
sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import build_presets as bp
bp.OUT = sys.argv[1]; bp.PREFIX = ""
bp.handmade = lambda comp, finish="full": comp
rows = [("step(0.5, q7)", "1.0, 1.0, 1.0"), ("step(0.999, q19)", "1.0, 0.9, 0.1"), ("step(0.999, q21)", "0.1, 0.9, 1.0"),
        ("step(0.999, q9)", "1.0, 1.0, 1.0"), ("q22", "0.2, 1.0, 0.3"), ("q23", "1.0, 0.15, 0.1"), ("q25", "1.0, 0.2, 1.0"),
        ("q29", "0.9, 0.5, 0.1"), ("mid * 0.3", "0.6, 0.6, 0.3"), ("treb * 0.3", "0.3, 0.6, 0.6")]
body = ""
for i, (expr, colr) in enumerate(rows):
    y0 = 0.01 + i * 0.099
    body += "    col += float3(%s) * saturate(%s) * step(%.3f, uv.y) * step(uv.y, %.3f);\n" % (colr, expr, y0, y0 + 0.085)
warp = """shader_body
{
    float3 prev = tex2D(sampler_main, uv + float2(1.0 / 960.0, 0.0)).xyz;
    float3 col = float3(0.0, 0.0, 0.0);
""" + body + """    ret = lerp(prev, col, step(1.0 - 1.5 / 960.0, uv.x));
}
"""
bp.write_preset("scope", warp, "shader_body\n{\n    float3 col = tex2D(sampler_main, uv).xyz;\n    ret = col;\n}\n")
