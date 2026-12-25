# Knurlink

Knurlink is a small pod that straps onto a barbell just inside the plates and talks to a phone app. It is designed to measure the speed of every rep, and to estimate reps in reserve and RPE from it.

**Status: design stage.** Nothing has been built or measured yet.

![The lifter moves the bar, the pod measures it and sends data over Bluetooth, and the phone app shows speed and effort to the lifter](docs/diagrams/01_system.svg)

## Documentation

- [Block diagrams](docs/block-diagrams.md): the hardware, the buses, the firmware and the app, one idea per diagram.
- [3D model](docs/3d-model/README.md): the Velcro strap pod, with pictures and printable files.

## Two hardware versions

| | First pod | Custom board |
|---|---|---|
| Purpose | Test the idea on a real bar | Smaller, once the first pod works |
| Processor | Seeed XIAO nRF52840 board | Raytac MDBT50Q-1MV2 (nRF52840) |
| Motion sensor | Adafruit 4692 (LSM6DSO32), 32 g | Bosch BMI270, 16 g |
| Sensor bus | I²C, 2 wires | SPI, 4 wires |
| Memory | 2 MB | 16 MB |
| State | Parts chosen, not ordered | Draft, 9 connections unrouted |
