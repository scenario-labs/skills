"""The matter of a rock wall, for Unreal Engine 5.9: one master material for every rock, and an instance a rock from its data.

	-ExecutePythonScript="living_rock.py <rock.json> [<rock.json> ...] [--pictures <folder>] [--to /Game/Rocks]"		(or the same line in an open editor's Python console, after "py ")

TAKES		a rock's data (rocks/limestone.json, rocks/slate.json beside this file: copy the nearer): "name"; "pictures", the folder living_rock_pictures.py
			filled (from the file's own folder when it is not absolute; or --pictures, the folder that holds one folder a rock, by its name); "surface", the words of its skin, its wall and its life (LIVING_SCALARS, LIVING_COLOURS,
			BROAD_SCALARS below, each with the number it has when it is not said); "look", what grows and runs on it by height (ROCK_SCALARS, ROCK_COLOURS).
WRITES		<to>/M_RockLiving, one for all; <to>/<name>/MI_<name>, one a rock; the pictures as textures beside it; <to>/T_Blotch.
COSTS		some fifteen seconds for the master the first time, its shaders after it (one to three minutes, once a machine); an instance costs nothing. A run with nothing changed makes nothing
			(material_graph.py keeps a key an asset in the project's Saved folder).

A WORD THAT IS NOT SAID IS NOUGHT, or what a pale limestone has: what only a rock in sheets needs (sheet_told, vein, ends_tint), or a red canyon (layers, varnish, scar, bands, salt), does nothing in another.
HEIGHTS ARE THE WORLD'S, over "sea_level_m" of the look: the wet line, the barnacles, the dark band. Where there is no sea it is said far below, and none of them shows.
WHAT A MESH MUST CARRY: a colour a point, four masks (red a fresh break, green iron, blue the soil a ledge holds, alpha water), data and never a colour; no UV is read by the living master: its
pictures lie on the planes of the world, so that they run on from a piece to the next.

The two builders take the module that makes a material (mat: its Graph and its instance): a project that has its own hands it over, and this file is the same in both."""
import importlib.util
import json
import os
import sys

import unreal

ROCK_NORMAL = """
// Triplanar detail normal in world space (whiteout blend): each plane's tangent normal is bent by the surface's own
// normal seen in that plane, then turned back to the world. Planes: X faces map (Y, -Z), Y faces (X, -Z), Z faces (X, Y).
float3 sx = float3(N.y, -N.z, N.x);
float3 rx = float3(TX.xy + sx.xy, abs(TX.z) * sx.z);
float3 wx = float3(rx.z, rx.x, -rx.y);
float3 sy = float3(N.x, -N.z, N.y);
float3 ry = float3(TY.xy + sy.xy, abs(TY.z) * sy.z);
float3 wy = float3(ry.x, ry.z, -ry.y);
float3 rz = float3(TZ.xy + N.xy, abs(TZ.z) * N.z);
return normalize(wx * W.x + wy * W.y + rz * W.z);
"""

ROCK_WEIGHTS = """
// How much each world plane shows on this face: sharp, so a face shows one projection except near an edge.
float3 w = pow(abs(N), 6.0);
return w / max(w.x + w.y + w.z, 0.0001);
"""

TRUE_FACE = """
// The way the face itself looks, from how the place moves from a pixel to the next; from afar, where a face is less than a pixel, the point's.
float3 face = cross(X, Y);
float far = saturate((GetPixelDepth(Parameters) - 3000.0) / 3000.0), size = length(face);
face = size > 1e-8 ? face / size : N;
face *= dot(face, N) < 0.0 ? -1.0 : 1.0;
return normalize(lerp(face, N, max(far, 0.65)));		// (a third of it: whole, each triangle of a lip chose for itself and its sides were seen)
"""

PIXEL_DRAW = """
// 0 to 1, another number at each pixel and at each frame, spread evenly over both (what the engine dithers a fade with)
return (float3)InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8);
"""

LICHEN_KEPT = """
// 1 on the share of the surface where the field is highest. The field is a sum of even noises: it gathers round 0.5,
// so the cut is read on its spread, by the logistic stand-in for the normal law.
float share = clamp(Amount * Thrive, 0.001, 0.999);
float cut = 0.5 - Spread * log(share / (1.0 - share)) / 1.702;
return saturate((Field - cut) * Edge);
"""

