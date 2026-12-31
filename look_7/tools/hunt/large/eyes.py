from base import *
U = [ndi.gaussian_filter(load(p.replace('_deep', '_upper')), 3) for p in MADE1]; U = [u - ndi.gaussian_filter(u, 20) for u in U]
def cc(u, v):
    U_ = np.fft.fft2(u); V_ = np.fft.fft2(v); c = np.fft.ifft2(U_ * np.conj(V_)).real / np.sqrt((u**2).sum() * (v**2).sum()); return np.max([c[:25, :25].max(), c[-25:, :25].max(), c[:25, -25:].max(), c[-25:, -25:].max()])
M = np.array([[cc(u, v) for v in U] for u in U]); 
for i in range(24): print('made', i + 1, 'same eye as', [(j + 1, round(float(M[i, j]), 2)) for j in np.argsort(-M[i]) if j != i][:4])
