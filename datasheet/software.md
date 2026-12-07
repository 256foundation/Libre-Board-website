---
title: Control and Software
pageClass: ds
---

# 5. Control and software interface {#software}

The compute module runs Linux. Everything on the board is reached
through standard kernel interfaces: I2C, SPI, USB, PCIe, and the
module's own fan and RTC drivers. This chapter lists what is on
which bus.

The device names are those seen under Raspberry Pi OS on the
Revision 3 test bench. The bench test,
[`test/board-test/libreboard_test.py`](__HW_TREE__/test/board-test),
exercises each device and is a working example of every access
described here.

## 5.1 I2C buses {#i2c}

| Linux bus | Module pins | Where it goes | Devices on the board |
| --- | --- | --- | --- |
| `i2c-0` | `ID_SD`, `ID_SC` (GPIO0, GPIO1) | `J8` pins 27 and 28 | `U10` EMC2305 at 0x4D. `U17` TCA9538 at 0x70. A HAT ID EEPROM at 0x50, if a HAT has one. |
| `i2c-1` | GPIO2, GPIO3 | `J8` pins 3 and 5, Qwiic `J16` | None. The bus is free for HATs and Qwiic devices. |
| `i2c-10` | `SDA0`, `SCL0` | `J5` pins 21 and 20 | None. Used by the camera or display on `J5`. |

`ID_SD` and `ID_SC` have 10 kΩ pull-ups to 3.3 V on the board
(`R29`, `R30`). The bench configuration enables the buses with
`dtparam=i2c0=on` and `dtparam=i2c_arm=on` in `config.txt`.

## 5.2 I/O expander {#expander}

`U17` is a TCA9538 8-bit I/O expander at address 0x70 on `i2c-0`.
It adds two control outputs without taking GPIO away from the HAT
header.

| Port | Net | Function |
| --- | --- | --- |
| P0 | `U16` output enable | Gate for the status LED data. Low opens the gate. A 10 kΩ pull-up keeps it shut. |
| P1 to P6 | | Not connected. |
| P7 | `HUB_SW_RESETz` | Hub reset request. Low resets the USB hub. |

All ports are inputs after power-up, so both functions start in
their safe state. The expander is powered from `HUB_3V3`. It keeps
its settings while the module is shut down. Its interrupt output
is not connected.

## 5.3 Hub reset {#hub-reset}

The supervisor `U19` (TPS3808) drives the hub's reset pin. It
resets the hub at power-up by itself. P7 of the I/O expander is
wired to the supervisor's manual reset input, so software can
reset the hub and every device behind it.

To reset the hub:

1. Write 0 to bit 7 of the output register (0x01).
2. Write 0 to bit 7 of the configuration register (0x03). P7 now
   drives low.
3. Wait a few milliseconds.
4. Write 1 to bit 7 of the configuration register. P7 is an input
   again and the supervisor's pull-up releases the request.

The supervisor stretches the pulse to the length the hub needs.
The hub and its devices then enumerate again.

## 5.4 Status LED {#status-led}

`U9` is an SK6812 addressable LED on the left edge. Its data input
comes from GPIO10, the SPI0 MOSI pin, through the buffer `U16`
(SN74AHCT1G125). The buffer shifts the 3.3 V signal to 5 V and
works as a gate.

GPIO10 is also pin 19 of the HAT header. The gate keeps the two
uses apart. While the gate is shut the LED sees nothing, and a HAT
can use SPI0 freely. To change the LED colour:

1. Set P0 of the I/O expander low. The gate opens.
2. Send the LED data on SPI0 MOSI, with no chip select asserted.
   The bench test encodes each LED bit as one SPI byte at
   6.4 MHz.
3. Set P0 high. The gate shuts and the LED holds its colour.

The bench configuration enables SPI0 with `dtparam=spi=on`.

## 5.5 Fan controller {#fan-controller}

`U10` is an EMC2305 at address 0x4D on `i2c-0`. It has five PWM
outputs with tachometer inputs. Channels 1 to 4 go to the 12 V fan
headers `J51` to `J54`. Channel 5 is not used.

- Each channel has a PWM duty register and a tachometer reading.
  The EMC2305 datasheet has the register map.
- The controller can also hold a target speed by itself, in its
  closed-loop mode.
- The product ID register reads 0x34 and the manufacturer ID
  register reads 0x5D.
- The controller's alert output is not connected.

The fan on `J14` is separate. The module's own fan driver controls
it.

## 5.6 USB topology {#usb-topology}

| Controller (Linux) | Port on the board | Speed |
| --- | --- | --- |
| `1000480000.usb` (dwc2) | `J11`, the flash port | USB 2.0 |
| `1f00200000.usb` (xHCI) | `J15`, through the mux `U21` | USB 3.0, 5 Gb/s |
| `1f00300000.usb` (xHCI) | Hub `U11`, then `J1`, `J6`, `J10`, `J17` on hub ports 1 to 4 | USB 2.0, 480 Mb/s |

The hub is a TUSB4041I. It enumerates with vendor ID 0451 and
product ID 8142. A hashboard keeps the same hub port number for as
long as it stays in the same connector, so software can tell the
four positions apart.

To use `J11` as a host port, the bench configuration has
`dtoverlay=dwc2,dr_mode=host`.

## 5.7 Signals used by the board {#gpio-use}

The board keeps all 28 header GPIO free where it can. This table
lists every module signal the board itself uses.

| Signal | Used for |
| --- | --- |
| `ID_SD`, `ID_SC` | Fan controller and I/O expander. Shared with the HAT ID EEPROM. |
| GPIO2, GPIO3 | Qwiic connector. Shared with the HAT header. |
| GPIO10 | Status LED data, through the gate. Shared with the HAT header. |
| GPIO14, GPIO15 | UART header `J19`, not fitted. Shared with the HAT header. |
| `Fan_PWM`, `Fan_Tacho` | Compute module fan `J14`. |
| `VBUS_EN` | Turns on VBUS for all five USB host ports. |
| `PCIE_PWR_EN` | Turns on the M.2 3.3 V supply. |
| `SD_PWR_ON` | Turns on the microSD supply. |
| `CAM_GPIO0`, `CAM_GPIO1`, `SDA0`, `SCL0` | Camera and display connector `J5`. |
| `LED_nPWR`, `LED_nACT` | Power and activity LEDs. |
| `Ethernet_nLED2`, `Ethernet_nLED3` | Ethernet jack LEDs. |
| `PWR_BUT`, `nRPIBOOT` | Buttons `SW1` and `SW2`, and header `J2`. |
| `EEPROM_nWP`, `PMIC_ENABLE`, `USB_OTG_ID`, `SYNC_OUT` | Header `J2`. |
| `WL_nDisable`, `BT_nDisable` | Header `J3`. |
| `VBAT` | RTC cell `BT1`. |