LIVING_STONE = """
// The colour of a rock from what happened to it, a pale limestone as the words stand (kit.json, a surface's "living"). A point has an AGE: 0 a slab
// that fell yesterday (cream, honey), 0.5 washed ivory, 1 the grey of a face no one has seen fall. Every other colour is laid on
// that one by its cause: the bed it is of, the iron of its joints, the water that comes down, the shade, the sun.
const float3 L = float3(0.2126, 0.7152, 0.0722);
// (Past: what happened to this place of the wall, WALL_PAST: older or younger, water, iron, a scar's fresh stone. Nought: the rock as it is)
float young = saturate(V.r + 0.55 * Past.w), rust = V.g, seep = saturate(V.a * (1.0 + min(Past.y, 0.0)) + 0.85 * max(Past.y, 0.0));
float sun = saturate(dot(N, Sun) * 0.6 + 0.45);
float roof = saturate(-N.z * 1.6 - 0.2);
float age = saturate(Age + AgeSpread * ((Wide.r - 0.5) * 0.75 + (Strata.g - 0.5) * 0.6 + (Small.b - 0.5) * 0.35) + 0.22 * saturate(N.z) + 0.25 * seep * (1.0 - young) - 0.75 * V.r - 0.3 * roof + Past.x);
float3 c = age < 0.5 ? lerp(FreshColour, WashedColour, age * 2.0) : lerp(WashedColour, OldColour, age * 2.0 - 1.0);
// its bed: one warmer, the next cooler, one paler
c *= lerp(1.0, lerp(BedWarm, BedCool, smoothstep(0.25, 0.75, Strata.r)) * (0.84 + 0.32 * Strata.b), BedTone);
// a sandstone's own bands: they follow the beds softly, never two of one thickness, strong here and gone there (Bands 0: none)
if (Bands > 0.0)
{
	float up = dot(At, SheetWay) * 0.01 + BandDrift * (2.0 * (Wide.r - 0.5) + 0.7 * (Small.b - 0.5)) + 0.4 * BandM * sin(dot(At.xy, float2(0.0061, 0.0079)) / BandM), b = 0.0;
	for (int j = 0; j < 3; j++)
	{
		float u = up / (BandM * (j == 0 ? 2.3 : j == 1 ? 0.9 : 0.31)) + 17.3 * j, cell = floor(u);
		float2 h = frac(sin(float2(cell, cell + 1.0) * 12.9898 + 4.1 * j) * 43758.5453);
		b += (j == 0 ? 0.5 : j == 1 ? 0.32 : 0.18) * lerp(h.x, h.y, smoothstep(0.0, 1.0, u - cell));
	}
	float3 band = b < 0.5 ? lerp(BandDark, (float3)1.0, smoothstep(0.2, 0.5, b)) : lerp((float3)1.0, BandPale, smoothstep(0.5, 0.8, b));
	c *= lerp((float3)1.0, band, Bands * (0.3 + 0.7 * smoothstep(0.3, 0.7, 0.6 * Wide.g + 0.4 * Strata.r)) * (1.0 - 0.4 * young));
}
// the photograph of the wall (its own mean taken out, so the age keeps its colour): water dark where water comes, faint where
// none does; rust where a bed holds iron; none of it on a fresh break
float held = smoothstep(0.52, 0.86, Strata.g * 0.6 + Wide.b * 0.4);
float depth = GetPixelDepth(Parameters), close = 1.0 - saturate((depth - 500.0) / 2000.0), flatly = smoothstep(0.55, 0.85, abs(N.z));
// (at hand its marks under 20 cm are a blur of its own pixels, and a run doubled their contrast: leopard spots. There the picture says
// where, a third of a metre wide, and the grain of the stone draws the edge)
float wall = max(dot(Broad, L), 0.004), mean = dot(WallMean, L), wideLight = max(dot(BroadWide, L), 0.004);
float detail = pow(clamp(wall / wideLight, 0.2, 4.0), lerp(1.0, NearDetail, close)), chip = 0.0, wideTold = wideLight / mean;
// (Chips: the picture's own marks are chips and cracks, not water. Nearer than some eight metres a pixel of it is wider than the screen's, and they are dough: they fade there, their relief too, and say only where the
// picture of the breaks, five times finer, draws the same thing with an edge)
WallNear = 1.0;
if (Chips > 0.0)
{
	float hand = Chips * (1.0 - smoothstep(400.0, 1100.0, depth));
	float marks = log(detail);
	chip = hand * smoothstep(0.06, 0.4, abs(marks));
	detail = pow(detail, 1.0 - 0.75 * hand);
	WallNear = 1.0 - 0.8 * hand;
	// (and its wide light, read at a hand's width, is a cloud up to some fifteen metres: there a dark stain is specks that the marks and the grain cut, thick in its middle and few at its rim)
	if (depth < 1800.0)
	{
		float stain = log(wideTold), speck = 0.9 * marks + 0.9 * (Frac.g - 0.5) + 0.6 * (dot(Skin, L) / dot(SkinMean, L) - 1.0);
		wideTold = exp(lerp(stain, 0.45 * max(stain, 0.0) - 0.42 * smoothstep(0.12, 0.5, -stain - 0.6 * speck), Chips * (1.0 - smoothstep(900.0, 1800.0, depth))));
	}
}
float light = clamp(wideTold * detail * (1.0 + close * (0.7 * (Frac.g - 0.5) + 0.5 * (dot(Skin, L) / dot(SkinMean, L) - 1.0))), 0.05, 4.0);
float3 seen = lerp(Broad / wall, BroadWide / wideLight, 0.6 * close);
float3 hue = clamp(seen / (WallMean / mean), 0.3, 3.0);
float rusty = saturate((hue.r / hue.b - 1.45) * 1.3);
float old = 1.0 - 0.75 * young;
float drawn = (light < 1.0 ? lerp(Calm, Runs, seep) * lerp(1.0, 0.45, roof) : 0.8) * lerp(1.0, 0.4, flatly);		// (no water runs on a level bed: its marks are of a wall)
c *= pow(hue, Chroma * old * lerp(hue.r > hue.b ? Warm : 1.0, 0.35 + Iron * (0.9 * held + 0.7 * rust), rusty)) * pow(light, drawn * old);
Film = saturate(1.0 - pow(min(lerp(light, clamp(wideLight / mean, 0.05, 4.0), Chips), 1.0), drawn * old)) * (1.0 - rusty);
if (Chips > 0.0)
	Film *= lerp(1.0, smoothstep(0.34, 0.56, Film + 0.7 * (Frac.g - 0.5)), Chips);		// (a film has an edge, and the grain draws it)
// a face that has just been opened: pale and clean, neither the marks of the years nor their rust
c = lerp(c, FreshColour * 1.22, 0.8 * Past.w);
// and what the mesh itself says broke lately: the cutter gives the back of an arch 0.35 to 0.65, not 1, and the spread of the ages is as wide as that (Scar 0: the age alone says it)
float bare = young;
if (Scar > 0.0)
{
	float open_ = Scar * smoothstep(ScarFrom, ScarFrom + 0.22, V.r);
	c = lerp(c, FreshColour * (0.86 + 0.28 * Strata.b) * pow(clamp(wideLight / mean, 0.05, 4.0), 0.3) * pow(detail, 0.9), 0.85 * open_);		// (no stain of the years; its chips and its cracks whole)
	Film *= 1.0 - 0.85 * open_;
	bare = max(young, open_);
}
// the thin leaning layers of a sandstone that the wind laid (Layers 0: none): sets of them, each leaning its way and cut flat by the next; in a set, layers that come down to its floor
// and lie flat there. By the place in the world alone: true on a face of any way it looks, and one from a piece to the next.
Rib = (float3)0.0;
float ribs = 0.0;
if (Layers > 0.0)
{
	float3 at = At * 0.01, dx = ddx(at), dy = ddy(at);
	float u = at.z / LayerSetsM + 0.04 * (Small.r - 0.5), low = -1.0e6, high = 1.0e6, own = 0.0;
	for (int i = -1; i < 3; i++)
	{
		float k = floor(u) + i;
		float3 h = frac(sin(k * float3(12.9898, 78.233, 37.719) + 1.7) * 43758.5453);
		float cut = k + 0.52 * (h.x - 0.5) + 0.2 * sin(dot(at.xy, float2(cos(h.y * 6.28), sin(h.y * 6.28))) * 0.5 / LayerSetsM + 6.28 * h.z);
		if (cut <= u && cut > low) { low = cut; own = k; }
		if (cut > u && cut < high) high = cut;
	}
	float4 h = frac(sin(own * float4(12.9898, 78.233, 37.719, 93.989) + 4.9) * 43758.5453);
	float v = (u - low) * LayerSetsM, tall = (high - low) * LayerSetsM;
	float lean = radians(LayerDip * (0.6 + 0.8 * h.x)), way = radians(LayerWay) + (frac(own * 0.5) < 0.25 ? 0.0 : 3.1416) + 1.3 * (h.y - 0.5);
	float2 along = float2(cos(way), sin(way));
	float toe = 0.05 + 0.28 * min(tall, 1.6), e = exp((v + 0.02) / toe), run = dot(at.xy, along), beside = dot(at.xy, along + float2(-along.y, along.x));
	float s = cos(lean) * (run * tan(lean) - toe * log(e - 1.0)) + 0.4 * LayerM * (Frac.g - 0.5) + 0.3 * LayerM * (Small.b - 0.5) + 0.08 * (Small.r - 0.5) + 0.9 * LayerM * clamp(log(detail), -1.0, 1.0);		// (the wall's own chips move an edge: from afar nothing else breaks it)
	float3 steep = cos(lean) * float3(along * tan(lean), -e / (e - 1.0));
	float pixel = max(abs(dot(steep, dx)) + abs(dot(steep, dy)), 0.0002), tone = 0.0, slope = 0.0, slot = 0.0;
	for (int j = 0; j < 3; j++)
	{
		// (a layer, a company of five or six, a bundle of some twenty-five: from further the eye is given fewer and wider ones, each with the same crisp edge, never the thin ones blurred. A layer is hard here and
		// soft a metre on. Nothing thinner than a pixel and a half is drawn)
		float thick = LayerM * (j == 0 ? 1.0 : j == 1 ? 5.5 : 26.0), q = s / thick + 31.0 * j + 7.7 * own;
		float rate = 1.0 + 0.4 * cos(0.9 * q) + 0.5 * cos(2.3 * q);
		float seen = saturate((thick / rate / pixel - 1.5) / 2.5) * (j == 2 ? LayerFar : 1.0);
		if (seen <= 0.0)
			continue;
		q += 0.444 * sin(0.9 * q) + 0.217 * sin(2.3 * q);
		// (the edge between two of them, LayerEdge wide or a pixel and a half: over it the one above, under it the one below)
		float cell = floor(q + 0.5) - 1.0, off = q - cell - 1.0, per = rate / thick, edge = min(max(LayerEdge, 1.4 * pixel) * per, 0.5), t = saturate(off / edge + 0.5);
		float m = beside / (j == 0 ? 1.3 : j == 1 ? 3.1 : 7.3) + 3.1 * j, part = smoothstep(0.0, 1.0, frac(m));
		// (a number of two whole numbers with no sine: a sum of two large ones is rounded otherwise from a side of a seam to the other, and every rib was cut square there)
		float4 rx = frac(float4(cell, cell, cell + 1.0, cell + 1.0) * 0.1031), ry = frac((floor(m) + float4(0.0, 1.0, 0.0, 1.0)) * 0.1031), rd = rx * (ry + 33.33) + ry * (rx + 33.33) + rx * (rx + 33.33);
		float4 r = smoothstep(0.15, 0.85, frac((rx + ry + 2.0 * rd) * (rx + rd)));
		float hard = lerp(r.x, r.y, part), next = lerp(r.z, r.w, part);
		tone += seen * (j == 0 ? 0.75 : 0.5) * (lerp(hard, next, t * t * (3.0 - 2.0 * t)) - 0.5);
		slope += seen * LayerDeep * (j == 0 ? 1.0 : j == 1 ? 1.7 : 2.6) * clamp((next - hard) * 6.0 * t * (1.0 - t) / edge * per, -90.0, 90.0);
		// (a hard one over a soft one is a lip: under it a line of shadow, black at the lip, gone a finger lower. The harder, the deeper it hangs over: lines of one width were drawn with a pen)
		float lip = saturate(2.2 * (hard - next) - 0.35);
		slot += seen * lip * t * saturate(1.0 - off / (max((j == 0 ? 2.0 : j == 1 ? 4.0 : 7.0) * LayerEdge * (0.35 + 1.9 * lip), 2.5 * pixel) * per));
	}
	// a set in four says nothing; worn smooth by places; an old break shows them faintly, a fresh one never
	float told = Layers * (h.w < 0.22 ? 0.12 : 0.65 + 0.35 * h.z) * lerp(0.2, 1.0, smoothstep(0.25, 0.5, 0.55 * Small.g + 0.45 * Wide.r)) * smoothstep(0.75, 0.3, V.r) * (1.0 - 0.6 * bare) * (1.0 - roof) * (1.0 - 0.65 * chip);		// (a chip takes a rib away)
	float line_ = saturate(1.0 - v / 0.03) * saturate(0.06 / pixel - 1.5) * told;
	c *= lerp((float3)1.0, lerp(float3(1.05, 1.0, 0.94), float3(0.95, 0.98, 1.02), h.z) * (0.84 + 0.32 * h.y), 0.8 * Layers * (1.0 - 0.6 * bare));
	c *= exp(1.5 * told * tone) * (1.0 - 0.65 * saturate(told * slot)) * (1.0 - 0.45 * line_);
	float3 rise = steep * slope;
	Rib = -told * (rise - N * dot(rise, N));
	ribs = told * (tone - 0.7 * slot);
}
// the grain: the skin of the stone (softer from afar: no island of it comes back as a pattern), and its breaks where it is broken
float broken = FracAmount * saturate(0.12 + 0.75 * young + 2.2 * (Small.g * 0.6 + Wide.b * 0.4 - 0.42));		// (calm here, broken there)
if (FracGather > 0.0)
	broken *= lerp(1.0, 1.5 * smoothstep(0.55, 0.78, 0.65 * Small.r + 0.35 * Wide.g), FracGather);		// (in patches a metre or two wide, and calm stone between)
broken = saturate(broken + 0.8 * FracAmount * chip);
Pitted = 0.25 + 1.1 * smoothstep(0.45, 0.75, Small.r * 0.5 + Wide.g * 0.5);
float3 grain = pow(clamp(Skin / SkinMean, 0.05, 4.0), SkinContrast * (1.0 - 0.6 * saturate(depth / 3500.0)) * (0.75 + 0.5 * Wide.b)) * (1.0 + (Frac.g - 0.5) * 1.6 * broken);
c *= max(grain, 0.08);
// iron in the small breaks, and honey where a roof keeps the stone dry: never even, or it is a fringe
float iron = saturate(Iron * Frac.r * broken * (0.3 + 0.9 * held));
c *= lerp((float3)1.0, HoneyTint, saturate(Honey * rust * smoothstep(0.35, 0.75, Small.r * 0.5 + Frac.g * 0.5)));
c *= lerp((float3)1.0, lerp(HoneyTint, RustTint, iron * iron), smoothstep(0.0, 0.7, iron));
// what stays dry under a lip, and the back of an opened joint: ochre, by patches and by beds
float ochre = saturate(Past.z * 1.3) * smoothstep(0.22, 0.62, Small.r * 0.35 + Wide.g * 0.3 + Strata.g * 0.35);
c *= lerp((float3)1.0, lerp(HoneyTint, RustTint, 0.55 * ochre * held), ochre);
// where water always comes down: nearly black
Film = saturate(Film + Veil * seep * (0.6 + 0.8 * (Small.b - 0.5)) + max(Past.y, 0.0));
c = lerp(c, FilmColour * grain, smoothstep(0.55, 1.0, Film) * FilmAmount);
// a desert's varnish (Varnish 0: none): curtains. A number a curtain says whether it hangs, from which ledge, how wide and how long; nothing cuts one across. Its sides wander slowly, its foot is a comb of drips
Skinned = 0.0;
if (Varnish > 0.0)
{
	bool east = abs(N.x) > abs(N.y);
	float side = (east ? At.y : At.x) * 0.01, high = At.z * 0.01, pixel = max(length(fwidth(At)) * 0.007, 0.001), curtain = 0.0;
	side += 0.05 * (Frac.g - 0.5) + 0.03 * (Small.b - 0.5);
	// its threads: a hand wide and a finger wide, each a little longer or darker than the next
	float2 cord = side / float2(0.23, 0.06) + 0.35 * sin(high * float2(0.6, 1.1)), knot = floor(cord), part = smoothstep(0.0, 1.0, cord - knot);
	float2 thread = lerp(frac(sin(knot * 12.9898 + float2(0.0, 5.0)) * 43758.5453), frac(sin((knot + 1.0) * 12.9898 + float2(0.0, 5.0)) * 43758.5453), part);
	thread = lerp((float2)0.5, thread, saturate(float2(0.23, 0.06) / pixel * 0.5 - 0.5));
	float drip = 0.6 * thread.x + 0.4 * thread.y;
	drip = smoothstep(0.1, 0.9, drip);
	for (int j = 0; j < 4; j++)
	{
		float wide = VarnishM * (j == 0 ? 2.6 : j == 1 ? 1.3 : j == 2 ? 0.6 : 0.3), a = (side + 0.13 * sin(0.37 * high + 0.31 * side + 1.9 * j) + 0.05 * sin(1.13 * high + 1.3 * side + 4.1 * j)) / wide + 50.0 * j + (east ? 0.0 : 31.0), cell = floor(a);
		float mid = (cell + 0.5) * wide / 7.0, home = floor(mid), reach = VarnishLongM * (j == 0 ? 1.0 : j == 1 ? 0.8 : j == 2 ? 0.55 : 0.35);
		float2 near = frac(sin(float2(home, home + 1.0) * 41.37 + 3.1 * j) * 43758.5453);
		float company = lerp(near.x, near.y, smoothstep(0.0, 1.0, mid - home));		// (dense here, bare stone there)
		float r = high / reach + near.x + (j < 2 ? 0.12 : 0.6) * frac(sin(cell * 27.17) * 43758.5453), hang = floor(r), down = (1.0 - (r - hang)) * reach;		// (one ledge for a company)
		float4 h = frac(sin((cell + 17.0 * hang) * float4(12.9898, 78.233, 37.719, 93.989) + 5.3 * j) * 43758.5453);
		float length_ = max(reach * (0.2 + 0.78 * h.y), 3.0) * (1.0 - 0.45 * drip), half_ = 0.5 * (0.3 + 0.7 * h.x) * lerp(1.0, 0.75, saturate(down / length_));
		float hem = min(0.6 * half_, 0.02 / wide + 0.07 * half_ + pixel / wide), off = abs(a - cell - 0.5 - (frac(7.3 * h.x + h.y) - 0.5) * (1.0 - 2.0 * half_));
		float one = step(h.z, (j < 2 ? 0.85 : 0.5) * smoothstep(0.22, 0.62, company)) * smoothstep(half_, half_ - hem, off) * smoothstep(0.0, 0.9, down - (j < 2 ? 2.2 : 0.7) * (1.0 - drip)) * (1.0 - smoothstep(0.8, 1.0, down / length_));
		curtain = max(curtain, one * (j < 2 ? 0.75 + 0.25 * h.w : 0.35 + 0.6 * h.w));
	}
	// (and where the mesh says that water comes down from a lip)
	curtain = max(curtain, 0.7 * smoothstep(0.3, 0.65, V.a) * smoothstep(1.5, 4.0, FootUp));
	curtain *= lerp(0.5, 1.0, drip) * smoothstep(0.75, 0.35, abs(N.z)) * (1.0 - roof) * (1.0 - smoothstep(0.1, 0.6, bare));
	curtain *= saturate(0.9 + 0.35 * (Frac.g - 0.5) + 0.5 * ribs);		// (thin on the grain that stands out)
	// (at hand a skin that is half there is specks, thin on what stands out, never a brown glass)
	float speck = 1.0 * (dot(Skin, L) / dot(SkinMean, L) - 1.0) + 1.4 * (Frac.g - 0.5);
	curtain = lerp(curtain, smoothstep(0.18, 0.78, curtain - speck), 0.75 * smoothstep(0.02, 0.2, curtain) * (1.0 - smoothstep(400.0, 1100.0, depth)));
	Skinned = saturate(1.15 * Varnish * curtain);
	c = lerp(c, VarnishColour * lerp((float3)1.0, grain, 0.7) * exp(0.9 * ribs), Skinned);
}
// pale salt that damp leaves near the foot, by patches (Salt 0: none)
if (Salt > 0.0)
	c = lerp(c, SaltColour * (0.65 + 0.35 * grain), 0.85 * Salt * saturate(1.0 - (FootUp - 3.0 * (Wide.g - 0.5)) / SaltToM) * smoothstep(0.35, 0.68, 0.5 * Small.r + 0.3 * Wide.b + 0.2 * Frac.g) * (1.0 - young) * (1.0 - 0.6 * Film));
// what never sees the sun stays damp and turns green
Damp = saturate((0.42 - sun) * 1.8 + 0.5 * seep - 0.15) * smoothstep(0.35, 0.7, Wide.g * 0.6 + Small.r * 0.4) * (1.0 - young) * (1.0 - roof) * Algae;
c *= lerp(1.0, AlgaeTint, Damp);
// dirt in what is hollow: warm, never grey
c *= lerp(DirtTint, 1.0, saturate(lerp(1.0, Frac.b, broken * 0.9)));
// a rock that splits in sheets: what is seen of it is a sheet's side, smooth, or their torn ends, dull (SheetTold 0: it has beds, nothing here)
float side = lerp(1.0, smoothstep(0.5, 0.88, abs(dot(N, SheetWay))), SheetTold), quartz = 0.0;
c *= lerp(EndsTint, (float3)1.0, side);
if (VeinAmount > 0.0)
{
	// quartz in the cracks that crossed the sheets, three ways: each its own width, swollen here and closed there, and it steps aside at each leaf
	float3 way0 = normalize(cross(SheetWay, float3(0.0, 0.0, 1.0)) + float3(0.0001, 0.0, 0.0)), way1 = cross(SheetWay, way0), at = At * 0.01;
	float pixel = max(length(fwidth(at)) * 0.7, 0.0015), leaf = floor(dot(at, SheetWay) / 0.21), rough = 0.018 * (Frac.g - 0.5) + 0.012 * clamp(dot(Skin, L) / dot(SkinMean, L) - 1.0, -1.0, 1.0);
	float jog = (frac(sin(leaf * 12.9898) * 43758.5453) - 0.5) * (1.0 - side);		// (on a sheet's own side there is one leaf: a step there was a painted edge)
	for (int k = 0; k < 3; k++)
	{
		float3 way = normalize(k == 0 ? way1 + 0.22 * way0 + 0.18 * SheetWay : k == 1 ? 0.55 * way1 - 0.8 * way0 - 0.2 * SheetWay : way1 - 0.4 * way0 - 0.45 * SheetWay);
		float s = dot(at, normalize(cross(way, SheetWay))), far = dot(at, way) + 0.07 * jog + 0.17 * sin(s * 0.83 + k * 2.1) + 0.045 * sin(s * 3.1 + k * 1.3) + rough;
		float cell = floor(far / VeinM + 0.37 * k);
		float2 own = frac(sin(float2(cell, cell + 17.0) * 78.233 + k * 3.7) * 43758.5453);
		float mid = (cell + 0.5 + 0.35 * (own.x * 2.0 - 1.0) - 0.37 * k) * VeinM;
		float wide = VeinWideM * (0.1 + 0.9 * own.y * own.y * own.y) * saturate(0.5 + 0.8 * sin(s * (0.45 + own.x) + own.y * 40.0)) * smoothstep(0.42, 0.6, Wide.g * 0.6 + own.x * 0.4) * (0.55 + 0.9 * Small.g);
		quartz = max(quartz, saturate((0.5 * wide - abs(far - mid)) / pixel + 0.5) * saturate(1.6 * wide / pixel));
	}
	quartz *= VeinAmount * (1.0 - 0.55 * Film) * smoothstep(0.22, 0.5, Frac.g * 0.6 + Small.b * 0.4);		// (splinters of the slate are held in it)
	c = lerp(c, VeinColour * lerp(1.0, HoneyTint, 0.6 * saturate(rust + iron)) * (0.45 + 0.55 * saturate(dot(grain, L))) * lerp(0.6, 1.0, Frac.b) * lerp(0.62, 1.0, Small.r), quartz);
}
Silk = max(side, 0.7 * quartz);
// lichens: the pale crusts on old faces, the orange in the sun and the salt; from afar their share is their tone
float afar = saturate((depth - 2500.0) / 6000.0);
float share = saturate(PaleAmount * 3.0 * smoothstep(0.30, 0.75, age) * smoothstep(0.38, 0.72, 1.0 - Wide.g * 0.65 - Small.b * 0.35)) * (1.0 - young) * (1.0 - 0.7 * Film) * PaleBand;
float pale = lerp(saturate((Lichen.g - 1.0 + share) * 26.0), share, afar);
share = saturate(OrangeAmount * 5.0 * smoothstep(0.52, 0.86, Wide.g * 0.5 + Small.g * 0.5) * sun * sun * saturate(0.4 + 1.4 * N.z)) * (1.0 - young) * (1.0 - 0.8 * Film) * OrangeBand;
float orange = lerp(saturate((Lichen.r - 1.0 + share) * 26.0), share, afar);
float crackle = lerp(Lichen.b, 0.7, afar);
c = lerp(c, PaleColour * (0.55 + 0.65 * crackle), pale * 0.82);
float inner = lerp(saturate((Lichen.r - 1.0 + share) * 7.0), 0.4, afar);
float3 crust = lerp(OrangeColour * float3(1.25, 1.45, 1.2), lerp(OrangeColour, PaleColour * float3(0.9, 0.8, 0.6), saturate(inner * 1.4 - 0.4)), saturate(inner * 2.5));
c = lerp(c, crust * (0.5 + 0.7 * crackle), orange * 0.85);
Crust = saturate(pale + orange);
Broken = broken;
Bright = 1.0 - age;
return c;
"""

