Round 2 sets with two trainings on a test: [[len([y for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'])]]
on OCTA-500, [[len([y for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'rose1_svc'])]] on ROSE-1
superficial, [[len([y for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'giarratano'])]] on Giarratano.
The two trainings of a round 2 set that lie farthest apart: on OCTA-500
[[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'))]] points at their own
thresholds and [[apart(max(abs(y['graders']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'))]]
at the graders' fraction; on ROSE-1 superficial
[[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'rose1_svc'))]] and
[[apart(max(abs(y['graders']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'rose1_svc'))]]; on Giarratano
[[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'giarratano'))]] and
[[apart(max(abs(y['graders']) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'giarratano'))]]. These are
ranges of two draws, not bounds: a difference between two sets is read against them, and under a point as nothing
(two points against the null set, whose trainings lie up to [[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'] == 'nullcurves' and y['test'] == 'octa500_3m'))]] apart on OCTA-500). One round 2 set is unsteady in the way the pilot's trees-only set was (4.7 points between its two trainings on
OCTA-500; `pilot/verify.md`, section 4.1): `[[sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][1]]]` on OCTA-500, whose two trainings lie
[[apart(sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][0])]] points apart at their own thresholds, [[apart(sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][2])]] at the graders' fraction and
[[apart(sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][3])]] at equal marked fractions. It is a superficial set read on the test of the slab of both; the two
trainings mark [[f3(T('octa500_3m', sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][1])['marks_real'][0])]] and [[f3(T('octa500_3m', sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[0][1])['marks_real'][1])]] of a real image.
Every other round 2 set on OCTA-500 repeats to [[apart(sorted(((abs(y['row']), y['tag'], abs(y['graders']), abs(y['equal'])) for y in R['yardstick'] if y['tag'].startswith('r2_') and y['test'] == 'octa500_3m'), reverse=True)[1][0])]] points or better in the rows, and every inner set to
[[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'].startswith('r2_') and '_inner' in y['tag'] and y['test'] == 'octa500_3m'))]]
([[apart(max(abs(y['graders']) for y in R['yardstick'] if y['tag'].startswith('r2_') and '_inner' in y['tag'] and y['test'] == 'octa500_3m'))]]
at the graders' fraction).
