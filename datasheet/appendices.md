---
title: Appendices
pageClass: ds
---

# Appendices {#appendices}

## Appendix A: Key components {#key-components}

The full bill of materials, with manufacturer and distributor part
numbers, is in [`bom/`](__HW_TREE__/bom) in the design repository.
The assembled board has 188 placed parts on 90 BOM lines.

| Ref. | Part | Function |
| --- | --- | --- |
| `Module1`, `Module2` | Amphenol 10164227-1001A1RLF | Compute module connectors, 100 pins each |
| `U4`, `U14` | TI TPS552892 | Buck-boost converters, 12 V and 5.2 V |
| `L2`, `L3` | Bourns SRN8040-4R7Y, 4.7 µH | Converter inductors |
| `U11` | TI TUSB4041I | 4-port USB 2.0 hub |
| `Y1` | Epson SG-210STF, 24 MHz | Hub clock |
| `U13` | TI TLV75712 | Hub core regulator, 1.2 V |
| `U20` | TI LP38693MP-3.3 | Hub and housekeeping regulator, 3.3 V |
| `U19` | TI TPS3808G01 | Hub reset supervisor |
| `U21` | TI HD3SS3220 | USB Type-C mux and port controller for `J15` |
| `U6`, `U15` | Diodes AP22653 | USB VBUS switches with current limit |
| `U12`, `U18` | Richtek RT9742 | HDMI 5 V and microSD power switches |
| `U8` | Diodes AP3441 | M.2 3.3 V buck regulator |
| `U7` | Abracon ASEK, 32.768 kHz | M.2 `SUSCLK` oscillator |
| `U10` | Microchip EMC2305 | Fan controller |
| `U17` | TI TCA9538 | I/O expander |
| `U16` | TI SN74AHCT1G125 | Level shifter and gate for the status LED |
| `U9` | SK6812, side emitting | Status LED |
| `U5` | Diodes 74LVC1G07 | Buffer for the power LED |
| `U3` | LINK-PP LPJG0926HENL | RJ45 jack with magnetics |
| `J1`, `J6`, `J10`, `J17` | Molex 216989-0001 | USB Type-C, USB 2.0, vertical |
| `J15` | Molex 105450-0101 | USB Type-C, full featured |
| `J11` | GCT USB4105 | USB Type-C, USB 2.0 |
| `J22` | EDAC 690-019-298-412 | HDMI Type A |
| `J5` | Hirose FH12-22S-0.5SH | 22-pin FPC connector |
| `J4` | TE 1-2199119-5 | M.2 M key socket |
| `J7` | Molex 503398-1892 | microSD socket |
| `J51`–`J54` | Molex 47053-1000 | 4-pin fan headers |
| `J14`, `J16` | JST BM04B-SRSS-TB | CM5 fan and Qwiic connectors |
| `J100`, `J101` | Keystone 7790 | M3 screw terminals |
| `BT1` | Keystone 3000TR | 12 mm coin cell holder |

## Appendix B: PCB and fabrication data {#pcb-data}

[Order from JLCPCB](/howto/order-from-jlcpcb) has the order
settings. This table is the summary.

| Parameter | Value |
| --- | --- |
| Layers | 6: top, ground, power, signal, ground, bottom |
| Stackup | JLC06161H-3313 |
| Copper | 1 oz outer layers, 0.5 oz inner layers |
| Material | FR4 |
| Surface finish | ENIG on the first Revision 3 run |
| Controlled impedance | 90 Ω differential for USB 2.0, USB 3.0, and PCIe. 100 Ω differential for Ethernet, MIPI, and HDMI. |
| Vias | Epoxy filled and capped. Several vias sit in component pads. |
| Smallest track and gap | 0.1 mm and 0.1 mm |
| Smallest via | 0.45 mm pad, 0.2 mm hole |
| Assembly | Top side only. Surface-mount and through-hole. |
| Design tool | KiCad 10 |

The M.2 standoff nuts and the parts marked as not fitted (`U1`,
`U2`, `J19`) are not placed by the assembler.