# What a piece of a great wall remembers (its rows are D0 to D6, seven times four numbers an instance): P is the
# place from the piece's own middle, metres, along the world's axes, so an event told to two pieces is one event, and no side of a piece is seen.
#	D0 D1 D2	the line along the piece, then the drift: (value, along, up) of age, of water, of iron
#	D3 D4		a scar: its line, where its middle is on it, half its width; its foot, its head, how fresh, a number of its own
#	D5 D6		the same of a run of water (over 0) or of the dry stone under a lip (under 0)
WALL_PAST = """
float3 at = float3(1.0, dot(P.xy, D0.xy), P.z);
float age = dot(at, float3(D0.zw, D1.x)), water = dot(at, D1.yzw), iron = dot(at, D2.xyz), fresh = 0.0;
float rag = Small.r - 0.5, wide = Wide.g - 0.5, pixel = max(length(fwidth(P)), 0.01);
if (D4.z > 0.0)
{
	// its sides are joints: straight, and at each bed the next block was held by another joint. Its head is a ledge.
	float s = dot(P.xy, D3.xy) - D3.z, bed = floor(Up / BedM + D4.w * 7.0);
	float2 jag = frac(sin(float2(bed * 12.9898, bed * 78.233) + D4.w * 37.7) * 43758.5453) * JagM;
	float in_ = min(min(D3.w - s - jag.x, D3.w + s - jag.y), min(D4.y - P.z, P.z - D4.x)) + rag * 0.35;
	fresh = D4.z * saturate(in_ / max(0.12, pixel) + 0.5);
	age -= fresh * 0.8;
	water *= 1.0 - 0.8 * fresh;
	iron = iron * (1.0 - fresh) + fresh * 0.6 * exp(-max(in_, 0.0) / 0.5) * saturate(rag * 3.0 + 0.5);
}
if (D6.z > 0.0)
{
	// from the head down, wider as it goes, never a ruled band: it wanders, and is by tongues
	float down = saturate((D6.y - P.z) / max(D6.y - D6.x, 1.0));
	float s = dot(P.xy, D5.xy) - D5.z + D5.w * (0.45 * sin(Up * 0.21 + D6.w * 6.28) + 1.3 * wide);
	float w = D5.w * (0.7 + 0.9 * down);
	float run = D6.z * smoothstep(0.0, 0.75, saturate(1.0 - abs(s) / (w * 1.6))) * saturate((D6.y - P.z) / 1.5);
	// its threads: some black, some washed clean between them, a hand to a metre wide, each its own length
	float thread = 0.0;
	for (int k = 0; k < 2; k++)
	{
		float across = s * (k ? 3.1 : 1.15) + 0.5 * sin(Up * (k ? 0.31 : 0.13) + k) + 40.0, cell = floor(across), part = smoothstep(0.0, 1.0, across - cell);
		float2 h = frac(sin(float2(cell, cell + 1.0) * 12.9898 + k * 4.1 + D6.w * 37.7) * 43758.5453);
		thread += (k ? 0.4 : 0.6) * lerp(h.x, h.y, part);
	}
	water += run * lerp(0.25, 1.0, smoothstep(0.38, 0.66, thread + 0.15 * rag));
	age += 0.3 * run;
}
else if (D6.z < 0.0)
{
	float s = dot(P.xy, D5.xy) - D5.z, dry = -D6.z * saturate((D5.w - abs(s) + wide * 3.0) / 4.0) * saturate((D6.y - P.z) / 0.5) * saturate((P.z - D6.x + wide * 4.0) / max(0.7 * (D6.y - D6.x), 1.0));
	iron += dry;
	water -= dry;
	age -= 0.25 * dry;
}
return float4(clamp(age, -1.0, 1.0), clamp(water, -1.0, 1.0), clamp(iron, 0.0, 1.0), fresh) * Told;
"""

# Moss by its place (the word moss_place): it asks for damp AND for somewhere that holds it. x: the share of the point it covers.
# Damp: the foot of a wall, what the sun never reaches, what a seep or a spray wets; the sun dries, and water that never stops sweeps it off. What holds: a level, the soil of a ledge, a hollow of the grain; a steep face holds little.
MOSS_PLACE = """
float sun = saturate(dot(N, Sun) * 0.6 + 0.45);
float foot = saturate(1.0 - (FootUp - 1.2 * (Wide.g - 0.5) * min(FootM, 2.0)) / max(FootM, 0.05));
float damp = saturate(0.12 + 0.35 * Soil + 0.6 * foot * foot + 0.9 * saturate(0.5 - sun) + 0.8 * Seep + 0.7 * Wet * (1.0 - smoothstep(0.75, 1.0, Wet)) - 0.3 * saturate(sun - 0.6));
float holds = saturate(smoothstep(0.3, 0.85, N.z) * (1.05 - 0.5 * H) + 0.7 * Soil * saturate(N.z + 0.6) + 0.55 * damp * saturate(N.z + 0.75));
// (its edge is sprigs: the grain of the breaks draws it, never a wash of green)
float n = 0.42 * Small.g + 0.26 * Wide.r + 0.32 * (1.0 - Frac.g);
return smoothstep(-0.05, 0.05, 1.1 * damp * holds + n - 1.0) * (1.0 - 0.9 * Young);
"""

# The state "wet" of a piece (0 to 1), by the numbers its instance holds: How much; At, Reach: round which upright line and how far, in metres from the
# piece's own middle along the world's axes (Reach 0: the whole piece); Low, High: between which heights, from that middle too (High not over Low: all of it).
ROCK_WET = """
if (How <= 0.0)
	return 0.0;
float s = saturate(How);
if (Reach > 0.0)
	s *= 1.0 - smoothstep(0.35, 1.0, length(P.xy - At) / Reach + 0.25 * (Small.r - 0.5));
if (High > Low)
	s *= smoothstep(Low - 0.5, Low + 0.5, P.z) * (1.0 - smoothstep(High - 0.3 * (High - Low), High, P.z));
// (its edge goes by tongues, as the ground's does)
return saturate(s + 1.7 * (0.9 * (Wide.g - 0.5) + 0.7 * (Small.r - 0.5)) * s * (1.0 - s));
"""

# What that wet does to the look: a spray's and a fall's breath, told to this piece, and nothing else: what falls from the sky is WEATHERED, by the ground's own function.
ROCK_DRINKS = """
float drunk = saturate(Wet * 1.7 - 0.4 * H);
Surface = float2(0.85 * drunk, 0.6 * drunk);
return C * lerp(1.0, 0.65, drunk) * lerp((float3)1.0, C / max(max(C.r, max(C.g, C.b)), 0.001), 0.3 * drunk);
"""

# the words of a surface's "living" and what each is called in the material
LIVING_SCALARS = {"age": ("Age", 1.0, 0.4), "age_spread": ("AgeSpread", 1.0, 0.7), "bed_tone": ("BedTone", 1.0, 0.7), "bed_m": ("BedCm", 100.0, 2600.0), "bed_long_m": ("BedLongCm", 100.0, 30000.0),
	"chroma": ("Chroma", 1.0, 0.9), "iron": ("Iron", 1.0, 1.0), "honey": ("Honey", 1.0, 1.0), "film": ("FilmAmount", 1.0, 0.85), "algae": ("Algae", 1.0, 0.8),
	"skin_contrast": ("SkinContrast", 1.0, 1.0), "skin_normal": ("SkinNormal", 1.0, 0.8),
	"fracture": ("FracAmount", 1.0, 1.0), "fracture_m": ("FracTileCm", 100.0, 230.0), "fracture_normal": ("FracNormal", 1.0, 1.0), "lichen_m": ("LichenTileCm", 100.0, 120.0),
	"warm": ("Warm", 1.0, 0.3), "wall_m": ("WallCm", 100.0, 1200.0), "sheen": ("Sheen", 1.0, 0.0), "near_detail": ("NearDetail", 1.0, 0.4), "chips": ("Chips", 1.0, 0.0),
	"past": ("PastTold", 1.0, 1.0), "past_bed_m": ("PastBedM", 1.0, 3.4), "past_jag_m": ("PastJagM", 1.0, 1.8),
	"sheet_told": ("SheetTold", 1.0, 0.0), "vein": ("VeinAmount", 1.0, 0.0), "vein_m": ("VeinM", 1.0, 7.0), "vein_wide_m": ("VeinWideM", 1.0, 0.06),
	"varnish": ("Varnish", 1.0, 0.0), "varnish_m": ("VarnishM", 1.0, 1.1), "varnish_long_m": ("VarnishLongM", 1.0, 22.0), "bands": ("Bands", 1.0, 0.0), "band_m": ("BandM", 1.0, 2.2), "band_drift_m": ("BandDrift", 1.0, 0.5),
	"salt": ("Salt", 1.0, 0.0), "salt_to_m": ("SaltToM", 1.0, 3.0),
	"layers": ("Layers", 1.0, 0.0), "layer_m": ("LayerM", 1.0, 0.03), "layer_sets_m": ("LayerSetsM", 1.0, 2.0), "layer_dip_deg": ("LayerDip", 1.0, 20.0), "layer_way_deg": ("LayerWay", 1.0, 45.0), "layer_deep_m": ("LayerDeep", 1.0, 0.008), "layer_edge_m": ("LayerEdge", 1.0, 0.004), "layer_far": ("LayerFar", 1.0, 0.0),
	"scar": ("Scar", 1.0, 0.0), "scar_from": ("ScarFrom", 1.0, 0.27), "fracture_gather": ("FracGather", 1.0, 0.0),
	"sea_bands": ("SeaBands", 1.0, 1.0), "moss_place": ("MossPlace", 1.0, 0.0), "moss_amount": ("MossAmount", 1.0, 1.0), "moss_foot_m": ("MossFootM", 1.0, 2.5)}		# (sheet_told, 0 to 1: a rock that splits in sheets, not in beds; vein: its quartz, the veins of a way vein_m apart, vein_wide_m the widest)
	# (layers, 0 to 1: the thin leaning layers of a sandstone that the wind laid: layer_m a middling one, layer_sets_m a middling set of them, layer_dip_deg how they lean, from 0.6 to 1.4 of it, layer_way_deg toward which bearing,
	# and the contrary, one set after the other: some 45 degrees off the wall's look, or a face shows them level; layer_deep_m how far a rib stands out, layer_edge_m how wide its edge is, layer_far, 0 to 1: bundles of some twenty-five layers, what is left of them past 20 m. scar, 0 to 1: how much of a break that the mesh tells (its red) is seen
	# as fresh stone, from scar_from up. fracture_gather, 0 to 1: the small breaks in patches, not everywhere)
	# (sea_bands, 0 or 1: the black weed, the barnacles and the orange of the salt live on rock that does not move and that the sea wets; 0 on a stone that waves or a brook roll: bare, of its rock's colour, darker where wet alone.
	# moss_place, 0 to 1: moss where it is damp and held (MOSS_PLACE), in place of half of all that faces up; moss_amount, 0 to 1: how much of that moss it bears, 0 on a stone that is turned over (bare whatever the biome says); moss_foot_m: how high the damp of a foot climbs: metres on a wall, a hand on a loose stone.
	# AN INSTANCE'S OWN NUMBERS, after the 28 of WALL_PAST and the foot's (28), all nought where nobody writes them: 29 inland, 0 to 1: the sea never comes here, whatever the height; 30 wet, 0 to 1; 31, 32 the line it stands
	# round, 33 its reach, 34, 35 its foot and its head (ROCK_WET))
	# (varnish, bands, salt: what a red canyon has and a pale coast has not, each 0 to 1. varnish_m: the width of a middling curtain; varnish_long_m: the longest; band_m: a middling band; band_drift_m: how far it wanders;
	# salt_to_m: how high over the wall's foot, which lay_wall.py tells each instance, or over the piece's own foot where it stands alone)
	# (past: how much of what a piece remembers is seen (0 none), the beds and the joints its scars' sides go by; warm: how much of the wall's warm hues
	# that are not rust stays; wall_m: the size of its picture; sheen: how smooth the best sheets are; near_detail: how much of the picture's own finest marks stays at hand, where they are a blur of its pixels; chips, 0 to 1: they are
	# chips and cracks, not water: at hand the picture of the breaks draws them)
