"""A small level to judge a wall in, near and far, in sun and in shade, always under the same light.

	-ExecutePythonScript="rock_plot.py make <name>.plan.json [--level /Game/Rocks/L_Plot] [--rock <rock.json> --pictures <folder>] [--overwrite]"
	<project> /Game/Rocks/L_Plot -game -windowed -ResX=1920 -ResY=1080 -RenderOffscreen -unattended -nosound
		-ExecutePythonScript="rock_plot.py eyes <name>.plan.json <out folder> [--level ...] [--only d3,d60] [--size 1920x1080] [--sun 14.0] [--shade 9.8] [--frames 160]"
		-ExecutePythonScript="rock_plot.py look <out folder> <name> <x,y,z> <x,y,z looked at> <fov> [--level ...] ..."		one eye of your own, metres
		-ExecutePythonScript="rock_plot.py cost <name>.plan.json <out folder> [--level ...] [--only ...] [--frames 160] [--hide <tag>] [--command <name=value;...>]"	with -ResX=2560 -ResY=1440

make		WRITES a level: the ground of the plan (wall_line.py wrote it beside), a sun, a physical sky, thin air, an exposure that never moves. --rock, --pictures: the ground wears the slopes of that rock (slope_ground.py; pictures: a folder that holds one folder a rock, by its name); a plain ground when
			they are not said. Then lay_wall.py --level stands the wall in it.
			A level that stands is emptied only when all it holds is a plot's or a wall's (the outliner's folders Plot and Wall): any other is refused and left as it is. --overwrite: a ground mesh of that name import_rock.py did not make.
eyes		WRITES <eye>_sun.png and <eye>_shade.png for each eye of the plan: 3, 15, 60 and 200 m from the rock, along the wall, a heap; a person's height. The sun of "sun" stands 50 degrees off the wall's look,
			32 high; or as the plan's "sun" says ({"aside_deg", "up_deg"}: a gorge is lit to its foot only by a high one); for "shade" it goes behind the wall. --sun, --shade: the exposure of each, EV100, HELD: two pictures are compared by their rock, never by what the camera made of it.
cost		(--hide Scree_<name>: without its stones) WRITES cost.json: for each eye the middle one of its frames, in milliseconds, on the card (gpu) as the engine's own profile of a run tells them, and by the clock (wall), at the whole of the pixels it says; with the last eye again at half the size a side, and
			the empty sky: a number that does not fall there measures something else.
COSTS		make some ten seconds. An eye 5 to 10 s once the shaders stand; --frames is how many are drawn before one is kept (light, streaming and the temporal filter settle meanwhile).
The eyes are the GAME'S, run by the editor's own program on that level, and it ends with them. Pictures taken in the editor's world lie: its clock stands still, so the bounced light never settles, and
a capture to a texture comes out twice as bright as it is.
A word of --only that names no eye of the plan is refused. A run that fails says "PLOT: FAILED" in the log and ends the game, with an exit code that is still 0: read the log, count the files."""
import json
import math
import os
import sys
import time

import unreal

SUN = "Plot_Sun"


def _put(cls, label, at=(0.0, 0.0, 0.0), turn=None):
	actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(cls, unreal.Vector(*at), turn or unreal.Rotator())
	actor.set_actor_label(label)
	actor.set_folder_path("Plot")
	actor.tags = [label]
	return actor


def ground_material(path):
	"""A plain ground, dry grass and earth by a noise in the world: something true for the rock's lightness to be read against."""
	import material_graph as mat
	g = mat.Graph(path)
	at = g.world_position()
	flat = g.mask(at, "rg")
	picture = "/Game/Rocks/T_blotch"
	if not unreal.EditorAssetLibrary.does_asset_exist(picture):
		raise RuntimeError("living_rock.py first: the ground wears its noise")
	big, small = ((g.sample(mat.Ref(picture), g.div(flat, size), linear=True), "RGB") for size in (3100.0, 170.0))
	where = g.saturate(g.mul(g.sub(g.add(g.mul(g.mask(big, "r"), 0.6), g.mul(g.mask(small, "g"), 0.4)), 0.35), 3.0))
	steep = g.saturate(g.mul(g.sub(0.85, g.mask(g.vertex_normal(), "b")), 5.0))
	base = g.lerp(g.colour("Earth", (0.15, 0.12, 0.085)), g.colour("Grass", (0.095, 0.105, 0.04)), where)
	base = g.lerp(base, g.colour("Bank", (0.085, 0.075, 0.06)), steep)
	return g.finish({"BaseColor": g.mul(base, g.add(0.7, g.mul(g.mask(small, "b"), 0.6))), "Roughness": g.value(0.95), "Specular": g.value(0.3)}, lazy=True)


