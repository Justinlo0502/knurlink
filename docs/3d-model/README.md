# Knurlink 3D model

This is the Velcro strap pod. It sits on the bar's shaft, just inside the plates, with its side against the sleeve collar.

**Status: concept.** Nothing has been printed, fitted or tested.

![A loaded barbell with the pod strapped to the shaft just inside the right-hand plates, and a close-up](images/on_the_bar.jpg)

## Putting it on

![Three steps: set the pod on the bar, wrap the strap under and up through the slot, pull tight and stick it down](images/fitting.jpg)

## What is inside

![Exploded view: lid, circuit board with processor, motion sensor and USB-C socket, battery cell, case and rubber pads](images/exploded.jpg)

![The circuit board close up: USB-C socket, charger, motion sensor, regulator, memory, button, processor module and antenna](images/board.jpg)

The parts are placed where an earlier draft of the circuit board put them. The current board is in [hardware/strap-board](../../hardware/strap-board/README.md), and the case still needs changes to fit it.

The part models come from the [KiCad libraries](https://gitlab.com/kicad/libraries/kicad-packages3D) (CC BY-SA 4.0). The charger is shown with a near-identical package, and the battery is drawn by hand. The files below use plain blocks for the electronics, to check that everything fits.

| Size | |
|---|---|
| Along the bar | 24 mm |
| Across the bar | 37 mm, or 53 mm with the strap slots |
| Height above the shaft | about 14 mm |
| Shaft | 29 mm |
| Strap | 16 mm wide |

## Files

| Part | How it is made | STEP | STL |
|---|---|---|---|
| Case | 3D printed | [tray.step](step/tray.step) | [tray.stl](stl/tray.stl) |
| Lid | 3D printed | [lid.step](step/lid.step) | [lid.stl](stl/lid.stl) |
| Rubber pads | cut or moulded | [rubber_pads.step](step/rubber_pads.step) | [rubber_pads.stl](stl/rubber_pads.stl) |

To change the model, edit [strap_pod.py](strap_pod.py), then run `pip install build123d` and `python3 strap_pod.py`. It rewrites the STEP and STL files and lists any parts that overlap. The pictures are made separately.

## Known limits

- **It fits the custom board, not the first pod.** The first pod stacks two ready-made boards, which need about 5 mm more height (estimate). That case has not been drawn.
- **Room at the rack is tight.** About 11 mm is left between the pod and the rack hook, using an estimated hook size. Measure your rack first.
- **Grip is untested.** The strap may slip or the pod may rock on hard landings.
- **The strap is bought, not printed.** It needs a sewn eye at one end.
