# What Libre Board Is

Libre Board is the computer inside a Bitcoin miner, published as
open hardware. This page explains what that computer does, what
is on the board, and what the board is for.

## What is inside a miner

A miner has four kinds of parts.

- **Hashboards** carry the mining chips. They do the hashing and
  make the heat.
- **A power supply** turns mains power into the low-voltage DC the
  hashboards need.
- **Fans** move the heat out.
- **A control board** runs the machine.

The control board does not hash. It is a small computer. It runs
the mining firmware, which fetches work from a pool, hands that
work to the hashboards, and sends the results back. It reads the
temperatures, sets the fan speeds, and gives you a web page or an
API to manage the machine.

![The parts of a miner. The control board sits between the pool, the user, the room, and the hashboards and fans. On the right, the open project for each layer: Ember One, Libre Board, Mujina, Hydrapool.](/miner-anatomy.svg){.diagram}

## A computer with a miner's connectors

Any computer that can run the firmware and reach the hashboards
can do this job. A laptop can. What makes a board a control board
is the set of connectors a miner needs, in one place, fed from the
miner's own supply.

Libre Board is that set of connectors around a Linux computer:

| A miner needs | Libre Board has |
| --- | --- |
| A computer for the firmware | A Raspberry Pi Compute Module 5 on two 100-pin connectors |
| Power from the miner's supply | A 12–24 V DC input, with its own 5 V and 12 V converters |
| A link to each hashboard | Four USB Type-C ports |
| Fan control | Four 12 V PWM fan headers with speed feedback |
| A network | Gigabit Ethernet, and the module's Wi-Fi |
| A way to see what it is doing | A status LED, HDMI, and a display connector |
| Room for what comes next | A 40-pin HAT header, a Qwiic connector, an M.2 socket, a USB 3.0 port |

The compute module is a full computer with its own processor,
memory, and storage. It runs a normal Linux system. The mining
firmware is one program on that system, and it can run beside
other programs.

The [datasheet](/datasheet/) has every connector and every pin.

## Why this layer matters

In a closed miner the control board is where the limits are set.
It decides which firmware may run, which pool the machine may
use, and what the owner may see and change. The hashboards do
what the control board tells them.

An open control board removes those limits at the point where
they are made. You can read the schematic, log in to the system,
run your own software, and change the hardware.
[Why Libre Board](/explanation/why-libre-board) has the longer
argument.

## What it is for

**Building a miner from open parts.**
[Ember One](https://emberone.org) hashboards plug into the USB-C
ports. [Mujina](https://mujina.org) is the firmware. Libre Board
has the same outline and mounting holes as Ember One, so the
boards stack.

**Doing more than mining on the same machine.** The board is a
Linux computer with an M.2 socket for a solid-state drive. A
Bitcoin node or a local pool such as
[Hydrapool](https://hydrapool.org) can run on it, next to the
firmware. That work is on the
[design goals](/explanation/design-goals) page.

**Putting the heat to use.** A miner that heats a room or a water
tank needs inputs a normal miner does not have: a thermostat, a
temperature probe, a relay. The HAT header and the Qwiic connector
are there for those. The firmware runs on the same computer that
reads them.

**Learning and development.** With the files, the firmware source,
and an open hashboard, every layer of a miner can be read and
changed. Libre Board has been used this way in public demos, some
with a small Bitaxe as the hashing device.

**Starting your own board.** Libre Board is a reference design. It
has more on it than most products need. It is easier to delete a
connector from a working design than to add one. Take the KiCad
files, remove the HDMI port or the M.2 socket, change the outline,
and build that.

## What it is not

- **It is not a miner by itself.** It has no mining chips. It
  needs hashboards.
- **It is not a product you can buy from the Foundation.** The 256
  Foundation publishes the design and does not sell boards.
  [Order from JLCPCB](/howto/order-from-jlcpcb) describes how to
  have boards made.
- **It is not a drop-in replacement for the control board in a
  commercial miner.** Its hashboard ports are USB-C. Other
  hashboards need an adapter from USB-C to their own connector.
- **It is not required for Mujina or Ember One.** Mujina runs on
  other Linux computers too, and an Ember One works from any USB
  host. Libre Board is the board that puts everything a
  standalone miner needs in one place.
- **It does not power the hashboards.** Each hashboard takes its
  own DC supply. Libre Board carries data to it over USB.

## Where it sits in the open stack

| Layer | Project |
| --- | --- |
| Hashboard | [Ember One](https://emberone.org) |
| Control board | Libre Board |
| Firmware | [Mujina](https://mujina.org) |
| Pool | [Hydrapool](https://hydrapool.org) |

The four are separate projects of the
[256 Foundation](https://256foundation.org). Each one works
without the others. Together they make a miner with no closed
layer.

## See also

- [Questions and answers](/explanation/questions)
- [Why Libre Board](/explanation/why-libre-board)
- [Datasheet](/datasheet/)
- [Where Libre Board is today](/explanation/status)