LIVING_COLOURS = {"skin_mean": ("SkinMean", (0.6, 0.6, 0.6)), "wall_mean": ("WallMean", (0.525, 0.399, 0.2551)), "sun": ("SunWay", (-0.85, -0.35, 0.4)), "fresh_colour": ("FreshColour", (0.75, 0.68, 0.545)), "washed_colour": ("WashedColour", (0.72, 0.705, 0.665)), "old_colour": ("OldColour", (0.34, 0.335, 0.315)),
	"honey_tint": ("HoneyTint", (0.98, 0.835, 0.60)), "iron_tint": ("IronTint", (0.62, 0.36, 0.17)), "film_colour": ("FilmColour", (0.055, 0.058, 0.06)), "algae_tint": ("AlgaeTint", (0.66, 0.71, 0.50)),
	"bed_warm": ("BedWarm", (1.05, 0.99, 0.90)), "bed_cool": ("BedCool", (0.88, 0.94, 0.98)),
	"sheet_way": ("SheetWay", (0.0, 0.0, 1.0)), "ends_tint": ("EndsTint", (1.0, 1.0, 1.0)), "vein_colour": ("VeinColour", (0.5, 0.49, 0.455)),
	"varnish_colour": ("VarnishColour", (0.035, 0.027, 0.025)), "band_pale": ("BandPale", (1.25, 1.18, 1.08)), "band_dark": ("BandDark", (0.80, 0.68, 0.62)), "salt_colour": ("SaltColour", (0.62, 0.58, 0.52)),		# (sheet_way: what its bands of colour are across, north, east, up: upright for level beds, else square to the sheets)
	"dirt_tint": ("DirtTint", (0.36, 0.31, 0.25)), "splash_tint": ("SplashTint", (0.62, 0.68, 0.46))}


# the words of a rock's "look" -> (material parameter, factor)
ROCK_SCALARS = {
	"sea_level_m": ("SeaLevelCm", 100.0),
	"tone_strength": ("ToneStrength", 1.0), "blotch_m": ("BlotchCm", 100.0), "band_ragged_m": ("BandRaggedCm", 100.0),
	"blotch_wide": ("BlotchWide", 1.0), "lichen_gather": ("LichenGather", 1.0), "lichen_grain": ("LichenGrain", 1.0),
	"wet_line_m": ("WetLineCm", 100.0), "wet_fade_m": ("WetFadeCm", 100.0), "wet_tone": ("WetTone", 1.0), "wet_roughness": ("WetRoughness", 1.0),
	"crust_to_m": ("CrustToCm", 100.0), "crust_amount": ("CrustAmount", 1.0),
	"dark_band_from_m": ("DarkBandFromCm", 100.0), "dark_band_to_m": ("DarkBandToCm", 100.0), "dark_band_tone": ("DarkBandTone", 1.0),
	"lichen_from_m": ("LichenFromCm", 100.0), "lichen_to_m": ("LichenToCm", 100.0), "lichen_fade_m": ("LichenFadeCm", 100.0), "lichen_amount": ("LichenAmount", 1.0),
	"pale_lichen_from_m": ("PaleFromCm", 100.0), "pale_lichen_amount": ("PaleAmount", 1.0),
	"top_from_m": ("TopFromCm", 100.0), "top_amount": ("TopAmount", 1.0), "growth": ("Growth", 1.0),
	"snow_from_m": ("SnowFromCm", 100.0), "snow_fade_m": ("SnowFadeCm", 100.0), "snow_amount": ("SnowAmount", 1.0), "snow_slope": ("SnowSlope", 1.0),
	"snow_roughness": ("SnowRoughness", 1.0),
}
# the words of a surface's "broad" and what each is called in the material
BROAD_SCALARS = {"mean": "BroadMean", "calm": "BroadCalm", "runs": "BroadRuns", "veil": "BroadVeil", "normal": "BroadNormal"}
ROCK_COLOURS = {"lichen_colour": "LichenColour", "pale_lichen_colour": "PaleColour", "top_colour": "TopColour", "crust_colour": "CrustColour", "tint": "Tint", "snow_colour": "SnowColour", "fresh_tint": "FreshTint", "rust_tint": "RustTint"}


# ---------------------------------------------------------------- what falls from the sky

# WHAT ROCK, ROOFS, WALLS, PAVING AND BOARDS SAY TO THE WEATHER. own: the five numbers of living_ground.MATTERS, and that table's where a word has none of its own (its tone and its roughness when damp, the rain
# it drinks in mm an hour, its small hollows in cm, the snow it takes); deep: its relief, cm; holds: the cosine to which snow keeps on it (ash the same share further); steep: what stays of the layer on a slope; slides: how much of a slope it leaves bare, by
# sheets; pools: whether water stands on it. (C, all: thatch is rough and holds to 60 degrees, a slate is smooth and lets go from 45.)
WEARS = {
	"rock": {"own": (0.5, 0.5, 0.5, 0.6, 1.0), "deep": 1.5, "holds": 0.64, "steep": 0.8, "slides": 0.0, "pools": 0.0},
	"paving": {"own": (0.52, 0.42, 2.0, 0.5, 1.0), "deep": 1.2, "holds": 0.66, "steep": 0.8, "slides": 0.0, "pools": 1.0},
	"board": {"deep": 0.4, "holds": 0.66, "steep": 0.5, "slides": 0.25, "pools": 0.0},
	"thatch": {"own": (0.45, 0.85, 40.0, 1.2, 1.0), "deep": 1.6, "holds": 0.52, "steep": 0.55, "slides": 0.12, "pools": 0.0},
	"slate": {"own": (0.40, 0.30, 0.3, 0.25, 1.0), "deep": 0.6, "holds": 0.62, "steep": 0.32, "slides": 0.75, "pools": 0.0},
	"shingle": {"own": (0.48, 0.6, 3.0, 0.5, 1.0), "deep": 0.8, "holds": 0.58, "steep": 0.45, "slides": 0.3, "pools": 0.0},
	"rubble": {"own": (0.52, 0.55, 3.0, 0.8, 1.0), "deep": 1.6, "holds": 0.66, "steep": 0.8, "slides": 0.0, "pools": 0.0},
	"daub": {"own": (0.55, 0.8, 12.0, 0.3, 1.0), "deep": 0.6, "holds": 0.66, "steep": 0.8, "slides": 0.0, "pools": 0.0},
	"turf": {"own": (0.62, 0.8, 25.0, 1.5, 1.0), "deep": 2.0, "holds": 0.5, "steep": 0.8, "slides": 0.0, "pools": 0.0},
	"metal": {"own": (0.8, 0.3, 0.1, 0.1, 1.0), "deep": 0.2, "holds": 0.68, "steep": 0.3, "slides": 0.6, "pools": 0.0}}

