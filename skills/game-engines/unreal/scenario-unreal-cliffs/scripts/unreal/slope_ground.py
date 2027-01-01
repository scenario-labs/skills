"""The ground between walls and under them: broken stone, earth and the bed of a river, in the colours of the rock that sheds them. One material by data, for a plot's ground.

	Called by rock_plot.py make --rock <rock.json> --pictures <folder>; the ground is wall_line.py's, whose points say what they are (red a soft bed, green rubble, blue a gully, alpha under a half in the water).

TAKES		of the rock's file, "slope" (WORDS below, each with what it is when it is not said), and of its pictures' folder the slope_<name>_*.png of living_rock_pictures.py: "coarse", "fine", "earth", its skin, and the
			relief of its breaks.
			"coarse", "fine", "earth": {"tile_m", "colour"}: the true size of the photograph, metres a side; its own mean is taken out and the rock's colour put in its place. The largest stone of a photograph is
			about a quarter of its side: a scree's coarse one is 1.7 m, so that nothing in it passes 0.4 m, and what is larger is a real stone (scree.py).
			"second": each photograph is laid twice, turned, the second time at this share of its size: where one gives way to the other is told by noises and by the stones' own height, so no tile is known again.
			"bands": up to four tints of the soft bed, one after another by height and never in a row that can be told: a band is band_m thick, or a half, or twice, and wanders.
			growth (rock_plot.py reads it in the plan): how much of "cover", what grows, there is in this country; 0 a desert.
WHERE		coarse stone in the cones, the gullies and in patches; fine stone where it is steep; earth where it is gentle, by a share; what grows, on the level and by the gullies, in patches; bare rock where a rib stands
			out (over 55 degrees). Each edge follows three noises and the relief of the stones themselves. Water is a dark smooth plane and nothing more: rivers have a skill of their own.
PROJECTED	on one of seven planes, the nearest to the ground's own: level, four that lean 35 degrees, two upright. The worst it is drawn out is 1.15 on a slope of 40 degrees, for 1.3 from above alone and 1.75 at 55. Each
			pixel reads one plane; between two, neighbours choose by turns and the frame's own filter mixes them: one reading a picture, not three."""
import json

import unreal

WORDS = {"coarse": {"tile_m": 1.7, "colour": [0.27, 0.245, 0.195]}, "fine": {"tile_m": 0.9, "colour": [0.215, 0.185, 0.135]}, "earth": {"tile_m": 1.9, "colour": [0.115, 0.088, 0.055]}, "rock_colour": None,		# (none said: half way from the washed to the old face, as a wall weathers)
	 "bands": [[1.0, 1.0, 1.0]], "band_m": 2.6,
	"dip": [0.0, 0.0], "earth_share": 0.4, "cover": 0.0, "cover_colour": [0.12, 0.12, 0.05], "gully": [0.8, 0.78, 0.74], "wet_colour": [0.018, 0.024, 0.022], "relief": 1.5, "second": 0.62}

