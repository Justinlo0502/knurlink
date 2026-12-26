# Strap pod board, rev D

The 20 × 33 mm board inside the pod. Two copper layers, 1.2 mm thick, parts on top and the battery cell underneath. USB-C is at one end and the antenna at the other.

> **Not built or tested yet.** The design passes KiCad's checks. Read the open items below before ordering.

![3D render of the board](images/board.png)

## Schematic

![Schematic: USB-C, charger and 3.0 V supply, processor module, motion sensor, flash memory, button and test points](images/schematic.png)

A sharper copy is in [schematic.pdf](schematic.pdf).

## Layout

Top layer on the left, bottom layer on the right, both seen from above.

![Copper on the top and bottom layers](images/copper.png)

## Checks

| Check | Result |
|---|---|
| Schematic (ERC) | 0 violations |
| Board (DRC) | 0 errors, 0 unconnected, 2 silkscreen warnings where the radio module's outline passes the board edge |
| Copper traced from the Gerber files | 0 opens, 0 shorts |

KiCad's own reports are in [checks](checks).

## Open before ordering

- **The case does not fit this board yet.** It needs a way to press the button, a larger and shallower USB opening, more room for the cell wires, and ribs to hold the cell and board.
- The button and LED have not been compared with their makers' drawings. Test one LED's polarity with a meter before soldering.
- The charger stops on a hot cell at about 45 °C, but part tolerances put that anywhere from 41 to 50 °C. Firmware must stop charging below 45 °C.
- The cell needs its own protection circuit. Connect it with USB unplugged, because the board does not fully block a reversed cell while USB is in.
- Bosch prefers a board of 0.8 mm or thinner under the motion sensor. This one is 1.2 mm.

## Files

- [kicad](kicad): the project. Open `knurlink_strap.kicad_pro` in KiCad 10.
- [gerbers](gerbers): manufacturing files. [placement.csv](placement.csv) has the part positions.
- [parts.csv](parts.csv): 47 parts with DigiKey numbers, about US$33 per board before shipping, tax and the bare board. Prices are approximate, from late 2026.

The render uses 3D models from the KiCad library, and most footprints come from there too ([CC BY-SA 4.0 with an exception for designs](https://www.kicad.org/libraries/license/)). The charger has no 3D model, so only its pads show.