def stranger(actor):
	"""Whether an actor of a level is neither a plot's nor a wall's."""
	return str(actor.get_folder_path()).split("/")[0] not in ("Plot", "Wall")


def make(file, level, rock=None, pictures=None, overwrite=False):
	if bool(rock) != bool(pictures):
		raise RuntimeError("--rock and --pictures go together: the rock's file, and the folder that holds one folder of pictures a rock")
	import import_rock
	with open(file, encoding="utf-8") as f:
		plan = json.load(f)
	levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
	home, old = level.rsplit("/", 1)[0], None
	if unreal.EditorAssetLibrary.does_asset_exist(level):		# (emptied, never deleted: a level that was open leaves its file, and no other can take its name)
		if not levels.load_level(level):
			raise RuntimeError("the level %s does not open" % level)
		old = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if not isinstance(a, unreal.WorldSettings)]
		others = [a.get_actor_label() for a in old if stranger(a)]
		if others or not old:
			raise RuntimeError("%s holds %s and was left as it is: another --level" % (level, "what no plot does (%s%s)" % (", ".join(others[:5]), " and %d more" % (len(others) - 5) if len(others) > 5 else "") if others else "no plot"))
	if rock:
		import slope_ground
		with open(rock, encoding="utf-8") as f:
			said = json.load(f)
		wear = slope_ground.material("%s/%s/M_%s_slope" % (home, said["name"], said["name"]), said, "%s/%s" % (pictures, said["name"]), "%s/%s" % (home, said["name"]), plan.get("growth", 1.0)).path
	else:
		wear = ground_material(home + "/M_PlotGround").path
	mesh = import_rock.mesh(os.path.join(os.path.dirname(os.path.abspath(file)), plan["ground"]), home + "/Grounds", "Ground_" + plan["name"], wear, 100.0, piece=False, overwrite=overwrite)
	if old is not None:
		unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actors(old)
	elif not levels.new_level(level):
		raise RuntimeError("the level %s was not made" % level)
	stand = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_object(mesh, unreal.Vector())
	stand.set_actor_label("Plot_Ground")
	stand.set_folder_path("Plot")
	sun = _put(unreal.DirectionalLight, SUN)
	light = sun.get_component_by_class(unreal.DirectionalLightComponent)
	light.set_mobility(unreal.ComponentMobility.MOVABLE)
	for word, value in (("intensity", 115000.0), ("atmosphere_sun_light", True), ("light_source_angle", 0.5357), ("use_temperature", False), ("cast_shadows", True)):
		light.set_editor_property(word, value)
	_put(unreal.SkyAtmosphere, "Plot_Air")
	sky = _put(unreal.SkyLight, "Plot_Sky").get_component_by_class(unreal.SkyLightComponent)
	sky.set_mobility(unreal.ComponentMobility.MOVABLE)
	sky.set_editor_property("real_time_capture", True)
	fog = _put(unreal.ExponentialHeightFog, "Plot_Haze").get_component_by_class(unreal.ExponentialHeightFogComponent)
	fog.set_editor_property("fog_density", 0.004)
	lens = _put(unreal.PostProcessVolume, "Plot_Lens")
	lens.set_editor_property("unbound", True)
	hold(lens, 14.0)
	eye = _put(unreal.CameraActor, "Plot_Eye", (-6000.0, 0.0, 170.0))
	eye.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
	eye.camera_component.set_editor_property("constrain_aspect_ratio", False)
	if not levels.save_current_level():
		raise RuntimeError("the level %s is not saved: is its file read-only?" % level)
	unreal.log("PLOT %s stands" % level)


def hold(lens, ev):
	"""The exposure, held at an EV100."""
	s = lens.get_editor_property("settings")
	for word, value in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM), ("auto_exposure_min_brightness", ev), ("auto_exposure_max_brightness", ev), ("auto_exposure_bias", 0.0),
			("motion_blur_amount", 0.0), ("vignette_intensity", 0.0), ("lens_flare_intensity", 0.0)):
		s.set_editor_property("override_" + word, True)
		s.set_editor_property(word, value)
	lens.set_editor_property("settings", s)


