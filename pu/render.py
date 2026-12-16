"""Render Price Unfolded curiosity-gap reels: Kokoro voice + PIL frames + ffmpeg.
usage: python3 render.py <reel_id|all> [--preview]
"""
import sys, os, math, random, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from scripts import REELS

W, H, FPS, SR = 1080, 1920, 30, 24000
KOK = '/tmp/claude-0/kok'
OUT = os.path.join(os.path.dirname(__file__))
WORK = '/tmp/claude-0/pu_work'
os.makedirs(WORK, exist_ok=True)
VOICE, SPEED = 'af_heart', 1.15

F_BLACK = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
F_BOLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
F_REG = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
F_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

INK = (46, 32, 24); SUB = (110, 95, 80); PAPER = (224, 209, 181)
YELLOW = (246, 196, 50); RED = (173, 49, 43); CREAM = (246, 239, 222); HIDDEN = (205, 190, 165)

def ease_out(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_back(t):
    t = max(0, min(1, t)); c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---------- static art ----------
def torn(draw, pts, fill, edge=(250, 245, 232), seed=0):
    rnd = random.Random(seed); out = []
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for j in range(n):
            t = j / n; out.append((x0 + (x1 - x0) * t + rnd.uniform(-5, 5), y0 + (y1 - y0) * t + rnd.uniform(-5, 5)))
    draw.polygon(out, fill=edge)
    inner = [(x + (W/2 - x) * 0.012, y + (H/2 - y) * 0.012) for x, y in out]
    draw.polygon(inner, fill=fill)

def paper_bg():
    rng = np.random.default_rng(3)
    base = np.ones((H, W, 3)) * np.array(PAPER)
    noise = rng.normal(0, 1, (H // 4, W // 4))
    noise = np.array(Image.fromarray(((noise + 3) * 40).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC)) / 255 - .5
    base += noise[..., None] * 18 + rng.normal(0, 3, (H, W, 1))
    im = Image.fromarray(base.clip(0, 255).astype('uint8'))
    d = ImageDraw.Draw(im)
    torn(d, [(-40, -40), (300, -40), (250, 120), (-40, 160)], (150, 109, 80), seed=1)
    torn(d, [(930, -40), (1120, -40), (1120, 170), (1050, 150)], (110, 150, 120), seed=2)
    torn(d, [(820, 1690), (1120, 1620), (1120, 1960), (800, 1960)], (150, 109, 80), seed=3)
    return im

_emoji = {}
def emoji_img(ch, size):
    k = (ch, size)
    if k not in _emoji:
        f = ImageFont.truetype(F_EMOJI, 109)
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor='mm')
        im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
        _emoji[k] = im
    return _emoji[k]

def tag(text, size, fill=YELLOW, fg=INK, angle=0, pad=(34, 16), f=F_BLACK, maxw=960):
    while size > 16 and font(f, size).getlength(text) + pad[0] * 2 > maxw: size -= 2
    fnt = font(f, size)
    l, t, r, b = fnt.getbbox(text)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w + 16, h + 16], fill=(0, 0, 0, 60))  # shadow
    d.rectangle([8, 8, w + 8, h + 8], fill=fill)
    d.text((8 + pad[0] - l, 8 + pad[1] - t), text, font=fnt, fill=fg)
    if angle: im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    return im

def paste_c(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def text_c(d, xy, s, f, size, fill=INK, anchor='mm', spacing=10, maxw=980):
    while size > 16 and max(font(f, size).getlength(l) for l in s.split('\n')) > maxw: size -= 2
    d.multiline_text(xy, s, font=font(f, size), fill=fill, anchor=anchor, align='center', spacing=spacing)

# ---------- audio ----------
def tts(lines):
    from kokoro_onnx import Kokoro
    k = Kokoro(f'{KOK}/kokoro-v1.0.onnx', f'{KOK}/voices-v1.0.bin')
    outs = []
    for s in lines:
        a, sr = k.create(s, voice=VOICE, speed=SPEED, lang='en-us')
        a = np.asarray(a, dtype=np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, nz[0] - 600): nz[-1] + 1200] if len(nz) else a
        outs.append(a)
    return outs

def sfx_pop(sr=SR):
    t = np.arange(int(.09 * sr)) / sr
    return (np.sin(2 * np.pi * (900 - 4000 * t) * t) * np.exp(-t * 45) * .5).astype(np.float32)
def sfx_whoosh(sr=SR, dur=.35):
    n = int(dur * sr); x = np.random.default_rng(1).normal(0, 1, n)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    x = np.convolve(x, np.ones(30) / 30, 'same')
    return (x * env * .35).astype(np.float32)
