"""Stands the pieces of a wall where wall_line.py said, in the open level or the one that is named.

	-ExecutePythonScript="lay_wall.py <name>.plan.json [--pieces /Game/Rocks/Pieces] [--material /Game/Rocks/slate/MI_slate] [--level /Game/Rocks/L_Plot] [--stand actors|instances]"

TAKES		a plan, and the meshes import_rock.py made of the same GLBs under --pieces. --material: worn by these pieces alone, for another age or another rock (their mesh's own otherwise).
WRITES		up to MANY pieces, an actor a piece; past it, one actor whose components each hold the instances of one mesh, at the same places: Nanite and the collision are the mesh's own either way, --stand says it instead. In the outliner's folder Wall/<name>, saved with the level. Laid again, what stands under that name goes first: a wall never stands twice.
			It goes once every mesh, material and stone of the new one is in hand: a name that is not there stops the run, and the old wall stands.
			An instance carries 29 numbers of its own: 28 of its past, nought here, and how much of it is under the foot of its wall, which the salt reads.
			The stones of <name>.scree.bin (scree.py) stand as instances too, an actor of their own, its tag Scree_<name>: a component a group, not drawn past the distance the plan says. They wear a child of their
			mesh's material with nothing grown on it, a little fresher than the wall ("STONES"), and count for the bounced light and for the walker only from half a metre.
			"growth" of the plan: how much of what grows on the heads of the rock is left, by a child of its material; 0 a desert.
COSTS		a second a hundred actors, a second or two for any number of instances.
Nothing is chosen here: a piece that stands badly is mended in the wall's line or in its words, and planned again."""
import array
import json
import os
import sys

import unreal


MANY = 200
STONES = {"TopAmount": 0.0, "Age": 0.5, "FilmAmount": 0.3, "Algae": 0.2, "PaleAmount": 0.5}		# (of the wall's own numbers, the share a loose stone keeps)


def component(actor, name):
	"""An instanced component of an actor of the level, by the engine's own way to add one in the editor."""
	system = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
	root = system.k2_gather_subobject_data_for_instance(actor)[0]
	handle, failed = system.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent))
	if not failed.is_empty():
		raise RuntimeError("no component (%s)" % failed)
	system.rename_subobject(handle, unreal.Text(name))
	return unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))


def child(parent, name, shares):
	"""A child of a material whose numbers are the parent's by some shares."""
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	import material_graph
	path = "%s_%s" % (parent.get_path_name().split(".")[0], name)
	read = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value if isinstance(parent, unreal.MaterialInstanceConstant) else unreal.MaterialEditingLibrary.get_material_default_scalar_parameter_value
	return material_graph.instance(path, parent, {key: share * read(parent, key) for key, share in shares.items()})


def stones(plan, folder, meshes, wear):
	"""What the loose stones of a plan are laid with, read before anything is taken away: (their rows, [(mesh, material) a group])."""
	said, rows = plan.get("scree") or {}, array.array("f")
	if not said.get("groups"):
		return rows, []
	with open(os.path.join(folder, said["file"]), "rb") as f:
		rows.frombytes(f.read())
	if len(rows) < 10 * max(g["first"] + g["count"] for g in said["groups"]):
		raise RuntimeError("%s holds fewer stones than its plan says: scree.py again" % said["file"])
	return rows, [(mesh, child(wear or mesh.get_material(0), "Stones", STONES)) for mesh in (meshes(g["mesh"]) for g in said["groups"])]


def strew(plan, rows, worn):
	"""The loose stones of a plan, with what stones() read."""
	actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
	said, tag = plan.get("scree") or {}, "Scree_" + plan["name"]
	for actor in [a for a in actors.get_all_level_actors() if tag in [str(t) for t in a.tags]]:
		actors.destroy_actor(actor)
	if not said.get("groups"):
		return 0
	holder = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector())
	holder.set_actor_label(tag)
	holder.set_folder_path("Wall/" + plan["name"])
	holder.tags = [tag]
	for group, (mesh, matter) in zip(said["groups"], worn):
		comp = component(holder, "%s_%g" % (group["mesh"], group["from_m"]))
		comp.set_static_mesh(mesh)
		comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
		comp.set_collision_profile_name("BlockAll" if group["solid"] else "NoCollision")
		comp.set_material(0, matter)
		if not group["solid"]:
			comp.set_editor_property("affect_distance_field_lighting", False)
			comp.set_editor_property("affect_dynamic_indirect_lighting", False)
		if group["far_m"]:
			comp.set_cull_distances(int(100 * group["far_m"]), int(100 * group["far_m"]))
		some = []
		for i in range(10 * group["first"], 10 * (group["first"] + group["count"]), 10):
			x, y, z, a, b, c, d, e, f_, g = rows[i:i + 10]
			t = unreal.Transform()
			t.translation, t.rotation, t.scale3d = unreal.Vector(100 * x, 100 * y, 100 * z), unreal.Quat(a, b, c, d), unreal.Vector(e, f_, g)
			some.append(t)
		comp.add_instances(some, False, True)
	unreal.log("WALL %s: %d loose stones in %d groups" % (plan["name"], said["stones"], len(said["groups"])))
	return said["stones"]