SLOPE = """
float3 n = normalize(N);
float soft = V.r, big = Big.r, mid = Mid.g, small = Small.b, up = saturate(n.z), wet = smoothstep(0.53, 0.47, V.a) * smoothstep(0.75, 0.9, up);
// the plane this pixel is read on
float2 px = Parameters.SvPosition.xy + 5.588238 * float(View.StateFrameIndexMod8);
float2 toss = frac(52.9829189 * frac(float2(dot(px, float2(0.06711056, 0.00583715)), dot(px, float2(0.00583715, 0.06711056)) + 0.37)));
float3 T = float3(1, 0, 0), B = float3(0, 1, 0);
bool wall = smoothstep(0.62, 0.52, up) > toss.y;
if (wall || smoothstep(0.90, 0.97, up) < toss.y)
{
	bool alongx = smoothstep(0.38, 0.62, abs(n.x) / (abs(n.x) + abs(n.y) + 1e-4)) > toss.x;
	float c = wall ? 0.0 : 0.819, s = wall ? -1.0 : -0.574;
	if (alongx) T = float3(c, 0, s * (n.x < 0 ? -1.0 : 1.0));
	else B = float3(0, c, s * (n.y < 0 ? -1.0 : 1.0));
}
float2 U = float2(dot(At, T), dot(At, B)), Ux = float2(dot(Dx, T), dot(Dx, B)), Uy = float2(dot(Dy, T), dot(Dy, B));
const float2x2 R = { 0.788, -0.616, 0.616, 0.788 };
float2 W = mul(R, U) + 3700.0, Wx = mul(R, Ux), Wy = mul(R, Uy);
#define ONE(P, K) Texture2DSampleGrad(P, GetMaterialSharedSampler(P##Sampler, Material.Wrap_WorldGroupSettings), U / (K), Ux / (K), Uy / (K))
#define TWO(P, K) Texture2DSampleGrad(P, GetMaterialSharedSampler(P##Sampler, Material.Wrap_WorldGroupSettings), W / (K * Second), Wx / (K * Second), Wy / (K * Second))
float other = (0.5 * Big.b + 0.5 * Mid.b - 0.5) * 7.0 + 0.5 + 1.2 * (small - 0.5);
float2 h1 = float2(ONE(CoarseR, CoarseCm).g, ONE(FineR, FineCm).g), h2 = float2(TWO(CoarseR, CoarseCm).g, TWO(FineR, FineCm).g);
float2 k2 = smoothstep(0.3, 0.7, other + 1.3 * (h2 - h1));
float CoarseH = lerp(h1.x, h2.x, k2.x), FineH = lerp(h1.y, h2.y, k2.y), ke = smoothstep(0.3, 0.7, other);
float3 Coarse = lerp(ONE(CoarseB, CoarseCm).rgb, TWO(CoarseB, CoarseCm).rgb, k2.x), Fine = lerp(ONE(FineB, FineCm).rgb, TWO(FineB, FineCm).rgb, k2.y), Earth = lerp(ONE(EarthB, EarthCm).rgb, TWO(EarthB, EarthCm).rgb, ke);
#define BENT(P, K, A) lerp(UnpackNormalMap(ONE(P, K)).xy, mul(UnpackNormalMap(TWO(P, K)).xy, R), A)
float2 CoarseN = BENT(CoarseM, CoarseCm, k2.x), FineN = BENT(FineM, FineCm, k2.y), EarthN = BENT(EarthM, EarthCm, ke);
float edge = 0.6 * (mid - 0.5) + 0.45 * (small - 0.5) + 0.5 * (big - 0.5);
float coarse = max(smoothstep(0.35, 0.65, V.g + 0.8 * edge * step(0.02, V.g)), smoothstep(0.4, 0.75, V.b + 0.6 * edge * step(0.02, V.b)));
coarse = max(coarse, smoothstep(0.60, 0.74, 0.55 * mid + 0.45 * Big.g) * (0.45 + 0.55 * soft));
coarse = saturate(coarse + (CoarseH - 0.5) * 3.2 * coarse * (1.0 - coarse));
float earth = smoothstep(-0.10, 0.10, 0.45 * big + 0.35 * mid + 0.2 * small - (1.0 - EarthShare) + 1.1 * (up - 0.84));
earth = saturate(earth - (FineH - 0.45) * 1.6 * earth * (1.0 - earth)) * (1.0 - coarse);
// the soft bed's own colours, by height
float high = (At.z + dot(At.xy, Dip.xy)) * 0.01 / BandM + 1.1 * (big - 0.5) + 0.35 * (mid - 0.5), cell = floor(high), part = high - cell;
float3 tint[4] = { Band0, Band1, Band2, Band3 };
float2 h = frac(sin(float2(cell, cell + 1.0) * 12.9898) * 43758.5453), k = floor(h * 3.999);
float3 band = lerp(lerp((float3)1.0, lerp(tint[(int)k.x], tint[(int)k.y], smoothstep(0.35, 0.9, part)), 0.9), (float3)1.0, 1.0 - soft);
float3 stone = Coarse / CoarseMean * CoarseColour * lerp(0.72, 1.12, CoarseH) * lerp((float3)1.0, band, 0.35), gravel = Fine / FineMean * FineColour * band, soil = Earth / EarthMean * EarthColour * band;
float3 c = lerp(lerp(gravel, soil, earth), stone, coarse);
float drink = max(saturate(V.b * 1.3) * soft, 0.8 * smoothstep(0.75, 0.55, V.a));		// (more by a gully and by the water)
float cover = Growth * smoothstep(0.80, 0.93, up) * (1.0 - 0.8 * coarse) * smoothstep(0.0, 0.10, 0.45 * mid + 0.35 * big + 0.2 * small - (1.0 - 0.62 * min(1.0, Cover * Growth) - 0.16 * drink) + 0.18 * (FineH - 0.5));
c = lerp(c, CoverColour * (0.35 + 0.65 * dot(Fine / FineMean, float3(0.3, 0.59, 0.11))), cover);
c *= lerp((float3)1.0, Gully, V.b * soft);
float cliff = smoothstep(0.60, 0.48, up + 0.14 * (small - 0.5));
float3 Rock = ONE(SkinB, SkinCm).rgb;
c = lerp(c, Rock / RockMean * RockColour * (0.7 + 0.6 * lerp(small, mid, 0.5)) * lerp((float3)1.0, band, 0.6), cliff);
c *= 0.84 + 0.32 * lerp(big, mid, 0.4);
float damp = saturate(V.b * (1.0 - soft));		// (by the water, and only there)
c *= lerp(1.0, 0.5, damp);
c = lerp(c, WetColour, wet);
Rough = lerp(lerp(0.93, 0.6, damp), 0.06, wet);
float2 bent = lerp(lerp(lerp(FineN, EarthN, earth), CoarseN, coarse), BENT(BreakM, 230.0, 0.0) * 1.2, cliff);
Way = normalize(n + (T * bent.x + B * bent.y) * Relief * (1.0 - wet));
Way = normalize(lerp(Way, float3(0.03 * (small - 0.5), 0.03 * (mid - 0.5), 1.0), wet));
return c;
"""


