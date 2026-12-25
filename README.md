# Knurlink

Knurlink is a small pod that straps onto a barbell, just inside the plates, and talks to a phone app. It is designed to measure the speed of every rep, and to estimate reps in reserve and RPE from it.

![A loaded barbell with the pod strapped to the shaft just inside the right-hand plates, and a close-up](docs/3d-model/images/on_the_bar.jpg)

> **Status: design stage.** Nothing has been built or measured yet. The pictures are 3D renders.

**Contents:** [What it does](#what-it-does) · [How it works](#how-it-works) · [The pod](#the-pod) · [Hardware](#hardware) · [Software](#software) · [Status and next steps](#status-and-next-steps) · [Files](#files)

## What it does

- **Speed of each rep**, and how much you slow down across a set.
- **Reps in reserve and RPE**, shown as a range. The app asks for your own call first.
- **Honest results.** A rep that fails its quality check is still counted, but shown without a number.
- **Bar tilt**, to show when one side rises before the other.

It does not measure forward and back bar path.

## How it works

The lifter moves the bar, and the bar moves the pod. The pod measures that motion and sends it to the phone. The phone works out the speed and effort of each rep.

![The lifter moves the bar, the pod measures it and sends data over Bluetooth, and the phone app shows speed and effort to the lifter](docs/diagrams/01_system.svg)

## The pod

A Velcro strap holds the pod to the shaft, with its side against the sleeve collar. Two rubber pads grip the bar.

![Three steps: set the pod on the bar, wrap the strap under and up through the slot, pull tight and stick it down](docs/3d-model/images/fitting.jpg)

Inside are one circuit board and one battery cell, in a printed case.

![Exploded view: lid, circuit board with processor, motion sensor and USB-C socket, battery cell, case and rubber pads](docs/3d-model/images/exploded.jpg)

The circuit board, close up:

![The circuit board close up: USB-C socket, charger, motion sensor, regulator, memory, button, processor module and antenna](docs/3d-model/images/board.jpg)

The model fits the custom board described below. The first pod needs a taller case, which is not drawn yet. Sizes, STEP and STL files are in [docs/3d-model](docs/3d-model/README.md).

## Hardware

There are two versions. The first pod is made of ready-made boards, to test the idea. The custom board comes after it works.

| | First pod | Custom board |
|---|---|---|
| Purpose | Test the idea on a real bar | Smaller, once the first pod works |
| Processor | Seeed XIAO nRF52840 board | Raytac MDBT50Q-1MV2 (nRF52840) |
| Motion sensor | Adafruit 4692 (LSM6DSO32), 32 g | Bosch BMI270, 16 g |
| Sensor bus | I²C, 2 wires | SPI, 4 wires |
| Memory | 2 MB | 16 MB |
| Battery | 150 mAh, protected | 150 mAh, protected |
| State | Parts chosen, not ordered | Draft, 9 connections unrouted |

### How to read the diagrams

Each block is one part or step, and its colour shows what kind. Each line is a real link, named by its label. This one is a made-up example.

![Example diagram: a processor linked to a sensor and display by one shared bus, to a phone by radio, and to a regulator by a power line](docs/diagrams/00_how_to_read.svg)

### The first pod, part by part

Two ready-made boards, joined by a two-wire I²C bus and one interrupt wire that says when samples are waiting.

![First pod: the XIAO nRF52840 board linked to the motion sensor over I2C, a button, USB, the battery cell and the phone](docs/diagrams/02_first_pod.svg)

### Power in the first pod

USB charges the cell, and the switch cuts the cell off completely. The switch must be on to charge. The regulator turns the changing cell voltage into a steady 3.3 V.

**One wire here can break the board.** The ADC line measures the cell through a voltage divider that P0.14 completes. Firmware must hold it low from its first line.

![First pod power: USB feeds the charger and regulator, a slide switch isolates the cell, and 3.3 V feeds the processor and sensor](docs/diagrams/05_first_pod_power.svg)

### The custom board

Everything on one 20 × 33 mm board. The sensor moves to a faster SPI bus.

![Custom board: BMI270 sensor on SPI, flash on quad SPI, nRF52840 module, USB-C socket, charger and 3.0 V regulator](docs/diagrams/11_custom_board.svg)

### Power on the custom board

It adds two protections that the first pod lacks. Q1 blocks a battery connected backwards, and a temperature sensor lets both the charger and the processor stop charging a hot cell. The processor also measures the cell voltage, which is not drawn.

![Custom board power: USB and the protected cell feed the charger, which feeds one 3.0 V regulator for every chip](docs/diagrams/12_custom_board_power.svg)

### Inside each bus, wire by wire

A bus is a group of wires that act as one connection. Here each line is one wire.

![I2C uses two wires, SPI uses four wires and quad SPI uses six wires](docs/diagrams/03_inside_the_buses.svg)

### What an I²C message looks like

The message is a row of bits on the data wire, one per clock tick. The processor first sends a 7-bit address, then one bit that says “write”. The sensor pulls the data line low to say it heard.

![An I2C message in order: start, seven address bits, a write bit, then an acknowledge from the sensor](docs/diagrams/04_i2c_on_the_wires.svg)

## Software

### The path of a sample

The first pod reads 833 samples a second and averages them to 208. They go to memory, to the phone and to the live speed filter at the same time.

![Samples enter at 833 per second, are checked for clipping, averaged to 208 per second, then stored, sent and used for live speed](docs/diagrams/06_sample_path.svg)

### What the pod is doing

The pod is always in one of five states. It uploads sets only when no set is running.

![The five pod states, Sleep, Idle, Armed, In set and Charging, and the events that move between them](docs/diagrams/07_pod_states.svg)

### From motion to bar speed

Adding up acceleration gives speed, and adding up speed gives height. Small errors build up, so the filter corrects them each time the bar is at rest.

**Known limit:** in simulation, about 1 in 19 of the reps it shows is still off by more than 0.02 m/s with no warning.

![Gyro and accelerometer readings become bar speed and height, and a rest and hit detector corrects them](docs/diagrams/08_speed_from_motion.svg)

### One set, from start to finish

Time runs from left to right. Each rep result reaches the phone at the next rest.

![A set of three reps in order: each rep result goes to the phone at the next rest, and the stored set uploads at the end](docs/diagrams/09_one_set_in_time.svg)

### Inside the phone app

The quality check is the honesty switch. If a rep passes, the app shows its speed. If it fails, the rep is still counted, but marked as not trusted and shown with no number.

Effort uses three inputs: speed, the lifter's history, and the lifter's own call. In simulation, speed improves the estimate by only about 0.2 reps over the other two.

![A quality check decides whether a rep shows its speed or no number, and speed, history and the lifter’s own call feed the effort estimate](docs/diagrams/10_phone_app.svg)

## Status and next steps

| Part | State |
|---|---|
| Speed filter | Tested in simulation only, with a known fault rate |
| First pod | Parts chosen, not ordered |
| Custom board | Draft, 9 connections unrouted |
| Case and strap | 3D model, not printed |
| Phone app | Designed |

1. Reduce the filter's silent errors in simulation.
2. Build the first pod and record a still bar, then light lifts.
3. Compare its speed with a trusted reference.
4. Finish the custom board only if the first pod gives good readings.

## Files

- [docs/block-diagrams.md](docs/block-diagrams.md): every diagram with the full explanation.
- [docs/diagrams](docs/diagrams): each diagram as `.svg`, `.png` and an editable `.drawio` file.
- [docs/3d-model](docs/3d-model/README.md): the pod's 3D model, with STEP and STL files.