def lay(plan, pieces, material=None, stand=None, folder="."):
	actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
	tag = "Wall_" + plan["name"]
	wear = unreal.EditorAssetLibrary.load_asset(material) if material else None
	if material and not isinstance(wear, unreal.MaterialInterface):
		raise RuntimeError("%s is no material: living_rock.py first" % material)
	place = lambda p: (unreal.Vector(*(100.0 * v for v in p["at"])), unreal.Rotator(roll=p["roll"], pitch=p["pitch"], yaw=p["yaw"]), unreal.Vector(p["scale"], -p["scale"] if p["mirror"] else p["scale"], p["scale"]))

	def brought(name):
		mesh = unreal.EditorAssetLibrary.load_asset("%s/%s" % (pieces, name))
		if not isinstance(mesh, unreal.StaticMesh):
			raise RuntimeError("%s/%s is not there: import_rock.py first" % (pieces, name))
		return mesh
	meshes = {name: brought(name) for name in sorted({p["mesh"] for p in plan["pieces"]})}
	grown = plan.get("growth", 1.0)
	rows, worn = stones(plan, folder, lambda name: meshes.get(name) or brought(name), wear)
	thin = {name: child(wear or mesh.get_material(0), "Grown", {"Growth": grown}) for name, mesh in meshes.items()} if grown != 1.0 else {name: wear for name in meshes}
	together = stand == "instances" if stand else len(plan["pieces"]) > MANY
	# (all is in hand: only now does the old wall go)
	old = [a for a in actors.get_all_level_actors() if tag in [str(t) for t in a.tags]]
	for actor in old:
		actors.destroy_actor(actor)
	strew(plan, rows, worn)

	def told(actor, label):
		actor.set_actor_label(label)
		actor.set_folder_path("Wall/" + plan["name"])
		actor.tags = [tag]
	if together:
		holder = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector())
		told(holder, tag)
		groups = {}
		for p in plan["pieces"]:
			groups.setdefault(p["mesh"], []).append(p)
		for name, some in sorted(groups.items()):
			comp = component(holder, name)
			comp.set_static_mesh(meshes[name])
			comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
			comp.set_collision_profile_name("BlockAll")
			if thin[name]:
				comp.set_material(0, thin[name])
			comp.set_editor_property("num_custom_data_floats", 29)
			comp.add_instances([unreal.Transform(*place(p)) for p in some], False, True)
			comp.set_editor_property("per_instance_sm_custom_data", [v for p in some for v in [0.0] * 28 + [float(p.get("foot_m", 0.0))]])
	for k, p in enumerate([] if together else plan["pieces"]):
		at, turn, size = place(p)
		actor = actors.spawn_actor_from_object(meshes[p["mesh"]], at, turn)
		actor.set_actor_scale3d(size)
		told(actor, "%s_%s_%02d" % (p["role"], p["mesh"], k))
		if thin[p["mesh"]]:
			actor.static_mesh_component.set_material(0, thin[p["mesh"]])
	unreal.log("WALL %s: %d pieces of %d meshes stand as %s, %d actors taken away" % (plan["name"], len(plan["pieces"]), len(meshes), "instances" if together else "actors", len(old)))


def main():
	args = sys.argv[1:]
	said = {word: args.pop(args.index(word) + 1) for word in ("--pieces", "--material", "--level", "--stand") if word in args}
	files = [a for a in args if not a.startswith("--")]
	if len(files) != 1:
		raise SystemExit(__doc__)
	levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
	if "--level" in said and not levels.load_level(said["--level"]):
		raise RuntimeError("the level %s does not open" % said["--level"])
	with open(files[0], encoding="utf-8") as f:
		lay(json.load(f), said.get("--pieces", "/Game/Rocks/Pieces"), said.get("--material"), said.get("--stand"), os.path.dirname(os.path.abspath(files[0])))
	if not levels.save_current_level():
		raise RuntimeError("the wall stands in the open level, which is not saved: is its file read-only?")


if __name__ == "__main__":
	main()
