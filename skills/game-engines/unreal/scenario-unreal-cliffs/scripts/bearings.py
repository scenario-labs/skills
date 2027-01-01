"""WHICH WAY A PIECE MAY LOOK. A rock with one governing plane (sheets, tilted beds) keeps that plane's way in the whole country, so a piece of it is cut for the bearing its wall looks to, and stands on no other.
Three words, on a piece or on its family; bearings: 0 north (+x), 90 east (+y), 180 south. A piece without looks_deg stands anywhere, and may be mirrored.

	looks_deg	the bearing the piece was cut for
	turns_deg	how far it may be turned from it with its planes still told true: one number, or [toward the way the sheets fall or its opposite, away from it]
	sheets_deg	the bearing the sheets fall toward, asked when turns_deg says two numbers

A piece with looks_deg is never mirrored: its planes would lean the other way."""
TURNS = 12.0		# degrees, when a piece says a bearing and no more
WORDS = ("looks_deg", "turns_deg", "sheets_deg")


def words(piece, family=None):
	"""What is said of a piece, its own words over its family's; None when it was cut for no bearing."""
	said = {k: v for one in (family or {}, piece) for k, v in one.items() if k in WORDS and v is not None}
	if "looks_deg" not in said:
		return None
	turns = said.get("turns_deg", TURNS)
	if isinstance(turns, (list, tuple)) and "sheets_deg" not in said:
		raise ValueError("turns_deg says two numbers, toward the sheets' way and away from it: sheets_deg is missing")
	return dict(said, turns_deg=turns)


def between(a, b, whole=360.0):
	"""How far from b to a, the short way, degrees: over 0 clockwise from above."""
	return (a - b + whole / 2) % whole - whole / 2


def most(said, turn):
	"""How far this piece may be turned to that side."""
	turns = said["turns_deg"]
	if not isinstance(turns, (list, tuple)):
		return float(turns)
	return float(turns[0] if between(said["sheets_deg"], said["looks_deg"], 180.0) * turn > 0 else turns[1])


def past(said, way):
	"""How many degrees a wall that looks to `way` is past what the piece bears: 0 when it answers."""
	if said is None:
		return 0.0
	turn = between(way, said["looks_deg"])
	return max(0.0, abs(turn) - most(said, turn))


def held(said, way):
	"""The yaw nearest to `way` the piece may stand at."""
	if said is None:
		return way
	turn = between(way, said["looks_deg"])
	return said["looks_deg"] + min(max(turn, -most(said, -1.0)), most(said, 1.0))


def middle(ways):
	"""The middle bearing of some ways that lie near one another, 0 to 360."""
	return (ways[0] + sum(between(v, ways[0]) for v in ways) / len(ways)) % 360


def missing(way, long_m, what="piece"):
	"""What is said of a stretch no piece answers."""
	return "no %s looks to %.0f: cut one (%.0f m of wall stand without)" % (what, way % 360, long_m)
