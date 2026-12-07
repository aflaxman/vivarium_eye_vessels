// Print the full prompt that a workflow script gives the call with a label, with stubbed agents.
const fs = require('fs')
const [file, argsJson, label, out] = process.argv.slice(2)
const body = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
let found = null
const agent = async (prompt, opts) => { if (opts.label === label && found === null) found = prompt; return { findings_for_a: 1, findings_for_b: 1, the_two_agree_on_every_record: false, both_agree_with_the_answers_by_construction: false, result_file: 'x' } }
const parallel = async (thunks) => Promise.all(thunks.map((t) => t()))
const fn = new Function('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'budget', 'workflow', 'return (async () => {' + body + '})()')
fn(JSON.parse(argsJson), agent, parallel, null, () => {}, () => {}, {}, null).then(() => { fs.writeFileSync(out, found || ''); console.log(label, (found || '').length) })
