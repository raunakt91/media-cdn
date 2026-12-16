"""Price Unfolded v2 renderer: cost-vs-price build-ups (product-shaped fill), then-vs-now, fair-or-not.
usage: python3 render2.py <reel_id|all> [--preview]
"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw
import soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from render import (W, H, FPS, SR, WORK, font, F_BLACK, F_BOLD, F_SEMI, F_REG, INK, SUB, YELLOW, RED, CREAM, HIDDEN,
                    ease_out, ease_back, paper_bg, emoji_img, tag, paste_c, text_c, tts,
                    sfx_pop, sfx_whoosh, sfx_riser, sfx_hit, music_bed)
from scripts2 import REELS
OUT = os.path.dirname(os.path.abspath(__file__))

# product silhouettes inside box x 90..410, y 300..1440
def shape_mask(kind):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    if kind == 'bottle':
        cx = 250
        d.rounded_rectangle([cx - 150, 640, cx + 150, 1440], 46, fill=255)          # body
        d.polygon([(cx - 150, 700), (cx - 46, 470), (cx + 46, 470), (cx + 150, 700)], fill=255)  # shoulders
        d.rectangle([cx - 46, 300, cx + 46, 500], fill=255)                          # neck
    elif kind == 'bucket':
        d.polygon([(70, 420), (430, 420), (380, 1440), (120, 1440)], fill=255)
        for i in range(7):  # popcorn puffs on top
            x = 95 + i * 52; d.ellipse([x - 40, 330 + (i % 2) * 30, x + 40, 410 + (i % 2) * 30], fill=255)
    else:
        d.rectangle([110, 330, 380, 1430], fill=255)
    return m

def shape_extent(kind):
    return {'bottle': (300, 1440), 'bucket': (330, 1440)}.get(kind, (330, 1430))

def build(reel, preview=False):
    beats = reel['beats']
    voices = tts([b['say'] for b in beats])
    gap, lead = 0.10, 0.08
    t = lead; starts = []
    for v in voices: starts.append(t); t += len(v) / SR + gap
    total = t + 0.7
    n = int(total * SR); mix = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for s, v in zip(starts, voices):
        i = int(s * SR); mix[i:i + len(v)] += v[:n - i]
    def add(x, at):
        i = int(at * SR); sfx[i:i + len(x)] += x[:max(0, n - i)]
    for b, s in zip(beats, starts):
        op = b['op']
        if op in ('seg', 'row', 'wage_l', 'wage_r'): add(sfx_pop(), s + .05)
        if op in ('guess', 'fact', 'end'): add(sfx_whoosh(), max(0, s - .15))
        if op.startswith('reveal'): add(sfx_riser(), max(0, s - .9)); add(sfx_hit(), s)
        if op == 'hook': add(sfx_hit() * .6, s)
    bed = music_bed(total)
    env = np.convolve((np.abs(mix) > .02).astype(np.float32), np.ones(4000) / 4000, 'same')
    final = mix + sfx + bed * (1 - .45 * np.clip(env * 3, 0, 1))
    final = final / max(1e-6, np.abs(final).max()) * .89
    wav = f"{WORK}/{reel['id']}.wav"; sf.write(wav, final, SR)

    bg = paper_bg().convert('RGBA')
    ep = tag(f"#{reel['num']}", 34, fill=RED, fg=CREAM, angle=-4, pad=(16, 8))
    brand = tag('WHERE YOUR MONEY GOES', 20, fill=INK, fg=CREAM, pad=(14, 6), f=F_BOLD)
    em_big = emoji_img(reel['emoji'], 380); em_small = emoji_img(reel['emoji'], 200); em_mid = emoji_img(reel['emoji'], 260)
    S = {b['op']: s for b, s in zip(beats, starts)}  # first start per op
    first = lambda op: next((s for b, s in zip(beats, starts) if b['op'] == op), None)
    end_t = first('end'); fact_t = first('fact'); end_b = beats[-1]; fact_b = next((b for b in beats if b['op'] == 'fact'), None)
    main_t = starts[2]

    # subtitles
    subs = []
    for b, s, v in zip(beats, starts, voices):
        words = b['say'].split(); dur = len(v) / SR; chunks, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or w[-1] in '.,?:': chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) for c in chunks); acc = 0
        for c in chunks:
            a = s + dur * acc / tot; acc += len(c); subs.append((a, s + dur * acc / tot, c))

    # layers geometry
    if reel['scene'] == 'layers':
        kind = reel['shape']; mask = shape_mask(kind); top, bot = shape_extent(kind)
        segs = [b for b in beats if b['op'] in ('seg', 'reveal')]
        # fill from the bottom: first seg at bottom; answer (reveal) at the top
        ys = []; y = bot
        for s in segs:
            h = s['frac'] * (bot - top); ys.append((y - h, y)); y -= h
        lab = []; last = 10 ** 9
        for (a, b) in ys:  # bottom-up, keep >= 165 px apart
            c = min((a + b) / 2, last - 165); lab.append(c); last = c
        if lab and lab[-1] < 330:
            sh = 330 - lab[-1]; lab = [l + sh for l in lab]
        seg_start = {id(b): s for b, s in zip(beats, starts)}
        outline = mask.filter(__import__('PIL.ImageFilter', fromlist=['x']).MaxFilter(25))

    def hook_scene(im, d, tt):
        k = ease_back((tt + .15) / .45)
        text_c(d, (W / 2, 250), reel['item'], F_BLACK, 66)
        paste_c(im, em_big, W / 2, 680 + math.sin(tt * 2.2) * 10, scale=.6 + .4 * k)
        if reel.get('price'): paste_c(im, tag(reel['price'], 64, angle=12), W / 2 + 230, 470, scale=k)
        text_c(d, (W / 2, 1060), reel['ask'] + ':', F_SEMI, 60, fill=SUB)
        wob = math.sin(tt * 9) * 4 if tt > starts[1] else 0
        paste_c(im, tag('$ ??', 120, angle=-3 + wob), W / 2, 1230, scale=(1 + .05 * math.sin(tt * 6)) * ease_back((tt + .2) / .4))
        if reel.get('verdict') and tt < starts[1]:
            paste_c(im, tag(reel['verdict'], 50, fill=INK, fg=YELLOW, angle=3, pad=(26, 12)), W / 2, 1460, scale=ease_back((tt - .6) / .35))
        if tt >= starts[1]:
            paste_c(im, tag('Lock in your guess', 52, fill=RED, fg=CREAM, angle=2, pad=(30, 14)), W / 2, 1480, scale=ease_back((tt - starts[1]) / .35))
            el = tt - starts[1]
            for i in range(3):
                d.ellipse([W/2 - 84 + i*70, 1576, W/2 - 56 + i*70, 1604], fill=RED if el > i * .6 else HIDDEN)

    def layers_scene(im, d, tt):
        paste_c(im, tag(reel['banner'], 60, fill=RED, fg=CREAM, angle=-1.5, pad=(36, 18)), W / 2, 175, scale=ease_back((tt - main_t) / .35))
        # outline + empty glass
        ol = Image.new('RGBA', (W, H), CREAM + (255,)); im.paste(ol, (0, 0), outline)
        fill = Image.new('RGBA', (W, H), HIDDEN + (255,)); fd = ImageDraw.Draw(fill)
        rev_t = None
        for i, (s, (a, b)) in enumerate(zip(segs, ys)):
            st = seg_start[id(s)]
            if s['op'] == 'reveal':
                rev_t = st
                if tt < st:
                    p = .5 + .5 * math.sin(tt * 6)
                    col = tuple(int(HIDDEN[j] * (1 - .3 * p) + YELLOW[j] * .3 * p) for j in range(3))
                    fd.rectangle([0, a, W, b], fill=col)
                    for yy in range(int(a) - 40, int(b), 26): fd.line([0, yy, 500, yy + 60], fill=(190, 175, 150), width=3)
                else:
                    k = ease_out((tt - st) / .5); fd.rectangle([0, b - (b - a) * k, W, b], fill=YELLOW)
            elif tt >= st:
                k = ease_out((tt - st) / .45)
                fd.rectangle([0, b - (b - a) * k, W, b], fill=s['color'])
                fd.line([0, a, W, a], fill=(250, 245, 232), width=3) if k > .95 else None
        im.paste(fill, (0, 0), mask)
        d = ImageDraw.Draw(im)
        for i, (s, (a, b)) in enumerate(zip(segs, ys)):
            st = seg_start[id(s)]; cy = lab[i]; mid = (a + b) / 2; xa = 430
            if s['op'] == 'reveal' and tt < st:
                d.line([400, mid, xa + 30, cy], fill=INK, width=3)
                d.text((xa + 50, cy - 18), '$ ??', font=font(F_BLACK, 84), fill=RED, anchor='ls')
                d.text((xa + 50, cy + 36), reel['ask'], font=font(F_BOLD, 42), fill=INK, anchor='ls')
                continue
            if tt < st: continue
            ka = ease_out((tt - st - .1) / .35); off = (1 - ka) * 120
            d.line([400, mid, xa + 30, cy], fill=INK, width=3); d.ellipse([392, mid - 8, 408, mid + 8], fill=INK)
            rv = s['op'] == 'reveal'
            d.text((xa + 50 + off, cy - 18), s['amt'], font=font(F_BLACK, 84 if rv else 64), fill=RED if rv else INK, anchor='ls')
            d.text((xa + 50 + off, cy + 30), s['label'], font=font(F_BOLD, 40), fill=INK, anchor='ls')
            if s.get('sub'): d.text((xa + 50 + off, cy + 74), s['sub'], font=font(F_REG, 32), fill=SUB, anchor='ls')
        if rev_t is not None and tt >= rev_t:
            k = ease_back((tt - rev_t) / .4); shake = math.sin((tt - rev_t) * 60) * 14 * max(0, 1 - (tt - rev_t) / .5)
            paste_c(im, tag(reel['answer'], 120, angle=-4), W / 2 + 150 + shake, 1560, scale=(2.2 - 1.2 * k) if k < 1 else 1, alpha=min(1, (tt - rev_t) / .12))

    def versus_scene(im, d, tt):
        L, R = reel['left'], reel['right']
        text_c(d, (W / 2, 200), reel['item'], F_BLACK, 66)
        k0 = ease_back((tt + .15) / .45)
        for side, c, cx in (('l', L, 280), ('r', R, 800)):
            d.text((cx, 380), c['year'], font=font(F_BLACK, 92), fill=RED, anchor='mm')
            paste_c(im, em_mid, cx, 600 + math.sin(tt * 2 + (cx > 500)) * 8, scale=.7 + .3 * k0)
            paste_c(im, tag(c['price'], 76, angle=-4 if side == 'l' else 4), cx, 820, scale=k0)
            wt = first('wage_' + side)
            if wt is not None and tt >= wt:
                ka = ease_back((tt - wt) / .35)
                d.text((cx, 960), 'min. wage', font=font(F_SEMI, 40), fill=SUB, anchor='mm')
                paste_c(im, tag(c['wage'], 56, fill=CREAM, angle=0, pad=(22, 10)), cx, 1040, scale=ka)
            rt = first('reveal_' + side)
            d.text((cx, 1190), 'work to buy one', font=font(F_SEMI, 40), fill=SUB, anchor='mm')
            if rt is None or tt < rt:
                paste_c(im, tag('?? min', 78, fill=HIDDEN, angle=-2), cx, 1290, scale=1 + .05 * math.sin(tt * 6))
            else:
                k = ease_back((tt - rt) / .4); shake = math.sin((tt - rt) * 60) * 12 * max(0, 1 - (tt - rt) / .5)
                paste_c(im, tag(c['mins'], 92, angle=-3), cx + shake, 1290, scale=(2 - k) if k < 1 else 1)
        d.line([W / 2, 340, W / 2, 1360], fill=(190, 175, 150), width=4)
        if starts[1] <= tt < first('wage_l'):
            paste_c(im, tag('Lock in your guess', 52, fill=RED, fg=CREAM, angle=2, pad=(30, 14)), W / 2, 1480, scale=ease_back((tt - starts[1]) / .35))
        elif tt < starts[1]:
            paste_c(im, tag(reel['verdict'], 50, fill=INK, fg=YELLOW, angle=3, pad=(26, 12)), W / 2, 1480, scale=ease_back((tt - .6) / .35))

    def calc_scene(im, d, tt):
        paste_c(im, em_small, W / 2, 330, scale=1)
        text_c(d, (W / 2, 500), reel['item'], F_BLACK, 62)
        rows = [b for b in beats if b['op'] in ('row', 'reveal')]
        for i, r in enumerate(rows):
            st = next(s for b, s in zip(beats, starts) if b is r)
            y = 680 + i * 190
            if r['op'] == 'reveal':
                d.line([200, y - 70, 880, y - 70], fill=INK, width=5)
                if tt < st:
                    paste_c(im, tag('$ ??', 110, angle=-3), W / 2, y + 30, scale=1 + .05 * math.sin(tt * 6))
                    d.text((W / 2, y + 140), reel['ask'], font=font(F_BOLD, 44), fill=INK, anchor='mm')
                else:
                    k = ease_back((tt - st) / .4); shake = math.sin((tt - st) * 60) * 14 * max(0, 1 - (tt - st) / .5)
                    paste_c(im, tag(r['amt'], 130, angle=-3), W / 2 + shake, y + 30, scale=(2.2 - 1.2 * k) if k < 1 else 1)
                    d.text((W / 2, y + 150), r['label'], font=font(F_BOLD, 44), fill=INK, anchor='mm')
                continue
            if tt < st: continue
            ka = ease_out((tt - st) / .35); off = (1 - ka) * 150
            d.text((150 - off, y), r['label'], font=font(F_BOLD, 50), fill=SUB, anchor='lm')
            d.text((930 + off, y), r['amt'], font=font(F_BLACK, 88), fill=INK, anchor='rm')

    def fact_scene(im, d, tt):
        k = ease_back((tt - fact_t) / .45)
        paste_c(im, em_small, W / 2, 470, scale=k)
        paste_c(im, tag(fact_b['big'], 190, angle=-3), W / 2, 820, scale=k)
        k2 = ease_out((tt - fact_t - .3) / .4)
        text_c(d, (W / 2, 1050 + (1 - k2) * 60), fact_b['line1'], F_BOLD, 54)
        text_c(d, (W / 2, 1140 + (1 - k2) * 60), fact_b['line2'], F_REG, 44, fill=SUB)

    def end_scene(im, d, tt):
        k = ease_back((tt - end_t) / .4)
        paste_c(im, em_small, W / 2, 360, scale=k)
        paste_c(im, tag(reel['verdict'], 76, fill=INK, fg=YELLOW, angle=-2, pad=(34, 18)), W / 2, 600, scale=k)
        text_c(d, (W / 2, 700), 'Comment below', F_BOLD, 44, fill=SUB)
        k1 = ease_out((tt - end_t - .3) / .4)
        text_c(d, (W / 2, 850 + (1 - k1) * 40), end_b['send'], F_BLACK, 52, spacing=14)
        k2 = ease_back((tt - end_t - .6) / .4)
        pre = "Tomorrow's video on "
        if end_b['tease'].startswith(pre):
            if k2 > 0: text_c(d, (W / 2, 1040), "Tomorrow's video on", F_BOLD, 46, fill=RED)
            paste_c(im, tag(end_b['tease'][len(pre):], 54, fill=RED, fg=CREAM, angle=-2, pad=(30, 16)), W / 2, 1130, scale=k2)
        else:
            paste_c(im, tag(end_b['tease'], 48, fill=RED, fg=CREAM, angle=-2, pad=(28, 14)), W / 2, 1100, scale=k2)
        text_c(d, (W / 2, 1270), 'Follow @price_unfolded', F_SEMI, 42, fill=SUB)
        text_c(d, (W / 2, 1440), reel['source'], F_REG, 26, fill=SUB)

    def frame(tt):
        im = bg.copy(); d = ImageDraw.Draw(im)
        sc = reel['scene']
        if tt >= end_t: end_scene(im, d, tt)
        elif fact_t is not None and tt >= fact_t: fact_scene(im, d, tt)
        elif sc == 'versus': versus_scene(im, d, tt)
        elif tt < main_t: hook_scene(im, d, tt)
        elif sc == 'layers': layers_scene(im, d, tt)
        else: calc_scene(im, d, tt)
        d = ImageDraw.Draw(im)
        paste_c(im, ep, W - 120, 1780); paste_c(im, brand, W / 2, 1855)
        if tt < end_t:
            cur = next((c for a, b, c in subs if a <= tt < b), None)
            if cur:
                f = font(F_BLACK, 50); l, t_, r, b_ = d.textbbox((0, 0), cur, font=f)
                wdt = r - l + 50
                d.rounded_rectangle([W / 2 - wdt / 2, 1655, W / 2 + wdt / 2, 1745], 18, fill=(35, 25, 20))
                d.text((W / 2, 1700), cur, font=f, fill=CREAM, anchor='mm')
        return im.convert('RGB')

    if preview:
        pts = [s + .9 for s in starts] + [total - .3]
        for i, p in enumerate(pts): frame(p).resize((360, 640)).save(f"{WORK}/v2_{reel['id']}_p{i}.jpg")
        return wav, total
    mp4 = os.path.join(OUT, f"{reel['id']}.mp4")
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                          '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k',
                          '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    frame(0.0).save(os.path.join(OUT, f"{reel['id']}_cover.jpg"), quality=90)
    return mp4, total

if __name__ == '__main__':
    which = sys.argv[1]; prev = '--preview' in sys.argv
    for r in REELS:
        if which in ('all', r['id']): print(r['id'], build(r, preview=prev))
