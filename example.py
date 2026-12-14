"""The example printed in the brief. Python 3, standard library only."""

# Order: parent, inherited helper, direct helper, independent agent.
paths = ["P", "PH", "D", "I"]
revoked = {"P"}
print([revoked.isdisjoint(path) for path in paths])
