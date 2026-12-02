"""The adapter's three printed parts as half profiles, in millimetres.

Each profile is a closed list of (r, z) points: r is the distance from the bottle's axis,
z the height above the underside of the support ring. Revolving a profile about the axis
gives the part. model.py builds the solids from these numbers and drawings.py draws the
part drawings and the lesson's figure from them, so all of them always agree.

Every height is set as a round step from the one before it. The bottle fixes the support
ring at 2 thick (nominal, until a bottle is measured), and the two 0.5 gaps around the collar
are part of the design, so the collar is 3 above its shoulder and 12 overall.
"""

# Threads. Printed threads need room to turn: the outside thread is made smaller and the
# inside thread larger than nominal by CLEAR on the diameter.
CLEAR = 0.4
M44 = dict(d=44.0, pitch=2.0)          # dome onto collar
M10 = dict(d=10.0, pitch=1.0)          # stem into dome
NPT = dict(d=10.29, pitch=25.4 / 27)   # 1/8-inch NPT stub for the valve, modelled straight


def core(d, pitch):
    """Root diameter of an outside ISO thread."""
    return d - 1.22687 * pitch


# Heights (z), each a round step from the last.
GAP = 0.5                            # collar top to ring, and collar shoulder to dome step
RING_UNDER, RING_TOP = 0.0, 2.0      # support ring, nominal until measured
DOME_STEP = RING_TOP - 5             # dome's step above the collar's shoulder
DOME_LOW = DOME_STEP - 10            # dome's bottom edge
COLLAR_TOP = RING_UNDER - GAP        # collar's flat top
THREAD_TOP = DOME_STEP - GAP         # collar's shoulder, top of the M44 thread
THREAD_LOW = THREAD_TOP - 9          # collar's bottom
CAVITY_TOP = RING_TOP + 20           # inside top of the dome, 2 above the 18 cap
WALL_TOP = CAVITY_TOP + 4            # top of the dome's wall
BORE_TOP = CAVITY_TOP + 10           # top of the M10 thread
BOSS_TOP = WALL_TOP + 16             # top of the boss; the dome is 55 tall
KNOB_TOP = BOSS_TOP + 5              # stem's knob; 60 from the dome's bottom
STUB_TOP = KNOB_TOP + 8              # the valve's stub

# Radii fixed by the design (diameters in the comments).
R_OUT = 25            # dome, Ø50
R_WALL = 19           # dome's wall above the cone, Ø38
R_CAVITY = 16         # dome's inside, Ø32, over the Ø30.5 cap
R_RING_BORE = 17      # dome's bore round the support ring, Ø34
R_BOSS = 9            # dome's boss and the stem's knob, Ø18
R_COLLAR_IN = 13      # collar round the Ø25.5 neck, Ø26
R_COLLAR_UP = 16.5    # collar above its shoulder, Ø33
R_SEAL_BORE = 5.5     # smooth hole the stem O-ring seals in, Ø11
R_SEAL = 5.4          # stem inside that hole
R_GROOVE = 4.3        # root of the stem O-ring groove (8 x 1.5 O-ring, 20 % squeeze)
R_NEEDLE = 1.025      # hole for the 2.0 mm needle, glued along the whole stem
R_TUBE = 1.0          # the needle itself
R_BORE = 0.8          # the needle's inside, 1.6 mm: the water touches only steel and the brass valve
NEEDLE_OUT = 7                        # needle's length below the stem
NEEDLE_IN = STUB_TOP - CAVITY_TOP     # and inside it, up to the top of the valve thread: 33


def build(clear):
    """Profiles and threads with the given thread clearance (0 gives the nominal sizes)."""
    hole44 = (M44["d"] + clear) / 2
    core44 = core(M44["d"] - clear, M44["pitch"]) / 2
    hole10 = (M10["d"] + clear) / 2
    core10 = core(M10["d"] - clear, M10["pitch"]) / 2
    corenpt = core(NPT["d"] - clear, NPT["pitch"]) / 2
    dome = [(hole44, DOME_LOW), (R_OUT, DOME_LOW), (R_OUT, DOME_LOW + 17), (R_WALL, DOME_LOW + 23),
            (R_WALL, WALL_TOP - 2), (R_WALL - 2, WALL_TOP), (R_BOSS, WALL_TOP), (R_BOSS, BOSS_TOP - 1),
            (R_BOSS - 1, BOSS_TOP), (6.0, BOSS_TOP), (R_SEAL_BORE, BOSS_TOP - 0.5), (R_SEAL_BORE, BORE_TOP),
            (hole10, BORE_TOP), (hole10, CAVITY_TOP), (R_CAVITY, CAVITY_TOP), (R_CAVITY, RING_TOP),
            (R_RING_BORE, RING_TOP), (R_RING_BORE, DOME_STEP), (hole44, DOME_STEP)]
    collar = [(R_COLLAR_IN, COLLAR_TOP), (R_COLLAR_UP - 2, COLLAR_TOP), (R_COLLAR_UP, COLLAR_TOP - 2),
              (R_COLLAR_UP, THREAD_TOP), (core44, THREAD_TOP), (core44, THREAD_LOW),
              (R_COLLAR_UP, THREAD_LOW), (R_COLLAR_IN, COLLAR_TOP - 6)]
    g = BORE_TOP + 1.5                     # bottom of the stem O-ring groove
    stem = [(R_NEEDLE, CAVITY_TOP), (core10, CAVITY_TOP), (core10, BORE_TOP), (R_SEAL, BORE_TOP),
            (R_SEAL, g), (R_GROOVE, g), (R_GROOVE, g + 2), (R_SEAL, g + 2), (R_SEAL, BOSS_TOP),
            (R_BOSS, BOSS_TOP), (R_BOSS, KNOB_TOP), (corenpt, KNOB_TOP), (corenpt, STUB_TOP), (R_NEEDLE, STUB_TOP)]
    needle = [(R_BORE, CAVITY_TOP - NEEDLE_OUT), (R_TUBE, CAVITY_TOP - NEEDLE_OUT + 1),
              (R_TUBE, CAVITY_TOP + NEEDLE_IN), (R_BORE, CAVITY_TOP + NEEDLE_IN)]
    # Threads on each part: (radius of the face it sits on, z from, z to, nominal, outside?)
    threads = {
        "dome": [(hole44, DOME_LOW, THREAD_TOP, M44, False), (hole10, CAVITY_TOP, BORE_TOP, M10, False)],
        "collar": [(core44, THREAD_LOW, THREAD_TOP, M44, True)],
        "stem": [(core10, CAVITY_TOP, BORE_TOP, M10, True), (corenpt, KNOB_TOP, STUB_TOP, NPT, True)],
    }
    return dict(dome=dome, collar=collar, stem=stem, needle=needle, threads=threads)


PRINTED = build(CLEAR)
NOMINAL = build(0)
DOME, COLLAR, STEM, THREADS = PRINTED["dome"], PRINTED["collar"], PRINTED["stem"], PRINTED["threads"]
