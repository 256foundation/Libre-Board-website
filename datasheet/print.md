---
title: Libre Board Datasheet
description: The Libre Board Revision 3 datasheet on one page, for printing.
pageClass: ds ds-print
sidebar: false
aside: false
footer: false
editLink: false
lastUpdated: false
prev: false
next: false
search: false
head:
  - - meta
    - name: robots
      content: noindex
---

<script setup>
import { onMounted } from 'vue'
import { withBase } from 'vitepress'

// One page holds every chapter, so links between chapters become
// links inside this page. Links to the rest of the site become
// absolute, so they still work from the PDF. Then build the table
// of contents from the headings.
onMounted(() => {
  const root = document.querySelector('.ds-print .vp-doc')
  if (!root) return
  const site = 'https://libreboard.org'
  const prefix = withBase('/datasheet/')
  const chapter = {
    '': 'introduction', features: 'features', power: 'power',
    interfaces: 'interfaces', software: 'software',
    mechanical: 'mechanical', 'circuit-diagrams': 'circuit-diagrams',
    appendices: 'appendices'
  }
  for (const a of root.querySelectorAll('a[href]')) {
    const href = a.getAttribute('href')
    if (!href || href.startsWith('#') || /^[a-z]+:/i.test(href)) continue
    const url = new URL(href, location.href)
    const file = /\.[a-z0-9]+$/i.test(url.pathname)
    if (url.pathname.startsWith(prefix) && !file) {
      const page = url.pathname.slice(prefix.length).replace(/(\.html|\/)$/, '')
      const id = url.hash ? url.hash.slice(1) : chapter[page]
      if (id && document.getElementById(id)) {
        a.setAttribute('href', '#' + id)
        a.removeAttribute('target')
        continue
      }
    }
    const path = url.pathname.slice(withBase('/').length - 1)
    a.setAttribute('href', site + path + url.hash)
  }
  const toc = document.getElementById('ds-toc')
  if (!toc) return
  const heads = root.querySelectorAll('h1[id], h2[id]')
  let html = ''
  for (const h of heads) {
    if (h.closest('.ds-cover') || h.closest('#ds-toc-wrap')) continue
    const top = h.tagName === 'H1' || h.id === 'introduction'
    const text = h.textContent.replace(/​/g, '').trim()
    html += `<li class="${top ? 'ch' : 'sec'}"><a href="#${h.id}">${text}</a></li>`
  }
  toc.innerHTML = html
  document.documentElement.dataset.dsReady = '1'
})
</script>

<div class="ds-cover">
  <div class="ds-cover-rule"></div>
  <img class="ds-cover-board" :src="withBase('/datasheet/board-top.webp')" alt="">
  <div class="ds-cover-text">
    <p class="ds-cover-title">Libre Board</p>
    <p class="ds-cover-sub">An open source control board for Bitcoin miners.</p>
    <p class="ds-cover-rev">Datasheet · Hardware revision 3 · 6 December 2026 · Draft for review</p>
  </div>
  <div class="ds-cover-rule"></div>
  <p class="ds-cover-org">256 Foundation · libreboard.org</p>
</div>

<div class="ds-colophon">

## Colophon {#colophon}

Libre Board is a project of the [256 Foundation](https://256foundation.org).

The hardware design is licensed under CERN-OHL-S-2.0.

This document describes hardware revision 3, design repository
commit `0dbe8d1` on the `__HW_BRANCH__` branch. The current
version is at [libreboard.org/datasheet](https://libreboard.org/datasheet/).

Document release: 6 December 2026. Draft for review.

</div>

<div id="ds-toc-wrap">

## Table of contents {#toc}

<ul id="ds-toc"></ul>

</div>

<!--@include: ./index.md#body-->

<!--@include: ./features.md{5,}-->

<!--@include: ./power.md{5,}-->

<!--@include: ./interfaces.md{5,}-->

<!--@include: ./software.md{5,}-->

<!--@include: ./mechanical.md{5,}-->

<!--@include: ./circuit-diagrams.md{9,}-->

<!--@include: ./appendices.md{5,}-->
