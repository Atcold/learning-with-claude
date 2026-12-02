"""Build the three printed parts with real threads and write STEP and STL files and a 3MF plate to build/.

Run:  uv run --with build123d --with bd_warehouse python model.py
"""
from pathlib import Path

from build123d import Axis, Face, Keep, Mesher, Plane, Pos, Wire, export_step, export_stl, revolve, split
from bd_warehouse.thread import IsoThread

import parts as p

OUT = Path(__file__).parent / "build"


def body(profile):
    wire = Wire.make_polygon([(r, 0, z) for r, z in profile], close=True)
    return revolve(Face(wire), Axis.Z, 360)


def add_threads(solid, name):
    for r, z0, z1, spec, outside in p.THREADS[name]:
        d = spec["d"] - p.CLEAR if outside else spec["d"] + p.CLEAR
        ridge = IsoThread(major_diameter=d, pitch=spec["pitch"], length=z1 - z0, external=outside,
                          end_finishes=("chamfer", "chamfer"))
        solid = solid + Pos(0, 0, z0) * ridge
    return solid


def main():
    OUT.mkdir(exist_ok=True)
    dome = add_threads(body(p.DOME), "dome")
    collar = add_threads(body(p.COLLAR), "collar")
    stem = add_threads(body(p.STEM), "stem")
    halves = [split(collar, Plane.XZ, keep=Keep.TOP), split(collar, Plane.XZ, keep=Keep.BOTTOM)]
    files = {"dome": dome, "collar-half-a": halves[0], "collar-half-b": halves[1], "needle-stem": stem}
    for name, solid in files.items():
        export_step(solid, str(OUT / f"{name}.step"))
        export_stl(solid, str(OUT / f"{name}.stl"))
        bb = solid.bounding_box()
        print(f"{name:14s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm   {solid.volume / 1000:6.2f} cm3"
              f"   valid={solid.is_valid}")
    plate(files)


def plate(files):
    """All four parts on one plate, upright as modelled and 10 apart, as a 3MF for Bambu Studio."""
    mesher = Mesher()
    x = 0
    for name, solid in files.items():
        bb = solid.bounding_box()
        placed = Pos(x - bb.min.X, -bb.center().Y, -bb.min.Z) * solid
        mesher.add_shape(placed, linear_deflection=0.01, angular_deflection=0.1, part_number=name)
        x += bb.size.X + 10
    mesher.write(str(OUT / "soda-pour-adapter.3mf"))


if __name__ == "__main__":
    main()
