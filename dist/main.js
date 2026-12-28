// The browser's half of the bargain: read a file, save a file. Everything else is Blood.
import { start, fail } from './vendor/host.js'
import { CELL, scenePainter } from './scene.js'

const OPEN = 1, SAVE = 2, SAY = 3
const $ = id => document.getElementById(id)
const encoder = new TextEncoder(), decoder = new TextDecoder()
const picker = $('file'), drop = $('drop')
const paintScene = scenePainter($('scene'))
let ui, send

/** Runs `use` with the address of a temporary copy of `bytes` in Blood's memory. */
function lend(bytes, use) {
  const { exports: e, alloc } = ui
  const room = Math.max(bytes.length, 1), at = alloc(room)
  try {
    new Uint8Array(e.memory.buffer, at, bytes.length).set(bytes)
    return use(at, bytes.length)
  } finally { if (!ui.dead) e.blood_free(at, room) }
}

/** Copies `room` bytes that `fill` writes into Blood's memory. */
function borrow(room, fill) {
  const { exports: e, alloc } = ui
  const at = alloc(Math.max(room, 1))
  try {
    const n = fill(at, room) >>> 0
    return new Uint8Array(e.memory.buffer, at, Math.min(n, room)).slice()
  } finally { if (!ui.dead) e.blood_free(at, Math.max(room, 1)) }
}

const text = read => decoder.decode(borrow(1024, (at, room) => read(ui.handle, at, room)))

// A file given before the converter is ready waits here.
let early
async function load(file) {
  if (!file) return
  if (!ui) { early = file; return }
  try {
    const data = new Uint8Array(await file.arrayBuffer())
    ui.guard(() => lend(encoder.encode(file.name), (n, nl) => lend(data, (d, dl) => ui.exports.file_load(ui.handle, n, nl, d, dl))))
    send()
  } catch (err) { fail(err) }
}

function save() {
  const e = ui.exports
  const size = e.file_result(ui.handle, 0, 0) >>> 0
  const bytes = borrow(size, (at, room) => e.file_result(ui.handle, at, room))
  const name = text(e.file_name)
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }))
  link.download = name
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 60_000)
  $('said').textContent = `${name} saved`
}

// The scene has its own frames: the labels on top only redraw when they change.
const MOST_CELLS = 2400
let beat = 0
function moveScene() {
  beat = 0
  if (!ui || ui.dead) return
  try {
    const { exports: e, alloc } = ui
    const { clientWidth: w, clientHeight: h } = $('surface')
    const head = alloc(24), room = MOST_CELLS * CELL, at = alloc(room)
    let frame
    try {
      const n = e.scene_cells(ui.handle, performance.now() / 1000, w, h, head, 6, at, MOST_CELLS) >>> 0
      frame = new Float32Array(e.memory.buffer, head, 6).slice()
      paintScene(new Uint8Array(e.memory.buffer, at, n * CELL), n, frame, w, h)
    } finally { if (!ui.dead) { e.blood_free(at, room); e.blood_free(head, 24) } }
    if (frame[5]) nextScene()
  } catch (err) { fail(err) }
}
// The liquid parts around the pointer.
const touch = (e, on) => {
  if (!ui || ui.dead) return
  const { clientWidth: w, clientHeight: h } = $('surface')
  ui.exports.scene_touch(ui.handle, e.clientX, e.clientY, w, h, on)
}
addEventListener('pointermove', e => touch(e, 1))
document.documentElement.addEventListener('pointerleave', e => touch(e, 0))
addEventListener('pointerup', e => { if (e.pointerType !== 'mouse') touch(e, 0) })
addEventListener('pointercancel', e => touch(e, 0))
const nextScene = () => { beat ||= requestAnimationFrame(moveScene) }

picker.addEventListener('change', () => { load(picker.files[0]); picker.value = '' })

let depth = 0
const holdsFile = e => e.dataTransfer?.types?.includes('Files')
addEventListener('dragenter', e => { if (holdsFile(e)) { depth++; drop.hidden = false } })
addEventListener('dragleave', e => { if (holdsFile(e) && --depth <= 0) { depth = 0; drop.hidden = true } })
addEventListener('dragover', e => { if (holdsFile(e)) e.preventDefault() })
addEventListener('drop', e => {
  if (!holdsFile(e)) return
  e.preventDefault()
  depth = 0
  drop.hidden = true
  load(e.dataTransfer.files[0])
})
addEventListener('paste', e => { if (e.clipboardData?.files.length) load(e.clipboardData.files[0]) })

// After each step the converter may still have sizes to work out, or a film to make. A little at a time, so the liquid keeps moving.
let weighing = 0
function weigh() {
  weighing = 0
  if (ui.dead) return
  const { exports: e, handle } = ui
  const until = performance.now() + 30
  try {
    let some = ui.guard(() => e.file_weigh(handle))
    while (some && e.file_busy(handle) && performance.now() < until) some = ui.guard(() => e.file_weigh(handle))
    if (some) send()
  } catch (err) { fail(err) }
}

// The labels are painted once, so their font has to be there first. Without it the system's font does.
const lettering = Promise.all(['700', '500'].map(w => document.fonts.load(`${w} 16px "Plus Jakarta Sans"`))).catch(() => {})
const patience = new Promise(done => setTimeout(done, 1500))
await Promise.race([lettering, patience])

start({
  wasm: 'transfuse.wasm',
  captureScroll: true,
  onOpen(opened, step) {
    ui = opened
    send = step
    if (early) setTimeout(() => { load(early); early = undefined })
  },
  onFrame() {
    nextScene()
    // Runs inside the click that caused it, so the browser allows the file dialog.
    const ask = ui.exports.file_ask(ui.handle)
    if (!ask || ask === SAY) weighing ||= setTimeout(weigh, ui.exports.file_busy(ui.handle) ? 0 : 40)
    if (ask === OPEN) picker.click()
    if (ask === SAVE) save()
    if (ask === SAY) $('said').textContent = text(ui.exports.file_said)
  },
}).catch(fail)

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(console.warn)
