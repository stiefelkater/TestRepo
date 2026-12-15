import subprocess, sys, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__)) + '/'
SONG = D + 'audio/song.mp3'
OUT = D + 'out/ideate-create-automate-photo.mp4'
os.makedirs(D + 'out', exist_ok=True)
W, H, FPS, DUR = 1280, 720, 25, 72.5
PREVIEW = [float(x) for x in sys.argv[1:]]  # times to dump as PNG instead of encoding

FM = D + 'fonts/PermanentMarker.ttf'
FJ = D + 'fonts/JetBrainsMono.ttf'
FI = D + 'fonts/InterTight.ttf'

group = Image.open(D + 'images/group.png').convert('RGB')
GCARDS = [(85, 377, 313, 542), (414, 364, 634, 524), (731, 423, 950, 580), (1058, 387, 1288, 551)]
def find_card(img):
    """Largest bright, low-saturation rectangle in the lower part of a close-up: the blank card."""
    from scipy import ndimage
    a = np.asarray(img).astype(int); mx = a.max(2); mn = a.min(2)
    m = ndimage.binary_opening((mx > 150) & ((mx - mn) < 35), iterations=3)
    lab, n = ndimage.label(m); best = None
    for i, s in enumerate(ndimage.find_objects(lab)):
        w = s[1].stop - s[1].start; h = s[0].stop - s[0].start
        if w * h > 20000 and (lab[s] == i + 1).mean() > 0.7 and (best is None or w * h > best[0]):
            best = (w * h, (s[1].start, s[0].start, s[1].stop, s[0].stop))
    return best[1] if best else None

# Close-ups: p1/p2 made 2026-12-15. p3/p4 are used automatically once they exist in images/.
CLOSE = {0: (Image.open(D + 'images/p1.png').convert('RGB'), (456, 468, 899, 768)),
         1: (Image.open(D + 'images/p2.png').convert('RGB'), (493, 453, 895, 743))}
CROP = {2: (440, 150, 1240, 600), 3: (536, 80, 1376, 552)}  # fallback 16:9 zooms into the group shot
for idx, name in ((2, 'p3.png'), (3, 'p4.png')):
    if os.path.exists(D + 'images/' + name):
        im = Image.open(D + 'images/' + name).convert('RGB')
        box = find_card(im)
        if box:
            CLOSE[idx] = (im, box); CROP.pop(idx, None)
            print('using close-up', name, 'card', box)
        else:
            print('WARNING: no blank card found in', name, '- keeping the zoomed group shot')
TILT = [-2.0, 1.5, -1.0, 2.0]

# cue list: (time, word, who) who=-1 all/anchor, -2 end
SECS = [
 ('intro', 0, '> world.status: overly complicated', [(2.2, 'Monday'), (4.4, '9:58 am'), (6.6, 'Running'), (8.8, 'Late')], None),
 ('chaos', 11, '> 214 unread · 9 policy tabs · 3 meetings about the meeting',
  [(11.1, 'Complicate'), (12.24, 'Escalate'), (13.36, 'Inundate'), (14.38, 'Frustrate'), (15.58, 'Agitate'), (16.5, 'Exasperate'),
   (17.64, 'Debate'), (18.18, 'Debate'), (18.74, 'Debate'), (19.96, 'Hesitate'), (21.1, 'Too late')],
  ['Meeting moved (again)', 'Re: Re: Fwd: URGENT', 'Policy_v7_FINAL(2).pdf', '214 unread', 'Build failed', 'Expense report overdue',
   'New required field', 'Quick call?', 'Who owns this?', 'Reply all…', 'Calendar conflict']),
 ('ideate', 23.3, '> ai --ideate   turn a messy brainstorm into options worth testing',
  [(23.42, '*Ideate'), (24.42, 'Contemplate'), (25.52, 'Speculate'), (26.64, 'Formulate'), (27.86, 'Iterate'), (28.74, 'Collaborate'), (30.02, 'Validate'), (31.22, '*Ideate')],
  ['14 ideas · 3 worth testing', 'Assumptions flagged', 'Risks listed']),
 ('create', 34.3, '> ai --create   first drafts, code, decks and models in minutes',
  [(34.42, '*Create'), (35.52, 'Generate'), (36.7, 'Illustrate'), (37.74, 'Translate'), (38.86, 'Calculate'), (39.76, 'Accelerate'), (41.18, 'Elevate'), (42.24, '*Create')],
  ['Draft ready', 'Deck: 12 slides', 'PR opened', 'Model built']),
 ('automate', 45.5, '> ai --automate   hand the repetitive work to an agent, keep the judgment',
  [(45.6, '*Automate'), (46.66, 'Orchestrate'), (47.82, 'Integrate'), (48.9, 'Delegate'), (49.88, 'Eliminate'), (51.12, 'Liberate'), (52.2, 'Concentrate'), (53.36, '*Automate')],
  ['✓ Report sent', '✓ Tickets triaged', '✓ Invoices matched', '✓ Tests passing']),
 ('finale', 55.5, '> chaos.level: manageable',
  [(55.68, '*Ideate'), (56.68, '*Create'), (57.8, '*Automate'), (58.86, 'Celebrate'), (60.02, 'Feeling great'), (61.1, 'Clean slate'), (62.28, 'Up to date'), (63.36, 'G’day, mate')], None),
 ('outro', 64.6, '> your turn', [(64.9, '*Your move'), (65.9, '*Ideate?'), (66.8, '*Create?'), (67.7, '*Automate?'), (68.6, '#')], None),
]
ORDER = [1, 3, 0, 2]
LEAD = 0.04
cues = []  # dict(t, sec, word, who, toast)
k = 0
for si, (sid, st, cap, cl, toasts) in enumerate(SECS):
    n = 0
    for t, w in cl:
        if w == '#':
            cues.append(dict(t=t - LEAD, si=si, w='', who=-2, toast=None))
        elif w[0] == '*':
            cues.append(dict(t=t - LEAD, si=si, w=w[1:], who=-1, toast=None))
        else:
            cues.append(dict(t=t - LEAD, si=si, w=w, who=ORDER[k % 4], toast=(toasts[n % len(toasts)] if toasts else None)))
            k += 1; n += 1
