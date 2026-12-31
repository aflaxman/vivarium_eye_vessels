"""bank of filters: log-Gabor filters at 10 wavelengths and 6 directions of a LINE (0 = along x, 90 = along y, 45 = rising to the right)"""
import sys, numpy as np
from common import *
LAM = [2.6, 3.7, 5.2, 7.4, 10.5, 14.8, 21, 30, 42, 60]
NO = 6
N = 360
fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
rad = np.hypot(fx, fy); rad[0, 0] = 1e-9
# direction of the wave; a line along x has its wave along y; y runs down, so up = -fy
wave = np.arctan2(-fy, fx)
FIL = {}
for s, l in enumerate(LAM):
    rr = np.exp(-(np.log(rad * l)) ** 2 / (2 * np.log(0.70) ** 2))
    rr[0, 0] = 0
    for o in range(NO):
        th = np.deg2rad(o * 180 / NO + 90)        # wave direction of a line of direction o*30
        d = np.arctan2(np.sin(wave - th), np.cos(wave - th))
        an = np.exp(-d ** 2 / (2 * np.deg2rad(18) ** 2))
        FIL[s, o] = 2 * rr * an                    # one side only: an analytic filter


def pad(a):
    p = (N - a.shape[0]) // 2
    return np.pad(a, p, mode='reflect')


def respond(a):
    F = np.fft.fft2(pad(a - a.mean()))
    p = (N - a.shape[0]) // 2
    return {k: np.fft.ifft2(F * v)[p:-p, p:-p] for k, v in FIL.items()}


if __name__ == '__main__':
    # test: a drawing of lines whose direction is known
    y, x = np.mgrid[:300, :300]
    for name, ang in (('lines along x', 0), ('lines rising to the right', 45), ('lines along y', 90), ('120', 120)):
        t = np.deg2rad(ang)
        c = (x * np.sin(t) + y * np.cos(t))       # distance across a line of direction t (up = -y)
        a = 50 + 50 * np.cos(2 * np.pi * c / 10.5)
        R = respond(a)
        P = np.array([[np.mean(np.abs(R[s, o][20:-20, 20:-20]) ** 2) for o in range(NO)] for s in range(len(LAM))])
        print(name, 'best scale', LAM[np.unravel_index(P.argmax(), P.shape)[0]], 'best direction', np.unravel_index(P.argmax(), P.shape)[1] * 30)
        print('   share by direction', (P.sum(0) / P.sum()).round(2))
    a = np.zeros((300, 300)); a[100, 50:250] = 100   # a single line along x
    R = respond(a); print('a drawn horizontal line, by direction', [round(float(np.mean(np.abs(R[2, o]) ** 2)), 2) for o in range(NO)])
