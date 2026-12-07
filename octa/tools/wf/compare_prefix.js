// node compare_prefix.js OLD_SCRIPT NEW_SCRIPT : run both with stub agents and compare the prompts call by call
const fs = require('fs')
const crypto = require('crypto')
const run = async path => {
  const src = fs.readFileSync(path, 'utf8')
  const end = src.indexOf('\n}\n', src.indexOf('export const meta')) + 3
  const body = src.slice(end)
  const calls = []
  const agent = async (prompt, opts) => {
    calls.push({ label: opts && opts.label, prompt })
    return { branch: 'b', commit: 'c', files: [], public_functions: [], tests: 't', departures: [], not_done: [], for_the_documents: [], findings: [], surviving_mutants: [], examined: [] }
  }
  const parallel = async thunks => Promise.all(thunks.map(t => t()))
  const pipeline = async (items, ...stages) => Promise.all(items.map(async (it, i) => { let r = it; for (const s of stages) r = await s(r, it, i); return r }))
  const fn = new Function('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'return (async () => {' + body + '})()')
  await fn(undefined, agent, parallel, pipeline, () => {}, () => {})
  return calls
}
;(async () => {
  const a = await run(process.argv[2])
  const b = await run(process.argv[3])
  const h = s => crypto.createHash('sha256').update(s).digest('hex').slice(0, 12)
  const n = Math.max(a.length, b.length)
  for (let i = 0; i < n; i++) {
    const x = a[i], y = b[i]
    const same = x && y && x.prompt === y.prompt && x.label === y.label
    console.log(String(i).padStart(2), (x ? x.label : '-').padEnd(22), (y ? y.label : '-').padEnd(22), x ? h(x.prompt) : '-'.padEnd(12), y ? h(y.prompt) : '-'.padEnd(12), same ? 'SAME' : 'differs', y ? (y.prompt.includes('keep saying that this is not settled') ? 'old premise' : 'new premise') : '')
  }
})().catch(e => { console.error('ERROR', e); process.exit(1) })
