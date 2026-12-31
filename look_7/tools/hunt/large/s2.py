from lib import *
from scipy import ndimage as ndi
print(sheet(MADE1, [f'made {i}' for i in range(1,25)], 6, 1.0, 'all_made.png', fn=lambda a: a*1.6))
print(sheet(REAL1[:24], [f'real {i}' for i in range(1,25)], 6, 1.0, 'all_real.png', fn=lambda a: a*1.6))
# smooth maps 
print(sheet(MADE1, [f'made {i}' for i in range(1,25)], 8, 0.7, 'smooth_made.png', fn=lambda a: ndi.gaussian_filter(a, 10, mode='reflect')*4.5))
print(sheet(REAL1, [f'real {i}' for i in range(1,35)], 8, 0.7, 'smooth_real.png', fn=lambda a: ndi.gaussian_filter(a, 10, mode='reflect')*4.5))
