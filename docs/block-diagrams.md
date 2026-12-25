# Knurlink block diagrams

These diagrams show the current design from 25 December 2026. Nothing has been built or measured yet.

**Basics**

- [How to read them](#how-to-read-them)
- [The whole system](#the-whole-system)

**First pod**

- [The first pod, part by part](#the-first-pod-part-by-part)
- [Inside each bus, wire by wire](#inside-each-bus-wire-by-wire)
- [What an I²C message looks like](#what-an-i²c-message-looks-like)
- [Power in the first pod](#power-in-the-first-pod)

**Software**

- [The path of a sample](#the-path-of-a-sample)
- [What the pod is doing](#what-the-pod-is-doing)
- [From motion to bar speed](#from-motion-to-bar-speed)
- [One set, from start to finish](#one-set-from-start-to-finish)
- [Inside the phone app](#inside-the-phone-app)

**Custom board**

- [The custom board](#the-custom-board)
- [Power on the custom board](#power-on-the-custom-board)

## How to read them

![Key to the diagrams: line styles, block colours and symbols](diagrams/00_how_to_read.svg)

The drawing style follows the figures in Harris and Harris, *Digital Design and Computer Architecture*: thick lines for buses, a slash with a count, blue for control, and a triangle where a clock enters. We added colours for the kind of block, power in red and radio as a dotted line.

**A bus is a group of wires that act as one connection.** In hardware diagrams the number by the slash counts the wires. In data diagrams it counts the bits in each value, as the textbook does.

The four board diagrams (the first pod, the custom board and the power diagram for each) use a simpler style, with a legend on each one. There, one line is one bus, and its label names it.

## The whole system

![The bar moves the pod, the pod measures and sends over Bluetooth, the phone app shows speed and effort to the lifter](diagrams/01_system.svg)

The lifter moves the bar, and the bar moves the pod. The pod measures that motion and sends it to the phone. The phone works out the speed and effort of each rep.

The app asks for the lifter's own call before it shows its estimate.

## The first pod, part by part

![First pod: the XIAO nRF52840 board linked to the motion sensor over I2C, a button, USB, the battery cell and the phone](diagrams/02_first_pod.svg)

The first pod is two ready-made boards joined by three signal wires and power. The sensor talks to the processor over a two-wire I²C bus. A third wire, INT1, tells the processor that samples are waiting, so it does not have to keep asking.

Wiring: SDA to D4, SCL to D5, INT1 to D2, button to D1. This shows the pod running from its cell. Charging is in the power diagram below.

## Inside each bus, wire by wire

![I2C uses two shared wires, SPI uses four wires, quad SPI uses six wires](diagrams/03_inside_the_buses.svg)

This opens up the thick lines. I²C saves wires by sharing one data line and calling each chip by an address. SPI adds a chip-select wire and separate data wires, so it runs faster. Quad SPI uses four data wires, so four bits move on each tick.

The sensor and the memory have separate buses. A slow memory erase therefore never blocks the sensor.

## What an I²C message looks like

![The two I2C wires while the processor calls sensor address 0x6A: start, seven address bits, write bit, acknowledge](diagrams/04_i2c_on_the_wires.svg)

Each clock tick carries one bit. The processor first sends a 7-bit address, then one bit that says “write”. The sensor pulls the data line low to say it heard.

## Power in the first pod

![First pod power: USB feeds the charger and regulator, a slide switch isolates the cell, and 3.3 V feeds the processor and sensor](diagrams/05_first_pod_power.svg)

USB charges the cell, and the switch cuts the cell off completely. The switch must be on to charge. The regulator turns the changing cell voltage into a steady 3.3 V.

**One wire here can break the board.** The ADC line measures the cell through a voltage divider that P0.14 completes. Firmware must hold it low from its first line.

## The path of a sample

![Samples enter at 833 per second, are checked for clipping, averaged to 208 per second, then stored, sent and used for live speed](diagrams/06_sample_path.svg)

The sensor produces 833 samples a second. Each one has six 16-bit numbers: 96 bits. The processor checks for clipping *before* it averages, because averaging would hide a clipped hit.

The averaged samples go three ways at once: into memory, to the phone, and into the live speed filter. This diagram is for the first pod. The custom board's sensor has different sample rates.

## What the pod is doing

![Pod state machine with five states: Sleep, Idle, Armed, In set and Charging](diagrams/07_pod_states.svg)

The pod is always in exactly one state. Memory is erased and sets are uploaded only outside a set, so nothing competes with recording. The gyro is zeroed only while the bar rests in the rack or on the floor, never on the lifter.

Plugging in USB leads to Charging from every state. One arrow is drawn to keep it readable.

## From motion to bar speed

![Gyro and accelerometer become bar speed and height by two integrations. A rest detector and a hit detector correct them](diagrams/08_speed_from_motion.svg)

Adding up acceleration over time gives speed, and adding up speed gives height. Small errors add up too. At each rest the speed must be zero, so whatever is left over is error. The filter resets it and spreads the correction back over the rep before measuring it.

**When is the bar at rest?** Part way up, a quiet bar counts as resting only if its speed is under 0.02 m/s for 0.15 s, or if it stays quiet for 5 s. That stops a slow grind from being mistaken for a rest. After a hit, such as a deadlift touching the floor, the tilt is levelled at the next quiet moment.

Tilt, speed and height update 208 times a second. The rest check and corrections run 52 times a second. This is a simplified view: the real filter corrects everything together.

**Known limit:** in simulation, about 1 in 19 of the reps it shows is still off by more than 0.02 m/s with no warning.

## One set, from start to finish

![Timing diagram of one three-rep set: height, rest signal, pod state, logging, rep results and upload](diagrams/09_one_set_in_time.svg)

This is a timing diagram: every row shares the same time axis. A flat line means nothing is happening, and a coloured cell means a value is active.

Each rep result appears a moment after the rep ends, because the filter waits for the next rest.

## Inside the phone app

![In the app a quality check decides whether a rep shows its speed or is marked with no number, and three inputs feed the effort estimate](diagrams/10_phone_app.svg)

The multiplexer is the honesty switch. If a rep fails its quality check, the control line picks “no number”. The rep is still counted, but marked as not trusted.

Effort uses three inputs: speed, the lifter's history, and the lifter's own call. In simulation, speed improves the estimate by only about 0.2 reps over the other two.

## The custom board

![Custom board: BMI270 sensor on SPI, flash on quad SPI, nRF52840 module, USB-C socket, charger and 3.0 V regulator](diagrams/11_custom_board.svg)

This puts everything on one 20 × 33 mm board. The sensor moves from I²C to SPI, and memory grows from 2 to 16 MB. It is a draft with nine connections still unrouted. The reversed-cell protection is in the power diagram below. Order the board only after the first pod gives good readings on a bar.

## Power on the custom board

![Custom board power: USB and the protected cell feed the charger, which feeds one 3.0 V regulator for every chip](diagrams/12_custom_board_power.svg)

It adds two protections that the first pod lacks. Q1 blocks a battery connected backwards, and a temperature sensor lets both the charger and the processor stop charging a hot cell. The processor also measures the cell voltage, which is not drawn.

## Changing a diagram

The four board diagrams are `02`, `05`, `11` and `12`. Open the `.drawio` file in [draw.io](https://app.diagrams.net), edit it, and export it over the `.svg` of the same name. The `.json` file beside it is the parts and links list it was drawn from.

For the others, edit `docs/diagrams/draw_all.py`, then run `python3 docs/diagrams/draw_all.py`. It needs Python and Pillow. It redraws every SVG and warns about overlapping text and lines that cross blocks.

## Sources

- [Harris and Harris, Chapter 7 slides](https://pages.hmc.edu/harris/class/e85/DDCArv_Ch7.pdf), for the drawing conventions.
- The project files `electrical/strap/electrical_package.md`, `electrical/xiao_pod.md`, `firmware/DESIGN.md`, `plan/architecture.md` and the draft schematic, for the design.