# The arithmetic of the wet, the snow and the ash is the ground's (living_ground.STATE_TOOLS, FRockStates.lie), and no line of it is here. Here is what a thing that STANDS adds to it: where the rain goes on a
# plumb face, what holds on a slope, and the thickness of the layer's edge. DRY, it is one test of a number the whole picture shares, and the look goes out as it came in, to the last bit.
WEATHERED = """
	Bent = N; Surface = float4(Rough, Mirror, Hollow, 0.0);
	[branch] if (max(State.x, max(State.y, State.z)) < 0.003) return Colour;
	FRockTops tops; FRockStates weather;
	float3 face = normalize(Face), bent = normalize(TO_WORLD);
	float2 away = face.xy / max(length(face.xy), 0.01);
	float wide = max(length(PX), length(PY)), plumb = 1.0 - smoothstep(EDGED ? 0.50 : 0.25, EDGED ? 0.85 : 0.60, face.z), open = Open * saturate(1.0 + 3.0 * face.z);
	// two looks of the stains of the place: some 90 and 20 cm, 20 and 5 cm
	uint w, h; BL.GetDimensions(w, h);
	float along = abs(face.x) > abs(face.y) ? P.y + 0.31 * P.x : P.x + 0.31 * P.y;
	float2 q = face.z > 0.35 ? P.xy : float2(along, P.z);
	q += 70.0 * sin(q.yx * float2(0.0061, 0.0047) + 1.3 * sin(q * 0.0029));		// (moved by a slow swell, or a tile of them comes back at its own step and a yard is a cloth)
	float3 a = BL.SampleLevel(View.MaterialTextureBilinearWrapedSampler, q / 270.0, log2(max(wide * w / 270.0, 1.0))).rgb;
	float3 b = BL.SampleLevel(View.MaterialTextureBilinearWrapedSampler, float2(0.83 * q.x - 0.56 * q.y, 0.56 * q.x + 0.83 * q.y) / 83.0 + 0.45 * a.rg, log2(max(1.4 * wide * w / 83.0, 1.0))).rgb;
	float swell = 0.5 * (a.r - 0.5) + 0.2 * (a.g - 0.5), tuft = 0.5 * (b.r - 0.5) + 0.4 * (b.g - 0.5), height = H < 0.0 ? 0.5 + 0.9 * tuft + 0.3 * swell : H;
	// THE RAIN ON A PLUMB FACE. It comes slanting: what looks at the wind is beaten, but for what an eave or a neighbour keeps from it, read up the drops' own way; it runs down from a top that is under the sky and
	// from under a ledge, by threads, each its own length; it splashes at the foot, where it reaches the ground: never in the lee, whose foot stays dry
	float wet = State.x * open, rain = Falls.x * open, drinks = plumb * saturate(Drinks * 0.6);
	[branch] if (State.x * plumb > 0.003)
	{
		float2 r = BL.SampleLevel(View.MaterialTextureBilinearWrapedSampler, float2(along / 170.0, P.z / 2900.0), log2(max(wide * w / 170.0, 1.0))).rg;
		float head = tops.top(Solid, P.xy - away * 16.0, Cover), under = tops.top(Solid, P.xy + away * 35.0, Cover);
		float drop = min(head > P.z - 10.0 ? max(head - P.z, 0.0) : 160.0, Ledge), thread = 0.65 * r.r + 0.35 * r.g;
		float run = max(saturate(1.35 - drop / (30.0 + 640.0 * thread * thread * thread)), 0.85 * smoothstep(0.52, 0.68, thread));
		// (6.5 m/s: how fast a drop of a steady rain falls. slant: how far it goes for each cm it falls. The picture from above does not say what is under a roof: how far the eave goes out is what stands over the
		// point without a gap, and its shade on the wall is that far, over the slant; past 1.2 m it is a room or a shed, and dry; what stands apart, over 2 m away, is a neighbour, and keeps what its top hides)
		float blows = max(length(Wind.xy), 0.1), faces = -dot(away, Wind.xy) / blows, slant = max(blows / 6.5, 0.05), eave = 0.0, over = 0.0;
		float2 from = P.xy + away * 6.0;
		[unroll] for (int i = 0; i < 4; i++)
		{
			float far = i == 0 ? 8.0 : i == 1 ? 30.0 : i == 2 ? 60.0 : 120.0, high_ = tops.top(Solid, from + away * far, Cover);
			if (high_ > P.z + 20.0 && over >= (i == 0 ? 0.0 : i == 1 ? 8.0 : i == 2 ? 30.0 : 60.0)) { over = far + 12.0; eave = high_; }
		}
		float beaten = over > 0.0 ? smoothstep(-15.0, 45.0, min(eave - 12.0 - P.z, Ledge) * slant * max(faces, 0.05) - over * (0.8 + 0.5 * r.g + 0.6 * tuft)) : 1.0;
		beaten *= tops.top(Solid, from - Wind.xy / blows * 210.0, Cover) > P.z + 210.0 / slant && over < 60.0 ? 0.25 : over > 120.0 ? 0.0 : 1.0;
		float seen = beaten * smoothstep(-0.15, 0.45, faces) * saturate(0.4 + blows / 6.0);
		run = max(open * run, seen * saturate(0.95 + 0.9 * swell + 0.6 * tuft));
		float foot = under > -1.0e6 && under < P.z + 12.0 ? saturate(1.3 - (P.z - under) / (14.0 + 46.0 * b.r)) * smoothstep(-0.45, 0.1, faces) * beaten : 0.0;
		wet = lerp(wet, State.x * max(run, 0.85 * foot), plumb); rain = lerp(rain, Falls.x * run, plumb);
	}
	wet *= 1.0 - Already;
	// (what drinks goes dark and MAT on a plumb face: the water is in its pores, not on it, and a film that shines there gave back in sky all that the pores had taken. What does not drink, a slate, keeps its film)
	rain *= 1.0 - 0.85 * drinks;
	float damp = lerp(DampRough, max(DampRough, 0.82), drinks);
	// WHAT LIES: a ledge of the grain holds a little of it on a face that does not; a slope keeps less, and bare sheets where it slid
	float slope = 1.0 - smoothstep(0.75, 0.95, face.z), kept = lerp(1.0, Steep, slope) * (1.0 - Slides * slope * smoothstep(-0.10, 0.06, swell + 0.35 * tuft)) * lerp(1.0, saturate(0.8 + 2.2 * swell + 0.9 * tuft), slope);
	float2 lies = State.yz * open * kept;
#if EDGED
	// A MANTLE THINS TO ITS EDGE: toward the slope that sheds it, and over the last hand before a drop, read from above; so thin, the stone's own grain breaks it (the hollows keep it, the heads come through)
	[branch] if (max(lies.x, lies.y) > 0.003)
	{
		float turn = 6.2831853 * InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), off = 0.0;
		float2 way = float2(cos(turn), sin(turn)) * (7.0 + 6.0 * b.g);
		float behind = 0.0;
		[unroll] for (int k = 0; k < 4; k++) { float near_ = P.z - tops.top(Solid, P.xy + way, Cover); off += saturate((near_ - 6.0) / 13.0); behind = max(behind, saturate((-near_ - 5.0) / 12.0)); way = float2(-way.y, way.x); }
		off *= 1.0 - 0.75 * behind;		// (a ledge has the wall behind it: snow is caught there, and keeps to its brink)
		lies *= saturate(1.05 - 0.60 * off + 0.6 * tuft * saturate(off)) * lerp(0.08, 1.0, smoothstep(Holds - 0.06, Holds + 0.24, face.z + 0.12 * tuft + 0.10 * (0.5 - height)));
	}
#endif
	float3 up = float3(face.xy, lerp(face.z, lerp(face.z, bent.z, 0.35) + 0.7 - Holds, saturate(20.0 * max(lies.x, lies.y))));
	float3 colour = Colour; float rough = Rough, mirror = Mirror, hollow = Hollow, high = (height - 0.5) * Deep, before = high, sward = 0.0;
	weather.lie(colour, bent, rough, mirror, hollow, high, sward, Deep, up, face, float4(wet, lies, 0.0), float4(0.0, Pools * State.w * open, rain, smoothstep(0.55, 0.8, Already)), float4(Tone, damp, Drinks, Takes),
		Hollows, wide, P.xy, Wind.xy, float3(0.0, 0.0, 0.0), float3(0.84, 0.86, 0.9), tuft, swell);
	mirror = lerp(mirror, min(mirror, 0.10), drinks * wet);
	// THE EDGE OF THE LAYER IS A STEP: its own height leans it
	[branch] if (max(lies.x, lies.y) > 0.003)
	{
		float lay = high - before; float2 rise = float2(ddx(lay), ddy(lay));
		float3 s = cross(PY, bent), t = cross(bent, PX); float det = dot(PX, s);
		float3 lean = (rise.x * s + rise.y * t) * (det < 0.0 ? -1.0 : 1.0) / max(abs(det), 1.0e-6);
		float step_ = length(lean);
		bent = normalize(bent - lean * min(1.0, 1.2 / max(step_, 0.001)) * saturate(1.6 - wide));
		Surface.a = saturate(lay * 3.0);
		// (and its foot is in its own shade: a rim a finger wide, which is what the eye knows a thickness by; where it thins out there is no step, and no rim)
		float rim = 4.0 * Surface.a * (1.0 - Surface.a) * saturate(1.6 - wide) * saturate(1.3 * step_ - 0.2);
		hollow *= 1.0 - 0.45 * rim; colour *= 1.0 - 0.25 * rim;
	}
	Bent = TO_LOOK; Surface = float4(saturate(rough), saturate(mirror), saturate(hollow), Surface.a);
	return colour;
"""

# THE HEAD OF A WALL (heads: the matters a mason lays). Snow lies on a head as on a roof: it bridges from stone to stone and makes one cap, whatever each stone's own top does. Judged stone by stone, a coping of stones on edge, round-headed
# and a hand apart, kept an eighth of it, and a close's wall stood bare beside white roofs (seen in the engine, 30 December 2026). So a point near the top there, whose head is broad (a cross of 24 cm finds it still under it: read in the
# picture from above), takes what falls by the head's own slope; its last hand thins. A ledge of the wall's face, a boulder, a stone alone are what they were, and the text of every other matter too.
HEADS = (
	("#if EDGED\n", "	float capped = 0.0; float2 whole = State.yz * open;\n#if EDGED\n"),
	("		lies *= saturate(1.05", """		float drops = 0.0; way *= 24.0 / (7.0 + 6.0 * b.g);
		[unroll] for (int e = 0; e < 4; e++) { drops += saturate((P.z - tops.top(Solid, P.xy + way, Cover) - 22.0) / 20.0); way = float2(-way.y, way.x); }
		capped = smoothstep(-0.25, 0.15, face.z + 0.1 * tuft) * smoothstep(-26.0, -12.0, P.z - tops.top(Solid, P.xy, Cover)) * saturate(2.6 - drops);
		whole *= saturate(1.15 - 0.22 * drops + 0.5 * tuft);
		lies *= saturate(1.05"""),
	("face.z + 0.12 * tuft + 0.10 * (0.5 - height)));\n", "face.z + 0.12 * tuft + 0.10 * (0.5 - height)));\n		lies = lerp(lies, max(lies, whole), capped);\n"),
	("+ 0.7 - Holds,", "+ 0.7 - lerp(Holds, 0.0, capped),"),
	("up, face, float4(wet, lies, 0.0)", "up, normalize(lerp(face, float3(0.0, 0.0, 1.0), 0.8 * capped)), float4(wet, lies, 0.0)"))
EDGED = ("rock", "paving", "rubble")		# what ends by an arris nobody laid snow to: a roof's edge is its eave, where it is thick


SKY_DRAW = """
float a = InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), b = InterleavedGradientNoise(Parameters.SvPosition.yx + 37.0, View.StateFrameIndexMod8);
return P + float3(a - 0.5, b - 0.5, 0.0) * 44.0 * N.z * N.z;
"""


def weathered(g, own, matter, blotch, height=None, already=0.0, ledge=None, pools=None, tangent=False, heads=False):
	"""What the weather does to a thing's own look, called LAST. own: {"colour", "normal" (of the world, or of the surface: tangent), "roughness", "specular", "hollow"}. matter: a word of WEARS. blotch: the picture of stains the
	thing reads already. height: its relief, 0 to 1, or none: the stains'. already: how wet it is by another cause than the sky (the sea, a seep, a spray): the rain adds nothing there, and nothing lies. ledge: how far over
	the point its own ledge stands, cm. pools: a share of its word's. heads: a mason's walls, whose head takes one cap of snow. Returns own, and "covered", the share a layer hides. With no rock_weather.py beside this file it never rains, and own goes out as it came."""
	if importlib.util.find_spec("rock_weather") is None:
		return own
	import living_ground
	import rock_weather
	said = WEARS[matter]
	tone, rough, drinks, hollows, takes = said.get("own") or living_ground.MATTERS[matter]
	kinds, f3, f4 = unreal.MaterialSamplerType, unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT4
	rock_weather.collection()		# (its numbers and its pictures stand before what reads them)
	rock_weather.pictures()
	at, face = g.world_position(), g.vertex_normal()
	# (what falls enters a hand under an eave, here and there: read at the point itself, the dry ground at a wall's foot had the pictures' own edge, by steps of 7 cm)
	sky = rock_weather.weather(g, g.custom(SKY_DRAW, [("P", at), ("N", face)], description="SkyDraw"), face)
	number = lambda name, v: g.scalar("Weather" + name, v, "Weather")
	told = WEATHERED
	for old, new in HEADS if heads else ():
		assert told.count(old) == 1, old
		told = told.replace(old, new)
	code = living_ground.STATE_TOOLS + "struct FRockTops { %s };" % rock_weather.TOP + told
	code = code.replace("TO_WORLD", "TransformTangentVectorToWorld(Parameters.TangentToWorld, N)" if tangent else "N").replace("TO_LOOK", "TransformWorldVectorToTangent(Parameters.TangentToWorld, bent)" if tangent else "bent").replace("EDGED", "%d" % (matter in EDGED))
	node = g.custom(code, [("Colour", own["colour"]), ("N", own["normal"]), ("Rough", own["roughness"]), ("Mirror", own["specular"]), ("Hollow", own.get("hollow", 1.0)), ("H", -1.0 if height is None else height),
		("P", at), ("PX", g.unary(unreal.MaterialExpressionDDX, at)), ("PY", g.unary(unreal.MaterialExpressionDDY, at)), ("Face", face), ("Open", sky["open"]), ("State", sky["state"]), ("Falls", sky["falls"]), ("Wind", sky["wind"]),
		("Cover", rock_weather._said(g, "WeatherCover")), ("Solid", g.texture_object(unreal.EditorAssetLibrary.load_asset(rock_weather.HOME + "/RT_WeatherSolid"), kinds.SAMPLERTYPE_LINEAR_COLOR)), ("BL", g.texture_object(blotch, kinds.SAMPLERTYPE_MASKS)),
		("Already", already), ("Ledge", 1.0e5 if ledge is None else ledge), ("Tone", number("Tone", tone)), ("DampRough", number("Rough", rough)), ("Drinks", number("Drinks", drinks)), ("Hollows", number("HollowsCm", hollows)),
		("Takes", number("Snow", takes)), ("Deep", number("DeepCm", said["deep"])), ("Holds", number("Holds", said["holds"])), ("Steep", number("Steep", said["steep"])), ("Slides", number("Slides", said["slides"])),
		("Pools", number("Pools", said["pools"]) if pools is None else g.mul(number("Pools", said["pools"]), pools))], f3, "Weathered", outputs=[("Bent", f3), ("Surface", f4)])[0]
	return {"colour": (node, "return"), "normal": (node, "Bent"), "roughness": g.mask((node, "Surface"), "r"), "specular": g.mask((node, "Surface"), "g"), "hollow": g.mask((node, "Surface"), "b"), "covered": g.mask((node, "Surface"), "a")}


