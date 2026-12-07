// Run a workflow script with agents that answer from a run's journal (by label; the last result of a label holds),
// and print the label, a hash and the length of every prompt: to see which prompts an edit changes.
const fs = require('fs')
const crypto = require('crypto')
const [file, argsJson, journal, show] = process.argv.slice(2)
const body = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
const rows = fs.readFileSync(journal, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l))
const labelOf = {}
const resultOf = {}
for (const r of rows) {
  if (r.type === 'started') labelOf[r.key] = r.label
  if (r.type === 'result') resultOf[labelOf[r.key]] = r.result
}
const calls = []
const agent = async (prompt, opts) => {
  const label = (opts && opts.label) || '(no label)'
  calls.push({ label, prompt, cached: label in resultOf })
  if (label in resultOf) return resultOf[label]
  return null
}
const parallel = async (thunks) => Promise.all(thunks.map((t) => t()))
const fn = new Function('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'budget', 'workflow', 'return (async () => {' + body + '})()')
fn(JSON.parse(argsJson), agent, parallel, null, () => {}, () => {}, {}, null).then((out) => {
  for (const c of calls) console.log(c.label, crypto.createHash('sha256').update(c.prompt).digest('hex').slice(0, 16), c.prompt.length, c.cached ? 'in the journal' : 'TO RUN')
  if (show) for (const c of calls) if (c.label === show) console.log('\n' + c.prompt.slice(-Number(process.argv[6] || 1500)))
  console.log('returns:', JSON.stringify(out).slice(0, 120))
})
