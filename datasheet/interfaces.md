---
title: Interfaces
pageClass: ds
---

# 4. Interfaces {#interfaces}

## 4.1 Compute module connectors {#cm5-connectors}

`Module1` and `Module2` are two 100-pin, 0.4 mm pitch
board-to-board connectors (Amphenol 10164227-1001A1RLF). `Module1`
carries module pins 1 to 100. `Module2` carries pins 101 to 200.
The footprint and the pin assignment are those of the Raspberry Pi
Compute Module 5. Four holes around the connectors take the
module's standoffs.

Any CM5 variant fits: with or without eMMC, with or without
wireless, any RAM size. A CM5 Lite has no eMMC and boots from the
microSD socket `J7` or from an NVMe drive.

These module interfaces are not brought out on the Libre Board:

- the second HDMI port (HDMI1)
- the second MIPI port (DPHY1)
- the SuperSpeed pairs of the module's second USB 3.0 port
- the Ethernet centre taps for Power over Ethernet

## 4.2 Hashboard USB-C ports {#hashboard-usb}

`J1`, `J6`, `J10`, and `J17` are vertical USB Type-C receptacles
along the top edge. The silkscreen reads "USB-C 2.0 to emberOne".
They are the four downstream ports of the USB 2.0 hub `U11`
(TUSB4041I). The hub's upstream port is the USB 2.0 pair of the
module's second USB 3.0 port.

| Connector | Hub port |
| --- | --- |
| `J1` | 1 |
| `J6` | 2 |
| `J10` | 3 |
| `J17` | 4 |

| Type-C pin | Connection |
| --- | --- |
| VBUS (A4, A9, B4, B9) | `USB2_VBUS`, 5.2 V through the shared switch `U6` |
| D+ (A6, B6), D− (A7, B7) | Hub downstream port. Both orientations are tied together on the board. |
| CC1, CC2 | 56 kΩ pull-up to VBUS on each pin. The port presents itself as a host that offers default USB power. |
| TX, RX, SBU | Not present. The connector is a USB 2.0 part. |
| GND, shell | Ground |

