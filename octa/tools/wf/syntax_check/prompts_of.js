// Run a workflow script with stubbed agents and print the prompt of every call, to hold two scripts against each other.
const fs = require('fs')
const [file, argsJson, scenario] = process.argv.slice(2)
const body = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
const calls = []
const canned = (label) => {
  if (label.startsWith('reading:compare-')) {
    const round = Number(label.split('-')[1])
    const agree = scenario === 'agree_at_1' ? true : round >= 2
    return { findings_for_a: agree ? 0 : 1, findings_for_b: agree ? 0 : 2, the_two_agree_on_every_record: agree, both_agree_with_the_answers_by_construction: agree }
  }
  return { result_file: 'x', verdict: 'fixed: the digest file stands and the harness takes it' }
}
const agent = async (prompt, opts) => { calls.push({ label: opts.label, prompt }); return canned(opts.label) }
const parallel = async (thunks) => Promise.all(thunks.map((t) => t()))
const fn = new Function('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'budget', 'workflow', 'return (async () => {' + body + '})()')
fn(JSON.parse(argsJson), agent, parallel, null, () => {}, () => {}, {}, null).then(() => {
  const crypto = require('crypto')
  for (const c of calls) console.log(c.label, crypto.createHash('sha256').update(c.prompt).digest('hex').slice(0, 16), c.prompt.length, c.prompt.includes('AMENDMENT A26') ? 'A26' : '-')
})
