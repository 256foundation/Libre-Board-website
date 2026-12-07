---
title: Datasheet
pageClass: ds
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Libre Board Datasheet

<div class="ds-meta">

Hardware revision 3 · Document release 6 December 2026 · Draft for review

</div>

<div class="ds-web-only">

This is the datasheet for the Libre Board, the 256 Foundation's
open source mining control board. It describes the Revision 3
design as it is drawn in the
[design repository](__HW_TREE__). Every figure and table is taken
from those files.

<p class="ds-actions">
  <a class="ds-button" :href="withBase('/libreboard-datasheet-rev3.pdf')" target="_blank" rel="noopener">Download the PDF</a>
  <a class="ds-button alt" :href="withBase('/datasheet/print')">Read as one page</a>
  <a class="ds-button alt" :href="withBase('/datasheet/libreboard-schematic.pdf')" target="_blank" rel="noopener">Schematic PDF</a>
</p>

| Chapter | What it covers |
| --- | --- |
| [1. Introduction](#introduction) | What the board is, and how to read this document. |
| [2. Features](/datasheet/features) | Feature list, connector locations, block diagram. |
| [3. Power](/datasheet/power) | Input, the two converters, rails, limits, sequencing. |
| [4. Interfaces](/datasheet/interfaces) | Every connector, header, button, and LED, with pinouts. |
| [5. Control and software](/datasheet/software) | I2C devices, GPIO use, USB topology, fan and LED control. |
| [6. Mechanical](/datasheet/mechanical) | Outline, mounting holes, connector positions. |
| [7. Circuit diagrams](/datasheet/circuit-diagrams) | The four schematic sheets. |
| [Appendices](/datasheet/appendices) | Key parts, PCB data, design limits, revision history. |

</div>

<!-- #region body -->
## 1. Introduction {#introduction}

<figure class="ds-fig">
  <img src="/datasheet/board-angle.webp" alt="3D render of the Libre Board Revision 3 from the design files, top side, seen from the HDMI and Ethernet edge.">
  <figcaption>Figure 1. Libre Board Revision 3, rendered from the KiCad files.</figcaption>
</figure>

The Libre Board is a control board for a Bitcoin miner. A control
board is the computer inside a miner. It runs the mining firmware,
talks to the hashboards, drives the fans, and connects the machine
to the network.

The Libre Board is a carrier board for a compute module. It takes
12–24 V DC, makes the 5 V the module needs, and brings the module's
interfaces out to connectors. The Revision 3 design is drawn for
the Raspberry Pi Compute Module 5 (CM5), on the two standard
100-pin connectors. The module runs a full Linux system.

Four USB Type-C ports connect the hashboards. They are drawn for
[Ember One](https://emberone.org) hashboards, which present
themselves as USB devices. [Mujina](https://mujina.org) is the
mining firmware that runs on the module. Four 12 V fan headers, a
40-pin HAT header, a Qwiic connector, an M.2 socket, HDMI, a
camera and display connector, and Gigabit Ethernet cover the rest
of what a miner needs.

The board is two things at once. It is a reference design, with the
KiCad project, the bill of materials, and the fabrication files
published under CERN-OHL-S-2.0. It is also a board that runs as
built. Use the files as they are, or remove what you do not need
and change the outline.

### 1.1 How to read this document {#conventions}

- Reference designators such as `J15` and `U11` match the
  silkscreen and the schematic.
- Net names such as `HUB_3V3` are the names used in the schematic.
- Voltages and current limits are design values. They are
  calculated from the resistor values in the schematic and the
  part datasheets. They are not measured limits.
- "Top", "bottom", "left", and "right" describe the board as seen
  from the component side with the hashboard USB-C ports at the
  top edge, as in [Figure 2](/datasheet/features#connector-locations).
- Linux device names are the ones seen under Raspberry Pi OS on
  the Revision 3 test bench.

This document describes the design. The validation record for
Revision 3 is on
[Where Libre Board is today](/explanation/status).

### 1.2 Related documents {#related}

- [Raspberry Pi Compute Module 5 datasheet](https://datasheets.raspberrypi.com/cm5/cm5-datasheet.pdf),
  for the module's own pins, power, and boot behaviour.
- [Raspberry Pi Compute Module 5 IO Board datasheet](https://datasheets.raspberrypi.com/cm5/cm5io-datasheet.pdf).
  Several circuits on the Libre Board follow that reference design.
- [Design files](/reference/design-files), for where each file is
  in the repository.
- [Order from JLCPCB](/howto/order-from-jlcpcb), for the
  fabrication and assembly settings.
<!-- #endregion body -->