The ports work as USB 2.0 host ports at up to 480 Mb/s. A cable
can be plugged in either way up. The four ports share one VBUS
switch with a limit of about 1.7 A. See
[Current limits](/datasheet/power#limits). VBUS is on while the
module asserts `VBUS_EN`.

The hub is held in reset at power-up by the supervisor `U19`.
Software can reset the hub again at any time through the I/O
expander. See [Hub reset](/datasheet/software#hub-reset).

Ember One hashboards connect here. Any USB 2.0 device works on
these ports, including a further hub.

## 4.3 USB 3.0 Type-C port {#usb3}

`J15`, silkscreen "USB3", is a full-featured USB Type-C receptacle
on the bottom edge. It carries the module's first USB 3.0 port at
up to 5 Gb/s, with the matching USB 2.0 pair.

`U21` (HD3SS3220) is a Type-C port controller with a SuperSpeed
mux. It reads the CC pins, works out which way up the plug is, and
routes the module's single SuperSpeed lane to the correct pair of
connector pins. SuperSpeed works in both plug orientations.

The port is a host port only. `U21` is strapped as a downstream
facing port and advertises 1.5 A on CC. VBUS comes from the switch
`U15`, with a limit of about 1.7 A. VBUS turns on when the module
asserts `VBUS_EN` and `U21` reports an attached device.

## 4.4 USB 2.0 flash port {#usb-flash}

`J11`, silkscreen "USB2 (flash)", is a USB 2.0 Type-C receptacle
on the left edge. It carries the module's USB 2.0 OTG port. Its CC
pins go to the module's `CC1` and `CC2` pins.

The main use is writing the module's eMMC with `rpiboot`:

1. Hold `SW2`, or fit a jumper on `J2` pins 1 and 2.
2. Apply power to the screw terminals.
3. Connect `J11` to the computer that runs `rpiboot`.

::: warning J11 has no VBUS
The VBUS pins of `J11` are not connected. The board cannot be
powered through `J11`, and the port does not power a device. Power
the board from the screw terminals. A device plugged into `J11`
must have its own supply.
:::

To use the port as a host port, fit a jumper on `J2` pins 9 and 10
(`USB_OTG`) and enable the controller in the operating system. See
the Compute Module 5 datasheet.

## 4.5 Ethernet {#ethernet}

`U3` is an RJ45 jack with integrated magnetics (LINK-PP
LPJG0926HENL, or the pin-compatible Taoglas TMJG4926HENL). The four
pairs go straight to the module's Gigabit Ethernet PHY. The port
supports 10, 100, and 1000 Mb/s.

| Jack LED | Driven by | Meaning |
| --- | --- | --- |
| Green | `Ethernet_nLED2` | On for a 100 Mb/s or 1 Gb/s link |
| Yellow | `Ethernet_nLED3` | Activity |

Power over Ethernet is not supported. The centre taps of the jack
are not connected. The footprints `U1` and `U2` next to the jack
are for the surge protection arrays of the Raspberry Pi reference
design. They are not fitted.

The PHY's IEEE 1588 `SYNC_OUT` signal is on `J2` pin 6.

## 4.6 HDMI {#hdmi}

`J22` is a full-size HDMI Type A receptacle on the bottom edge. It
carries the module's HDMI0 output. The TMDS pairs, DDC, CEC, and
hot-plug detect go straight to the module. Pin 18 gets 5 V through
the current-limited switch `U12`.

## 4.7 Camera and display connector {#mipi}

`J5`, silkscreen "CAM/DISP", is a 22-pin, 0.5 mm pitch FPC
connector on the bottom edge. It carries the module's first MIPI
port (`MIPI0`), four data lanes. The port works as DSI for a
display or as CSI-2 for a camera. The pinout is the one used on
the Raspberry Pi 5 and the Compute Module 5 IO Board, so the
standard 22-pin cables fit.

| Pin | Signal | Pin | Signal |
| --- | --- | --- | --- |
| 1 | GND | 12 | D2_P |
| 2 | D0_N | 13 | GND |
| 3 | D0_P | 14 | D3_N |
| 4 | GND | 15 | D3_P |
| 5 | D1_N | 16 | GND |
| 6 | D1_P | 17 | `CAM_GPIO0` |
| 7 | GND | 18 | `CAM_GPIO1` |
| 8 | CLK_N | 19 | GND |
| 9 | CLK_P | 20 | `SCL0` |
| 10 | GND | 21 | `SDA0` |
| 11 | D2_N | 22 | 3.3 V |

The I2C pins are the module's `SCL0` and `SDA0`. No jumper is
needed. The 3.3 V on pin 22 comes from the module's 3.3 V output.

## 4.8 M.2 socket {#m2}

`J4` is an M.2 M key socket on the right edge. It carries one PCIe
lane from the module, with the reference clock, `PERST#`,
`CLKREQ#`, and `PEWAKE#`. It is meant for NVMe drives.

- Card lengths 2230, 2242, 2260, and 2280 fit. Each length has a
  standoff position marked in the silkscreen.
- The standoffs are M2 surface-mount nuts. The assembler does not
  place them. Solder a nut at the position your card needs.
- 3.3 V for the card comes from the buck regulator `U8`. The module
  turns it on with `PCIE_PWR_EN`.
- `U7` supplies the 32.768 kHz `SUSCLK`.
- The card's LED output drives the green LED `D3`.

The link runs at PCIe Gen 2 (5 GT/s) by default. The Compute
Module 5 documentation describes Gen 3 as possible and not
supported.

## 4.9 microSD socket {#microsd}

`J7` is a push-push microSD socket on the left edge.

::: warning CM5 Lite only
The socket is wired to the module's SD interface. A module with
eMMC uses that interface for the eMMC, and a card in the socket
does nothing. The silkscreen says "SD card only used for CM5
modules without eMMC".
:::

Card power is switched by `U18` from the module's 3.3 V output.
The card-detect contacts are not connected.

## 4.10 HAT header {#hat}

`J8` is the Raspberry Pi 40-pin GPIO header. The four HAT mounting
holes are at the standard 58 × 49 mm spacing. See
[Mechanical](/datasheet/mechanical).

| Function | Pin | Pin | Function |
| --- | --- | --- | --- |
| 3.3 V | 1 | 2 | 5 V |
| GPIO2 (SDA1) | 3 | 4 | 5 V |
| GPIO3 (SCL1) | 5 | 6 | GND |
| GPIO4 | 7 | 8 | GPIO14 (TXD0) |
| GND | 9 | 10 | GPIO15 (RXD0) |
| GPIO17 | 11 | 12 | GPIO18 |
| GPIO27 | 13 | 14 | GND |
| GPIO22 | 15 | 16 | GPIO23 |
| 3.3 V | 17 | 18 | GPIO24 |
| GPIO10 (MOSI) | 19 | 20 | GND |
| GPIO9 (MISO) | 21 | 22 | GPIO25 |
| GPIO11 (SCLK) | 23 | 24 | GPIO8 (CE0) |
| GND | 25 | 26 | GPIO7 (CE1) |
| `ID_SD` | 27 | 28 | `ID_SC` |
| GPIO5 | 29 | 30 | GND |
| GPIO6 | 31 | 32 | GPIO12 |
| GPIO13 | 33 | 34 | GND |
| GPIO19 | 35 | 36 | GPIO16 |
| GPIO26 | 37 | 38 | GPIO20 |
| GND | 39 | 40 | GPIO21 |

All 28 GPIO go to the header. The board shares four of them with
its own circuits. A HAT can still use them, with these limits:

| Pins | Shared with | What to know |
| --- | --- | --- |
| 3, 5 (GPIO2, GPIO3) | Qwiic connector `J16` | One I2C bus. Addresses must not clash. |
| 27, 28 (`ID_SD`, `ID_SC`) | Fan controller `U10` at 0x4D, I/O expander `U17` at 0x70 | A HAT ID EEPROM at 0x50 is fine. Do not put another device at 0x4D or 0x70 on these pins. |
| 19 (GPIO10) | Status LED `U9`, through the gated buffer `U16` | The LED only sees GPIO10 while software opens the gate. SPI traffic to a HAT does not reach the LED. |
| 8, 10 (GPIO14, GPIO15) | UART header `J19`, not fitted | No conflict unless `J19` is fitted and used. |

The 5 V pins are connected to the board's 5.2 V rail. The 3.3 V
pins are connected to the module's 3.3 V output and count against
its 600 mA limit. Powering the board through the header's 5 V pins
has not been tested.

## 4.11 Qwiic connector {#qwiic}

`J16` is a 4-pin JST-SH connector (1 mm pitch) wired to the
SparkFun Qwiic and Adafruit STEMMA QT convention. It is the I2C
bus on GPIO2 and GPIO3, at 3.3 V. Linux calls this bus `i2c-1`.

| Pin | Signal |
| --- | --- |
| 1 | GND |
| 2 | 3.3 V |
| 3 | SDA (GPIO2) |
| 4 | SCL (GPIO3) |

## 4.12 12 V fan headers {#fans}

`J51` to `J54` are standard 4-pin PWM fan headers (Molex
47053-1000). The silkscreen numbers them 1 to 4.

| Pin | Signal |
| --- | --- |
| 1 | GND |
| 2 | +12 V |
| 3 | Tachometer, pulled up to 3.3 V through 10 kΩ |
| 4 | PWM |

Each header is one channel of the fan controller `U10` (EMC2305):
header 1 is PWM1 and TACH1, and so on. The fifth channel of the
controller is not used. Software sets the PWM duty and reads the
fan speed over I2C. See
[Fan controller](/datasheet/software#fan-controller).

The 12 V on pin 2 is always on while the board is powered. Speed
control needs a 4-pin fan. A 3-pin fan runs at full speed.

## 4.13 Compute module fan connector {#cm5-fan}

`J14`, silkscreen "CM5 FAN", is a 4-pin JST-SH connector with the
same pinout as the fan connector on the Raspberry Pi 5. Fans made
for the Raspberry Pi 5 fit. The module drives it directly, and
Raspberry Pi OS controls it from the processor temperature.

| Pin | Signal |
| --- | --- |
| 1 | 5 V |
| 2 | PWM (`Fan_PWM`) |
| 3 | GND |
| 4 | Tachometer (`Fan_Tacho`) |

## 4.14 Real-time clock battery {#rtc}

`BT1` is a holder for a 12 mm lithium coin cell: CR1216, CR1220,
or CR1225. It feeds the module's `VBAT` pin and keeps the
real-time clock running while the board has no power. The board
works without a cell. The clock is then set from the network after
boot.

Use a primary (non-rechargeable) cell only if RTC charging is left
off in the module's settings. It is off by default.

## 4.15 Buttons {#buttons}

Both buttons are right-angle tactile switches on the left edge.

| Ref. | Silkscreen | Signal | Function |
| --- | --- | --- | --- |
| `SW1` | Power Button | `PWR_BUT` | Works like the button on a Raspberry Pi 5. A short press starts a module that is shut down. A press while running asks the operating system to shut down. A long press forces power off. |
| `SW2` | disable eMMC Boot (flash mode) | `nRPIBOOT` | Hold while power is applied. The module skips the eMMC and waits for `rpiboot` on `J11`. |

## 4.16 Headers and jumpers {#headers}

### J2, configuration header {#j2}

`J2` is a 2 × 7 pin header, 2.54 mm pitch. The odd pins are all
ground. A jumper across a pair pulls that signal low.

| Pins | Signal | Silkscreen | Fit a jumper to |
| --- | --- | --- | --- |
| 1–2 | `nRPIBOOT` | eMMC Boot_dis | Force USB boot (`rpiboot`). Same as holding `SW2`. |
| 3–4 | `EEPROM_nWP` | EEPROM write_dis | Write-protect the module's boot EEPROM. |
| 5–6 | `SYNC_OUT` | | No jumper. Pin 6 is the IEEE 1588 timing output of the Ethernet PHY. |
| 7–8 | | | No jumper. Pin 8 is not connected. |
| 9–10 | `USB_OTG_ID` | USB_OTG | Make the USB 2.0 port on `J11` a host port. |
| 11–12 | `PMIC_ENABLE` | PMIC_Enable | Hold the module powered off. |
| 13–14 | `PWR_BUT` | PWR_Button | No jumper. Connect an external power button here. |

### J3, radio disable {#j3}

`J3` is a 1 × 3 pin header at the top right corner.

| Pin | Signal | Jumper |
| --- | --- | --- |
| 1 | `WL_nDisable` | 1–2 disables Wi-Fi |
| 2 | GND | |
| 3 | `BT_nDisable` | 2–3 disables Bluetooth |

### J19, UART header (not fitted) {#j19}

`J19` is a 1 × 3 footprint for a debug UART. No header is fitted.
The same signals are on `J8` pins 8 and 10.

| Pin | Signal |
| --- | --- |
| 1 | GND |
| 2 | GPIO14, `TXD0`, output from the module |
| 3 | GPIO15, `RXD0`, input to the module |

## 4.17 LEDs {#leds}

| Ref. | Silkscreen | Colour | Function |
| --- | --- | --- | --- |
| `D1` | Pwr | Red | The module's `LED_nPWR` signal. Works like the red LED on a Raspberry Pi 5. It is lit while the module is shut down with power present. |
| `D2` | Act | Green | The module's `LED_nACT` signal. Works like the green LED on a Raspberry Pi 5. It flashes on storage activity and shows boot error patterns. |
| `D3` | M2 Act LED | Green | Activity of the M.2 card. |
| `U9` | Status | RGB | SK6812 addressable LED for software. See [Status LED](/datasheet/software#status-led). |
| `U3` | | Green, yellow | Ethernet link speed and activity. See [Ethernet](#ethernet). |
