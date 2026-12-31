"""An air as a file of numbers, and what those numbers do. Standard library alone; no engine.

    python air.py table [air.json ...]          contrast a dark rock keeps, by hour and distance; the beam; the haze overhead
    python air.py check [air.json ...]          what an air must not do (hide its landmark, wash out what is near); exits 1 on a fault
    python air.py bake air.json [out.json] [--overwrite]    the curves by hour of that air, over the world's: what a sky actor reads.
                                                A file that stands is written over with --overwrite alone
    python air.py set air.json 6.7 [words]      every number to give each engine component at one hour, with the light of the mist
    python air.py scale 2000 [0.72]             the distance scale that leaves that share of contrast across a valley of so many metres, at noon

Words of set, for a place in a mist or a wood: pool=1 level=20 eye=21.7 ground=20 crowns=0 (metres over the sea; shares 0 to 1),
and through=0.82,0.78,0.70: the engine's own transmittance of the sun to the ground, when you have it. Without it a flat slab of air is taken.

With no air named: every file of airs/. The laws' numbers are rules.json, the sun, the eye and the size of the world world.json.
The laws and their reasons: references/distance.md, references/mist-light.md. The engine's side: references/engine.md."""
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (60, 300, 1000, 2500, 5000)
BLUE = 0.0331  # the engine's Rayleigh scattering, per km at the sea
BLUE_SHARES = (0.175287, 0.409607, 1.0)
TAKEN = 0.000444  # the engine's Mie absorption, per km
FOG_PER_M = 0.048045  # what a height fog density of 1 stops, per metre
FOG_VOLUME = 0.9609  # the volumetric grid reads the same density a little higher: this evens the two
NEEDED = {"height_m", "damp", "salt", "dust", "ash", "land_albedo", "wind", "stands_out"}
BOUNDS = {"height_m": (0, 5000), "damp": (0, 1), "salt": (0, 3), "dust": (0, 1), "ash": (0, 1), "haze": (0.1, 2), "high_km": (0, 4), "aloft_km": (0.1, 4), "land_albedo": (0.02, 0.95), "sun_through": (0.1, 1), "air_c": (-60, 55), "wind_from_deg": (0, 360)}
OTHERS = {"wind", "stands_out", "clouds_km", "clouds", "near", "crowns", "mist", "colour", "closes_view", "own_sky"}
DAY = tuple(h / 10 for h in range(240))  # check looks at every one: the worst hour is not one of a few
NEAR_WORDS = {"near": ("per_m", "half_m"), "crowns": ("per_m", "half_m"), "mist": ("per_m", "half_m", "over_m")}


def read(path):
	with open(path, encoding="utf-8") as f:
		return json.load(f)


RULE = read(os.path.join(HERE, "rules.json"))
WORLD = read(os.path.join(HERE, "world.json"))


def at(track, hour):
	"""A curve at an hour: straight between two keys, and round midnight. A bare number never moves."""
	if isinstance(track, (int, float)):
		return float(track)
	keys = sorted(track)
	keys = [[keys[-1][0] - 24, keys[-1][1]], *keys, [keys[0][0] + 24, keys[0][1]]]
	hour %= 24
	for (h0, v0), (h1, v1) in zip(keys, keys[1:]):
		if h0 <= hour <= h1:
			return v0 if h1 == h0 else v0 + (v1 - v0) * (hour - h0) / (h1 - h0)
	raise ValueError("a curve with no key")


def clip(v, low, high):
	return max(low, min(high, v))


def smooth(low, high, v):
	t = clip((v - low) / (high - low), 0, 1)
	return t * t * (3 - 2 * t)


# --- from one line to the curves ---------------------------------------------------------------------------------------

def humidity(damp, hour):
	h = RULE["humidity"]
	return clip(at(h["by_hour"], hour) + h["by_damp"] * (damp - 0.5), h["least"], h["most"])


def growth(damp, hour):
	"""How much more a haze stops once its grains have taken water, against the same at the reference humidity."""
	h = RULE["humidity"]
	return ((1 - humidity(damp, hour)) / (1 - h["reference"])) ** -h["exponent"]


def matters(line, hour):
	"""{matter: scattering per km at the sea}."""
	a = RULE["matters"]
	return {
		"haze": line.get("haze", 1) * a["haze"]["per_km"] * growth(line["damp"], hour),
		"salt": line["salt"] * a["salt"]["per_km"] * math.exp(a["salt"]["by_wind"] * at(line["wind"], hour)),
		"dust": line["dust"] * a["dust"]["per_km"],
		"ash": line["ash"] * a["ash"]["per_km"],
	}


