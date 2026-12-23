#!/usr/bin/env node
// Rebuilds Transfuse whenever its code changes, then refreshes the browser and restarts the app.
//   scripts/dev.mjs [--web | --app] [FILE]     FILE is opened in the app after every restart.
import { spawn, spawnSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, watch } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join, resolve } from 'node:path'

const args = process.argv.slice(2)
const file = args.find(a => !a.startsWith('--'))
const opened = file ? [resolve(file)] : []
process.chdir(join(import.meta.dirname, '..'))
const doWeb = !args.includes('--app'), doApp = !args.includes('--web')
const PORT = Number(process.env.PORT ?? 8931)
const mac = process.platform === 'darwin'
const env = { ...process.env, PATH: `${process.env.HOME}/.blood/bin:${process.env.PATH}` }
if (process.platform === 'linux') env.BLOOD_CC = resolve('scripts/linux-cc')
mkdirSync('build/dev', { recursive: true })

const run = (command, list, extra = {}) => new Promise(done => {
  const child = spawn(command, list, { env: { ...env, ...extra } })
  let text = ''
  child.stdout.on('data', d => text += d)
  child.stderr.on('data', d => text += d)
  child.on('error', e => done(String(e)))
  child.on('close', code => done(code === 0 ? '' : text || `${command} stopped with code ${code}`))
})
const bytes = path => existsSync(path) ? readFileSync(path) : Buffer.alloc(0)

