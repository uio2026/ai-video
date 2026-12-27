"""Moments that both the picture and the sound need: drops, the ramp's bells, the cradle's clicks, the chirp."""

import math

import numpy as np

from timeline import STARTS, TOTAL, when

G = 9.81


def rain(t0, t1, every, seed, area=(2.2, 1.4), centre=(0.0, 0.0)):
    """Drops at irregular times between t0 and t1, scattered over an area: (time, x, z, size)."""
    rng = np.random.default_rng(seed)
    out, t = [], t0
    while t < t1:
        out.append((t, centre[0] + rng.uniform(-1, 1) * area[0] / 2, centre[1] + rng.uniform(-1, 1) * area[1] / 2, rng.uniform(0.5, 1.0)))
        t += every * rng.uniform(0.55, 1.45)
    return out


# The opening: one drop, then two more, then a gentle rain while the narration asks why.
OPEN_DROP = when("o_drop|1", -0.15)           # the first drop touches the water
OPENING = [(OPEN_DROP, 0.0, 0.0, 1.0), (OPEN_DROP + 1.9, 0.55, -0.35, 0.8), (OPEN_DROP + 2.7, -0.6, -0.15, 0.7)]
OPENING += rain(OPEN_DROP + 4.0, when("o_ask|1"), 1.1, 7)
# The end returns to the water.
END_DROP = when("x_end", 1.2)
ENDING = [(END_DROP, 0.0, 0.0, 1.0)] + rain(END_DROP + 3.5, TOTAL, 2.4, 11)
# Chapter cards and the title rest on a quiet pool with a few drops.
CARD_DROPS = {}
for key, start in STARTS.items():
    if key in ("open",):
        continue
    CARD_DROPS[key] = [(start + 0.5, 0.0, 0.0, 1.0)] + rain(start + 2.4, start + 7.5, 1.6, sum(map(ord, key)))

# Galileo's ramp: the ball is let go, and bells hang where it is after 1, 2, 3 and 4 seconds.
RAMP_GO = when("m_galileo|1", 1.2)
RAMP_STEP = 1.0                                  # seconds between bells
RAMP_UNIT = 0.085                                 # metres rolled in the first step
RAMP_BELLS = [RAMP_GO + RAMP_STEP * k for k in (1, 2, 3, 4)]
RAMP_AGAIN = when("m_galileo|3", 0.4)            # a second roll, for "the square of the time"
RAMP_BELLS += [RAMP_AGAIN + RAMP_STEP * k for k in (1, 2, 3, 4)]


def ramp_distance(t, go=None):
    """Distance along the ramp, in units of the first step, for the roll that started at go."""
    s = max(0.0, t - go) / RAMP_STEP
    return min(s, 4.35) ** 2


# Newton's cradle: one ball swings in, the far ball swings out, and back.
CRADLE_GO = when("e_cradle", 0.3)
CRADLE_PERIOD = 1.30      # the time of one full there-and-back, two clicks


def cradle(t):
    """Swing angles (radians) of the end balls: left, right. Negative swings left."""
    u = t - CRADLE_GO
    amp = 0.55 * math.exp(-max(0.0, u) * 0.02)
    if u < 0:
        k = min(1.0, (u + 1.4) / 1.2)
        return -amp * max(0.0, k) ** 1.5 * 1.0, 0.0
    ph = (u / CRADLE_PERIOD) % 1.0
    if ph < 0.5:
        return 0.0, amp * math.sin(ph * 2 * math.pi)
    return -amp * math.sin((ph - 0.5) * 2 * math.pi), 0.0


def cradle_clicks(t1):
    out, u = [], 0.0
    while CRADLE_GO + u < t1:
        out.append(CRADLE_GO + u)
        u += CRADLE_PERIOD / 2
    return out


CLICKS = cradle_clicks(when("e_noether", -0.6))

# The pendulum: let go at the start of its shot, slowly losing its swing in the heat chapter.
PEND_GO = when("e_swing", -1.0)
PEND_LEN = 1.1
PEND_PERIOD = 2 * math.pi * math.sqrt(PEND_LEN / G)


def pendulum(t, damp=0.0, since=None):
    """Swing angle of the pendulum at time t."""
    u = t - PEND_GO
    a = 0.62
    if since is not None and t > since:
        a *= math.exp(-(t - since) * damp)
    return a * math.cos(2 * math.pi * u / PEND_PERIOD)


# LIGO's chirp: a rising whistle in the last second before the merger.
CHIRP = when("r_ligo|1", 1.4)

# The bell when the light clock ticks, and the electrons arriving.
CLOCK_GO = when("r_clock", 0.4)
CLOCK_T = 0.95            # seconds per tick of the clock at rest
GAMMA = 1.6               # how much slower the moving clock ticks (v = 0.78 c)
REST_TICKS = [CLOCK_GO + k * CLOCK_T for k in range(1, 15) if CLOCK_GO + k * CLOCK_T < when("r_emc2", -0.8)]
MOVE_TICKS = [CLOCK_GO + k * CLOCK_T * GAMMA for k in range(1, 10) if CLOCK_GO + k * CLOCK_T * GAMMA < when("r_emc2", -0.8)]