def key(hour, value, digits=4):
	return [float(hour), float("%.*g" % (digits, value))]


def shut(track):
	return track[0][1] if all(k[1] == track[0][1] for k in track) else track


def bake(air):
	"""{curve: keys} of an air: the rule, then what was held by eye ("held"), which wins and says why."""
	line, base, hours, near_hours = air["line"], WORLD["curves"], RULE["hours"], RULE["near_hours"]
	kinds = RULE["matters"]
	out = {"mie_scale": shut([key(h, sum(matters(line, h).values())) for h in hours])}
	if line["dust"] or line["ash"]:
		for c, name in enumerate("rgb"):
			out["mie_absorb_" + name] = shut([key(h, TAKEN + sum(v * (1 - kinds[m]["sent_back"][c]) / kinds[m]["sent_back"][c] for m, v in matters(line, h).items() if "sent_back" in kinds[m])) for h in hours])
	stops = RULE["eye"]["stops_by_albedo"] * math.log2(line["land_albedo"] / RULE["eye"]["reference_albedo"])
	if "aloft_km" in line:
		o, parts = RULE["overhead"], matters(line, 12.0)
		noon = sum(parts.values())
		tall = min(line["aloft_km"] * at(base["aerial_distance_scale"], 12.0), o["most_km"])
		out["mie_height_km"] = shut([key(h, tall * noon / sum(matters(line, h).values())) for h in hours])
		deep = max(tall * noon - o["clear_under"], 0)
		soft = 1 + o["glare"] * (1 - math.exp(-deep / o["glare_depth"]))
		if soft >= 1.05:
			out["sun_soft"] = round(soft, 2)
		usual = at(base["mie_anisotropy"], 12.0)
		forward = sum(v * kinds[m].get("forward", usual) for m, v in parts.items()) / noon
		if abs(forward - usual) > 0.005:
			out["mie_anisotropy"] = round(forward, 3)
		veil = RULE["eye"]["veil"]
		white = 1 - (1 - kinds["ash"]["sent_back"][1]) / veil["black_at"] if line["ash"] else 1.0
		stops += veil["stops"] * max(white, 0) * (1 - math.exp(-deep / veil["depth"]))
	if line.get("high_km"):
		out["rayleigh_scale"] = round(BLUE * math.exp(-line["high_km"] / 8), 5)
	if "clouds" in line:
		out["cloud_cover"] = line["clouds"]["cover"]
	if "clouds_km" in line:
		out["cloud_bottom_km"], out["cloud_height_km"] = line["clouds_km"]
	if line["land_albedo"] != RULE["eye"]["reference_albedo"]:
		out["ground_albedo"] = line["land_albedo"]
	if abs(stops) > 0.02:
		out["exposure_bias"] = [[h, round(b + stops * at(RULE["eye"]["by_day"], h), 3)] for h, b in base["exposure_bias"]]
	if line.get("sun_through", 1) != 1:
		out["sun_through"] = line["sun_through"]
	for word, track in (("near", "near_per_m"), ("crowns", "crown_per_m")):
		if word in line:
			out[track] = shut([key(h, line[word]["per_m"] * min(growth(line["damp"], h) / growth(line["damp"], 12.0), RULE["near"]["most_growth"]), 3) for h in near_hours])
			out["near_half_m"], out["near_reach_m"] = line[word]["half_m"], RULE["near"]["reach_m"]
	if "mist" in line:
		m, r = line["mist"], RULE["mist"]
		stands = [1.0 if m.get("all_day") else clip((humidity(line["damp"], h) - r["none_under"]) / (r["whole_over"] - r["none_under"]), 0, 1) for h in near_hours]
		out["mist_per_m"] = shut([key(h, m["per_m"] * s, 3) for h, s in zip(near_hours, stands)])
		out["mist_half_m"], out["mist_over_m"], out["mist_stops"] = m["half_m"], m["over_m"], r["stops"]
		if m.get("everywhere"):
			out["mist_everywhere"] = 1.0
	if "colour" in line:
		out["near_r"], out["near_g"], out["near_b"] = line["colour"]
	return {**out, **{k: v["keys"] for k, v in air.get("held", {}).items()}}


def whole(air):
	return {**WORLD["curves"], **bake(air)}


# --- what the eye keeps ------------------------------------------------------------------------------------------------

