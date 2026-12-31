from lib import *
r = [1, 5, 9, 13, 17, 21]; m = [1, 4, 7, 10, 13, 16]
print(sheet([REAL1[i-1] for i in r[:3]] + [MADE1[i-1] for i in m[:3]], [f'real {i}' for i in r[:3]] + [f'made {i}' for i in m[:3]], 3, 2.2, 'sheet1.png'))
print(sheet([REAL1[i-1] for i in r[3:]] + [MADE1[i-1] for i in m[3:]], [f'real {i}' for i in r[3:]] + [f'made {i}' for i in m[3:]], 3, 2.2, 'sheet2.png'))