def material(path, rock, folder, home, growth=1.0):
	"""The material of a plot's ground for a rock's file (already read); folder: its pictures; home: where its textures go; growth: the plan's."""
	import import_rock
	import living_rock
	import material_graph as mat
	said = rock.get("slope", {})
	if set(said) - set(WORDS) - {"doc"}:
		raise RuntimeError("slope: unknown words %s" % sorted(set(said) - set(WORDS)))
	w = dict(WORDS, **said)
	with open(folder + "/pictures.json", encoding="utf-8") as f:
		means = json.load(f)
	g = mat.Graph(path)
	at, n = g.world_position(), g.vertex_normal()
	flat = g.mask(at, "rg")
	picture = lambda name, kind: import_rock.texture("%s/%s.png" % (folder, name), home + "/Pictures", "T_" + name, kind)
	noise = import_rock.texture(folder + "/blotch.png", home.rsplit("/", 1)[0], "T_blotch", "masks")
	big, mid, small = ((g.sample(noise, g.add(g.div(flat, size), g.append(a, 0.31)), linear=True), "RGB") for size, a in ((3700.0, 0.0), (810.0, 0.37), (190.0, 0.61)))
	pins = [("At", at), ("N", n), ("V", None), ("Big", big), ("Mid", mid), ("Small", small), ("Dx", g.unary(unreal.MaterialExpressionDDX, at)), ("Dy", g.unary(unreal.MaterialExpressionDDY, at)), ("Second", w["second"])]
	kinds = {"B": ("basecolor", "colour", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR), "M": ("normal", "normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), "R": ("rha", "masks", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)}
	for name in ("coarse", "fine", "earth"):
		label = name.capitalize()
		for end, (what, kind, sampler) in kinds.items():
			if (name, end) != ("earth", "R"):
				pins.append((label + end, g.texture_object(picture("slope_%s_%s" % (name, what), kind), sampler)))
		pins += [(label + "Cm", 100.0 * w[name]["tile_m"]), (label + "Mean", tuple(means["slope_%s_mean" % name])), (label + "Colour", g.colour(label + "Colour", w[name]["colour"], "Slope"))]
	pins += [("SkinB", g.texture_object(picture("skin_basecolor", "colour"), kinds["B"][2])), ("SkinCm", 100.0 * rock["surface"]["tile_m"]), ("BreakM", g.texture_object(picture("fracture_n", "normal"), kinds["M"][2])), ("RockMean", tuple(means["skin_mean"])),
		("RockColour", tuple(w["rock_colour"] or [0.27 * (a + b) for a, b in zip(*(rock["surface"]["living"].get(k, living_rock.LIVING_COLOURS[k][1]) for k in ("washed_colour", "old_colour")))]))]
	paint = g.node(unreal.MaterialExpressionVertexColor)
	pins[2] = ("V", g.append((paint, ""), (paint, "A")))
	bands = [tuple(w["bands"][k % len(w["bands"])]) for k in range(4)]
	pins += [("Band%d" % k, b) for k, b in enumerate(bands)] + [("Dip", (w["dip"][0], w["dip"][1], 0.0)), ("BandM", w["band_m"]), ("EarthShare", w["earth_share"]), ("Cover", w["cover"]), ("Growth", growth), ("CoverColour", tuple(w["cover_colour"])),
		("Gully", tuple(w["gully"])), ("WetColour", tuple(w["wet_colour"])), ("Relief", w["relief"])]
	made = g.custom(SLOPE, pins, description="SlopeGround", outputs=[("Rough", unreal.CustomMaterialOutputType.CMOT_FLOAT1), ("Way", unreal.CustomMaterialOutputType.CMOT_FLOAT3)])[0]
	return g.finish({"BaseColor": (made, "return"), "Normal": (made, "Way"), "Roughness": (made, "Rough"), "Specular": g.value(0.35)}, tangent_space_normal=False, lazy=True)