def sun_height(hour):
	w = WORLD["sun"]
	return w["noon_deg"] * math.sin(math.pi * (hour - w["sunrise_hour"]) / (w["sunset_hour"] - w["sunrise_hour"]))


def far_per_km(t, hour, z_m=0.0):
	"""What the far air stops, red green blue, per km of this world."""
	mie, ray = at(t["mie_scale"], hour), at(t.get("rayleigh_scale", BLUE), hour)
	fade = math.exp(-z_m / 1000 / at(t.get("mie_height_km", 1.2), hour))
	size = at(t["aerial_distance_scale"], hour)
	return [(ray * c * math.exp(-z_m / 8000) + (mie + at(t.get("mie_absorb_" + n, TAKEN), hour)) * fade) * size for n, c in zip("rgb", BLUE_SHARES)]


def near_per_m(t, hour, up=1.7, crowns=1.0, pool=1.0):
	air = (at(t.get("near_per_m", 0), hour) + crowns * at(t.get("crown_per_m", 0), hour)) * 2 ** (-up / at(t.get("near_half_m", 25), hour))
	where = max(pool, at(t.get("mist_everywhere", 0), hour))
	return air + where * at(t.get("mist_per_m", 0), hour) * 2 ** (-(up - at(t.get("mist_over_m", 1), hour)) / at(t.get("mist_half_m", 5), hour))


def kept(t, hour, metres, z_m=0.0, crowns=0.0, pool=0.0):
	"""The share of its contrast a thing keeps, in green, along a level look."""
	return math.exp(-far_per_km(t, hour, z_m)[1] * metres / 1000 - near_per_m(t, hour, crowns=crowns, pool=pool) * metres)


def beam(t, hour):
	"""What a beam adds to the dark behind it, seen from the side (1: it doubles it)."""
	b = RULE["beam"]
	g, c = at(t["fog_scattering"], hour), math.cos(math.radians(b["off_the_sun_deg"]))
	phase = (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * c) ** 1.5)
	through = at(t.get("sun_through", 1), hour) * math.exp(-0.1 / max(math.sin(math.radians(sun_height(hour))), 0.05))
	return near_per_m(t, hour) * b["wide_m"] * at(t["sun_lux"], hour) * through * phase / (b["floor_lux"] * b["floor_albedo"] / math.pi)


# --- the light in a mist -----------------------------------------------------------------------------------------------

def colour_of(kelvin):
	"""Linear red green blue of a black body, as FLinearColor::MakeFromColorTemperature gives it."""
	t = clip(kelvin, 1000, 15000)
	u = (0.860117757 + 1.54118254e-4 * t + 1.28641212e-7 * t * t) / (1 + 8.42420235e-4 * t + 7.08145163e-7 * t * t)
	v = (0.317398726 + 4.22806245e-5 * t + 4.20481691e-8 * t * t) / (1 - 2.89741816e-5 * t + 1.61456053e-7 * t * t)
	x, y = 3 * u / (2 * u - 8 * v + 4), 2 * v / (2 * u - 8 * v + 4)
	X, Z = x / y, (1 - x - y) / y
	return [max(c, 0.0) for c in (3.2404542 * X - 1.5371385 - 0.4985314 * Z, -0.969266 * X + 1.8760108 + 0.041556 * Z, 0.0556434 * X - 0.2040259 + 1.0572252 * Z)]


def sun_colour(t, hour):
	"""What the sun is told over the air: its temperature, and the light color beside it (world.json, "sun")."""
	return [k * c for k, c in zip(colour_of(at(t.get("sun_temperature_k", 7380), hour)), WORLD["sun"]["temperature_colour"])]


def lobe_seen(height_deg):
	r = RULE["mist_light"]
	return 1 - smooth(r["lobe_low_deg"], r["lobe_high_deg"], height_deg)


OZONE_KM = 15.0  # the depth of a tent 15 km to each side of its height, whole at its top


def swallowed(t, hour):
	"""Vertical depths of what is taken and never comes back: ozone, and the haze's own absorption."""
	ozone = [c * OZONE_KM for c in WORLD["ozone_per_km"]]
	return [o + at(t.get("mie_absorb_" + n, TAKEN), hour) * at(t.get("mie_height_km", 1.2), hour) for o, n in zip(ozone, "rgb")]


def slab(t, hour):
	"""The sun's transmittance through a flat slab of air. For want of the engine's own, which bends with the planet."""
	path = 1 / max(math.sin(math.radians(sun_height(hour))), 0.05)
	ray, mie, tall = at(t.get("rayleigh_scale", BLUE), hour), at(t["mie_scale"], hour), at(t.get("mie_height_km", 1.2), hour)
	return [math.exp(-path * (ray * c * 8 + mie * tall + s)) for c, s in zip(BLUE_SHARES, swallowed(t, hour))]


