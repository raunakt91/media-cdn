import json, subprocess, sys, os, wave
import numpy as np

B = os.path.dirname(os.path.abspath(__file__))
SR = 48000

def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def load(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

def timeline(r):
    t = 0.12; out = []
    for i, l in enumerate(r["lines"]):
        if l["k"] == "sk": t += 0.35
        if l["k"] == "end": t += 0.15
        d = 1.35 if l["k"] == "turn" else dur(f"{B}/vo/{r['id']}_{i}.wav")
        L = dict(l); L.update(start=round(t, 3), dur=round(d, 3), vo=f"{B}/vo/{r['id']}_{i}.wav")
        out.append(L); t += d + 0.08
    return out, t + 2.2

# ---------- synth ----------
def env(n, a=0.005, d=1.0):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def tanpura(T, f0=138.6, step=0.95):
    n = int(T * SR); out = np.zeros(n + SR * 4, np.float32)
    seq = [f0 * 1.5 / 2, f0, f0, f0 / 2]
    t = 0.0; k = 0
    while t < T:
        f = seq[k % 4]; m = int(SR * 3.5); tt = np.arange(m) / SR
        s = sum((0.6 / h) * np.sin(2 * np.pi * f * h * tt + h) * np.exp(-tt / (1.6 + 0.25 * h)) for h in range(1, 14))
        s *= np.minimum(tt / 0.01, 1)
        i0 = int(t * SR); out[i0:i0 + m] += s.astype(np.float32)
        t += step; k += 1
    tt = np.arange(len(out)) / SR
    pad = 0.25 * (np.sin(2 * np.pi * f0 / 2 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 0.75 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * tt))
    out += pad.astype(np.float32)
    out = out[:n]; return out / (np.abs(out).max() + 1e-9)

def bell(f=880):
    m = int(SR * 3); t = np.arange(m) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / dd) for r, a, dd in [(1, 1, 1.4), (2.76, .5, .8), (5.4, .3, .5), (8.93, .15, .3)])
    return (s * np.minimum(t / 0.002, 1) * 0.5).astype(np.float32)

def whoosh(L=0.5):
    m = int(SR * L); rng = np.random.default_rng(1); x = rng.standard_normal(m).astype(np.float32)
    t = np.arange(m) / m; y = np.zeros(m, np.float32); a = 0.0
    for i in range(m):  # sweeping one-pole lowpass
        c = 0.02 + 0.5 * t[i]; a += c * (x[i] - a); y[i] = a
    return y * np.sin(np.pi * t) ** 2 * 0.9

def pop(f0=900, f1=380, L=0.09):
    m = int(SR * L); t = np.arange(m) / SR; f = np.linspace(f0, f1, m)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03) * 0.7).astype(np.float32)

def scratch():
    m = int(SR * 0.18); rng = np.random.default_rng(3); t = np.arange(m) / m
    return (rng.standard_normal(m) * (1 - t) * 0.25).astype(np.float32)

def ding():
    a = pop(1320, 1300, 0.25) * 0.8; b = pop(1760, 1740, 0.35) * 0.8
    out = np.zeros(int(SR * 0.5), np.float32); out[:len(a)] += a; out[int(SR * .12):int(SR * .12) + len(b)] += b
    return out

def place(buf, s, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(s))
    if i < len(buf): buf[i:j] += s[:j - i] * g

