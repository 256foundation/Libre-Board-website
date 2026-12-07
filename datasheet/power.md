---
title: Power
pageClass: ds
---

# 3. Power {#power}

The board runs from one DC supply. Two buck-boost converters make
a 5.2 V rail and a 12 V rail from it. The compute module makes its
own 3.3 V and 1.8 V from the 5.2 V rail and shares them with the
board.

<figure class="ds-fig">
  <img src="/datasheet/power-tree.svg" alt="Power tree. The screw terminals feed two TPS552892 buck-boost converters. U14 makes 5.2 V for the compute module, the power switch for the four hashboard USB-C ports, the power switch for the USB 3.0 port, HDMI, the M.2 regulator, and the hub regulator. U4 makes 12 V for the four fan headers.">
  <figcaption>Figure 4. Power tree.</figcaption>
</figure>

## 3.1 DC input {#input}

The input is two Keystone 7790 screw terminals with M3 screws.
`J100` is positive and `J101` is ground. The silkscreen marks them
"+" and "−", with "12-24 VDC" between them.

| Parameter | Value | Notes |
| --- | --- | --- |
| Nominal input voltage | 12 V to 24 V DC | Silkscreen rating. |
| Turn-on threshold, input rising | 9.4 V | Design value, both converters. Set by `R6`/`R7` and `R18`/`R19` (301 kΩ, 45.3 kΩ). |
| Turn-off threshold, input falling | 7.9 V | Design value. |
| Input capacitor voltage rating | 50 V | `C20`, `C21`, `C22`, `C51`, `C52`, `C54`. |

::: warning No input protection
There is no fuse, no reverse-polarity protection, and no surge
clamp between the screw terminals and the converters. Check the
polarity before you apply power. Use a supply with current
limiting, or add a fuse in the positive lead.
:::

Both converters are buck-boost parts. Each rail stays in
regulation when the input is above or below its output voltage, so
the 12 V fan rail holds 12 V from a 12 V supply as well as from a
24 V supply.

## 3.2 5.2 V rail {#rail-5v}

`U14` is a TPS552892 buck-boost converter. It makes the `+5v` rail.
The output is set by `R53` (100 kΩ) and `R54` (30.1 kΩ) to 5.19 V.
The compute module accepts 4.75 V to 5.25 V on its 5 V input. The
set point is in the upper half of that range to allow for the drop
between the converter and the module under load.

The converter starts by itself when the input passes the turn-on
threshold. Its output voltage is fixed by the two resistors. It has
no connection to the I2C bus.

The rail feeds:

- the compute module, on pins 77, 79, 81, 83, 85, and 87
- the 5 V pins of the HAT header, `J8` pins 2 and 4
- the USB power switches `U6` and `U15`
- the HDMI 5 V switch `U12`
- the M.2 3.3 V regulator `U8`
- the hub 3.3 V regulator `U20`
- the compute module fan connector `J14`
- the status LED `U9` and its level shifter `U16`
- the 5 V supply of `U21`, the Type-C controller for `J15`

## 3.3 12 V rail {#rail-12v}

`U4` is a second TPS552892. It makes the `+12V` rail. The output is
set by `R55` (100 kΩ) and `R56` (11.0 kΩ) to 12.1 V. The rail
feeds pin 2 of the four fan headers `J51` to `J54` and nothing
else.

`U4` has no enable input from the compute module. The 12 V rail is
on whenever the input is above the turn-on threshold. It does not
follow the module's power state.

## 3.4 Rails made by the compute module {#rails-cm5}

The CM5 has two regulated outputs for the carrier board. Each can
supply 600 mA in total, 300 mA per pin.

| Rail | Net | Loads on the Libre Board |
| --- | --- | --- |
| 3.3&nbsp;V | `+3.3v` | `J8` pins 1 and 17, Qwiic `J16`, `J5` pin 22, fan controller `U10`, the microSD switch `U18`, the Ethernet jack LEDs, the 3.3 V supply of the mux `U21`, and the I2C and tachometer pull-ups. |
| 1.8&nbsp;V | `+1V8` | The 24 MHz hub oscillator `Y1`, and the enable input of the hub core regulator `U13`. |

A HAT, a Qwiic device, a camera or display, and a microSD card all
draw from the same 600 mA. Add their currents before you connect
several at once. The USB hub is not on this rail. It has its own
regulator.

The module's I/O voltage input, `GPIO_VREF`, is tied to 3.3 V. The
GPIO on the HAT header are 3.3 V signals.

## 3.5 Other rails on the board {#rails-other}

