---
title: Mechanical
pageClass: ds
---

# 6. Mechanical {#mechanical}

<figure class="ds-fig">
  <img src="/datasheet/mechanical.svg" alt="Mechanical drawing of the Libre Board Revision 3, top side. The board is 125 by 125 mm. Corner mounting holes are on a 116 by 97 mm pattern. HAT mounting holes are on a 58 by 49 mm pattern. Connector centre lines are dimensioned from the top-left corner.">
  <figcaption>Figure 5. Mechanical drawing, top side. Dimensions in mm.</figcaption>
</figure>

| Parameter | Value |
| --- | --- |
| Outline | 125.00 × 125.00 mm, corner radius 2.56 mm |
| Thickness | 1.6 mm nominal. The fabricated stackup measures about 1.54 mm. |
| Layers | 6 |
| Component side | Top only |

The outline and the four corner holes match the
[Ember One](https://emberone.org) hashboard, so the two boards
stack on the same standoffs.

## 6.1 Mounting holes {#mounting-holes}

All positions are hole centres, measured from the top-left corner
of the board as shown in Figure 5. X runs to the right. Y runs
down.

| Holes | Diameter | Positions (X, Y) | Pattern |
| --- | --- | --- | --- |
| Board mounting, 4 × | 2.7 mm, for M2.5 | (4.52, 23.30), (120.52, 23.30), (4.52, 120.30), (120.52, 120.30) | 116.00 × 97.00 mm |
| HAT mounting, 4 × | 2.7 mm, for M2.5 | (11.21, 21.77), (69.21, 21.77), (11.21, 70.77), (69.21, 70.77) | 58.00 × 49.00 mm |
| M.2 standoff, 4 × | Sized for an M2 surface-mount nut | Y = 86.00. X = 89.22 (2230), 77.22 (2242), 59.22 (2260), 39.22 (2280) | |

## 6.2 Connector positions {#connector-positions}

Centre lines of the connectors a case has to clear, measured from
the top-left corner. Figures are rounded to 0.1 mm. Take exact
positions from the KiCad board file.

| Edge | Ref. | Connector | Centre | Overhang past the board edge |
| --- | --- | --- | --- | --- |
| Top | `J1`, `J6`, `J10`, `J17` | Hashboard USB-C, vertical | X = 7.7, 16.2, 25.2, 33.7 | None. The plug enters from above. |
| Top | `J100`, `J101` | Screw terminals | X = 49.0, 69.5 | The courtyard reaches 3.5 mm past the edge. |
| Left | `J11` | USB-C, flash | Y = 33.8 | 1.3 mm |
| Left | `SW1`, `SW2` | Buttons | Y = 45.7, 56.7 | The button caps reach past the edge. |
| Left | `J7` | microSD | Y = 83.8 | None |
| Bottom | `J5` | CAM/DISP | X = 39.0 | None |
| Bottom | `J22` | HDMI | X = 60.3 | 0.7 mm |
| Bottom | `U3` | Ethernet | X = 94.6 | 2.1 mm |
| Bottom | `J15` | USB-C, USB 3.0 | X = 111.9 | 0.5 mm |
| Right | `J4` | M.2 socket | Y = 86.0 | None. The card lies over the board. |
| Right | `J14` | CM5 fan | Y = 12.0 | None |

The overhang figures are the footprint courtyards. The connector
bodies themselves are slightly smaller.

A HAT covers the area between the four HAT holes. The USB hub and
both converters sit under it. Use standoffs of the usual HAT
height or taller, and check the clearance to the capacitors next
to the converters.

::: tip Design files
For a case design, use the 3D model. KiCad exports a STEP file of
the board with its components from
[`libreboard.kicad_pcb`](__HW_TREE__/libreboard.kicad_pcb).
:::
