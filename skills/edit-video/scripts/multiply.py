"""G01: multiply a tonally shaped copy of the same frame in full-range RGB."""
DEFAULT_STRENGTH = 0.75
DEFAULT_LOOK = "natural"
LOOKS = ("natural", "golden")
# Neutral copy with a lifted toe to keep texture in the low end.
CURVE = "0/0.56 0.1/0.47 0.2/0.44 0.32/0.56 0.5/0.87 0.65/1 0.82/1 1/1"
# On the duplicate only, mix 80% Rec.709 luma with 20% of the original
# channel. This makes the tint depend mainly on brightness, not hue.
GOLDEN = (
    "colorchannelmixer=0.37008:0.57216:0.05776:0:"
    "0.17008:0.77216:0.05776:0:0.17008:0.57216:0.25776:0,"
    "curves=r='0/0.18 0.25/0.19 0.39/0.23 0.48/0.28 0.56/0.48 0.68/0.93 0.82/1 1/1':"
    "g='0/0.39 0.2/0.43 0.39/0.56 0.54/0.65 0.70/0.70 0.87/0.78 1/0.97':"
    "b='0/0.45 0.29/0.63 0.45/0.79 0.55/0.74 0.71/0.48 0.84/0.39 1/0.76'"
)


def make_grade(filters, source, strength, look=DEFAULT_LOOK):
    if look not in LOOKS:
        raise ValueError(f"Unknown multiply look: {look}")
    if strength == 0:
        return source
    rgb = "scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=gbrp16le"
    tone = GOLDEN if look == "golden" else f"curves=all='{CURVE}'"
    # Keep both branches on the same time base. Never multiply YUV chroma.
    filters.extend([
        f"[{source}]split[under][copy]",
        f"[under]{rgb}[base_rgb]",
        f"[copy]unsharp=5:5:0.70:3:3:0,unsharp=13:13:0.55:3:3:0,"
        f"{rgb},{tone}[layer_rgb]",
        f"[base_rgb][layer_rgb]blend=all_mode=multiply:all_opacity={strength},"
        "scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p[graded]",
    ])
    return "graded"