def mix(r, L, T):
    n = int(T * SR) + SR
    voice = np.zeros(n, np.float32); sk = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    for l in L:
        if l["k"] == "turn": continue
        (sk if l["k"] == "sk" else voice)[int(l["start"] * SR):int(l["start"] * SR) + len(load(l["vo"]))] += load(l["vo"])
    k = {l["k"]: l for l in L}
    tTurn, tSk, tEnd = k["turn"]["start"], k["sk"]["start"], k["end"]["start"]
    place(fx, ding() if r["hook"] != "doors" else bell(440), 0.05, 0.5)
    place(fx, pop(700, 1000, 0.12), k["q"]["start"], 0.6)
    f = k["fake"]
    for n_, _ in enumerate(f["strike"]):
        place(fx, pop(), f["start"] + f["dur"] * n_ * 0.18, 0.45)
        place(fx, scratch(), f["start"] + f["dur"] * (0.62 + n_ * 0.08), 0.8)
    place(fx, whoosh(0.5), tTurn - 0.2, 0.9)
    place(fx, bell(660), tTurn, 0.35)
    for l in L:
        if l["k"] == "reveal": place(fx, pop(500, 1200, 0.14), l["start"], 0.7)
    place(fx, bell(523), tSk - 0.3, 0.6)
    place(fx, whoosh(0.4), tEnd - 0.15, 0.5)
    # music bed with ducking
    mus = tanpura(n / SR, r.get("music_f0", 138.6), r.get("music_step", 0.95))
    vact = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(SR * 0.25)) / (SR * 0.25), "same")
    gain = 0.20 - 0.11 * np.clip(vact * 3, 0, 1)
    sk_zone = np.zeros(n, np.float32); sk_zone[int(tSk * SR) - int(SR * .6):int((tSk + k["sk"]["dur"]) * SR)] = 1
    gain = gain + 0.05 * sk_zone
    fade = np.ones(n, np.float32); fo = int(SR * 1.5); fade[int(T * SR) - fo:int(T * SR)] = np.linspace(1, 0, fo); fade[int(T * SR):] = 0
    fi = int(SR * 0.4); fade[:fi] *= np.linspace(0, 1, fi)
    os.makedirs(f"{B}/tmp", exist_ok=True)
    def wr(p, x):
        x = np.clip(x, -1, 1); w = wave.open(p, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    wr(f"{B}/tmp/{r['id']}_voice.wav", voice); wr(f"{B}/tmp/{r['id']}_sk.wav", sk)
    wr(f"{B}/tmp/{r['id']}_bed.wav", (mus * gain * fade + fx * 0.8)[:int(T * SR)])
    out = f"{B}/tmp/{r['id']}_mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/tmp/{r['id']}_voice.wav", "-i", f"{B}/tmp/{r['id']}_sk.wav", "-i", f"{B}/tmp/{r['id']}_bed.wav", "-filter_complex",
        "[0]aecho=0.85:0.55:70|140:0.16|0.08,highpass=f=80,equalizer=f=3000:t=q:w=1:g=2[v];"
        "[1]aecho=0.8:0.6:90|180|300:0.3|0.2|0.12,highpass=f=70[s];"
        "[v][s][2]amix=inputs=3:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
        "-map", "[o]", "-ar", "48000", "-t", f"{T:.3f}", out], check=True)
    return out

if __name__ == "__main__":
    os.makedirs(f"{B}/tmp", exist_ok=True); os.makedirs(f"{B}/prev", exist_ok=True)
    only = sys.argv[1:]
    for p in only:
        r = json.load(open(p))
        L, T = timeline(r)
        ex = dict(flash=r["flash"], slot=r["slot"], opts=r["opts"])
        for l in L:
            if l["k"] == "turn": l["flash"] = ex["flash"]
            if l["k"] == "end": l["opts"] = ex["opts"]
        data = dict(id=r["id"], verse=r["verse"], hook=r["hook"], slotAnswer=ex["slot"], lines=L, total=T, notifs=r.get("notifs"), hookText=r.get("hookText"), clock=r.get("clock"), look=r.get("look"), msgs=r.get("msgs"), chatName=r.get("chatName"), chatInitial=r.get("chatInitial"), chatStatus=r.get("chatStatus"), seenText=r.get("seenText"))
        print(r["id"], f"{T:.1f}s")
        a = mix(r, L, T)
        json.dump(data, open(f"{B}/tmp/{r['id']}.json", "w"), ensure_ascii=False)
        st = os.environ.get("STILLS")
        if st: subprocess.run(["node", f"{B}/render.js", f"{B}/tmp/{r['id']}.json", a, f"{B}/prev/{r['id']}", st], check=True)
        else: subprocess.run(["node", f"{B}/render.js", f"{B}/tmp/{r['id']}.json", a, f"{B}/out/{r['id']}.mp4"], check=True)
