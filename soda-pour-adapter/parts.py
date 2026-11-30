"""The adapter's three printed parts as half profiles, in millimetres.

Each profile is a closed list of (r, z) points: r is the distance from the bottle's axis,
z the height above the underside of the support ring. Revolving a profile about the axis
gives the part. model.py builds the solids from these numbers and drawings.py draws the
part drawings from them, so the print files and the drawings always agree.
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


# Heights (z) shared by the parts.
RING_UNDER, RING_TOP = 0.0, 1.8      # support ring, nominal
THREAD_LOW, THREAD_TOP = -12.0, -3.5 # M44 on the collar
DOME_LOW, DOME_STEP = -12.5, -3.0    # dome's bottom edge; its step above the collar's shoulder
CAVITY_TOP, WALL_TOP = 21.3, 25.3    # inside top of the dome; top of its wall
BORE_TOP, BOSS_TOP = 31.3, 41.3      # top of the M10 thread; top of the boss
KNOB_TOP, STUB_TOP = 47.5, 55.5      # stem's knob and the valve's stub

R_HOLE44 = (M44["d"] + CLEAR) / 2               # dome's thread hole
R_CORE44 = core(M44["d"] - CLEAR, M44["pitch"]) / 2   # collar's thread root
R_HOLE10 = (M10["d"] + CLEAR) / 2               # dome's M10 hole
R_CORE10 = core(M10["d"] - CLEAR, M10["pitch"]) / 2   # stem's thread root
R_CORENPT = core(NPT["d"] - CLEAR, NPT["pitch"]) / 2  # stem's stub root
R_SEAL_BORE = 5.5     # smooth hole the stem O-ring seals in
R_SEAL = 5.4          # stem inside that hole
R_GROOVE = 4.3        # root of the stem O-ring groove (8 x 1.5 O-ring, 20 % squeeze)
R_NEEDLE = 1.025      # 2.0 mm needle, glued
R_BORE = 0.8          # water path, 1.6 mm

DOME = [(R_HOLE44, DOME_LOW), (25.0, DOME_LOW), (25.0, 4.0), (18.75, 10.25), (18.75, 23.3), (16.75, WALL_TOP),
        (9.0, WALL_TOP), (9.0, BOSS_TOP - 1), (8.0, BOSS_TOP), (6.0, BOSS_TOP), (R_SEAL_BORE, BOSS_TOP - 0.5),
        (R_SEAL_BORE, BORE_TOP), (R_HOLE10, BORE_TOP), (R_HOLE10, CAVITY_TOP), (15.75, CAVITY_TOP),
        (15.75, RING_TOP), (16.8, RING_TOP), (16.8, DOME_STEP), (R_HOLE44, DOME_STEP)]

COLLAR = [(12.9, -0.5), (14.54, -0.5), (16.6, -2.56), (16.6, THREAD_TOP), (R_CORE44, THREAD_TOP),
          (R_CORE44, THREAD_LOW), (16.2, THREAD_LOW), (12.9, -6.5)]

STEM = [(R_NEEDLE, CAVITY_TOP), (R_CORE10, CAVITY_TOP), (R_CORE10, BORE_TOP), (R_SEAL, BORE_TOP),
        (R_SEAL, 32.8), (R_GROOVE, 32.8), (R_GROOVE, 34.8), (R_SEAL, 34.8), (R_SEAL, BOSS_TOP),
        (9.0, BOSS_TOP), (9.0, KNOB_TOP), (R_CORENPT, KNOB_TOP), (R_CORENPT, STUB_TOP), (R_BORE, STUB_TOP),
        (R_BORE, CAVITY_TOP + 6), (R_NEEDLE, CAVITY_TOP + 6)]

# Threads on each part: (radius of the face it sits on, z from, z to, nominal, outside?)
THREADS = {
    "dome": [(R_HOLE44, DOME_LOW, THREAD_TOP, M44, False), (R_HOLE10, CAVITY_TOP, BORE_TOP, M10, False)],
    "collar": [(R_CORE44, THREAD_LOW, THREAD_TOP, M44, True)],
    "stem": [(R_CORE10, CAVITY_TOP, BORE_TOP, M10, True), (R_CORENPT, KNOB_TOP, STUB_TOP, NPT, True)],
}
