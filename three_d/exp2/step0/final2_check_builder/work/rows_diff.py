import sys, difflib
d = open(sys.argv[1]).read().splitlines()
c = open(sys.argv[2]).read()
added = [l[1:] for l in d if l.startswith('+') and not l.startswith('+++')]
removed = [l[1:] for l in d if l.startswith('-') and not l.startswith('---')]
A = [l for l in added if l.strip() and l not in c]
R = [l for l in removed if l.strip() and l not in c]
for old, new in zip(R, A):
    print('ROW', new[:60])
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            print('   ', tag, '| OLD:', repr(old[i1:i2]), '| NEW:', repr(new[j1:j2]))
