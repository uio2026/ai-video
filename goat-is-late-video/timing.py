"""Every moment of the film, in seconds. The picture and the sound both read it, so neither can be early or late."""
FPS = 30; BEAT = .5
RING = 'rat ox tiger rabbit dragon snake horse goat monkey rooster dog pig'.split()      # clockwise from the top
SHOTS = [('roll', 0.), ('title', 14.), ('strike', 26.), ('standins', 34.), ('gallop', 50.), ('eater', 64.), ('found', 80.), ('home', 90.), ('hand', 100.), ('light', 114.), ('morning', 138.)]
END = 156.
STROKES = [26., 30., 35., 41., 47.5, 54., 60., 77., 86., 93., 97., 114.]      # stroke k lights the pane of WHO[k]: first the one after the Goat, last the Goat
WHO = [RING[(8 + k) % 12] for k in range(12)]
ROLL = {n: 1.5 + k for k, n in enumerate(RING[:7])}                          # the drum taps that the animals answer
TITLE = 15.; TITLE_BITES = [20., 20.5, 21., 22., 22.5]                       # Is, Is, L, 晚, 晚
EATEN = {'tail': 0., 'wan': 22.5, 'butterfly': 67.5, 'fish': 71.5, 'firework': 75.5, 'fu': 83.5}      # when each thing is swallowed and turns into a hole
START = dict(SHOTS)
def shot(t): return max((s for s in SHOTS if s[1] <= t + 1e-6), key=lambda s: s[1])[0]
def stroke(t): return sum(s <= t + 1e-6 for s in STROKES)                    # how many strokes have sounded
def eaten(t): return frozenset(k for k, v in EATEN.items() if v <= t + 1e-6)