def daylight(t, hour, through=None):
	"""Lux on open level ground from the sun and the sky together, red green blue: what a mist gives back is of this light."""
	slope = math.sin(math.radians(sun_height(hour)))
	if slope <= 0:
		return [0.0, 0.0, 0.0]
	lux = at(t["sun_lux"], hour) * at(t.get("sun_through", 1), hour)
	path = 1 / max(slope, 0.05)
	out = [lux * slope * (T + 0.5 * max(math.exp(-c * path) - T, 0)) for T, c in zip(through or slab(t, hour), swallowed(t, hour))]
	# daylight is never violet: its green follows its red and its blue
	out[1] = max(out[1], out[2] * (out[0] / out[2]) ** RULE["mist_light"]["daylight_power"])
	# so far of a white sun; the one sun of the world is told its own colour, or the mist is lit by a second one, cream
	return [c * s for c, s in zip(out, sun_colour(t, hour))]


def mist_at(t, hour, eye, level, pool):
	"""What the mist does to the sun at the eye: the share that comes whole, the share that keeps a direction, what a metre stops."""
	r = RULE["mist_light"]
	top = max(pool, at(t.get("mist_everywhere", 0), hour)) * at(t.get("mist_per_m", 0), hour)
	if top <= 1e-6:
		return 1.0, 1.0, 0.0
	half = max(at(t.get("mist_half_m", 5), hour), 1)
	over = eye - level - at(t.get("mist_over_m", 1), hour)
	slope = max(math.sin(math.radians(sun_height(hour))), r["least_slope"])

	def stops(height):
		return top * 2 ** clip(-height / half, -20, 6)

	def left(height):
		return math.exp(-stops(height) * half / math.log(2) / slope)
	straight = left(min(over, -0.5 * half))
	share = r["lobe_share"] * lobe_seen(sun_height(hour))
	return left(over), straight + share * (straight ** r["leaves_the_lobe"] - straight), stops(over)


