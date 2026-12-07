---
title: Circuit Diagrams
pageClass: ds
---

<script setup>
import { withBase } from 'vitepress'
</script>

# 7. Circuit diagrams {#circuit-diagrams}

The schematic has four sheets. Click a sheet to open it at full
size. The same sheets are in one file as the
<a :href="withBase('/datasheet/libreboard-schematic.pdf')" target="_blank" rel="noopener">schematic PDF</a>.
The KiCad source is in the [design repository](__HW_TREE__).

<figure class="ds-fig ds-sheet">
  <a :href="withBase('/datasheet/schematic-1-top.svg')" target="_blank" rel="noopener"><img src="/datasheet/schematic-1-top.svg" alt="Schematic sheet 1: top level, power input, the two converters, fan controller, fan headers, and the flash port." loading="lazy"></a>
  <figcaption>Figure 6. Sheet 1, top level: DC input, the 5.2 V and 12 V converters, the fan controller and fan headers, and the flash port <code>J11</code>.</figcaption>
</figure>

<figure class="ds-fig ds-sheet">
  <a :href="withBase('/datasheet/schematic-2-highspeed.svg')" target="_blank" rel="noopener"><img src="/datasheet/schematic-2-highspeed.svg" alt="Schematic sheet 2: compute module high-speed connector, USB hub, hashboard ports, USB 3.0 port and mux, HDMI, and the MIPI connector." loading="lazy"></a>
  <figcaption>Figure 7. Sheet 2, CM5 high speed: module pins 101 to 200, the USB hub and hashboard ports, the USB 3.0 port and its mux, HDMI, and the camera and display connector.</figcaption>
</figure>

<figure class="ds-fig ds-sheet">
  <a :href="withBase('/datasheet/schematic-3-gpio.svg')" target="_blank" rel="noopener"><img src="/datasheet/schematic-3-gpio.svg" alt="Schematic sheet 3: compute module GPIO connector, Ethernet, HAT header, microSD, buttons, LEDs, I/O expander, and headers." loading="lazy"></a>
  <figcaption>Figure 8. Sheet 3, CM5 GPIO: module pins 1 to 100, Ethernet, the HAT header, microSD, buttons, LEDs, the I/O expander, Qwiic, and the configuration headers.</figcaption>
</figure>

<figure class="ds-fig ds-sheet">
  <a :href="withBase('/datasheet/schematic-4-m2.svg')" target="_blank" rel="noopener"><img src="/datasheet/schematic-4-m2.svg" alt="Schematic sheet 4: M.2 socket and its 3.3 V regulator." loading="lazy"></a>
  <figcaption>Figure 9. Sheet 4, M.2: the socket, its 3.3 V regulator, and the 32.768 kHz clock.</figcaption>
</figure>
