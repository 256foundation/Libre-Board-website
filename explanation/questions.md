# Questions and Answers

Short answers to the questions that come up most about Libre
Board. [What Libre Board is](/explanation/what-is-libre-board) is
the longer introduction.

## What is a control board?

It is the computer inside a miner. It runs the mining firmware,
talks to the hashboards, drives the fans, and connects the machine
to the network. "Control board" is the mining industry's name for
what other products call a controller or a mainboard.

## Is mining firmware a special kind of software?

No. On Libre Board the firmware is a program that runs on Linux,
like any other. [Mujina](https://mujina.org) can be built and run
on a desktop computer too. The board is called a control board
because of its connectors, not because of its software.

## Do I need a Libre Board to run Mujina or an Ember One?

No. Mujina runs on other Linux computers, and an Ember One
connects to any USB host. Libre Board is for a miner that stands
by itself: one board with the power input, the hashboard ports,
the fan headers, and the network.

## How many hashboards can one board run?

There are four hashboard ports. They are ordinary USB 2.0 host
ports, so a USB hub adds more. How many hashboards one board can
serve in practice has not been measured.

## Does the board power the hashboards?

No. Each hashboard takes its own DC supply. The USB-C ports carry
data, and a small amount of 5 V shared between the four ports. See
[Power](/datasheet/power#limits) in the datasheet.

## What power supply does it need?

12 to 24 V DC on the two screw terminals. The board makes its own
5 V and 12 V from that. The input has no reverse-polarity
protection, so check the polarity. See
[DC input](/datasheet/power#input).

## Which compute module does it take?

The Revision 3 design is drawn for the Raspberry Pi Compute Module
5, in any of its variants. The two 100-pin connectors are a
footprint other module makers use too. Trying other modules is a
[design goal](/explanation/design-goals). None has been tested on
this board.

## Can it run hashboards from an Antminer or a Whatsminer?

Not directly. Those hashboards have their own connectors and
signals. Libre Board speaks USB. Another hashboard needs an
adapter between a USB-C port and that hashboard's data connector.
See [Hashboards](/reference/specifications#hashboards).

## Can it run a Bitcoin node?

The board is a Linux computer with an M.2 socket for an NVMe
drive, so a node can run on it beside the firmware. A written
procedure is on the [design goals](/explanation/design-goals)
page. It does not exist yet.

## How is it different from a Bitaxe?

A Bitaxe is a complete small miner. Its mining chip, its power
stage, and a microcontroller are on one board. Libre Board has no
mining chip. It is the control board for larger machines, and it
runs Linux. In demos a Bitaxe has been connected to a Libre Board
as the hashing device.

## How is it different from the Raspberry Pi CM5 IO Board?

Both are carrier boards for the CM5, and parts of the Libre Board
follow the IO Board's reference circuits. The IO Board is a
general development board powered from 5 V USB-C. Libre Board is
built for a miner:

- It takes 12–24 V DC and makes 5 V itself.
- It has four USB-C ports on a hub for hashboards.
- It has a fan controller and four 12 V fan headers.
- It has a Qwiic connector and a software-controlled status LED.
- It has the outline and mounting holes of an Ember One.

It leaves out the IO Board's second HDMI port, second camera and
display connector, USB Type-A ports, and Power over Ethernet
header.

## Where can I buy one?

The 256 Foundation publishes the design and does not sell boards.
You can have boards made from the published files.
[Order from JLCPCB](/howto/order-from-jlcpcb) describes the order.

## Can I change the design?

Yes. The hardware is licensed
[CERN-OHL-S-2.0](__HW_TREE__/LICENSE). You may modify it and build
your version. If you distribute a modified design or boards made
from it, the licence asks you to publish your design files under
the same licence.

## Which revision should I build?

Revision 3. It is on the `__HW_BRANCH__` branch of the design
repository. [Revisions](/reference/revisions) explains the
branches, and [Where Libre Board is today](/explanation/status)
has the test record.

## See also

- [What Libre Board is](/explanation/what-is-libre-board)
- [Datasheet](/datasheet/)
- [Community](/community)
