"""Check bridge spans against the river data."""

def check_span(way, rivers):
	from fords import crossings
	if way.get("bridge"):
		rid = way["bridge"]["river"]
		if rid not in rivers or len(list(crossings(way["line"], rivers[rid]["line"]))) != 1:
			raise ValueError("%s: expected one crossing of %s" % (way["id"], rid))