def sfx_riser(sr=SR, dur=.9):
    n = int(dur * sr); t = np.arange(n) / sr
    f = 300 + 900 * (t / dur) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * (t / dur) ** 2 * .18).astype(np.float32)
def sfx_hit(sr=SR):
    t = np.arange(int(.7 * sr)) / sr
    thump = np.sin(2 * np.pi * (110 - 60 * t) * t) * np.exp(-t * 9) * .7
    ding = (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 6) * .16
    return (thump + ding).astype(np.float32)

def music_bed(dur, sr=SR):
    n = int(dur * sr); t = np.arange(n) / sr; out = np.zeros(n, np.float32)
    bpm = 100; beat = 60 / bpm
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    for i in range(int(dur / beat) + 1):
        st = int(i * beat * sr); ch = chords[(i // 4) % 4]
        seg = np.arange(min(int(beat * sr), n - st)) / sr
        if len(seg) <= 0: break
        env = np.exp(-seg * 3.2)
        tone = sum(np.sin(2 * np.pi * f * seg) + .3 * np.sin(4 * np.pi * f * seg) for f in ch) / 3
        out[st:st + len(seg)] += (tone * env * .06).astype(np.float32)
        if i % 2 == 0:  # soft kick
            k = np.sin(2 * np.pi * (90 - 50 * seg) * seg) * np.exp(-seg * 14) * .18
            out[st:st + len(seg)] += k.astype(np.float32)
        hh = np.random.default_rng(i).normal(0, 1, len(seg)) * np.exp(-seg * 60) * .015
        out[st:st + len(seg)] += hh.astype(np.float32)
    return out

# ---------- reel ----------
def build(reel, preview=False):
    beats = reel['beats']
    voices = tts([b['say'] for b in beats])
    gap, lead = 0.10, 0.08
    t = lead; starts = []
    for v in voices:
        starts.append(t); t += len(v) / SR + gap
    total = t + 0.7
    # audio mix
    n = int(total * SR); mix = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for s, v in zip(starts, voices):
        i = int(s * SR); mix[i:i + len(v)] += v[:n - i]
    def add(x, at):
        i = int(at * SR); sfx[i:i + len(x)] += x[:max(0, n - i)]
    for b, s in zip(beats, starts):
        if b['op'] == 'seg': add(sfx_pop(), s + .05)
        if b['op'] in ('guess', 'fact', 'end'): add(sfx_whoosh(), max(0, s - .15))
        if b['op'] == 'reveal': add(sfx_riser(), max(0, s - .9)); add(sfx_hit(), s)
        if b['op'] == 'hook': add(sfx_hit() * .6, s)
    bed = music_bed(total)
    duck = np.ones(n, np.float32)
    env = np.convolve((np.abs(mix) > .02).astype(np.float32), np.ones(4000) / 4000, 'same')
    duck = 1 - .45 * np.clip(env * 3, 0, 1)
    final = mix * 1.0 + sfx + bed * duck
    final = final / max(1e-6, np.abs(final).max()) * .89
    wav = f"{WORK}/{reel['id']}.wav"; sf.write(wav, final, SR)

    bg = paper_bg().convert('RGBA')
    ep = tag(f"#{reel['num']}", 34, fill=RED, fg=CREAM, angle=-4, pad=(16, 8))
    brand = tag('WHERE YOUR MONEY GOES', 20, fill=INK, fg=CREAM, pad=(14, 6), f=F_BOLD)
    em_big = emoji_img(reel['emoji'], 380); em_small = emoji_img(reel['emoji'], 200)
    price_tag = tag(reel['price'], 64, angle=12)
    banner = tag(reel['banner'], 60, fill=RED, fg=CREAM, angle=-1.5, pad=(36, 18))

    # bar geometry
    BX0, BX1, BY0, BY1 = 110, 380, 330, 1430
    segs = [b for b in beats if b['op'] in ('seg', 'reveal')]
    ys = []; y = BY0
    for s in segs:
        h = s['frac'] * (BY1 - BY0); ys.append((y, y + h)); y += h
    # label positions: centered on segment, pushed down to avoid overlap, then up if overflow
    lab = []; last = 0
    for (a, b) in ys:
        c = max((a + b) / 2, last + 175); lab.append(c); last = c
    over = lab[-1] - 1500
    if over > 0:
        for i in range(len(lab) - 1, -1, -1):
            lab[i] -= over;
            if i and lab[i] - lab[i - 1] < 175: over = lab[i - 1] - (lab[i] - 175)
            else: break

    def beat_at(tt):
        i = 0
        for k, s in enumerate(starts):
            if tt >= s: i = k
        return i

    subs = []  # (start, end, text)
    for b, s, v in zip(beats, starts, voices):
        words = b['say'].split(); dur = len(v) / SR
        chunks, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or w[-1] in '.,?:': chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) for c in chunks); acc = 0
        for c in chunks:
            a = s + dur * acc / tot; acc += len(c); subs.append((a, s + dur * acc / tot, c))

    seg_start = {id(b): s for b, s in zip(beats, starts)}
    reveal_t = next(s for b, s in zip(beats, starts) if b['op'] == 'reveal')
    first_bar = next(s for b, s in zip(beats, starts) if b['op'] == 'seg')
    fact_t = next((s for b, s in zip(beats, starts) if b['op'] == 'fact'), None)
    end_t = next(s for b, s in zip(beats, starts) if b['op'] == 'end')
    fact_b = next((b for b in beats if b['op'] == 'fact'), None)
    end_b = beats[-1]

    def frame(tt):
        im = bg.copy(); d = ImageDraw.Draw(im)
        if tt < first_bar:
            # HOOK scene
            k = ease_back((tt + .15) / .45)
            text_c(d, (W / 2, 250), reel['item'], F_BLACK, 66)
            bob = math.sin(tt * 2.2) * 10
            paste_c(im, em_big, W / 2, 680 + bob, scale=.6 + .4 * k)
            paste_c(im, price_tag, W / 2 + 230, 470, scale=k)
            text_c(d, (W / 2, 1060), reel['ask'] + ':', F_SEMI, 60, fill=SUB)
            wob = math.sin(tt * 9) * 4 if tt > starts[1] else 0
            pulse = 1 + .05 * math.sin(tt * 6)
            q = tag('$ ??', 120, angle=-3 + wob)
            paste_c(im, q, W / 2, 1230, scale=pulse * ease_back((tt + .2) / .4))
            if tt >= starts[1]:
                kk = ease_back((tt - starts[1]) / .35)
                g = tag('Lock in your guess 👇'.replace(' 👇', ''), 52, fill=RED, fg=CREAM, angle=2, pad=(30, 14), f=F_BLACK)
                paste_c(im, g, W / 2, 1480, scale=kk)
                # 3-dot countdown
                el = tt - starts[1]
                for i in range(3):
                    on = el > i * .6
                    d.ellipse([W/2 - 70 + i*70 - 14, 1590 - 14, W/2 - 70 + i*70 + 14, 1590 + 14], fill=RED if on else HIDDEN)
        elif fact_t is None or tt < fact_t:
            # BAR scene
            paste_c(im, banner, W / 2, 175, scale=ease_back((tt - first_bar) / .35))
            d.rectangle([BX0 - 26, BY0 - 26, BX1 + 26, BY1 + 26], fill=CREAM)
            d.rectangle([BX0, BY0, BX1, BY1], fill=HIDDEN)
            for i, (s, (a, b)) in enumerate(zip(segs, ys)):
                st = seg_start[id(s)]
                if s['op'] == 'reveal':
                    if tt < st:
                        # hidden slot pulses with ??
                        p = .5 + .5 * math.sin(tt * 6)
                        col = tuple(int(HIDDEN[j] * (1 - .25 * p) + YELLOW[j] * .25 * p) for j in range(3))
                        d.rectangle([BX0, a, BX1, b], fill=col)
                        for yy in range(int(a), int(b), 26):
                            d.line([BX0, yy, BX1, yy + 26], fill=(190, 175, 150), width=3)
                        cy = lab[i]
                        d.line([BX1 + 8, (a + b) / 2, BX1 + 70, cy], fill=INK, width=3)
                        d.text((BX1 + 95, cy - 20), '$ ??', font=font(F_BLACK, 84), fill=RED, anchor='ls')
                        d.text((BX1 + 95, cy + 40), reel['ask'], font=font(F_BOLD, 44), fill=INK, anchor='ls')
                        continue
                    k = ease_out((tt - st) / .5)
                    d.rectangle([BX0, a, BX1, a + (b - a) * k], fill=YELLOW)
                    flash = max(0, 1 - (tt - st) / .25)
                    if flash: d.rectangle([0, 0, W, H], fill=None)
                else:
                    if tt < st: continue
                    k = ease_out((tt - st) / .4)
                    d.rectangle([BX0, a - (1 - k) * 200, BX1, b - (1 - k) * 200], fill=s['color'])
                cy = lab[i]; ka = ease_out((tt - st - .1) / .35); off = (1 - ka) * 120
                d.line([BX1 + 8, (a + b) / 2, BX1 + 70, cy], fill=INK, width=3)
                d.ellipse([BX1 + 2, (a + b) / 2 - 8, BX1 + 18, (a + b) / 2 + 8], fill=INK)
                d.text((BX1 + 95 + off, cy - 20), s['amt'], font=font(F_BLACK, 84 if s['op'] == 'reveal' else 66), fill=RED if s['op'] == 'reveal' else INK, anchor='ls')
                d.text((BX1 + 95 + off, cy + 32), s['label'], font=font(F_BOLD, 42), fill=INK, anchor='ls')
                if s['sub']: d.text((BX1 + 95 + off, cy + 78), s['sub'], font=font(F_REG, 34), fill=SUB, anchor='ls')
            if tt >= reveal_t:
                k = ease_back((tt - reveal_t) / .4)
                shake = math.sin((tt - reveal_t) * 60) * 14 * max(0, 1 - (tt - reveal_t) / .5)
                st_tag = tag(reel['answer'], 120, angle=-4)
                paste_c(im, st_tag, W / 2 + shake, 1572, scale=(2.2 - 1.2 * k) if k < 1 else 1, alpha=min(1, (tt - reveal_t) / .12))
                d = ImageDraw.Draw(im)
        elif tt < end_t:
            # FACT scene
            k = ease_back((tt - fact_t) / .45)
            paste_c(im, em_small, W / 2, 470, scale=k)
            paste_c(im, tag(fact_b['big'], 190, angle=-3), W / 2, 820, scale=k)
            k2 = ease_out((tt - fact_t - .3) / .4)
            text_c(d, (W / 2, 1050 + (1 - k2) * 60), fact_b['line1'], F_BOLD, 54)
            text_c(d, (W / 2, 1140 + (1 - k2) * 60), fact_b['line2'], F_REG, 44, fill=SUB)
        if tt >= end_t:
            im = bg.copy(); d = ImageDraw.Draw(im)
            k = ease_back((tt - end_t) / .4)
            paste_c(im, em_small, W / 2, 520, scale=k)
            text_c(d, (W / 2, 800), end_b['send'], F_BLACK, 62, spacing=16)
            k2 = ease_back((tt - end_t - .5) / .4)
            pre = "Tomorrow's video on "
            if end_b['tease'].startswith(pre):
                if k2 > 0: text_c(d, (W / 2, 1010), "Tomorrow's video on", F_BOLD, 46, fill=RED)
                paste_c(im, tag(end_b['tease'][len(pre):], 54, fill=RED, fg=CREAM, angle=-2, pad=(30, 16)), W / 2, 1100, scale=k2)
            else:
                paste_c(im, tag(end_b['tease'], 46, fill=RED, fg=CREAM, angle=-2, pad=(28, 14)), W / 2, 1060, scale=k2)
            text_c(d, (W / 2, 1240), 'Follow @price_unfolded', F_SEMI, 42, fill=SUB)
            text_c(d, (W / 2, 1420), reel['source'], F_REG, 26, fill=SUB)
        # chrome
        paste_c(im, ep, W - 120, 1780)
        paste_c(im, brand, W / 2, 1855)
        # subtitles (sound-off viewers), not on end card
        if tt < end_t:
            cur = next((c for a, b, c in subs if a <= tt < b), None)
            if cur:
                f = font(F_BLACK, 50); l, t_, r, b_ = d.textbbox((0, 0), cur, font=f)
                wdt = r - l + 50; cx, cy = W / 2, 1700
                d.rounded_rectangle([cx - wdt / 2, cy - 45, cx + wdt / 2, cy + 45], 18, fill=(35, 25, 20))
                d.text((cx, cy), cur, font=f, fill=CREAM, anchor='mm')
        return im.convert('RGB')

    if preview:
        pts = [starts[0] + .6, starts[1] + .8] + [s + .7 for s in starts[2:]] + [total - .3]
        for i, p in enumerate(pts): frame(p).resize((360, 640)).save(f"{WORK}/{reel['id']}_p{i}.jpg")
        return wav, total
    mp4 = os.path.join(OUT, f"{reel['id']}.mp4")
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                          '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    frame(0.0).save(os.path.join(OUT, f"{reel['id']}_cover.jpg"), quality=90)
    return mp4, total

if __name__ == '__main__':
    which = sys.argv[1]; prev = '--preview' in sys.argv
    for r in REELS:
        if which in ('all', r['id']):
            print(r['id'], build(r, preview=prev))
