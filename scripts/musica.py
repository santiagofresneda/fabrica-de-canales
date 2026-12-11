# Música de fondo original (generada por código): pads suaves + arpegio + pulso.
import numpy as np, soundfile as sf
import sys
SR = 44100; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 440.0; BPM = 88
n = int(SR * DUR); t = np.arange(n) / SR
beat = 60 / BPM; bar = beat * 4
def hz(m): return 440 * 2 ** ((m - 69) / 12)
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
out = np.zeros(n, dtype=np.float32)
nbars = int(DUR / bar) + 1
for b in range(nbars):
    ch = prog[b % 4]; s = int(b * bar * SR); e = min(n, int((b + 1) * bar * SR) + int(0.5 * SR))
    if s >= n: break
    tt = np.arange(e - s) / SR
    env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) * 3)
    for m in ch:
        f = hz(m)
        w = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.3) + 0.15 * np.sin(2 * np.pi * f * 1.003 * tt)
        out[s:e] += (0.06 * env * w).astype(np.float32)
    # bajo
    f = hz(ch[0] - 12)
    out[s:e] += (0.09 * env * np.sin(2 * np.pi * f * tt)).astype(np.float32)
    # arpegio (corcheas)
    for k in range(8):
        m = ch[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
        ss = s + int(k * beat / 2 * SR); ee = min(n, ss + int(0.6 * SR))
        if ss >= n: break
        tk = np.arange(ee - ss) / SR
        out[ss:ee] += (0.035 * np.exp(-tk * 6) * np.sin(2 * np.pi * hz(m) * tk)).astype(np.float32)
    # pulso suave
    for k in range(4):
        ss = s + int(k * beat * SR); ee = min(n, ss + int(0.25 * SR))
        if ss >= n: break
        tk = np.arange(ee - ss) / SR
        out[ss:ee] += (0.08 * np.exp(-tk * 18) * np.sin(2 * np.pi * (55 + 60 * np.exp(-tk * 30)) * tk)).astype(np.float32)
fade = np.ones(n, dtype=np.float32); fi = int(2 * SR); fo = int(4 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
out *= fade; out /= np.max(np.abs(out)); out *= 0.8
sf.write("musica.wav", np.stack([out, out], 1), SR)
print("ok")