# card state per cue
state = ['', '', '', '']
acc = [False] * 4
for c in cues:
    if c['who'] == -1:
        state = [c['w']] * 4; acc = [True] * 4
    elif c['who'] == -2:
        state = [''] * 4; acc = [False] * 4
    else:
        state = state[:]; acc = acc[:]
        state[c['who']] = c['w']; acc[c['who']] = False
    c['state'] = state; c['acc'] = acc

def fit_font(text, bw, bh):
    for size in range(160, 10, -2):
        f = ImageFont.truetype(FM, size)
        lines = text.split(' ') if len(text) > 11 and ' ' in text else [text]
        bb = [f.getbbox(l) for l in lines]
        tw = max(b[2] - b[0] for b in bb); th = sum(b[3] - b[1] for b in bb) + (len(lines) - 1) * size * 0.15
        if tw <= bw and th <= bh:
            return f, lines
    return ImageFont.truetype(FM, 12), [text]

def ink(img, box, text, red, tilt):
    if not text:
        return
    x0, y0, x1, y1 = box
    bw, bh = (x1 - x0), (y1 - y0)
    f, lines = fit_font(text, bw * 0.78, bh * 0.62)
    layer = Image.new('L', (bw, bh), 0)
    d = ImageDraw.Draw(layer)
    sz = f.size
    bbs = [f.getbbox(l) for l in lines]
    total = sum(b[3] - b[1] for b in bbs) + (len(lines) - 1) * sz * 0.15
    y = (bh - total) / 2
    for l, b in zip(lines, bbs):
        d.text(((bw - (b[2] - b[0])) / 2 - b[0], y - b[1]), l, font=f, fill=235)
        y += (b[3] - b[1]) + sz * 0.15
    layer = layer.rotate(tilt, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7))
    color = (178, 24, 38) if red else (24, 22, 26)
    img.paste(Image.new('RGB', (bw, bh), color), (x0, y0), layer)

plate_cache = {}
def plate(ci, shot):
    key = (ci, shot)
    if key in plate_cache:
        return plate_cache[key]
    c = cues[ci] if ci >= 0 else dict(state=['Ideate', 'Create', 'Automate', 'Celebrate'] if ci == -9 else [''] * 4, acc=[True, True, True, False] if ci == -9 else [False] * 4)
    if shot in CLOSE:
        im, box = CLOSE[shot]
        im = im.copy()
        ink(im, box, c['state'][shot], c['acc'][shot], TILT[shot])
    else:
        im = group.copy()
        for i in range(4):
            if shot in CROP and i != shot: continue
            ink(im, GCARDS[i], c['state'][i], c['acc'][i], TILT[i])
        if shot in CROP:
            x0, y0, x1, y1 = CROP[shot]
            im = im.crop((x0, y0, x1, y1)).resize((1376, 774), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
            # spotlight the subject, darken neighbours
            gx0, _, gx1, _ = GCARDS[shot]
            sx = ((gx0 + gx1) / 2 - x0) / (x1 - x0) * 1376
            xs = np.arange(1376)
            m = np.clip(1 - (np.abs(xs - sx) / 1376 - 0.17) * 2.2, 0.42, 1)
            arr = np.asarray(im).astype(np.float32) * m[None, :, None]
            im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    if len(plate_cache) > 12:
        plate_cache.pop(next(iter(plate_cache)))
    plate_cache[key] = im
    return im

# vignette and grain
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1.08 - 0.45 * np.clip(r - 0.45, 0, None) ** 1.4, 0.35, 1)[..., None]
rng = np.random.default_rng(7)

