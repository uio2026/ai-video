"""Moments that picture and sound both need, in seconds of the film."""

from timeline import STARTS, TOTAL, when

# a whirlwind lifts Lucian's ship
WHIRL = when("o_lucian|1", 0.2)
# Cyrano's machine goes up on fireworks
FIREWORKS = when("w_godwin|2", 0.5)
# the years roll on from 1771 to 2440 while Mercier's hero sleeps
SLEEP = (when("w_future|2", 0.2), when("w_future|2", 3.4))
# lightning over Lake Geneva in the summer of 1816, and the spark of life
LIGHTNING = [when("s_summer|1", 0.3), when("s_summer|1", 3.1), when("s_summer|2", 1.6), when("s_mary|2", 2.6)]
SPARK = when("s_mary|2", 2.6)
# the Columbiad fires; the capsule comes home into the sea
CANNON = when("v_moon|1", 0.9)
SPLASH = when("v_moon|2", 2.2)
# the time traveller's dial runs from 1895 to 802,701
DIAL = (when("v_time", 2.2), when("v_time", 6.4))
# Méliès: the projector runs through the chapter on machines and dreams
PROJECTOR = (STARTS["machines"], STARTS["golden"])
# Goddard's rocket leaves the ground
GODDARD = when("m_rockets|3", 1.8)
# Asimov's laws are typed out
TYPING = (when("g_asimov", 0.3), when("g_asimov|1", 0.0))
# Sputnik's beeps
SPUTNIK = (when("g_sputnik", 2.4), when("g_sputnik|2", 0.0))
# Apollo's radio tones
QUINDAR = [when("i_2001|2", 0.2), when("i_moon", 0.1)]
LAUNCH = when("i_moon", 0.0)
# a television tuned to a dead channel
STATIC = (when("c_gibson|1", -0.3), when("c_gibson|2", 0.2))
MODEM = when("c_web", 0.0)
# the last note
END = TOTAL
