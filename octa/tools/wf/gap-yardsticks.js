export const meta = {
  name: 'gap-yardsticks',
  description: 'Read five papers for how large the spaces between capillaries are in healthy eyes on OCT angiography; verify every extracted number against the text',
  phases: [
    { title: 'Read', detail: 'one reader per paper extracts numbers with quotes' },
    { title: 'Verify', detail: 'a second reader tries to refute each number against the full text' },
  ],
}

const PAPERS = [
  { key: 'krawitz2018', cite: 'Krawitz BD et al. 2018. Parafoveal Nonperfusion Analysis in Diabetic Retinopathy Using Optical Coherence Tomography Angiography. Transl Vis Sci Technol 7(4):4. PMID 30009090, PMC6042523, doi:10.1167/tvst.7.4.4' },
  { key: 'schottenhamml2016', cite: 'Schottenhamml J et al. 2016. An automatic, intercapillary area-based algorithm for quantifying diabetes-related capillary dropout using optical coherence tomography angiography. Retina 36 Suppl 1:S93-S101. PMID 28005667, PMC5193238, doi:10.1097/IAE.0000000000001288' },
  { key: 'terada2022', cite: 'Terada N et al. 2022. The intercapillary space spectrum as a marker of diabetic retinopathy severity on optical coherence tomography angiography. Sci Rep 12:3089. PMID 35197526, PMC8866469, doi:10.1038/s41598-022-07128-0' },
  { key: 'jeremic2025', cite: 'Jeremic N et al. 2025. Superficial Retinal Intercapillary Oxygen Diffusion and Perfusion Deficit Alterations in Patients With Coronary Artery Disease. Invest Ophthalmol Vis Sci 66(9):27. PMID 40637508, PMC12255177, doi:10.1167/iovs.66.9.27' },
  { key: 'salz2016', cite: 'Salz DA et al. 2016. Select Features of Diabetic Retinopathy on Swept-Source Optical Coherence Tomographic Angiography Compared With Fluorescein Angiography and Normal Eyes. JAMA Ophthalmol 134(6):644-50. PMID 27055248, PMC5312730, doi:10.1001/jamaophthalmol.2016.0600' },
]

const WHY = `WHY THIS IS ASKED
A simulation of the capillary beds of the healthy human retina leaves, in its superficial bed, places without any capillary: before a mending step the largest circle that holds no vessel is 165 to 200 um across in a 6 mm field, after it 218 to 242 um, and the closed space about such a circle has an area of up to about 0.2 mm2. We need published numbers from HEALTHY human eyes to hold that against: how large the largest spaces between capillaries are on OCT angiography of the superficial bed (and of other slabs, named as such), and what a published rule would call nonperfused.

HOW TO READ
Fetch the full text with the PubMed tools: first call ToolSearch with the query "select:mcp__PubMed__get_full_text_article,mcp__PubMed__get_article_metadata", then get the full text by its PMC id. If the full text cannot be had, say so plainly and work from the abstract alone (get_article_metadata). Report ONLY what the paper states. No number from memory, no number from another paper. Write no file.`

const NUMBERS_SCHEMA = {
  type: 'object',
  properties: {
    paper: { type: 'string' },
    full_text_read: { type: 'boolean' },
    setting: { type: 'string', description: 'device, wavelength and speed, scan size and sampling, pixel size of the analysed image, slab (how it is bounded), whether frames were averaged and how many, how the image was made binary, what was excluded (large vessels, small areas, the avascular zone), who the healthy eyes are (n eyes, n people, age)' },
    numbers: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          measure: { type: 'string' },
          definition: { type: 'string', description: 'as the paper defines it' },
          group: { type: 'string', description: 'which eyes, how many' },
          region: { type: 'string', description: 'where in the retina, with distances and whether they are radii or diameters' },
          value: { type: 'string', description: 'the number(s) with spread, exactly as stated' },
          unit: { type: 'string' },
          where: { type: 'string', description: 'section, table or figure' },
          quote: { type: 'string', description: 'the sentence or table row, verbatim, at most 40 words' },
        },
        required: ['measure', 'definition', 'group', 'region', 'value', 'unit', 'where', 'quote'],
      },
    },
    not_given: { type: 'array', items: { type: 'string' }, description: 'what was looked for and is not in the paper' },
    cautions: { type: 'array', items: { type: 'string' }, description: 'what stands between these numbers and a comparison with a vessel graph (blur, thresholds, averaging, slab, field)' },
  },
  required: ['paper', 'full_text_read', 'setting', 'numbers', 'not_given', 'cautions'],
}

