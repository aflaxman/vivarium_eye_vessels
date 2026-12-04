| reference run -> other run | leaves of the reference (state + node table) | equal | lists of keys that differ | other leaves that differ | leaves only in the reference | leaves only in the other |
|---|---|---|---|---|---|---|
| pinned U -> copy U, eye 3001 | 586 + 49 | 632 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| pinned U -> copy U, eye 2004 | 511 + 49 | 557 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| pinned U -> copy U, eye 103 | 535 + 49 | 581 | 3 (state, /'params', /'mesh') | 0 | 0 | 23 |
| study's copy U -> copy U, eye 3001 | 607 + 49 | 655 | 1 (/'params') | 0 | 0 | 2 |
| study's copy U -> copy U, eye 2004 | 532 + 49 | 580 | 1 (/'params') | 0 | 0 | 2 |
| study's copy U -> copy U, eye 103 | 556 + 49 | 604 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 2004 | 618 + 49 | 666 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S -> copy S (bound off), eye 103 | 642 + 49 | 690 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 2004 | 618 + 49 | 666 | 1 (/'params') | 0 | 0 | 2 |
| study's copy S0 -> copy S0 (bound off), eye 103 | 642 + 49 | 690 | 1 (/'params') | 0 | 0 | 2 |
| study's copy, stage without the hold -> copy, eye 3001 | 693 + 49 | 741 | 1 (/'params') | 0 | 0 | 2 |
| study's copy, rules while the eye develops -> copy, eye 103 | 558 + 49 | 606 | 1 (/'params') | 0 | 0 | 2 |
| copy U -> copy with refine_bound 2 and refine_slack 0.3 but no stage, eye 3001 | 609 + 49 | 656 | 0 () | 2 (state/'params'/'refine_bound', state/'params'/'refine_slack') | 0 | 0 |

- leaves only in the other run, pinned U -> copy U: state/'mesh'/'foveal_log', state/'params'/'fine_during', state/'params'/'fine_gain', state/'params'/'fine_power', state/'params'/'fine_q', state/'params'/'fine_reach'/#len, state/'params'/'fine_reach'[0], state/'params'/'fine_reach'[1], state/'params'/'refine_below', state/'params'/'refine_bound', state/'params'/'refine_carry'/#len, state/'params'/'refine_carry'[0], state/'params'/'refine_carry'[1], state/'params'/'refine_carry'[2], state/'params'/'refine_hold', state/'params'/'refine_rounds', state/'params'/'refine_slack', state/'params'/'refine_template', state/'params'/'refine_touch', state/'params'/'template_q', state/'params'/'template_thin', state/'study', state/'study_closing'
- leaves only in the other run, study's copy U -> copy U: state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy S -> copy S (bound off): state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy S0 -> copy S0 (bound off): state/'params'/'refine_bound', state/'params'/'refine_slack'
- leaves only in the other run, study's copy: state/'params'/'refine_bound', state/'params'/'refine_slack'