// ---- Browser ----
const WASM = 'build/dev/transfuse.wasm'
const pages = new Set()
let problem = ''
const tell = (event, data = '') => { for (const page of pages) page.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`) }
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.wgsl': 'text/plain' }
const headers = Object.fromEntries([...readFileSync('web/host/_headers', 'utf8').matchAll(/^\s+([\w-]+):\s*(.+)$/gm)].map(m => [m[1], m[2]]))
// Added to the page here only: reloads it, or shows why the code didn't compile.
const CLIENT = `const news = new EventSource('/dev/news')
news.addEventListener('reload', () => location.reload())
news.addEventListener('problem', e => {
  document.querySelector('#dev-problem')?.remove()
  const text = JSON.parse(e.data)
  if (!text) return
  const box = Object.assign(document.createElement('pre'), { id: 'dev-problem', textContent: text })
  box.setAttribute('role', 'alert')
  Object.assign(box.style, { position: 'fixed', inset: 'auto 0 0', zIndex: 99, margin: 0, padding: '16px', maxHeight: '60vh', overflow: 'auto', background: '#f4eee3', color: '#1d0b0f', font: '13px/1.5 ui-monospace, monospace' })
  document.body.append(box)
})`
function serve(request, response) {
  const path = new URL(request.url, 'http://dev').pathname
  if (path === '/dev/news') {
    response.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store' })
    response.write(`event: problem\ndata: ${JSON.stringify(problem)}\n\n`)
    pages.add(response)
    request.on('close', () => pages.delete(response))
    return
  }
  const send = (body, type) => response.writeHead(200, { ...headers, 'content-type': type }).end(body)
  if (path === '/dev/client.js') return send(CLIENT, TYPES['.js'])
  const root = resolve('web/host')
  const found = path === '/transfuse.wasm' ? resolve(WASM) : join(root, path === '/' ? 'index.html' : decodeURIComponent(path))
  if ((!found.startsWith(root + '/') && found !== resolve(WASM)) || !existsSync(found) || !extname(found)) return response.writeHead(404).end('Not found')
  let body = readFileSync(found)
  if (path === '/') body = body.toString().replace('</body>', '<script type="module" src="/dev/client.js"></script></body>')
  send(body, TYPES[extname(found)] ?? 'application/octet-stream')
}

// ---- App ----
// Its own name and id, or macOS may open this one when you ask for Transfuse.
const BUNDLE = 'build/dev/Transfuse Dev.app'
// Kept up to date once `build-native.sh --install` has put it there.
const INSTALLED = '/Applications/Transfuse.app'
const BINARY = resolve(mac ? `${BUNDLE}/Contents/MacOS/Transfuse` : 'build/dev/transfuse-studio')
let app, opening
async function stopApp() {
  await opening
  if (mac) spawnSync('pkill', ['-f', BINARY])
  else app?.kill()
}
function startApp() {
  if (mac) {
    spawnSync('codesign', ['--force', '--sign', '-', BUNDLE])
    if (existsSync(INSTALLED)) {
      rmSync(INSTALLED, { recursive: true })
      spawnSync('ditto', ['build/Transfuse.app', INSTALLED])
      cpSync('build/dev/last', `${INSTALLED}/Contents/MacOS/Transfuse`)
      spawnSync('codesign', ['--force', '--sign', '-', INSTALLED])
    }
    // -g leaves the keyboard with whatever you are typing in.
    opening = run('open', ['-g', '-n', BUNDLE, '--args', ...opened])
  } else app = spawn(BINARY, opened, { stdio: 'inherit' })
}
if (doApp && mac) {
  if (!existsSync('build/Transfuse.app')) spawnSync('scripts/build-native.sh', { stdio: 'inherit' })
  await stopApp()
  rmSync(BUNDLE, { recursive: true, force: true })
  cpSync('build/Transfuse.app', BUNDLE, { recursive: true })
  const plist = `${BUNDLE}/Contents/Info.plist`
  spawnSync('plutil', ['-replace', 'CFBundleName', '-string', 'Transfuse Dev', plist])
  spawnSync('plutil', ['-replace', 'CFBundleIdentifier', '-string', 'dev.atlesque.transfuse.dev', plist])
}

// ---- Build ----
let started = false
/// Side by side, each with its own cache: in one cache, each build throws away the other's work.
async function build(hostChanged) {
  const from = Date.now(), did = []
  const web = async () => {
    const before = bytes(WASM)
    const trouble = await run('blood', ['--db', 'build/dev/cache-web', 'build', 'transfuse.web', '--target', 'wasm32-unknown-unknown', '--emit', 'cdylib', '--opt', '1', '-o', WASM], { BLOOD_CPU: '-mno-simd128' })
    if (!trouble && (hostChanged || !before.equals(bytes(WASM)))) { tell('reload'); did.push('browser') }
    return trouble
  }
  const desktop = async () => {
    const next = 'build/dev/next', last = 'build/dev/last'
    const trouble = await run('blood', ['--db', 'build/dev/cache-app', 'build', 'transfuse.desktop.main', '--opt', '3', '-o', next])
    // The bundle's copy is signed, so compare with the build before it.
    if (!trouble && (!started || !bytes(last).equals(bytes(next)))) {
      await stopApp()
      cpSync(next, last)
      cpSync(next, BINARY)
      startApp()
      did.push('app')
    }
    return trouble
  }
  const troubles = await Promise.all([doWeb && web(), doApp && desktop()])
  // Mostly the same mistake twice, so one is enough.
  problem = (troubles.find(Boolean) || '').trim()
  tell('problem', problem)
  const time = `${((Date.now() - from) / 1000).toFixed(1)} s`
  console.log(problem ? `\n${problem}\n\nStill showing the last version that worked.` : did.length ? `Updated ${did.join(' and ')} in ${time}` : `Nothing changed (${time})`)
  started = true
}

let busy = false, waiting = false, host = false, timer
async function changed() {
  if (busy) { waiting = true; return }
  busy = true
  do {
    waiting = false
    const h = host
    host = false
    await build(h)
  } while (waiting)
  busy = false
}
for (const folder of ['core', 'studio', 'web', 'desktop'])
  watch(folder, { recursive: true }, (_, name) => {
    if (!name || !/\.(blood|js|css|html|svg|wgsl|plist)$/.test(name)) return
    if (folder === 'web' && !name.endsWith('.blood')) host = true
    clearTimeout(timer)
    timer = setTimeout(changed, 100)
  })
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, async () => { if (doApp) await stopApp(); process.exit() })

if (doWeb) createServer(serve).listen(PORT, '127.0.0.1', () => console.log(`Browser version: http://localhost:${PORT}`))
console.log('Watching for changes. Stop with Ctrl+C.')
changed()