def shoot(shots, out, size, looks, ev, frames, level, high=None, cost=False, hide=None, more=None):
	"""The pictures, one after another, in the running game: a generator, a frame a step."""
	world = unreal.find_object(None, "%s.%s" % (level, level.rsplit("/", 1)[1]))
	if world is None:
		raise RuntimeError("%s is not the level that runs: it is named on the command line, before -game" % level)
	command = lambda line: unreal.SystemLibrary.execute_console_command(world, line)

	def tagged(label):
		found = unreal.GameplayStatics.get_all_actors_with_tag(world, label)
		if not found:
			raise RuntimeError("%s has no %s: rock_plot.py make writes it" % (level, label))
		return found[0]
	for line in ("DisableAllScreenMessages", "r.ScreenPercentage 100", "r.EyeAdaptation.CachedLightingPreExposure 8", *(c.replace("=", " ") for c in (more or "").split(";") if c)):		# (the light a project keeps clips above EV 12 at the engine's own 4: shade turns to black pools)
		command(line)
	yield
	player = unreal.GameplayStatics.get_player_controller(world, 0)
	if player is None:
		raise RuntimeError("nobody plays %s: the eyes are the game's, -game on the command line" % level)
	pawn = player.get_controlled_pawn()
	if pawn:
		pawn.destroy_actor()
	sun, lens, eye = tagged(SUN), tagged("Plot_Lens"), tagged("Plot_Eye")
	player.set_view_target_with_blend(eye)
	for actor in unreal.GameplayStatics.get_all_actors_with_tag(world, hide) if hide else []:		# (what a thing costs: the same eyes without it)
		actor.set_actor_hidden_in_game(True)
	high, costs = high or {}, {}
	if cost:		# (a number of the card says nothing without its pixels, and without two others: the empty sky, and a quarter of the pixels, where it must fall)
		for line in ("r.VSync 0", "t.MaxFPS 0", "r.DynamicRes.OperationMode 0", "r.ScreenPercentage 100"):
			command(line)
		first = shots[-1]
		shots = shots + [dict(first, name="sky", to=[first["at"][0] + 0.1, first["at"][1], first["at"][2] + 100.0]), dict(first, name=first["name"] + "_half", half=True)]
		seen_ = player.get_viewport_size()
		costs["pixels"] = [int(v) for v in seen_]
	for light in ("sun",) if cost else ("sun", "shade"):
		sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-high.get("up_deg", 32.0), yaw=looks + 180.0 + high.get("aside_deg", 50.0)) if light == "sun" else unreal.Rotator(roll=0.0, pitch=-28.0, yaw=looks + 20.0), False)
		hold(lens, ev[light])
		for shot in shots:
			at, to = (unreal.Vector(*(100.0 * v for v in shot[word])) for word in ("at", "to"))
			eye.set_actor_location_and_rotation(at, unreal.MathLibrary.find_look_at_rotation(at, to), False, True)
			eye.camera_component.set_editor_property("field_of_view", float(shot["fov"]))
			for k in range(frames):
				yield
				if k in (2, 20):		# (what this view asked for: shaders, meshes, textures; a surface whose shaders are not there is drawn in grey squares)
					unreal.AutomationLibrary.finish_loading_before_screenshot()
			if cost:
				command("r.ScreenPercentage %d" % (50 if shot.get("half") else 100))
				for k in range(40):
					yield
				folder = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + "Profiling/CSV"
				was = set(os.listdir(folder)) if os.path.isdir(folder) else set()
				command("csvprofile start")
				began = time.perf_counter()
				for k in range(frames):
					yield
				began = time.perf_counter() - began
				command("csvprofile stop")
				for k in range(900):
					yield
					new = [f for f in (os.listdir(folder) if os.path.isdir(folder) else []) if f not in was and f.endswith(".csv")]
					if new and k > 60:
						break
				else:
					raise RuntimeError("no profile was written")
				with open(folder + "/" + new[0], encoding="utf-8", errors="replace") as f:
					rows = [line.strip().split(",") for line in f if line.strip()]
				got = {}
				for word, column in (("gpu", "GPUTime"), ("frame", "FrameTime"), ("draw", "RenderThreadTime"), ("rhi", "RHIThreadTime"), ("game", "GameThreadTime")):
					if column not in rows[0]:
						continue
					k = rows[0].index(column)
					numbers = sorted(float(row[k]) for row in rows[1:] if len(row) > k and row[k].replace(".", "", 1).isdigit())
					got[word + "_ms"] = round(numbers[len(numbers) // 2], 2) if numbers else None
				got["wall_ms"] = round(1000 * began / frames, 2)		# (by the clock, over the same frames: with no screen to wait for, the profile's own frame does not count the wait for the card)
				costs[shot["name"]] = got
				os.remove(folder + "/" + new[0])
				unreal.log("PLOT COST %s %s" % (shot["name"], json.dumps(got)))
				continue
			file = "%s/%s_%s.png" % (out, shot["name"], light)
			if os.path.exists(file):
				os.remove(file)
			command('HighResShot %dx%d filename="%s"' % (*size, file))
			for _ in range(600):
				yield
				if os.path.exists(file):
					break
			else:
				raise RuntimeError("%s was not written" % file)
			unreal.log("PLOT %s_%s.png" % (shot["name"], light))
	if cost:
		with open(out + "/cost.json", "w", encoding="utf-8", newline="\n") as f:
			json.dump(costs, f, indent="\t")
	command("quit")


def leave(level):
	"""Ends the game after a fault, whatever level it runs (the fault may be that --level names another); an open editor is left alone."""
	if "-game" in unreal.SystemLibrary.get_command_line().lower().split():
		unreal.SystemLibrary.execute_console_command(unreal.find_object(None, "%s.%s" % (level, level.rsplit("/", 1)[1])), "quit")


def play(steps, level):
	"""Plays a generator a frame at a time."""
	unreal.EditorPythonScripting.set_keep_python_script_alive(True)
	held = {}

	def tick(_):
		try:
			next(steps)
			return
		except StopIteration:
			pass
		except Exception as error:
			unreal.log_error("PLOT: FAILED, %s: %s" % (type(error).__name__, error))
			leave(level)
		unreal.unregister_slate_post_tick_callback(held["tick"])
		unreal.EditorPythonScripting.set_keep_python_script_alive(False)
	held["tick"] = unreal.register_slate_post_tick_callback(tick)


def main():
	args = sys.argv[1:]
	said = {word: args.pop(args.index(word) + 1) for word in ("--level", "--only", "--size", "--sun", "--shade", "--frames", "--rock", "--pictures", "--hide", "--command") if word in args}
	overwrite = "--overwrite" in args
	args = [a for a in args if not a.startswith("--")]
	level = said.get("--level", "/Game/Rocks/L_Plot")
	if len(args) == 2 and args[0] == "make":
		make(args[1], level, said.get("--rock"), said.get("--pictures"), overwrite)
		return
	if (len(args), args[:1]) not in ((3, ["eyes"]), (3, ["cost"]), (6, ["look"])):
		raise SystemExit(__doc__)
	high = None
	if args[0] in ("eyes", "cost"):
		with open(args[1], encoding="utf-8") as f:
			plan = json.load(f)
		high = plan.get("sun")
		names = [e["name"] for e in plan["eyes"]]
		only = said["--only"].split(",") if "--only" in said else names
		unknown = [name for name in only if name not in names]
		if unknown or not only:
			raise SystemExit("REFUSED: %s: the eyes of %s are %s" % ("no eye is called %s" % ", ".join(repr(name) for name in unknown) if unknown else "no eye to take", args[1], ", ".join(names) or "none"))
		shots, out, looks = [e for e in plan["eyes"] if e["name"] in only], args[2], plan["looks_deg"]
	else:
		at, to = ([float(v) for v in a.split(",")] for a in args[3:5])
		shots, out, looks = [{"name": args[2], "at": at, "to": to, "fov": float(args[5])}], args[1], math.degrees(math.atan2(at[1] - to[1], at[0] - to[0]))
	out = os.path.abspath(out).replace("\\", "/")
	os.makedirs(out, exist_ok=True)
	play(shoot(shots, out, [int(v) for v in said.get("--size", "1920x1080").split("x")], looks, {"sun": float(said.get("--sun", 13.0)), "shade": float(said.get("--shade", 9.8))}, int(said.get("--frames", 160)), level, high, args[0] == "cost", said.get("--hide"), said.get("--command")), level)


if __name__ == "__main__":
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	main()
