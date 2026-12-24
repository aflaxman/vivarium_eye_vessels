export const meta = {
  name: "camera-cut-into-the-package",
  description: "The upper slab ends at the border of the layers, the deep slab gets its own numbers, the fade goes out: code, tests, documents",
  phases: [{ title: "Build", detail: "one hand, by the brief" }],
}
const SCHEMA = {
  type: "object",
  properties: {
    done: { type: "boolean" },
    summary: { type: "string" },
    decisions: { type: "array", items: { type: "string" } },
    not_done: { type: "array", items: { type: "string" } },
    tests_run: { type: "array", items: { type: "string" } },
    six_older_presets_unchanged: { type: "string" },
    how_to_set_the_numbers_anew: { type: "string" },
    what_stays_by_hand: { type: "array", items: { type: "string" } },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["done", "summary", "decisions", "not_done", "tests_run", "six_older_presets_unchanged", "how_to_set_the_numbers_anew", "what_stays_by_hand", "refused_by_a_safeguard"],
}
phase("Build")
return await agent("Read the brief " + args.brief + " whole and do what it asks. It is a large piece of work: plan it, do it step by step, and write the report as you go. Your answer is the summary of the report.", { label: "camera cut", phase: "Build", schema: SCHEMA })
