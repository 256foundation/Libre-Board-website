---
title: Features
pageClass: ds
---

# 2. Features {#features}

- Carrier for a Raspberry Pi Compute Module 5, on two 100-pin
  board-to-board connectors
- 12–24 V DC input on two M3 screw terminals
- Two buck-boost converters on the board: 5.2 V for the module and
  the USB ports, 12 V for the fans
- 4 × USB Type-C, USB 2.0, on a TUSB4041 hub, for hashboards
- 1 × USB Type-C, USB 3.0 host, with an orientation mux
- 1 × USB Type-C, USB 2.0, for flashing the module (`rpiboot`)
- Gigabit Ethernet RJ45
- Wi-Fi and Bluetooth from the compute module, with a header to
  disable either radio
- 1 × full-size HDMI
- 1 × MIPI DSI/CSI-2 connector (22-pin, 0.5 mm pitch), for a
  display or a camera
- M.2 M key socket on PCIe ×1, for NVMe drives 2230 to 2280
- microSD card socket, for CM5 Lite modules
- Raspberry Pi 40-pin HAT header, with the HAT mounting holes
- Qwiic connector (I2C, 3.3 V)
- 4 × 12 V 4-pin PWM fan headers on an EMC2305 fan controller,
  with tachometer inputs
- 1 × 4-pin JST-SH fan connector for the compute module fan
- Addressable RGB status LED (SK6812)
- Power and activity LEDs, and an M.2 activity LED
- Power button, and a flash-mode button that disables eMMC boot
- Real-time clock backup on a 12 mm coin cell
- Configuration header for boot, EEPROM write-protect, and USB
  role
- 125 × 125 mm, six layers, with the same outline and corner
  holes as Ember One

## 2.1 Connector locations {#connector-locations}

<figure class="ds-fig">
  <img src="/datasheet/connector-map.svg" alt="Top view of the Libre Board Revision 3 with numbered callouts on every connector, button, and LED, and lettered callouts on the main integrated circuits.">
  <figcaption>Figure 2. Top side. Numbers mark connectors, buttons, and LEDs. Letters mark the main ICs.</figcaption>
</figure>

| No. | Ref. | Silkscreen | Function | Section |
| --- | --- | --- | --- | --- |
| 1 | `J100`, `J101` | 12-24 VDC, +, − | DC input, screw terminals | [3.1](/datasheet/power#input) |
| 2 | `J1`, `J6`, `J10`, `J17` | USB-C 2.0 to emberOne | Hashboard ports, USB 2.0, hub ports 1 to 4 | [4.2](/datasheet/interfaces#hashboard-usb) |
| 3 | `D1`, `D2` | Pwr, Act | Power LED (red), activity LED (green) | [4.17](/datasheet/interfaces#leds) |
| 4 | `U9` | Status | RGB status LED | [4.17](/datasheet/interfaces#leds) |
| 5 | `J11` | USB2 (flash) | USB 2.0 Type-C, `rpiboot` port | [4.4](/datasheet/interfaces#usb-flash) |
| 6 | `SW1` | Power Button | Power button | [4.15](/datasheet/interfaces#buttons) |
| 7 | `SW2` | disable eMMC Boot (flash mode) | Flash-mode button | [4.15](/datasheet/interfaces#buttons) |
| 8 | `J8` | Raspberry Pi HAT | 40-pin GPIO header | [4.10](/datasheet/interfaces#hat) |
| 9 | `J7` | SD card | microSD socket, CM5 Lite only | [4.9](/datasheet/interfaces#microsd) |
| 10 | `J2` | PWR_Button … eMMC Boot_dis | Configuration header, 2 × 7 | [4.16](/datasheet/interfaces#j2) |
| 11 | `J19` | UART0RXD, UART0TXD, GND | UART header, not fitted | [4.16](/datasheet/interfaces#j19) |
| 12 | `J16` | Qwiic | I2C connector, 3.3 V | [4.11](/datasheet/interfaces#qwiic) |
| 13 | `BT1` | CR1225 | RTC coin cell holder | [4.14](/datasheet/interfaces#rtc) |
| 14 | `J51`–`J54` | 12V FAN 1 2 3 4 | 12 V PWM fan headers | [4.12](/datasheet/interfaces#fans) |
| 15 | `J5` | CAM/DISP | MIPI DSI/CSI-2, 22-pin FPC | [4.7](/datasheet/interfaces#mipi) |
| 16 | `J22` | HDMI | HDMI Type A | [4.6](/datasheet/interfaces#hdmi) |
| 17 | `U3` | Ethernet | Gigabit Ethernet RJ45 | [4.5](/datasheet/interfaces#ethernet) |
| 18 | `J15` | USB3 | USB 3.0 Type-C host port | [4.3](/datasheet/interfaces#usb3) |
| 19 | `J4` | M.2 M Key | M.2 socket and standoff positions | [4.8](/datasheet/interfaces#m2) |
| 20 | `D3` | M2 Act LED | M.2 activity LED (green) | [4.17](/datasheet/interfaces#leds) |
| 21 | `Module1`, `Module2` | | Compute module connectors | [4.1](/datasheet/interfaces#cm5-connectors) |
| 22 | `J14` | CM5 FAN | Compute module fan, 5 V | [4.13](/datasheet/interfaces#cm5-fan) |
| 23 | `J3` | nBT_Dis GND nWireless_Dis | Radio disable header | [4.16](/datasheet/interfaces#j3) |

| Letter | Ref. | Part | Function |
| --- | --- | --- | --- |
| A | `U11` | TUSB4041I | 4-port USB 2.0 hub for the hashboard ports |
| B | `U14` | TPS552892 | Buck-boost converter, 5.2 V rail |
| C | `U4` | TPS552892 | Buck-boost converter, 12 V fan rail |
| D | `U17` | TCA9538 | I2C I/O expander: status LED gate, hub reset |
| E | `U10` | EMC2305 | I2C fan controller, four channels used |
| F | `U21` | HD3SS3220 | USB Type-C orientation mux and port controller for `J15` |

All parts are on the top side. The bottom side carries test points
and the Liberty artwork in silkscreen.

## 2.2 Block diagram {#block-diagram}

<figure class="ds-fig">
  <img src="/datasheet/block-diagram.svg" alt="Block diagram. The compute module is in the centre. USB, boot, and configuration connectors are on the left. Ethernet, HDMI, MIPI, M.2, the HAT header, Qwiic, and the module fan are on the right. The fan controller, the I/O expander, and the status LED are below.">
  <figcaption>Figure 3. Block diagram. Solid lines are data. Dashed lines are control signals from the I/O expander.</figcaption>
</figure>

The compute module carries the processor, the RAM, the storage,
the radios, the Ethernet PHY, and its own power management. The
Libre Board adds the power conversion, the connectors, a USB hub
for the hashboards, and a fan controller.

Three USB ports leave the module, and each one has its own job:

- The USB 2.0 pair of the module's second USB 3.0 port feeds the
  hub `U11`. The hub's four downstream ports are the hashboard
  connectors. The SuperSpeed pairs of that port are not used.
- The module's first USB 3.0 port goes through the mux `U21` to
  `J15`.
- The module's USB 2.0 OTG port goes to `J11`. This is the port
  `rpiboot` uses to write the eMMC.
