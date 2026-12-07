#!/usr/bin/env node
// Print /datasheet/print from the built site to
// public/libreboard-datasheet-rev3.pdf with headless Chrome.
//
//   just pdf        (builds first, then runs this)
//
// Chrome is found on PATH or in the usual macOS location. Set CHROME
// to use another binary. No npm dependency is needed.
import { spawn, spawnSync } from 'node:child_process'
import { existsSync, statSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const out = resolve(root, 'public/libreboard-datasheet-rev3.pdf')
const port = process.env.PDF_PORT || '4179'
const base = process.env.DOCS_BASE || '/'
const url = `http://127.0.0.1:${port}${base}datasheet/print`

function findChrome() {
  const candidates = [
    process.env.CHROME,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'
  ].filter(Boolean)
  for (const c of candidates) {
    if (c.includes('/') ? existsSync(c) : spawnSync('which', [c]).status === 0) return c
  }
  console.error('No Chrome found. Set CHROME to a Chrome or Chromium binary.')
  process.exit(1)
}

if (!existsSync(resolve(root, '.vitepress/dist/datasheet/print.html'))) {
  console.error('Build the site first: just build')
  process.exit(1)
}

const server = spawn('npx', ['vitepress', 'preview', '--host', '127.0.0.1', '--port', port], {
  cwd: root, stdio: 'ignore'
})

async function waitForServer() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(url)
      if (r.ok) return
    } catch {}
    await new Promise((r) => setTimeout(r, 250))
  }
  throw new Error(`preview server did not answer at ${url}`)
}

let code = 0
try {
  await waitForServer()
  const r = spawnSync(findChrome(), [
    '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
    '--run-all-compositor-stages-before-draw', '--virtual-time-budget=15000',
    `--print-to-pdf=${out}`, url
  ], { stdio: ['ignore', 'ignore', 'inherit'] })
  if (r.status !== 0 || !existsSync(out)) throw new Error('Chrome did not write the PDF')
  console.log(`${out} (${Math.round(statSync(out).size / 1024)} kB)`)
} catch (e) {
  console.error(String(e.message || e))
  code = 1
} finally {
  server.kill()
}
process.exit(code)
