import pickle, sys
stem, n = sys.argv[1], int(sys.argv[2]); d = {'real': {}, 'made': {}}
for k in range(n):
    for nm, i, f in pickle.load(open(f'{stem}_{k}.pkl', 'rb')): d[nm][i] = f
pickle.dump({k: [v[i] for i in sorted(v)] for k, v in d.items()}, open(f'{stem}.pkl', 'wb')); print({k: len(v) for k, v in d.items()})
