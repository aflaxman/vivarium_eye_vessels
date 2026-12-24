export const meta = {
  name: "two-rules-into-the-package",
  description: "Two small rules of the vessels become part of the package: code read and mended, doors, tests, documents, two open tests",
  phases: [{ title: "Build", detail: "one hand, by the brief" }],
}
const SCHEMA = {
  type: "object",
  properties: {
    done: { type: "boolean" },
    summary: { type: "string" },
    faults_found_and_mended: { type: "array", items: { type: "string" } },
    not_done: { type: "array", items: { type: "string" } },
    tests_run: { type: "array", items: { type: "string" } },
    names_of_new_or_changed_parameters: { type: "array", items: { type: "string" } },
    how_to_measure_the_pins_again: { type: "string" },
    how_to_print_the_numbers_of_the_documents: { type: "string" },
    refused_by_a_safeguard: { type: "string" },
  },
  required: ["done", "summary", "faults_found_and_mended", "not_done", "tests_run", "names_of_new_or_changed_parameters", "how_to_measure_the_pins_again", "how_to_print_the_numbers_of_the_documents", "refused_by_a_safeguard"],
}
phase("Build")
return await agent("Read the brief " + args.brief + " whole and do what it asks. It is a large piece of work: plan it, do it step by step, and write the report as you go. Your answer is the summary of the report.", { label: "two rules", phase: "Build", schema: SCHEMA })
