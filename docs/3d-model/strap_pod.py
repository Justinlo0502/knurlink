"""Knurlink Velcro strap pod: printed case, rubber pads and simple models of the parts inside.

Run `pip install build123d`, then `python3 strap_pod.py`. It writes step/ and stl/ beside this
file and prints any parts that overlap.

Frame, in mm: the bar runs along X and its axis is y = z = 0. The sleeve collar is at x = 0 and
the pod sits at x from -W to 0. +Z points from the bar out through the pod. +Y is the USB end.
"""
import itertools
import os

from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))

W = 24.0                    # length along the bar, set by the 19.75 mm wide cell
HALF_Y = 18.5               # half the case length across the bar
SADDLE_R = 16.2             # curve under the case
PAD_R = 14.05               # pads start 0.45 inside the 14.5 mm shaft radius, so they squeeze
SADDLE_Z = 8.0
FLOOR, TOP = 17.6, 28.6
WALL, LID_T = 1.6, 1.8
STRAP_W = 16.0
BOARD_Z, BOARD_T = 22.2, 1.2
PARTS_Z = BOARD_Z + BOARD_T
MID = -W / 2
SPLIT = TOP - LID_T         # where the lid meets the tray


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def bar_cylinder(r, x0=-W - 1, x1=1.0):
    return Pos((x0 + x1) / 2, 0, 0) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def snap_ridge(x, r, length):
    return Pos(x, 0, TOP - 3.2) * Rot(90, 0, 0) * Cylinder(r, length)


def usb_opening(z0, z1):
    return box(MID - 4.8, MID + 4.8, HALF_Y - 4, HALF_Y + 1, z0, z1)


def tray():
    t = box(-W, 0, -HALF_Y, HALF_Y, SADDLE_Z, SPLIT)
    t = fillet(t.edges().filter_by(Axis.Z), 2.5)
    t -= box(-W + WALL, -WALL, -HALF_Y + WALL, HALF_Y - WALL, FLOOR, TOP)
    t -= usb_opening(PARTS_Z, TOP)
    for s in (-1, 1):
        # The board rests on a ledge at each end, so the wider cell can drop in between them.
        y0, y1 = sorted((s * (HALF_Y - WALL - 1.2), s * (HALF_Y - WALL)))
        t += box(MID - 9, MID + 9, y0, y1, BOARD_Z - 1.0, BOARD_Z)
        # Strap ears
        y0, y1 = sorted((s * (HALF_Y - 1), s * 26.7))
        ear = fillet(box(MID - 10.5, MID + 10.5, y0, y1, SADDLE_Z, 14).edges().filter_by(Axis.Z), 1.5)
        y0, y1 = sorted((s * 19.2, s * 23.2))
        t += ear - box(MID - STRAP_W / 2 - 0.4, MID + STRAP_W / 2 + 0.4, y0, y1, 5, 20)
    for x in (-W + WALL, -WALL):
        t -= snap_ridge(x, 0.55, 14)
    return t - bar_cylinder(SADDLE_R)


def lid():
    l = box(-W, 0, -HALF_Y, HALF_Y, SPLIT, TOP)
    l = fillet(l.edges().filter_by(Axis.Z), 2.5)
    l = chamfer(l.faces().sort_by(Axis.Z)[-1].edges(), 0.7)
    g = WALL + 0.1
    lip = box(-W + g, -g, -HALF_Y + g, HALF_Y - g, TOP - 4, SPLIT)
    lip -= box(-W + g + 0.9, -g - 0.9, -HALF_Y + g + 0.9, HALF_Y - g - 0.9, TOP - 5, TOP)
    lip -= usb_opening(TOP - 5, SPLIT)
    lip -= box(MID - 5.8, MID + 5.8, -HALF_Y, -HALF_Y + 4, TOP - 5, SPLIT)      # room for the processor
    lip -= box(MID - 9.8, MID - 6, -6.5, -1.5, TOP - 5, SPLIT)                  # and for the button
    for x in (-W + g, -g):
        lip += snap_ridge(x, 0.5, 12)
    l += lip
    for x in (MID - 9.2, MID + 9.2):          # four posts hold the board down
        for y in (-14.5, 14.0):
            l += box(x - 0.4, x + 0.4, y - 1, y + 1, PARTS_Z, SPLIT)
    return l


def rubber_pads():
    ring = bar_cylinder(SADDLE_R, -W, 0) - bar_cylinder(PAD_R)
    return ring & (box(-W, 0, -13, -7.5, 0.4, 30) + box(-W, 0, 7.5, 13, 0.4, 30))


def on_board(x, y, w, d, h):
    """A part on top of the board. x and y are from the board centre, as in the KiCad draft."""
    return box(MID - x - w / 2, MID - x + w / 2, y - d / 2, y + d / 2, PARTS_Z, PARTS_Z + h)


parts = {
    # printed or cut
    "tray": tray(),
    "lid": lid(),
    "rubber_pads": rubber_pads(),
    # electronics, as plain blocks: Adafruit 1317 cell and the draft custom board
    "cell": fillet(box(MID - 9.875, MID + 9.875, -11, 15, FLOOR, FLOOR + 3.8).edges().filter_by(Axis.Z), 1.5),
    "board": fillet(box(MID - 10, MID + 10, -16.5, 16.5, BOARD_Z, PARTS_Z).edges().filter_by(Axis.Z), 1.0),
    "processor": on_board(0, -8.75, 10.5, 15.5, 2.0),
    "usb": on_board(0, 12.825, 8.94, 7.35, 3.2),
    "motion_sensor": on_board(-3.5, 2.6, 3.0, 2.5, 0.8),
    "flash": on_board(6.9, 3.9, 5.0, 6.0, 0.8),
    "charger": on_board(-7.7, 11.2, 3.0, 3.0, 0.9),
    "button": on_board(7.9, -4.0, 3.2, 4.2, 2.5),
}
PRINTED = ("tray", "lid", "rubber_pads")


def volume(shape):
    if shape is None:
        return 0.0
    try:
        return abs(shape.volume)
    except AttributeError:
        return sum(abs(s.volume) for s in shape)


if __name__ == "__main__":
    for d in ("step", "stl"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    for name in PRINTED:
        export_step(parts[name], f"{HERE}/step/{name}.step")
    for name, shape in parts.items():
        export_stl(shape, f"{HERE}/stl/{name}.stl", tolerance=0.01, angular_tolerance=0.12)
    clashes = [(a, b, round(v, 2)) for a, b in itertools.combinations(parts, 2)
               if (v := volume(parts[a] & parts[b])) > 0.05]
    print("overlaps:", clashes or "none")
    for name in PRINTED:
        box_ = parts[name].bounding_box().size
        print(f"{name}: {len(parts[name].solids())} solid(s), {volume(parts[name]) / 1000:.1f} cm3, "
              f"{box_.X:.1f} x {box_.Y:.1f} x {box_.Z:.1f} mm")
