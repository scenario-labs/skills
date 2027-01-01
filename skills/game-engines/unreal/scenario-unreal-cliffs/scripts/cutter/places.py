"""WHERE THINGS ARE AND WHAT THIS MACHINE GIVES, said here once: no other file of this folder holds a path.

	BLENDER		the program that cuts (4.5 or later: its solver MANIFOLD)			the one on the PATH
	DATA		what the paths inside a rock's or a mass's file start from: its picture, the body of an arch			the folder over this one
	ROCKS		<rock>.json				<DATA>/rocks
	MASSES		<family>.json			<DATA>/masses
	OUT			what a family's "out" starts from			the current folder
	WORK		the stages of a mass while it is cut, one folder a mass, removed when it passes			<current folder>/hew_work
	THREADS		how many a process may take for its numbers			8
	GPU			1: the grey eyes are drawn on the graphics card, when Blender knows how to use the one there is			0

Each is taken from the environment first (STONE_BLENDER, STONE_WORK ...: hew.py's own arguments set them, and what it starts inherits them), then from places_here.py beside this file when somebody wrote one (the same names, in capitals: a project's answers for good), then from the last column."""
import os
import shutil
import sys

FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, FOLDER)
try:
	import places_here as OURS
except ImportError:
	OURS = None
PLAIN = {"BLENDER": lambda: shutil.which("blender") or "", "DATA": lambda: os.path.dirname(FOLDER), "ROCKS": lambda: os.path.join(said("DATA"), "rocks"), "MASSES": lambda: os.path.join(said("DATA"), "masses"),
	"OUT": os.getcwd, "WORK": lambda: os.path.join(os.getcwd(), "hew_work"), "THREADS": lambda: "8", "GPU": lambda: ""}


def said(name):
	got = os.environ.get("STONE_" + name) or getattr(OURS, name, "") or PLAIN[name]()
	return str(got) if name in ("THREADS", "GPU") else os.path.abspath(got) if got else ""


def blender():
	got = said("BLENDER")
	if not os.path.isfile(got):
		sys.exit("Blender is not found%s: --blender <path of its program>, or STONE_BLENDER" % (" at " + got if got else ""))
	return got


def on_card(scene):
	"""The eyes drawn on the graphics card when GPU says so: the first way of using one that this Blender has and that finds one. None: they stay on the processor, and it is said."""
	if said("GPU") in ("", "0"):
		return
	import bpy
	have = bpy.context.preferences.addons["cycles"].preferences
	for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
		try:
			have.compute_device_type = kind
		except TypeError:		# (not in this build)
			continue
		have.get_devices()
		if any(d.type == kind for d in have.devices):
			for d in have.devices:
				d.use = d.type != "CPU"
			scene.cycles.device = "GPU"
			return
	print("no graphics card Blender can use: drawn on the processor", flush=True)


def under(name, path):
	"""A path of a data file, from the folder it starts from; a whole one stays as it is."""
	return os.path.join(said(name), path)
