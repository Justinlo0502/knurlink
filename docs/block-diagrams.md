# Knurlink block diagrams

Every diagram has its own legend. They show the current design from 25 December 2026. Nothing has been built or measured yet.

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

![Example diagram: a processor linked to a sensor and display by one shared bus, to a phone by radio, and to a regulator by a power line](diagrams/00_how_to_read.svg)

This is a made-up example, not our pod. Each block is one part or one step, and its colour shows what kind. Each line is a real link, and its label names it. A legend sits under every diagram.

**A bus is a group of wires that act as one connection.** We draw a bus as one line, such as I2C or SPI. A dot means the lines are joined, so the parts share that bus.

In the diagrams of software, blocks are steps and lines carry data. The legend says so each time.

## The whole system

![The lifter moves the bar, the pod measures it and sends data over Bluetooth, and the phone app shows speed and effort to the lifter](diagrams/01_system.svg)

The lifter moves the bar, and the bar moves the pod. The pod measures that motion and sends it to the phone. The phone works out the speed and effort of each rep.

The app asks for the lifter's own call before it shows its estimate.

## The first pod, part by part

![First pod: the XIAO nRF52840 board linked to the motion sensor over I2C, a button, USB, the battery cell and the phone](diagrams/02_first_pod.svg)

The first pod is two ready-made boards joined by three signal wires and power. The sensor talks to the processor over a two-wire I²C bus. A third wire, INT1, tells the processor that samples are waiting, so it does not have to keep asking.

Wiring: SDA to D4, SCL to D5, INT1 to D2, button to D1. This shows the pod running from its cell. Charging is in the power diagram below.

## Inside each bus, wire by wire

![I2C uses two wires, SPI uses four wires and quad SPI uses six wires](diagrams/03_inside_the_buses.svg)

This opens up the bus lines, so here each line is one wire. I²C saves wires by sharing one data line and calling each chip by an address. SPI adds a chip-select wire and separate data wires, so it runs faster. Quad SPI uses four data wires, so four bits move on each tick.

The sensor and the memory have separate buses. A slow memory erase therefore never blocks the sensor.

## What an I²C message looks like

![An I2C message in order: start, seven address bits, a write bit, then an acknowledge from the sensor](diagrams/04_i2c_on_the_wires.svg)

The message is a row of bits on the data wire, one per clock tick. The processor first sends a 7-bit address, then one bit that says “write”. The sensor pulls the data line low to say it heard.

## Power in the first pod

![First pod power: USB feeds the charger and regulator, a slide switch isolates the cell, and 3.3 V feeds the processor and sensor](diagrams/05_first_pod_power.svg)

USB charges the cell, and the switch cuts the cell off completely. The switch must be on to charge. The regulator turns the changing cell voltage into a steady 3.3 V.

**One wire here can break the board.** The ADC line measures the cell through a voltage divider that P0.14 completes. Firmware must hold it low from its first line.

## The path of a sample

![Samples enter at 833 per second, are checked for clipping, averaged to 208 per second, then stored, sent and used for live speed](diagrams/06_sample_path.svg)

The sensor produces 833 samples a second. Each one has six 16-bit numbers: 96 bits. The processor checks for clipping *before* it averages, because averaging would hide a clipped hit.

The averaged samples go three ways at once: into memory, to the phone, and into the live speed filter. This diagram is for the first pod. The custom board's sensor has different sample rates.

## What the pod is doing

![The five pod states, Sleep, Idle, Armed, In set and Charging, and the events that move between them](diagrams/07_pod_states.svg)

The pod is always in exactly one state. Memory is erased and sets are uploaded only outside a set, so nothing competes with recording. The gyro is zeroed only while the bar rests in the rack or on the floor, never on the lifter.

Plugging in USB leads to Charging from every state. Only the arrow from Idle is drawn, to keep it readable.

## From motion to bar speed

![Gyro and accelerometer readings become bar speed and height, and a rest and hit detector corrects them](diagrams/08_speed_from_motion.svg)

Adding up acceleration over time gives speed, and adding up speed gives height. Small errors add up too. At each rest the speed must be zero, so whatever is left over is error. The filter resets it and spreads the correction back over the rep before measuring it.

**When is the bar at rest?** Part way up, a quiet bar counts as resting only if its speed is under 0.02 m/s for 0.15 s, or if it stays quiet for 5 s. That stops a slow grind from being mistaken for a rest. After a hit, such as a deadlift touching the floor, the tilt is levelled at the next quiet moment.

Tilt, speed and height update 208 times a second. The rest check and corrections run 52 times a second. This is a simplified view: the real filter corrects everything together.

**Known limit:** in simulation, about 1 in 19 of the reps it shows is still off by more than 0.02 m/s with no warning.

## One set, from start to finish

![A set of three reps in order: each rep result goes to the phone at the next rest, and the stored set uploads at the end](diagrams/09_one_set_in_time.svg)

Time runs from left to right, for a set of three reps. The top row is the pod, and the bottom row is what reaches the phone.

Each rep result appears a moment after the rep ends, because the filter waits for the next rest.

## Inside the phone app

![A quality check decides whether a rep shows its speed or no number, and speed, history and the lifter’s own call feed the effort estimate](diagrams/10_phone_app.svg)

The quality check is the honesty switch. If a rep passes, the app shows its speed. If it fails, the rep is still counted, but marked as not trusted and shown with no number.

Effort uses three inputs: speed, the lifter's history, and the lifter's own call. In simulation, speed improves the estimate by only about 0.2 reps over the other two.

## The custom board

![Custom board: BMI270 sensor on SPI, flash on quad SPI, nRF52840 module, USB-C socket, charger and 3.0 V regulator](diagrams/11_custom_board.svg)

This puts everything on one 20 × 33 mm board. The sensor moves from I²C to SPI, and memory grows from 2 to 16 MB. Rev D is laid out on two layers and passes KiCad's checks, but it has not been built. The files are in [hardware/strap-board](../hardware/strap-board/README.md). The reversed-cell protection is in the power diagram below. Order the board only after the first pod gives good readings on a bar.

## Power on the custom board

![Custom board power: USB and the protected cell feed the charger, which feeds one 3.0 V regulator for every chip](diagrams/12_custom_board_power.svg)

It adds two protections that the first pod lacks. Q1 blocks a battery connected backwards, and a temperature sensor lets both the charger and the processor stop charging a hot cell. The processor also measures the cell voltage, which is not drawn.

## Changing a diagram

Open the `.drawio` file in [draw.io](https://app.diagrams.net), edit it, and export it over the `.svg` of the same name. The `.json` file beside it lists the blocks and links it was drawn from.

## Sources

- The project files `electrical/strap/electrical_package.md`, `electrical/xiao_pod.md`, `firmware/DESIGN.md`, `plan/architecture.md` and the draft schematic, for the design.
