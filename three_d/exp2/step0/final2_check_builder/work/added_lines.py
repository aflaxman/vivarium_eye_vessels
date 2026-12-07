import sys, re
d = open(sys.argv[1]).read().splitlines()
c = open(sys.argv[2]).read()
hunks = [l for l in d if l.startswith('@@')]
print('hunks', len(hunks))
added = [l[1:] for l in d if l.startswith('+') and not l.startswith('+++')]
removed = [l[1:] for l in d if l.startswith('-') and not l.startswith('---')]
print('added lines', len(added), 'removed lines', len(removed))
missing = [l for l in added if l.strip() and l not in c]
print('added lines not verbatim in changed_passages:', len(missing))
for l in missing:
    print('   +', l[:230].replace('\n',' '), '...' if len(l) > 230 else '')
missing_r = [l for l in removed if l.strip() and l not in c]
print('removed lines not verbatim in changed_passages:', len(missing_r))
for l in missing_r:
    print('   -', l[:230], '...' if len(l) > 230 else '')