fj = ImageFont.truetype(FJ, 22)
ft = ImageFont.truetype(FI, 22); ft.set_variation_by_axes([600])
fend = ImageFont.truetype(FM, 74)
fsub = ImageFont.truetype(FI, 26); fsub.set_variation_by_axes([500])
fsmall = ImageFont.truetype(FI, 18); fsmall.set_variation_by_axes([400])

def cue_at(t):
    i = -1
    for j, c in enumerate(cues):
        if c['t'] <= t: i = j
        else: break
    return i

def sec_at(t):
    s = 0
    for i, S in enumerate(SECS):
        if t >= S[1]: s = i
    return s

def frame(t):
    i = cue_at(t)
    if i < 0:
        shot, start, end, ci = 'G', 0.0, cues[0]['t'], -1
    else:
        c = cues[i]
        ci = i
        shot = 'G' if c['who'] < 0 else c['who']
        start = c['t']; end = cues[i + 1]['t'] if i + 1 < len(cues) else DUR
    base = plate(ci, shot)
    # push-in
    p = min(1, (t - start) / max(0.5, end - start))
    if shot == 'G' and i < 0:
        z = 1.0 + 0.10 * (t / cues[0]['t'])
    else:
        z = 1.02 + 0.05 * (1 - (1 - p) ** 2)
    bw, bh = base.size
    cw = min(bw, bh * 16 / 9) / z; ch = cw * 9 / 16
    cx = bw / 2; cy = min(bh - ch / 2, max(ch / 2, bh / 2 + (bh * 0.02 if shot != 'G' else 0)))
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    im = base.resize((W, H), Image.BICUBIC, box=box)
    # cut flash on new card
    if i >= 0 and t - start < 0.08 and cues[i]['who'] != -2:
        im = ImageEnhance.Brightness(im).enhance(1.18)
    d = ImageDraw.Draw(im, 'RGBA')
    si = sec_at(t)
    sid, sst, cap = SECS[si][0], SECS[si][1], SECS[si][2]
    ending = i >= 0 and cues[i]['who'] == -2
    if ending:
        e = min(1, (t - cues[i]['t']) / 0.6)
        im = ImageEnhance.Brightness(im).enhance(1 - 0.6 * e)
        d = ImageDraw.Draw(im, 'RGBA')
        a = int(255 * e)
        parts = [('Ideate. ', (255, 255, 255)), ('Create. ', (255, 255, 255)), ('Automate.', (232, 52, 74))]
        tw = sum(fend.getlength(s) for s, _ in parts); x = (W - tw) / 2
        for s, col in parts:
            d.text((x, 270), s, font=fend, fill=col + (a,)); x += fend.getlength(s)
        s = 'Less chaos. More done.'
        d.text(((W - fsub.getlength(s)) / 2, 380), s, font=fsub, fill=(230, 230, 230, a))
        s = 'An unofficial spoof. Original words and music. Not affiliated with any band.'
        d.text(((W - fsmall.getlength(s)) / 2, 650), s, font=fsmall, fill=(190, 190, 190, a))
    else:
        # terminal caption, typed on
        n = int(max(0, t - sst) * 55)
        txt = cap[:n] + ('▌' if n < len(cap) else '')
        if txt:
            tw = fj.getlength(cap)
            d.rectangle((28, 24, 28 + tw + 28, 24 + 40), fill=(0, 0, 0, 185))
            d.text((42, 30), txt, font=fj, fill=(214, 255, 225, 255))
        # toast
        if i >= 0 and cues[i]['toast'] and t - cues[i]['t'] < 1.8:
            c = cues[i]; age = t - c['t']
            a = min(1, age / 0.15) * (1 if age < 1.4 else max(0, 1 - (age - 1.4) / 0.4))
            rr = random.Random(int(c['t'] * 100))
            tw0 = ft.getlength(c['toast']) + 36
            tx = rr.randint(40, 120) if rr.random() < 0.5 else W - tw0 - rr.randint(40, 120)
            ty = rr.randint(95, 170) - int(12 * age)
            good = c['toast'].startswith('✓')
            tw = ft.getlength(c['toast'])
            d.rounded_rectangle((tx, ty, tx + tw + 36, ty + 48), 12, fill=((217, 247, 228) if good else (255, 255, 255)) + (int(240 * a),))
            d.text((tx + 18, ty + 11), c['toast'], font=ft, fill=(20, 20, 20, int(255 * a)))
    arr = np.asarray(im).astype(np.float32)
    arr = arr * VIG
    arr += rng.normal(0, 9, (H, W, 1)).astype(np.float32)
    # faint scanlines
    arr[::3] *= 0.94
    return np.clip(arr, 0, 255).astype(np.uint8)

if PREVIEW:
    for t in PREVIEW:
        Image.fromarray(frame(t)).save(D + f'out/prev_{t:05.2f}.png')
    sys.exit()

ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', SONG, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', str(DUR), '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for f in range(N):
    ff.stdin.write(frame(f / FPS).tobytes())
    if f % 250 == 0: print(f, '/', N, flush=True)
ff.stdin.close(); ff.wait()
print('done', ff.returncode)