def settings(air, hour, pool=0.0, level=0.0, eye=1.7, ground=0.0, crowns=0.0, through=None):
	"""[(component, property, value)] at one hour and one spot."""
	t = whole(air)

	def v(name, rest):
		return at(t.get(name, rest), hour)
	direct, seen, per_m = mist_at(t, hour, eye, level, pool)
	near = v("near_per_m", 0) + crowns * v("crown_per_m", 0)
	mist = max(pool, v("mist_everywhere", 0)) * v("mist_per_m", 0)
	any_near = near + mist > 1e-6
	day = daylight(t, hour, through)
	kelvin, high = v("sun_temperature_k", 7380), sun_height(hour)
	# a drop is white and has no colour but the light's: only a dust or a smoke says one
	grain = [v(n, 1) for n in ("near_r", "near_g", "near_b")]
	taken = [v("mie_absorb_" + n, TAKEN) for n in "rgb"]
	slope = max(math.sin(math.radians(high)), RULE["mist_light"]["least_slope"])
	lights = max(seen, 0.02)
	rows = [
		("Sun", "height, degrees", high),
		("Sun", "Intensity (lux)", v("sun_lux", 1e5) * v("sun_through", 1)),
		("Sun", "Temperature (K)", kelvin),
		("Sun", "LightColor, linear (the Moon's too)", WORLD["sun"]["temperature_colour"]),
		("Sun", "DiffuseScale, SpecularScale", direct),
		("Sun", "VolumetricScatteringIntensity", seen),
		("Sun", "ShadowSourceAngleFactor", v("sun_soft", 1)),
		("SkyLight", "Intensity", v("sky_light", 1)),
		("SkyLight", "height of the capture, cm", 400 * round(0.25 * eye) + 200 if mist > 1e-6 else 0),
		("SkyAtmosphere", "MieScatteringScale", v("mie_scale", 0.003996)),
		("SkyAtmosphere", "MieAbsorptionScale", max(taken)),
		("SkyAtmosphere", "MieAbsorption", [c / max(taken) for c in taken]),
		("SkyAtmosphere", "MieExponentialDistribution (km)", v("mie_height_km", 1.2)),
		("SkyAtmosphere", "MieAnisotropy", v("mie_anisotropy", 0.8)),
		("SkyAtmosphere", "RayleighScatteringScale", v("rayleigh_scale", BLUE)),
		("SkyAtmosphere", "OtherAbsorptionScale (the ozone)", max(WORLD["ozone_per_km"])),
		("SkyAtmosphere", "OtherAbsorption", [c / max(WORLD["ozone_per_km"]) for c in WORLD["ozone_per_km"]]),
		("SkyAtmosphere", "GroundAlbedo", v("ground_albedo", 0.402)),
		("SkyAtmosphere", "AerialPespectiveViewDistanceScale", v("aerial_distance_scale", 1)),
		("SkyAtmosphere", "HeightFogContribution", lights),
		("HeightFog", "SkyAtmosphereAmbientContributionColorScale", [1 / lights] * 3),
		("HeightFog", "height of the component, cm", 100 * ground),
		("HeightFog", "FogDensity", max(near / FOG_PER_M, 2e-8)),
		("HeightFog", "FogHeightFalloff", 10 / max(v("near_half_m", 25), 1)),
		("HeightFog", "SecondFogData: density", mist / FOG_PER_M),
		("HeightFog", "SecondFogData: height falloff", 10 / max(v("mist_half_m", 5), 1)),
		("HeightFog", "SecondFogData: height offset, cm", 100 * (level + v("mist_over_m", 1) - ground)),
		("HeightFog", "FogCutoffDistance, cm", 0 if any_near else 1),
		("HeightFog", "FogInscatteringLuminance", [c * (1 - seen) / (2 * math.pi) if mist > 1e-6 else 0 for c in day]),
		("HeightFog", "DirectionalInscatteringLuminance", [0, 0, 0]),
		("HeightFog", "VolumetricFogScatteringDistribution", v("fog_scattering", 0.2)),
		("HeightFog", "VolumetricFogAlbedo", grain),
		("HeightFog", "VolumetricFogExtinctionScale", FOG_VOLUME if any_near else 0),
		("HeightFog", "VolumetricFogDistance, cm", 100 * v("near_reach_m", 640)),
		("VolumetricCloud", "LayerBottomAltitude (km)", v("cloud_bottom_km", 5)),
		("VolumetricCloud", "LayerHeight (km)", v("cloud_height_km", 10)),
		("Exposure", "AutoExposureBias", v("exposure_bias", 0) + v("mist_stops", 0) * (1 - math.exp(-60 * per_m))),
		("Exposure", "AutoExposureMinBrightness (EV)", v("exposure_min_ev", -2)),
		("Exposure", "AutoExposureMaxBrightness (EV)", v("exposure_max_ev", 16)),
		("A field laid on the ground", "White", [1.0, 1.0, 1.0]),
		("A field laid on the ground", "Returned", [c / (2 * math.pi) for c in day]),
		("A field laid on the ground", "SunPath", (1 + (RULE["mist_light"]["leaves_the_lobe"] - 1) * lobe_seen(high)) / slope),
	]
	# said by every air: the same components are used again, and the last air's cover would stay
	rows.insert(-6, ("Cloud material", "Cloud_GlobalCoverage", v("cloud_cover", 0) if "cloud_cover" in t else "the parent material's own: put it back"))
	return rows


# --- the commands ------------------------------------------------------------------------------------------------------

def table(name, air):
	t, line = whole(air), air["line"]
	print("%s: %s" % (name, air.get("moment", "")))
	for h in RULE["seen_at"]:
		far = far_per_km(t, h, line["height_m"])
		said = "" if not {"near", "crowns", "mist"} & set(line) else "; in its near air %3.0f %% at 60 m, %3.0f at 300; a beam adds %.0f %%" % (*(100 * kept(t, h, d, line["height_m"], 1, 1) for d in (60, 300)), 100 * beam(t, h))
		over = (at(t["mie_scale"], h) + at(t.get("mie_absorb_g", TAKEN), h)) * at(t.get("mie_height_km", 1.2), h)
		print("  %5.1f h  sun %3.0f deg  keeps %s %%  view %5.1f km  overhead %.3f%s" % (h, sun_height(h), " ".join("%3.0f" % (100 * kept(t, h, d, line["height_m"])) for d in FAR), 3.912 / far[1], over, said))