def build_rock_master(mat, path, defaults, blotch, foot=False, painted=False, matters=False, broad=False, living=False):
	"""mat: the module that makes a material (Graph). path: where. With none of the words below it is the plain rock; living, with matters and broad, is the one a wall wears.
	foot: the master of built pieces, the same material with a second matter at the piece's foot. A hut
	whose hull of planks rests on a dry-stone wall is one mesh: below FootToCm above the piece's own base (a line that
	wanders by FootRaggedCm) it wears the foot's surface, above it its own. Only the pieces that need it pay for the
	second surface.
	painted: the master of a surface made for one large built piece (a tower 30 m tall). The piece's own painted
	colour, laid on its own UV from its reference photograph, says what it looks like from afar (soot on one side,
	streaks under an opening, green run down from bronze); spread over such a piece it holds a pixel a centimetre and
	is a blur at 2 m. So it is only the tone: the projected surface, divided by its own mean colour, gives the grain
	on top of it, as sharp as on any rock. PaintedAmount 0 is the projected surface alone.
	matters: the master of a rock whose points say what they are (the cutter writes the
	colour of each point): red a fresh break (darker, bluer, no lichen yet), green the rust of a joint, blue the soil a
	ledge holds, alpha what seeps. Without it the graph is what it was, word for word.
	broad: the master of such a rock whose pieces also wear a picture of a whole wall at its true size (laid on the piece's own UV,
	each mass its own window, the same picture's height
	cut into the mesh). Of its colour only the light is read, over its own mean, raised to a power that the seep of the points
	sets: faint where no water comes (BroadCalm), charcoal under a lip (BroadRuns). Its points are 6 cm apart and
	a thread of water is 2 to 5 wide: the paint says where, the picture says what. Without it, likewise, nothing changes.
	living: the master of a pale rock of beds whose colour is told by its age and by what ran over it (LIVING_STONE;
	its pictures: living_rock_pictures.py). It goes with matters and broad; without it nothing changes.
	The picture of its wall is read in the world, on the plane the face looks to, never on the mesh's own UV: that one was drawn out on
	ridges and lips, and cut by a straight seam wherever its window changed. Two sizes and two places of it fade in one another (no
	window comes back), and each choice is drawn by the pixel over a band, so that no join of planes is seen: one read each.

	The material every rock piece wears: a tiling detail surface projected on the three world planes, so it is as
	sharp on a 40 m islet as on a stone, continues across pieces that touch, and keeps its strata level (or along the
	country's dip) whatever way a piece is turned. The world's height then paints the shore on it, each band broken by
	the blotch noise so none is a line: wet rock at the water, barnacles in the tide's reach, the black lichen band,
	orange lichen in colonies above the splash, pale lichen higher, moss and soil on the tops. Every number is a
	parameter an instance sets from its data."""
	g = mat.Graph(path)
	position = g.world_position()
	n = g.vertex_normal()
	tile = g.scalar("TileCm", 160.0, "Surface")
	# the strata's dip: the vertical coordinate sheared along the map, so the bedding planes tilt across the whole coast
	dip = g.colour("StrataDip", (0.0, 0.0, 0.0), "Surface")
	x = g.mask(position, "r")
	y = g.mask(position, "g")
	z = g.add(g.mask(position, "b"), g.dot(g.mask(position, "rg"), g.mask(dip, "rg")))
	minus_z = g.mul(z, -1.0)
	planes = {"x": g.append(y, minus_z), "y": g.append(x, minus_z), "z": g.append(x, y)}
	# (a living stone chooses its planes also by the way a face truly looks: where a normal is evened over a thin ridge or a lip it looks
	# elsewhere, and the picture read that way was drawn out along the ridge)
	looks = g.custom(TRUE_FACE, [("N", n), ("X", g.unary(unreal.MaterialExpressionDDX, position)), ("Y", g.unary(unreal.MaterialExpressionDDY, position))], description="TrueFace") if living else n
	weights = g.custom(ROCK_WEIGHTS, [("N", looks)], description="TriplanarWeights")
	blotch_cm = g.scalar("BlotchCm", 700.0, "Shore")
	# the same noise looked at a second time, BlotchWide times larger and moved aside: one tile of 7 m repeated along
	# 40 m of cliff drew the same colonies and the same scallops of the bands every tile
	wide_cm = g.mul(blotch_cm, g.scalar("BlotchWide", 3.3, "Shore"))
	aside = g.append(0.37, 0.61)
	colour = {}
	tangent = {}
	packed = {}
	noise = {}
	wide_noise = {}
	for axis in ("x", "y", "z"):
		uv = g.div(planes[axis], tile)
		colour[axis] = (g.sample_param("BaseColor", defaults["basecolor"], uv), "RGB")
		tangent[axis] = (g.sample_param("Normal", defaults["normal"], uv, normal=True), "RGB")
		packed[axis] = (g.sample_param("RHA", defaults["rha"], uv, linear=True), "RGB")
		noise[axis] = (g.sample(blotch, g.div(planes[axis], blotch_cm), linear=True), "RGB")
		wide_noise[axis] = (g.sample(blotch, g.add(g.div(planes[axis], wide_cm), aside), linear=True), "RGB")

	def blend(values):
		return g.total([g.mul(values[a], g.mask(weights, c)) for a, c in (("x", "r"), ("y", "g"), ("z", "b"))])

	def ramp(value, start, width):
		"""0 below start, 1 above start + width."""
		return g.saturate(g.div(g.sub(value, start), width))

	def keep(value, share, edge):
		"""1 on the share of the surface where the noise is highest (the blotch channels are spread evenly)."""
		return g.saturate(g.mul(g.sub(value, g.one_minus(share)), edge))

	def lit(tint):
		"""A band's colour, shaded by the rock's own relief so it sits in the stone instead of floating on it."""
		return g.mul(tint, g.add(0.6, g.mul(height, 0.65)))

	base = blend(colour)
	maps = blend(packed)
	blotches = blend(noise)
	normal = g.custom(ROCK_NORMAL, [("N", n), ("TX", tangent["x"]), ("TY", tangent["y"]), ("TZ", tangent["z"]), ("W", weights)], description="TriplanarNormal")
	at_foot = None
	if foot:
		foot_tile = g.scalar("FootTileCm", 160.0, "Foot")
		foot_colour = {}
		foot_tangent = {}
		foot_packed = {}
		for axis in ("x", "y", "z"):
			uv = g.div(planes[axis], foot_tile)
			foot_colour[axis] = (g.sample_param("FootBaseColor", defaults["basecolor"], uv, group="Foot"), "RGB")
			foot_tangent[axis] = (g.sample_param("FootNormal", defaults["normal"], uv, normal=True, group="Foot"), "RGB")
			foot_packed[axis] = (g.sample_param("FootRHA", defaults["rha"], uv, linear=True, group="Foot"), "RGB")
		# How high above the piece's own base this point is: each instance has its own. The base is the instance's own
		# origin brought to the world (the engine's "object position" is the middle of the bounds: a hut six metres
		# long was stone to above its door).
		pivot = g.node(unreal.MaterialExpressionTransformPosition, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE,
			transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
		g.link(g.value((0.0, 0.0, 0.0)), pivot, "")
		above = g.sub(g.mask(position, "b"), g.mask((pivot, ""), "b"))
		line = g.add(g.scalar("FootToCm", 0.0, "Foot"), g.mul(g.sub(g.mask(blotches, "r"), 0.5), g.scalar("FootRaggedCm", 6.0, "Foot")))
		at_foot = g.saturate(g.div(g.sub(line, above), 2.0))
		maps = g.lerp(maps, blend(foot_packed), at_foot)
		foot_normal = g.custom(ROCK_NORMAL, [("N", n), ("TX", foot_tangent["x"]), ("TY", foot_tangent["y"]), ("TZ", foot_tangent["z"]), ("W", weights)], description="TriplanarNormalFoot")
		normal = g.normalize(g.lerp(normal, foot_normal, at_foot))
	roughness = g.lerp(g.scalar("RoughnessLow", 0.0, "Surface"), g.scalar("RoughnessHigh", 1.0, "Surface"), g.mask(maps, "r"))
	height = g.mask(maps, "g")
	cavity = g.mask(maps, "b")
	stains = g.mask(blotches, "r")
	colonies = g.mask(blotches, "g")
	speckles = g.mask(blotches, "b")
	wide = blend(wide_noise)
	wide_stains = g.mask(wide, "r")
	wide_colonies = g.mask(wide, "g")
	wide_speckles = g.mask(wide, "b")
	# the tone and the bands' edges wander with the stains of both looks together, the wide one first, spread as one
	# alone was (two even noises added gather round their middle)
	stains = g.sub(g.add(g.mul(stains, 0.47), g.mul(wide_stains, 0.88)), 0.175)

	tone_strength = g.scalar("ToneStrength", 0.35, "Surface")
	own = None
	if painted:
		# the piece's own painted colour is the tone; the projected surface keeps its grain and gives up its tone (its
		# colour over its own mean colour)
		own = (g.sample_param("Painted", defaults["basecolor"], g.texture_coordinate(), group="Painted"), "RGB")
		own = g.mul(own, g.scalar("PaintedGain", 1.0, "Painted"))
		amount = g.scalar("PaintedAmount", 1.0, "Painted")
		base = g.lerp(base, g.mul(own, g.div(base, g.colour("DetailMean", (0.1, 0.1, 0.1), "Painted"))), amount)
	base = g.mul(base, g.add(g.sub(1.0, g.mul(tone_strength, 0.5)), g.mul(stains, tone_strength)))
	if not living:
		base = g.mul(base, g.colour("Tint", (1.0, 1.0, 1.0), "Surface"))
	young = None
	if matters:
		paint = g.node(unreal.MaterialExpressionVertexColor)
		young, rust, soil, seep = (paint, "R"), (paint, "G"), (paint, "B"), (paint, "A")
		if living:
			own_ = {name: g.scalar(name, default, "Living") for name, _, default in LIVING_SCALARS.values()}
			hue = {name: g.colour(name, default, "Living") for name, default in LIVING_COLOURS.values()}
			# the breaks, the lichens and the wall are read on one plane, the one the face looks to: one read each, not three.
			# Where a face turns from one plane to the next, each pixel draws which it reads, over some fifteen degrees, by the stone's own
			# relief first: the frames add up to a blend. (A plain choice drew a straight edge there: a join of planes.) A choice has
			# no slope of its own, so each place carries the slopes of the plane it is of: read by the difference of two pixels, all blurred.
			chance = g.mask(g.custom(PIXEL_DRAW, [], description="PixelDraw"), "r")
			drawn = g.mul(g.sub(g.add(g.mul(chance, 0.6), g.mul(height, 0.4)), 0.5), g.scalar("PlaneBand", 1.5, "Living"))

			def over(a, b):
				return g.saturate(g.mul(g.add(g.sub(g.mask(weights, a), g.mask(weights, b)), drawn), 1000.0))

			def either(a, b, second):
				return tuple(g.lerp(one, two, second) for one, two in zip(a, b))

			def read(name, default, place, across, group="Living", **kind):
				node = g.sample_param(name, default, g.div(place[0], across), group=group, **kind)
				node.props["mip_value_mode"] = unreal.TextureMipValueMode.TMVM_DERIVATIVE
				g.link(g.div(place[1], across), node, "DDX(UVs)")
				g.link(g.div(place[2], across), node, "DDY(UVs)")
				return (node, "RGB")
			sloped = {axis: (value, g.unary(unreal.MaterialExpressionDDX, value), g.unary(unreal.MaterialExpressionDDY, value)) for axis, value in planes.items()}
			level = g.mul(over("b", "r"), over("b", "g"))
			facing = g.append(g.append(g.mul(g.one_minus(level), over("r", "g")), g.mul(g.one_minus(level), g.one_minus(over("r", "g")))), level)
			plane = either(either(sloped["y"], sloped["x"], over("r", "g")), sloped["z"], level)
			frac = read("Fracture", defaults["rha"], plane, own_["FracTileCm"], linear=True)
			bent = read("FractureNormal", defaults["normal"], plane, own_["FracTileCm"], normal=True)
			crusts = read("Lichens", defaults["rha"], plane, own_["LichenTileCm"], linear=True)
			# the wall's picture as it is, and the same mirrored, a third larger, elsewhere
			mirror = g.append(-0.77, 0.77)
			other = g.saturate(g.mul(g.sub(g.add(g.mul(g.sub(g.mul(g.add(g.mask(wide, "g"), g.mask(blotches, "g")), 0.5), 0.5), 4.0), 0.5), g.add(g.mul(chance, 0.7), 0.15)), 1000.0))
			wall_at = either(plane, (g.add(g.mul(plane[0], mirror), g.mul(own_["WallCm"], g.append(0.43, 0.19))), g.mul(plane[1], mirror), g.mul(plane[2], mirror)), other)
			wall_colour = read("WallColour", defaults["basecolor"], wall_at, own_["WallCm"])
			wall_wide = g.sample_param("WallColour", defaults["basecolor"], g.div(wall_at[0], own_["WallCm"]), group="Living")
			wall_wide.props.update(mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL, const_mip_value=5)
			# the beds, by the height in the world (or the sheets, across the one way they lie in the world): they run on from a piece to the next
			strata = (g.sample(blotch, g.append(g.div(g.add(x, g.mul(y, 0.7)), own_["BedLongCm"]), g.add(g.div(g.dot(g.append(g.append(x, y), z), hue["SheetWay"]), own_["BedCm"]), g.mul(wide_stains, 0.035))), linear=True), "RGB")
			# where the sea is at home: this surface's word, and this piece's own number
			at_sea = g.one_minus(g.saturate((g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=29, const_default_value=0.0), "")))
			sea_bands = g.mul(own_["SeaBands"], at_sea)
			# the heights where each lichen lives, as below
			from_sea = g.add(g.sub(g.mask(position, "b"), g.scalar("SeaLevelCm", 0.0, "Shore")), g.mul(g.sub(stains, 0.5), g.scalar("BandRaggedCm", 120.0, "Shore")))
			orange_band = g.mul(ramp(from_sea, g.scalar("LichenFromCm", 350.0, "Shore"), 120.0), g.one_minus(ramp(from_sea, g.scalar("LichenToCm", 1400.0, "Shore"), g.scalar("LichenFadeCm", 600.0, "Shore"))))
			orange_band = g.mul(orange_band, own_["SeaBands"])
			# what this piece of the wall remembers, by its own numbers: 0 where it has none (WALL_PAST; whoever lays the wall writes them)
			middle = g.node(unreal.MaterialExpressionTransformPosition, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE,
				transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
			g.link(g.value((0.0, 0.0, 0.0)), middle, "")
			told = [(g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=k, const_default_value=0.0), "") for k in range(28)]
			past = g.custom(WALL_PAST, [("P", g.mul(g.sub(position, (middle, "")), 0.01)), ("Up", g.mul(g.mask(position, "b"), 0.01)), ("Small", blotches), ("Wide", wide),
				("Told", own_["PastTold"]), ("BedM", own_["PastBedM"]), ("JagM", own_["PastJagM"])]
				+ [("D%d" % k, g.append(g.append(told[4 * k], told[4 * k + 1]), g.append(told[4 * k + 2], told[4 * k + 3]))) for k in range(7)],
				output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT4, description="WallPast")
			# (how high over the foot of its wall: the piece's own foot, less what the laying says is buried of it, or stands under it)
			foot_up = g.sub(g.mul(g.sub(g.mask(position, "b"), g.mask((middle, ""), "b")), 0.01), (g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=28, const_default_value=0.0), ""))
			of_piece = [(g.node(unreal.MaterialExpressionPerInstanceCustomData, data_index=k, const_default_value=0.0), "") for k in range(30, 36)]
			state_wet = g.custom(ROCK_WET, [("P", g.mul(g.sub(position, (middle, "")), 0.01)), ("How", of_piece[0]), ("At", g.append(of_piece[1], of_piece[2])), ("Reach", of_piece[3]), ("Low", of_piece[4]), ("High", of_piece[5]),
				("Small", blotches), ("Wide", wide)], output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, description="RockWet")
			stone = g.custom(LIVING_STONE, [("N", n), ("Past", past), ("V", g.append((paint, ""), seep)), ("Skin", blend(colour)), ("Frac", frac), ("Lichen", crusts),
				("Broad", wall_colour), ("BroadWide", (wall_wide, "RGB")),
				("Strata", strata), ("Wide", wide), ("Small", blotches), ("Calm", g.scalar("BroadCalm", 0.45, "Broad")), ("Runs", g.scalar("BroadRuns", 1.7, "Broad")),
				("Veil", g.scalar("BroadVeil", 0.2, "Broad")), ("Sun", hue["SunWay"]), ("OrangeAmount", g.scalar("LichenAmount", 0.2, "Shore")), ("PaleAmount", g.scalar("PaleAmount", 0.3, "Shore")),
				("OrangeColour", g.colour("LichenColour", (0.55, 0.3, 0.04), "Shore")), ("PaleColour", g.colour("PaleColour", (0.5, 0.53, 0.45), "Shore")), ("OrangeBand", orange_band),
				("PaleBand", ramp(from_sea, g.scalar("PaleFromCm", 600.0, "Shore"), 250.0)), ("RustTint", hue["IronTint"]), ("At", position), ("FootUp", foot_up)]
				+ [(name, own_[name]) for name in ("Age", "AgeSpread", "BedTone", "Chroma", "Iron", "Honey", "FilmAmount", "Algae", "SkinContrast", "FracAmount", "Warm", "NearDetail", "Chips", "SheetTold", "VeinAmount", "VeinM", "VeinWideM", "Varnish", "VarnishM", "VarnishLongM", "Bands", "BandM", "BandDrift", "Salt", "SaltToM", "Layers", "LayerM", "LayerSetsM", "LayerDip", "LayerWay", "LayerDeep", "LayerEdge", "LayerFar", "Scar", "ScarFrom", "FracGather")]
				+ [(name, hue[name]) for name in ("SkinMean", "WallMean", "FreshColour", "WashedColour", "OldColour", "HoneyTint", "FilmColour", "AlgaeTint", "DirtTint", "BedWarm", "BedCool", "SheetWay", "EndsTint", "VeinColour", "VarnishColour", "BandPale", "BandDark", "SaltColour")],
				description="LivingStone", outputs=[(name, unreal.CustomMaterialOutputType.CMOT_FLOAT1) for name in ("Film", "Damp", "Crust", "Broken", "Bright", "Pitted", "Silk", "Skinned", "WallNear")] + [("Rib", unreal.CustomMaterialOutputType.CMOT_FLOAT3)])[0]
			base = g.mul((stone, "return"), g.colour("Tint", (1.0, 1.0, 1.0), "Surface"))
			# (the points tell a fringe 12 cm wide under a lip: what is wet is the picture's threads, not the points')
			seep = g.mul(g.saturate(g.add((stone, "Film"), g.mul((stone, "Damp"), 0.4))), 0.4)
			breaks = g.custom(ROCK_NORMAL, [("N", n), ("TX", bent), ("TY", bent), ("TZ", bent), ("W", facing)], description="NormalBreaks")
			# (the wall's own relief: its picture is told green up, the engine reads green down)
			flat = g.mul(read("BroadNormal_", defaults["normal"], wall_at, own_["WallCm"], group="Broad", normal=True), g.append(g.append(g.sub(1.0, g.mul(other, 2.0)), -1.0), 1.0))
			turn = g.custom(ROCK_NORMAL, [("N", n), ("TX", flat), ("TY", flat), ("TZ", flat), ("W", facing)], description="NormalWall")[0]
			normal = g.normalize(g.total([n, g.mul(g.sub(normal, n), g.mul(own_["SkinNormal"], (stone, "Pitted"))), g.mul(g.sub(breaks, n), g.mul(own_["FracNormal"], (stone, "Broken"))),
				g.mul(g.sub((turn, ""), n), g.mul(g.scalar("BroadNormal", 0.7, "Broad"), (stone, "WallNear"))), (stone, "Rib")]))
			# a fresh break is a little brighter to the light than chalk; a crust is dull; water polishes
			roughness = g.saturate(g.add(roughness, g.add(g.mul((stone, "Bright"), -0.10), g.mul(g.sub(0.5, g.mask(frac, "g")), 0.35))))
			# (a sheet of slate is silk to the light, the next one is not; never under a crust)
			silk = g.saturate(g.mul(g.sub(g.add(g.mul(g.mask(strata, "b"), 0.5), g.mul(g.mask(blotches, "g"), 0.5)), 0.38), 4.0))
			roughness = g.saturate(g.sub(roughness, g.mul(g.mul(g.mul(own_["Sheen"], silk), (stone, "Silk")), g.one_minus((stone, "Crust")))))
		if broad and not living:
			uv = g.texture_coordinate()
			light = g.div(g.dot((g.sample_param("BroadColour", defaults["basecolor"], uv, group="Broad"), "RGB"), (0.2126, 0.7152, 0.0722)), g.scalar("BroadMean", 0.57, "Broad"))
			streak = g.saturate(g.one_minus(light))
			base = g.mul(base, g.power(light, g.lerp(g.scalar("BroadCalm", 0.45, "Broad"), g.scalar("BroadRuns", 1.7, "Broad"), seep)))
			base = g.mul(base, g.lerp((1.0, 1.0, 1.0), g.colour("BroadTint", (0.88, 0.96, 1.08), "Broad"), streak))
			seep = g.mul(seep, g.saturate(g.add(g.scalar("BroadVeil", 0.2, "Broad"), g.mul(streak, 2.0))))
			turn = g.node(unreal.MaterialExpressionTransform, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
			g.link((g.sample_param("BroadNormal_", defaults["normal"], uv, normal=True, group="Broad"), "RGB"), turn, "")
			normal = g.normalize(g.add(normal, g.mul(g.sub((turn, ""), n), g.scalar("BroadNormal", 0.7, "Broad"))))
		if not living:
			base = g.mul(base, g.lerp((1.0, 1.0, 1.0), g.colour("FreshTint", (0.58, 0.66, 0.84), "Matters"), young))
			base = g.mul(base, g.lerp((1.0, 1.0, 1.0), g.colour("RustTint", (1.8, 1.08, 0.62), "Matters"), g.mul(rust, g.scalar("RustAmount", 0.8, "Matters"))))
	if foot:
		# the foot's matter keeps its own colour: the tint is the upper matter's
		foot_base = blend(foot_colour)
		if painted:
			foot_base = g.lerp(foot_base, g.mul(own, g.div(foot_base, g.colour("FootDetailMean", (0.1, 0.1, 0.1), "Painted"))), amount)
		foot_base = g.mul(foot_base, g.add(g.sub(1.0, g.mul(tone_strength, 0.5)), g.mul(stains, tone_strength)))
		base = g.lerp(base, foot_base, at_foot)

	sea = g.sub(g.mask(position, "b"), g.scalar("SeaLevelCm", 0.0, "Shore"))
	# every band's edge wanders up and down with the stains
	ragged = g.add(sea, g.mul(g.sub(stains, 0.5), g.scalar("BandRaggedCm", 120.0, "Shore")))
	open_sky = g.saturate(g.add(g.mul(g.mask(n, "b"), 0.8), 0.6))
	# Lichen grows in colonies of every size, thick on one face and absent from the next, and keeps to the stone that
	# stands proud of its cracks. One noise of one size cut at a fixed share drew colonies all alike, evenly strewn
	# over every face: a regular speckle on the cliffs. A lichen's field is now three
	# sizes of the noise together (the wide look's colonies are sheets, this look's are colonies, the wide look's
	# speckles are the small ones) and the stone's own relief (LichenGrain: how far a colony's edge follows it); the
	# share kept of it goes from nothing to several times the amount with the wide stains (LichenGather: 0 strews it
	# evenly again). Over a whole coast the amount is still the share covered.
	gather = g.scalar("LichenGather", 1.5, "Shore")
	grain = g.scalar("LichenGrain", 0.25, "Shore")
	# the surface's own mean relief: its height map read at its smallest mip
	relief_mean = g.node(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name="RHA", texture=defaults["rha"],
		sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS, group="Surface",
		mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL, const_mip_value=14)
	g.link(g.append(0.5, 0.5), relief_mean, "UVs")
	relief_mean = g.mask((relief_mean, "RGB"), "g")
	if foot:
		# a piece of two matters: below its line the relief read is the foot's, and so is its mean (a
		# bronze of 0.47 over a masonry of 0.87 would have read every stone of a tower's foot as standing proud)
		foot_mean = g.node(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name="FootRHA", texture=defaults["rha"],
			sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS, group="Foot",
			mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL, const_mip_value=14)
		g.link(g.append(0.5, 0.5), foot_mean, "UVs")
		relief_mean = g.lerp(relief_mean, g.mask((foot_mean, "RGB"), "g"), at_foot)
	relief = g.sub(height, relief_mean)
	proud = g.mul(relief, grain)

	def thick(least, by_relief, by_grain):
		"""How thick a crust lies: more on the stone that stands proud, less in its hollows, uneven over a metre with
		the stains, with a little grain. One fine grain alone drew every crust in dots."""
		return g.saturate(g.total([g.value(least), g.mul(relief, by_relief), g.mul(g.sub(stains, 0.5), 0.3), g.mul(g.sub(speckles, 0.5), by_grain)]))

	def colonised(sheets, colonies_, small, weights, amount, thrives, edge=22.0):
		"""1 where a lichen grows: the share "amount" of the surface, on average, gathered where it thrives."""
		field = g.add(g.total([g.mul(sheets, weights[0]), g.mul(colonies_, weights[1]), g.mul(small, weights[2])]), proud)
		thrive = g.mul(g.add(gather, 1.0), g.power(thrives, gather))
		# how far the field spreads round its middle: each even noise by its weight, and the relief (0.2 on a slate)
		spread = g.power(g.add(sum(w * w for w in weights) / 12.0, g.mul(g.mul(grain, grain), 0.04)), 0.5)
		return g.custom(LICHEN_KEPT, [("Field", field), ("Amount", amount), ("Thrive", thrive), ("Spread", spread), ("Edge", edge)],
			output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, description="LichenKept")

	# orange lichen: colonies above the splash, on faces open to the sky, thinning out higher
	orange = g.mul(ramp(ragged, g.scalar("LichenFromCm", 350.0, "Shore"), 120.0),
		g.one_minus(ramp(ragged, g.scalar("LichenToCm", 1400.0, "Shore"), g.scalar("LichenFadeCm", 600.0, "Shore"))))
	orange = g.mul(g.mul(orange, colonised(wide_colonies, colonies, wide_speckles, (0.2, 0.45, 0.35), g.scalar("LichenAmount", 0.2, "Shore"), wide_stains)), open_sky)
	if matters:
		orange = g.mul(orange, g.one_minus(young))
	if not living:
		base = g.lerp(base, lit(g.colour("LichenColour", (0.55, 0.3, 0.04), "Shore")), g.mul(orange, thick(0.85, 0.7, 0.2)))
	# pale lichen: grey-green crusts higher up, in sheets, where the orange is not
	pale = g.mul(ramp(ragged, g.scalar("PaleFromCm", 600.0, "Shore"), 250.0), colonised(g.one_minus(wide_colonies), g.one_minus(colonies), g.one_minus(wide_speckles),
		(0.45, 0.25, 0.3), g.scalar("PaleAmount", 0.3, "Shore"), g.one_minus(wide_stains)))
	if matters:
		pale = g.mul(pale, g.one_minus(young))
	if not living:
		base = g.lerp(base, lit(g.colour("PaleColour", (0.5, 0.53, 0.45), "Shore")), g.mul(pale, thick(0.55, 0.9, 0.15)))
	# moss and soil: on what faces the sky, well above the sea
	top = g.mul(g.saturate(g.mul(g.sub(g.mask(n, "b"), 0.72), 6.0)), ramp(ragged, g.scalar("TopFromCm", 500.0, "Shore"), 250.0))
	top = g.mul(top, keep(g.add(g.mul(stains, 0.6), g.mul(colonies, 0.4)), g.scalar("TopAmount", 0.75, "Shore"), 5.0))
	if matters:
		# (TopAmount 0 is nought, on the soil that the points tell too; the smallest share said is whole)
		top = g.mul(g.saturate(g.add(g.mul(top, 0.5), g.mul(soil, 0.9))), g.saturate(g.mul(g.scalar("TopAmount", 0.75, "Shore"), 1000.0)))
		# (Growth: how much of it a country bears: 1 all, 0 a desert, between the two patches of it and bare rock)
		top = g.mul(top, keep(g.add(g.mul(stains, 0.6), g.mul(colonies, 0.4)), g.mul(g.scalar("Growth", 1.0, "Shore"), 1.25), 5.0))
	if living:
		# (by its place: damp, and held. No salt where the sea never comes)
		moss = g.custom(MOSS_PLACE, [("N", n), ("Sun", hue["SunWay"]), ("FootUp", foot_up), ("FootM", own_["MossFootM"]), ("Seep", seep), ("Wet", state_wet), ("H", height), ("Soil", soil), ("Young", young), ("Small", blotches), ("Wide", wide), ("Frac", frac)],
			output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, description="MossPlace")
		moss = g.mul(g.mul(moss, g.lerp(1.0, ramp(ragged, g.scalar("TopFromCm", 500.0, "Shore"), 250.0), at_sea)), g.saturate(g.mul(g.mul(g.scalar("TopAmount", 0.75, "Shore"), g.scalar("Growth", 1.0, "Shore")), 1000.0)))
		top = g.lerp(top, g.mul(moss, own_["MossAmount"]), own_["MossPlace"])
	base = g.lerp(base, lit(g.colour("TopColour", (0.1, 0.12, 0.045), "Shore")), top)
	# snow: in a cold country, above its snow line (SnowFromCm, whole SnowFadeCm higher; the line wanders with the
	# stains as every band's does), on what faces the sky more than SnowSlope says: the top of a block, a ledge, the
	# floor of a groove, the broken cap of a face are white and the wall between them stays dark and bare. It lies
	# over the moss and the lichens, fills the grain of the stone (the normal goes back toward the piece's own shape)
	# and has its own roughness. SnowAmount is the share of such ground it takes; 0, which is what a rock that says
	# nothing of it gets, leaves the material exactly as it was.
	snow = g.mul(g.saturate(g.mul(g.sub(g.mask(n, "b"), g.scalar("SnowSlope", 0.5, "Snow")), 5.0)), ramp(ragged, g.scalar("SnowFromCm", 1000000.0, "Snow"), g.scalar("SnowFadeCm", 1500.0, "Snow")))
	snow = g.mul(snow, keep(g.add(g.mul(stains, 0.6), g.mul(colonies, 0.4)), g.scalar("SnowAmount", 0.0, "Snow"), 5.0))
	base = g.lerp(base, g.mul(g.colour("SnowColour", (0.84, 0.86, 0.9), "Snow"), g.add(0.82, g.mul(height, 0.22))), snow)
	normal = g.normalize(g.lerp(normal, n, g.mul(snow, 0.7)))
	roughness = g.lerp(roughness, g.scalar("SnowRoughness", 0.7, "Snow"), snow)
	# black lichen: the dark band above the tide
	dark = g.mul(ramp(ragged, g.scalar("DarkBandFromCm", 140.0, "Shore"), 50.0), g.one_minus(ramp(ragged, g.scalar("DarkBandToCm", 380.0, "Shore"), 120.0)))
	if living:
		# (the weed's edge climbs where water runs and in the cracks, by tongues of a metre or two, thin at its
		# head and nearly black at the water: the band above, one line that wanders wide, read as a belt with a ruled top. Only
		# what is wide moves it by much: the speckles of the noise, 5 to 20 cm, moved by a metre and a half, were the leopard's spots
		# all over a wall at 2 m; the grain of the stone breaks the edge by a hand)
		climbs = g.total([g.mul(g.sub(wide_stains, 0.5), 190.0), g.mul(g.sub(g.mask(blotches, "r"), 0.5), 130.0), g.mul(g.sub(0.5, g.mask(frac, "g")), 45.0), g.mul(g.sub(0.5, height), 40.0), g.mul((stone, "Film"), 110.0)])
		under = g.sub(g.add(g.scalar("DarkBandToCm", 380.0, "Shore"), climbs), sea)
		dark = g.mul(g.mul(g.saturate(g.div(under, 80.0)), g.add(0.35, g.mul(g.saturate(g.div(under, 170.0)), 0.65))), sea_bands)
		base = g.mul(base, g.lerp((1.0, 1.0, 1.0), g.mul(hue["SplashTint"], g.scalar("DarkBandTone", 0.45, "Shore")), dark))
	else:
		base = g.mul(base, g.lerp(1.0, g.scalar("DarkBandTone", 0.45, "Shore"), dark))
	# barnacles: a pale crust in the tide's reach, in patches of every size (the fine grain alone, cut at a fixed share,
	# drew the foot of every cliff and needle in even dots)
	crust = g.mul(g.one_minus(ramp(ragged, g.scalar("CrustToCm", 170.0, "Shore"), 70.0)), ramp(sea, -60.0, 60.0))
	crust = g.mul(crust, colonised(colonies, wide_speckles, speckles, (0.4, 0.3, 0.3), g.scalar("CrustAmount", 0.6, "Shore"), wide_stains, 10.0))
	if living:
		crust = g.mul(crust, sea_bands)
	base = g.lerp(base, lit(g.colour("CrustColour", (0.5, 0.47, 0.4), "Shore")), g.mul(crust, thick(0.8, 0.7, 0.25)))
	roughness = g.lerp(roughness, 0.92, g.saturate(g.total([crust, orange, pale, top] if not living else [crust, (stone, "Crust"), top])))
	# wet rock at the water
	wet = g.saturate(g.div(g.sub(g.scalar("WetLineCm", 90.0, "Shore"), sea), g.scalar("WetFadeCm", 110.0, "Shore")))
	if living:
		wet = g.mul(wet, at_sea)
	if matters:
		wet = g.saturate(g.add(wet, g.mul(seep, g.scalar("SeepAmount", 0.75, "Matters"))))
	base = g.mul(base, g.lerp(1.0, g.scalar("WetTone", 0.5, "Shore"), wet))
	roughness = g.lerp(roughness, g.scalar("WetRoughness", 0.3, "Shore"), g.mul(wet, g.one_minus(g.mul(crust, 0.6))))

	if living:
		base = g.mul(base, g.lerp(hue["DirtTint"], (1.0, 1.0, 1.0), g.saturate(g.add(g.mul(cavity, 0.75), 0.25))))
		cavity = g.mul(cavity, g.lerp(1.0, g.mask(frac, "b"), g.mul((stone, "Broken"), 0.8)))
	else:
		base = g.mul(base, g.lerp(0.55, 1.0, cavity))
	mirror = g.sub(0.5, g.mul((stone, "Skinned"), 0.45)) if living else None
	if living:
		# (the state "wet" comes last: spray, a fall's breath, what is told to this piece)
		drinks = g.custom(ROCK_DRINKS, [("C", base), ("Wet", state_wet), ("H", height)], description="RockDrinks", outputs=[("Surface", unreal.CustomMaterialOutputType.CMOT_FLOAT2)])[0]
		base = (drinks, "return")
		roughness = g.lerp(roughness, 0.35, g.mask((drinks, "Surface"), "r"))
		mirror = g.lerp(mirror, 0.25, g.mask((drinks, "Surface"), "g"))
	# (a black skin gives back the sky more than its own colour, and in the shade it was navy: it shines less. 0.5 is what a stone has)
	own = weathered(g, {"colour": base, "normal": normal, "roughness": roughness, "specular": mirror if living else g.value(0.5), "hollow": cavity}, "rock", blotch, height=height,
		already=g.saturate(g.add(wet, state_wet)) if living else wet)
	return g.finish({"BaseColor": own["colour"], "Normal": own["normal"], "Roughness": own["roughness"], "AmbientOcclusion": own["hollow"], "Specular": own["specular"]}, tangent_space_normal=False, lazy=True)


def rock_instance(mat, path, master, surface, textures, settings=None, foot=None, painted=None, broad=None, living=None):
	"""An instance of the rock master for one surface, with the bands of a height when given ("settings"). foot: (the foot's
	surface, its textures) for a surface of built pieces, whose master is the one with a foot. painted: (the painted
	colour's texture, the mean colour of the surface's own maps, that of its foot's or None) for a surface that says
	"painted", whose master is a painted one. broad: (colour, normal) of the picture of a surface that says "broad"."""
	scalars = {"TileCm": surface["tile_m"] * 100.0, "RoughnessLow": surface.get("roughness", [0.0, 1.0])[0], "RoughnessHigh": surface.get("roughness", [0.0, 1.0])[1]}
	colours = {}
	more = {}
	if foot:
		scalars.update({"FootTileCm": foot[0]["tile_m"] * 100.0, "FootToCm": surface["foot"]["to_m"] * 100.0, "FootRaggedCm": surface["foot"].get("ragged_m", 0.06) * 100.0})
		more = {"FootBaseColor": foot[1]["basecolor"], "FootNormal": foot[1]["normal"], "FootRHA": foot[1]["rha"]}
	if painted:
		scalars.update({"PaintedAmount": surface["painted"].get("amount", 1.0), "PaintedGain": surface["painted"].get("gain", 1.0)})
		colours["DetailMean"] = painted[1]
		if painted[2] is not None:
			colours["FootDetailMean"] = painted[2]
		more = dict(more, Painted=painted[0])
	if broad:
		scalars.update({name: surface["broad"][word] for word, name in BROAD_SCALARS.items() if word in surface["broad"]})
		if "tint" in surface["broad"]:
			colours["BroadTint"] = surface["broad"]["tint"]
		more = dict(more, BroadNormal_=broad[1]) if living else dict(more, BroadColour=broad[0], BroadNormal_=broad[1])
	if living:
		for word, value in surface["living"].items():
			if word in LIVING_SCALARS:
				scalars[LIVING_SCALARS[word][0]] = value * LIVING_SCALARS[word][1]
			elif word in LIVING_COLOURS:
				colours[LIVING_COLOURS[word][0]] = value
			elif word not in ("doc", "maps", "lichens"):
				raise RuntimeError("%s: unknown word of \"living\": \"%s\"" % (path, word))
		colours.setdefault("SkinMean", living[1])
		more = dict(more, **living[0])
	for key, value in (settings or {}).items():
		if key in ROCK_SCALARS:
			scalars[ROCK_SCALARS[key][0]] = value * ROCK_SCALARS[key][1]
		elif key in ROCK_COLOURS:
			colours[ROCK_COLOURS[key]] = value
		elif key == "strata_dip":
			colours["StrataDip"] = (value[0], value[1], 0.0)
		elif key != "doc":
			raise RuntimeError("%s: unknown rock setting \"%s\"" % (path, key))
	return mat.instance(path, master, scalars=scalars, colours=colours,
		textures=dict({"BaseColor": textures["basecolor"], "Normal": textures["normal"], "RHA": textures["rha"]}, **more), lazy=True)


def neutral(mat):
	"""The textures a master's parameters hold until an instance gives its own: the engine's, each of the kind its
	sampler reads (a parameter's own texture must be, or the material does not compile). A master used to hold the
	maps of the first surface that built it: its graph then changed with the order of what was built."""
	masks = mat.Ref("/Engine/EngineMaterials/DefaultDiffuse_TC_Masks")
	return {"basecolor": mat.Ref("/Engine/EngineResources/WhiteSquareTexture"), "normal": mat.Ref("/Engine/EngineMaterials/FlatNormal"),
		"rha": masks, "orm": masks, "matter": masks}


def make(file, to="/Game/Rocks", pictures=None):
	"""The master when it is due and the instance of one rock; pictures: a folder that holds one folder a rock, by its name. Returns the instance."""
	import import_rock
	import material_graph as mat
	with open(file, encoding="utf-8") as f:
		rock = json.load(f)
	folder = pictures + "/" + rock["name"] if pictures else os.path.join(os.path.dirname(os.path.abspath(file)), rock["pictures"])
	with open(folder + "/pictures.json", encoding="utf-8") as f:
		means = json.load(f)
	home = "%s/%s" % (to, rock["name"])

	def texture(name, kind, where=home + "/Pictures"):
		return import_rock.texture("%s/%s.png" % (folder, name), where, "T_" + name, kind)
	master = build_rock_master(mat, to + "/M_RockLiving", neutral(mat), texture("blotch", "masks", to), matters=True, broad=True, living=True)
	surface = dict(rock["surface"], living=dict({"wall_mean": means["wall_mean"]}, **rock["surface"]["living"]))
	made = rock_instance(mat, "%s/MI_%s" % (home, rock["name"]), master, surface, {"basecolor": texture("skin_basecolor", "colour"), "normal": texture("skin_normal", "normal"), "rha": texture("skin_rha", "masks")},
		rock.get("look"), broad=(None, texture("wall_n", "normal")),
		living=({"WallColour": texture("wall", "colour"), "Fracture": texture("fracture", "masks"), "FractureNormal": texture("fracture_n", "normal"), "Lichens": texture("lichen", "masks", to)}, means["skin_mean"]))
	for one in mat.take_log():
		unreal.log("ROCK %s: %s" % (one["path"], "kept" if one["made"] is None else "made in %s s (%s)" % (one["seconds"], one["made"])))
	return made


def main():
	args = sys.argv[1:]
	said = {word: args.pop(args.index(word) + 1) for word in ("--to", "--pictures") if word in args}
	files = [a for a in args if not a.startswith("--")]
	if not files:
		raise SystemExit(__doc__)
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	for file in files:
		make(file, said.get("--to", "/Game/Rocks"), said.get("--pictures"))


if __name__ == "__main__":
	main()