const VERDICT_SCHEMA = {
  type: 'object',
  properties: {
    paper: { type: 'string' },
    full_text_read: { type: 'boolean' },
    checks: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          measure: { type: 'string' },
          verdict: { type: 'string', enum: ['confirmed', 'wrong', 'misread', 'cannot be checked'] },
          right_value: { type: 'string', description: 'when wrong or misread: what the paper says, with the quote' },
          note: { type: 'string' },
        },
        required: ['measure', 'verdict', 'right_value', 'note'],
      },
    },
    missed: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          measure: { type: 'string' },
          value: { type: 'string' },
          where: { type: 'string' },
          quote: { type: 'string' },
        },
        required: ['measure', 'value', 'where', 'quote'],
      },
    },
    setting_right: { type: 'string', description: 'is the setting as extracted right; what is wrong in it' },
  },
  required: ['paper', 'full_text_read', 'checks', 'missed', 'setting_right'],
}

const results = await pipeline(
  PAPERS,
  p => agent(
    `${WHY}

YOUR PAPER: ${p.cite}

WHAT TO EXTRACT (every one that the paper gives, each with the place and a verbatim quote):
1. The size of the LARGEST spaces between capillaries in healthy or control eyes: the mean of the 10 or 20 largest intercapillary areas, a maximum, an upper centile, the top ten perfusion deficits, with and without the foveal avascular zone.
2. The reference values of healthy eyes for the area of an intercapillary space and for its width (minor axis, or any other width), by distance from the fovea or from the margin of the avascular zone if the paper gives them so; means and standard deviations.
3. Any rule by which a space counts as nonperfused or as a deficit (a threshold of area, of width, of distance from the nearest vessel), and how much of a healthy eye is over that rule (per cent of area, count).
4. The share of tissue farther than a stated distance from the nearest vessel, and the distance.
5. Counts and total areas of intercapillary spaces per image in healthy eyes, and the distribution of their areas if given (median, centiles, histogram described).
6. Anything on capillary-free zones beside arteries.
7. The setting, in full (see the schema): device, scan size, sampling and pixel size, slab, averaging, how the image is made binary, what is excluded.
Say what of 1 to 6 the paper does NOT give. Name the cautions for holding these numbers against a vessel graph.`,
    { label: 'read:' + p.key, phase: 'Read', schema: NUMBERS_SCHEMA },
  ),
  (extracted, p) => agent(
    `${WHY}

YOUR TASK IS A CHECK. A colleague read this paper and extracted the numbers below. Assume the extraction has errors: a number from the wrong group (patients instead of controls), a wrong unit (um2 against mm2, radius against diameter, pixels against um), a median called a mean, a value that includes the foveal avascular zone called one that excludes it, a wrong slab, a quote that is not in the text. Fetch the paper yourself and hold every number against the text.

THE PAPER: ${p.cite}
THE EXTRACTION: ${JSON.stringify(extracted)}

For each number: confirmed (the quote is in the text and the number says what the extraction says), wrong (give the right value with its quote), misread (the number is in the text but means something else: say what), or cannot be checked (say why). Then: what did the extraction miss of the seven things that were asked for (the largest spaces in healthy eyes; reference values of area and width by eccentricity; a rule for nonperfusion and how much of a healthy eye is over it; the share of tissue beyond a distance from the nearest vessel; counts, totals and distributions; capillary-free zones beside arteries; the setting)? And is the setting right?`,
    { label: 'verify:' + p.key, phase: 'Verify', schema: VERDICT_SCHEMA },
  ).then(v => ({ key: p.key, cite: p.cite, extracted, verdict: v })),
)

return results.filter(Boolean)