def faults(air):
	line, eye, out = air.get("line", {}), RULE["eye"], []
	unknown, missing = set(line) - set(BOUNDS) - OTHERS, NEEDED - set(line)
	if unknown or missing:
		return ["unknown words %s, missing words %s" % (sorted(unknown), sorted(missing))]
	if "aloft_km" not in line and not line.get("own_sky"):
		out.append("says no aloft_km: its sky is an empty planet's (own_sky: true when that was looked at and kept)")
	for word, (low, high) in BOUNDS.items():
		if word in line and not low <= line[word] <= high:
			out.append("%s is %s, outside %s to %s" % (word, line[word], low, high))
	for word, parts in NEAR_WORDS.items():
		if word not in line:
			continue
		if not all(isinstance(line[word].get(part), (int, float)) for part in parts):
			out.append("%s wants %s, each a number" % (word, ", ".join(parts)))
			continue
		if not line[word]["per_m"] >= 0:
			out.append("%s: per_m is %s: air never stops less than nothing" % (word, line[word]["per_m"]))
		if not line[word]["half_m"] > 0:
			out.append("%s: half_m is %s, and must be over 0" % (word, line[word]["half_m"]))
	if line.get("sun_through", 1) != 1 and line["dust"] + line["ash"]:
		out.append("sun_through beside dust or ash dims the sun twice: the atmosphere already does it")
	out += ["%s is held and says not why" % k for k, v in air.get("held", {}).items() if not v.get("why")]
	if out:
		return out
	t = whole(air)
	for thing, km in line["stands_out"]:
		least, when = 1.0, 0.0
		for h in DAY:
			share = math.exp(-far_per_km(t, h, line["height_m"])[1] * km)
			if line.get("mist", {}).get("everywhere"):
				# the look climbs out of a level mist to the head of a tall thing
				share *= math.exp(-near_per_m(t, h, crowns=0) * line["mist"]["half_m"] / math.log(2) * 1000 * km / eye["tall_m"])
			else:
				share *= math.exp(-near_per_m(t, h, crowns=0, pool=0) * 1000 * km)
			least, when = min((least, when), (share, h))
		if least < eye["landmark_keeps"]:
			out.append("%s at %g km keeps %.1f %% of its contrast at %g h, under %g" % (thing, km, 100 * least, when, 100 * eye["landmark_keeps"]))
	if not line.get("closes_view"):
		near, h = min((kept(t, h, 300, line["height_m"]), h) for h in DAY)
		if near < eye["near_keeps"]:
			out.append("at %g h a rock at 300 m keeps %.1f %%, under %g (closes_view: true when that is wanted)" % (h, 100 * near, 100 * eye["near_keeps"]))
	return out


def scale(metres, keeps):
	"""With ordinary country air at noon."""
	t = {**WORLD["curves"], "mie_scale": RULE["matters"]["haze"]["per_km"], "aerial_distance_scale": 1.0}
	return max(1.0, -math.log(keeps) / (far_per_km(t, 12.0)[1] * metres / 1000))


def main(words):
	do, rest = (words[0], words[1:]) if words else ("", [])
	if do in ("table", "check"):
		bad, paths = 0, rest or sorted(glob.glob(os.path.join(HERE, "airs", "*.json")))
		if not paths:
			raise SystemExit("no air to read: %s holds no .json, and none was named" % os.path.join(HERE, "airs"))
		for path in paths:
			air, name = read(path), os.path.splitext(os.path.basename(path))[0]
			if do == "table":
				table(name, air)
				continue
			found = faults(air)
			bad += len(found)
			print("%s: %s" % (name, "; ".join(found) or "holds"))
		return 1 if bad else 0
	if do == "bake" and [w for w in rest if w != "--overwrite"]:
		over, rest = "--overwrite" in rest, [w for w in rest if w != "--overwrite"]
		text = json.dumps(whole(read(rest[0])), indent=1)
		if rest[1:]:
			if os.path.exists(rest[1]) and not over:
				raise SystemExit("%s exists: name another file, or say --overwrite" % rest[1])
			with open(rest[1], "w" if over else "x", encoding="utf-8", newline="\n") as f:
				f.write(text + "\n")
		else:
			print(text)
		return 0
	if do == "set" and len(rest) >= 2:
		given = dict(w.split("=", 1) for w in rest[2:])
		given = {k: [float(x) for x in v.split(",")] if k == "through" else float(v) for k, v in given.items()}
		for part, name, value in settings(read(rest[0]), float(rest[1]), **given):
			print("%-28s %-46s %s" % (part, name, ", ".join("%.4g" % x for x in value) if isinstance(value, list) else value if isinstance(value, str) else "%.6g" % value))
		return 0
	if do == "scale" and rest:
		print("aerial_distance_scale %.1f" % scale(float(rest[0]), float(rest[1]) if rest[1:] else 0.72))
		return 0
	print(__doc__)
	return 2


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