| Net | Source | Voltage | Enabled by | Feeds |
| --- | --- | --- | --- | --- |
| `HUB_3V3` | `U20` LP38693MP-3.3, linear, from `+5v` | 3.3&nbsp;V | Always on with `+5v` | Hub `U11` 3.3 V supply, hub core regulator `U13`, reset supervisor `U19`, I/O expander `U17`, power and activity LEDs. |
| `HUB_VDD` | `U13` TLV75712, linear, from `HUB_3V3` | 1.2&nbsp;V | `+1V8` from the module | Hub `U11` core. |
| `M2_3v3` | `U8` AP3441, buck, from `+5v` | 3.3&nbsp;V | `PCIE_PWR_EN` from the module | M.2 socket `J4`, the 32.768 kHz oscillator `U7`, the M.2 activity LED. |
| `USB2_VBUS` | `U6` AP22653 switch, from `+5v` | 5.2&nbsp;V | `VBUS_EN` from the module | VBUS of the four hashboard USB-C ports, `J1`, `J6`, `J10`, `J17`. |
| `USB3_VBUS` | `U15` AP22653 switch, from `+5v` | 5.2&nbsp;V | `VBUS_EN`, and a device attached to `J15` | VBUS of the USB 3.0 Type-C host port, `J15`. |
| `HDMI_5v` | `U12` RT9742 switch, from `+5v` | 5.2&nbsp;V | Always on with `+5v` | Pin 18 of the HDMI connector, `J22`. |
| `SD_PWR` | `U18` RT9742 switch, from `+3.3v` | 3.3&nbsp;V | `SD_PWR_ON` from the module | microSD socket `J7`. |

`HUB_3V3` is separate from the module's 3.3 V output for two
reasons. The hub does not load the module's 600 mA budget. And the
rail stays up while the module is shut down, so the red power LED
can show that state and the I/O expander keeps its outputs.

## 3.6 Current limits {#limits}

These limits come from the parts and the resistor values in the
schematic. The continuous output current of the two converters has
not been characterised. Their inductors, `L2` and `L3`, are rated
4.1 A.

| Output | Limit | Set by |
| --- | --- | --- |
| VBUS, hashboard USB-C ports `J1`, `J6`, `J10`, `J17` | About 1.7 A, shared by the four ports | `U6` with `R12` = 15 kΩ |
| VBUS, USB 3.0 Type-C host port `J15` | About 1.7 A | `U15` with `R46` = 15 kΩ |
| Current advertised on the CC pins of `J15` | 1.5 A | `U21`, `R59` |
| Current advertised on the hashboard ports | Default USB power | 56 kΩ pull-ups from CC to VBUS, `R34` to `R41` |
| HDMI 5 V | 500 mA switch | `U12` |
| microSD supply | 1 A switch | `U18` |
| 3.3 V from the module | 600 mA total | CM5 |
| 1.8 V from the module | 600 mA total | CM5 |

The four hashboard ports share one power switch. An overload on
one port turns off VBUS on all four.

## 3.7 Power-up sequence {#sequence}

1. The input rises above 9.4 V. `U14` and `U4` start. `+5v`,
   `+12V`, and `HUB_3V3` come up.
2. The compute module's power management starts from `+5v` and
   brings up `+3.3v` and `+1V8`.
3. `+1V8` enables the hub core regulator `U13`.
4. The supervisor `U19` watches the hub core rail. It holds the
   hub in reset until the core rail is above about 1.05 V, and for
   a delay after that. This gives the hub the reset timing its
   datasheet asks for.
5. The module drives `VBUS_EN` high. `U6` turns on VBUS for the
   hashboard ports. `U21` starts looking for a device on the USB
   3.0 port `J15`, and `U15` turns on VBUS there when one is
   attached.
6. The module drives `PCIE_PWR_EN` high and `U8` powers the M.2
   socket.

When the module shuts down, `+3.3v` and `+1V8` turn off. `+5v`,
`+12V`, and `HUB_3V3` stay on. The red power LED lights. Pressing
the power button starts the module again.

## 3.8 Test points {#test-points}

The test points are bare pads on the bottom side. Each has its
name in the bottom silkscreen.

| Ref. | Silkscreen | Net |
| --- | --- | --- |
| `TP2` | +12V | `+12V` |
| `TP6` | +5V | `+5v` |
| `TP8` | +3.3V | `+3.3v`, from the module |
| `TP3` | M2 +3.3V | `M2_3v3` |
| `TP4`, `TP5`, `TP7`, `TP9` | GND | Ground |
| `TP10`, `TP11` | I2C SDA1, I2C SCL1 | `ID_SD`, `ID_SC`. This is the bus with the fan controller and the I/O expander. Linux calls it `i2c-0`. |
| `TP12`, `TP13` | I2C +3.3V, I2C GND | Supply for a probe on that bus. |
| `TP14`, `TP15` | I2C SDA0, I2C SCL0 | `SDA0`, `SCL0`. This is the camera and display bus on `J5`. |
| `TP16`, `TP17` | I2C +3.3V, I2C GND | Supply for a probe on that bus. |