## Appendix C: Design notes for Revision 3 {#design-notes}

Facts about the Revision 3 design that a builder or a designer of
a derived board should know. Each one follows from the schematic.

- **No input protection.** There is no fuse, reverse-polarity
  protection, or surge clamp on the DC input.
- **The 12 V fan rail cannot be switched off.** `U4` runs whenever
  the input is present.
- **The hashboard ports share one VBUS switch.** Power to a single
  port cannot be turned off or cycled. A software hub reset
  re-enumerates all four ports without removing VBUS.
- **The hashboard ports are USB 2.0.** The hub is a USB 2.0 part
  and the connectors have no SuperSpeed contacts.
- **`J11` has no VBUS.** It neither takes power nor supplies it.
- **One HDMI port and one MIPI port.** The module's second HDMI
  output and second MIPI port are not brought out.
- **No Power over Ethernet.**
- **The module's 3.3 V output is shared.** The HAT header, Qwiic,
  the camera and display connector, and the microSD card all draw
  from the same 600 mA.
- **The on-board I2C devices share the HAT ID pins.** Addresses
  0x4D and 0x70 on `ID_SD` and `ID_SC` are taken.
- **Hub downstream pair routing.** On the four hashboard ports the
  D+ and D− traces run on different layers.
  [Issue 27](__HW_REPO__/issues/27) in the design repository
  describes this and proposes a routing change for a later
  revision.

The validation record for Revision 3 is on
[Where Libre Board is today](/explanation/status).

## Appendix D: Hardware revision history {#hardware-history}

This datasheet covers Revision 3 only. The board's silkscreen
shows the revision next to the 256 Foundation mark.
[Revisions](/reference/revisions) says which branch holds which
revision.

Changes in Revision 3, compared with Revision 2:

- **Power.** The two converters are TPS552892 parts with outputs
  set by resistors. They start by themselves. The earlier parts
  needed their output voltage programmed over I2C before the
  module could boot. The turn-on threshold is 9.4 V, so a 12 V
  supply starts the board. The 5 V output capacitors and the
  capacitor ratings on the 12 V rail are corrected.
- **USB hub.** The hub has its own 3.3 V rail, a 1.2 V core
  regulator rated 1 A, a reset supervisor, a VBUS detect divider,
  and a clock at the correct level. The hashboard ports present
  host pull-ups on CC. Software can reset the hub through the I/O
  expander.
- **USB 3.0 port.** `J15` has a Type-C mux and port controller.
  SuperSpeed works in both plug orientations, the port advertises
  1.5 A, and VBUS turns on when a device attaches.
- **Ethernet.** The jack is specified as LINK-PP LPJG0926HENL. The
  surge protection arrays `U1` and `U2` are not fitted.
- **Status LED.** The LED gate is held shut by default. The I/O
  expander has fixed address straps.
- **Fan controller.** The unused fifth tachometer input has a
  pull-up.
- **Production.** The repository has JLCPCB order files, a
  sourcing report, and a bench test for assembled boards.

## Appendix E: Documentation release history {#doc-history}

| Date | Hardware | Change |
| --- | --- | --- |
| 6 December 2026 | Revision 3, commit `0dbe8d1` | First draft for review. |

## Appendix F: Licence and notice {#licence}

The Libre Board hardware design is licensed under
[CERN-OHL-S-2.0](__HW_TREE__/LICENSE). You may use, study, modify,
make, and distribute the design under the terms of that licence.

The 256 Foundation publishes the design. It does not manufacture
or sell boards. This document describes the design files. It is
provided as is, without warranty of any kind. Anyone who builds or
uses a board is responsible for checking that it is fit and safe
for their use, including compliance with the electrical safety and
radio rules that apply to them.

Raspberry Pi is a trademark of Raspberry Pi Ltd. Qwiic is a
trademark of SparkFun Electronics. STEMMA QT is a trademark of
Adafruit Industries. HDMI is a trademark of HDMI Licensing
Administrator, Inc. USB Type-C is a trademark of the USB
Implementers Forum.
