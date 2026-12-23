"""Modo Rips v3 (2026-12-23): user's reference = black 9:16, centred window, 2-line hook with red + green words, meme b-roll dissolved over
the reel. Moment: "If we hit another one, what are you gonna do?" / "Burn down the city!" -> they hit it ($1,286).
B-roll: public-domain newsreel "Pooches on Parade in Miami" (archive.org SF172), procedural fire. Music: X-COOL 2 (user's Drive, BGSONGS).
Usage: modo3.py [safe]   safe = official footage only (no dogs)"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(3)
R = os.path.dirname(os.path.abspath(__file__)); SAFE = 'safe' in sys.argv; VID = 'm3city_safe' if SAFE else 'm3city'
SRC = f'{R}/footage/modo/modo.mp4'; DOG = f'{R}/footage/modo/broll/pooches_sf172.mpg'; RES = f'{R}/public/res'
WD = f'{R}/out/m3work/{VID}'; os.makedirs(WD, exist_ok=True)
F = 30; WW, WH, WY = 1080, 1200, 372
P = (280, 495, 560)   # app panel: centre x, centre y, crop width (1080p coords); height = width * WH/WW
# t0, t1, crop(cx, cy, w), opts. Audio is the source at t0..t1; broll=(dog t, alpha) replaces/dissolves only the picture.
S = [
 (129.10, 129.70, (940, 520, 800), dict(punch=1, shake=1)),
 (73.70, 75.40, (1060, 540, 972), {}),
 (75.40, 76.95, (1330, 480, 760), dict(punch=1, fire=.85)),
 (76.95, 77.75, (1080, 540, 860), dict(punch=1, fire=1, shake=1)),
 (77.75, 78.65, (1060, 540, 972), dict(broll=(12.35, 1, 95))),
 (78.95, 80.60, P, dict(whip=1)),
 (80.60, 82.90, P, dict(broll=(28.5, .6, 125), build=1)),
 (82.90, 84.18, (280, 495, 470), dict(build=2)),
 (84.18, 85.12, P, dict(punch=2, flash=1, shake=2)),
 (85.12, 85.80, (1080, 540, 900), dict(punch=1, pip=1, whip=1)),
 (85.80, 86.55, (1100, 540, 972), dict(broll=(45.0, 1, 170), pip=1, punch=1)),
 (86.55, 88.00, (1120, 520, 800), dict(punch=1, pip=1, shake=1)),
 (88.00, 88.62, (1150, 540, 900), dict(pip=1, fire=.7, punch=1)),
 (88.62, 89.40, (760, 540, 860), dict(pip=1, fire=.8)),
 (120.95, 122.75, (1130, 540, 900), dict(fire=1, whip=1, pip=1)),
]
T = [0]
for s in S: T.append(T[-1] + round((s[1] - s[0]) * F))
N = T[-1]; REV = T[8]; DUR = N / F
CAPT = [('IF WE HIT', 73.70, 74.24), ('ANOTHER ONE', 74.24, 74.74), ("WHAT ARE YOU", 74.74, 75.04), ('GONNA DO?', 75.04, 75.44),
        ('BURN DOWN', 75.50, 76.36), ('THE CITY!', 76.36, 77.0), ('HERE WE GO!', 79.0, 79.9), ('HERE WE GO!', 80.9, 81.7)]

def sh(*a, **k): return subprocess.run(a, check=True, **k)

def frames(src, t0, n, vf, w, h):
    r = sh('ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', src, '-vf', vf + f',fps={F},format=bgr24', '-frames:v', str(n), '-f', 'rawvideo', '-', capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    return a if len(a) >= n else np.concatenate([a, np.repeat(a[-1:], n - len(a), 0)])

def grade(im):
    x = im.astype(np.float32) / 255
    x = np.where(x > .7, .7 + (x - .7) * .62, x); x = np.clip((x - .5) * 1.14 + .51, 0, 1); g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.28, 0, 1)
    b = cv2.GaussianBlur(cv2.resize(np.maximum(x - .7, 0), (270, 300)), (0, 0), 9)          # glow on highlights
    return np.clip(x + .4 * cv2.resize(b, (WW, WH)), 0, 1)

rng = np.random.default_rng(3)
def tile_noise(n):
    z = np.zeros((n, n), np.float32)
    for o, a in ((8, .5), (16, .28), (32, .15), (64, .07)):
        g = rng.random((o, o), np.float32); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); z += a * cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC)
    return z
NZ, NZ2 = tile_noise(512), tile_noise(512)
def fire(k, amt):
    h, w = 300, 270; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = k / F
    wob = NZ2[((yy * 1.2 + t * 260).astype(int)) % 512, (xx * 1.1).astype(int) % 512] - .5
    n = NZ[((yy * 1.0 + t * 420).astype(int)) % 512, ((xx * 1.9 + wob * 70).astype(int)) % 512]
    d = 1 - yy / h; e = np.abs(xx / w - .5) * 2
    v = np.clip((n - .33) * 2.6 + 0.68 * amt - d * (2.5 - 1.15 * e ** 2), 0, 1); v = cv2.GaussianBlur(v, (0, 0), 1.2)
    f = np.stack([np.clip(v * 1.6 - 1.3, 0, .22), np.clip(v * 1.45 - .5, 0, .72), np.clip(v * 2.0, 0, .96)], 2)
    return cv2.resize(f, (WW, WH), interpolation=cv2.INTER_CUBIC).clip(0, 1)

FT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def text(parts, size, stroke=0, emoji=None):
    f = ImageFont.truetype(FT, size); w = sum(f.getlength(t) for t, _ in parts) + (size * 1.2 if emoji else 0)
    im = Image.new('RGBA', (int(w) + 40, int(size * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for t, c in parts: d.text((x, size * .2), t, font=f, fill=c, stroke_width=stroke, stroke_fill='black'); x += f.getlength(t)
    if emoji: im.alpha_composite(Image.open(f'{RES}/emoji/{emoji}.png').convert('RGBA').resize((int(size * 1.05),) * 2), (int(x + size * .1), int(size * .27)))
    return im
def paste(dst, im, cx, cy, s=1.0, a=1.0):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    p = np.asarray(im).astype(np.float32) / 255; x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + im.width, 1080), min(y + im.height, 1920)
    p = p[y0 - y:y1 - y, x0 - x:x1 - x]; al = p[..., 3:] * a
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + p[..., 2::-1] * al
Wt, Rd, Gr, Yl = 'white', '#FF3131', '#3BFF6B', '#FFE14A'
H1 = [text([('They said they’d ', Wt), ('burn', Rd)], 72), text([('the city', Rd), (' if they ', Wt), ('hit again', Gr)], 72, emoji='1f62d')]
H2 = [text([('They actually ', Wt), ('hit it', Gr)], 80, emoji='1f480'), text([('$1,286', Gr), (' on ', Wt), ('Modo Rips', Rd)], 80)]
CP = [(text([(t, Yl if '!' in t else Wt)], 98, 10), a, b) for t, a, b in CAPT]

def pip():
    r = frames(SRC, 88.0, 1, 'crop=640:800:240:560,scale=300:376', 300, 376)[0][..., ::-1]
    im = Image.fromarray(r).convert('RGBA'); fr = Image.new('RGBA', (316, 392), (255, 255, 255, 255)); fr.paste(im, (8, 8))
    m = Image.new('L', fr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 315, 391], 24, fill=255); fr.putalpha(m); return fr
PIP = pip()
PIP0 = next(T[i] for i, s in enumerate(S) if s[3].get('pip'))

def warp(im, z, dx=0, dy=0, rot=0):
    M = cv2.getRotationMatrix2D((WW / 2, WH / 2), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(im, M, (WW, WH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

def beats():
    r = sh('ffmpeg', '-v', 'error', '-ss', str(MO), '-t', str(DUR), '-i', f'{R}/footage/modo/broll/xcool.mp3', '-af', 'lowpass=f=140', '-ac', '1', '-ar', '6000', '-f', 's16le', '-', capture_output=True).stdout
    x = np.frombuffer(r, np.int16) / 32768.; n = len(x) // 200; e = np.sqrt((x[:n * 200].reshape(n, -1) ** 2).mean(1))
    d = np.maximum(np.diff(e, prepend=0), 0); out = []
    for i in range(REV + 6, min(n, N)):
        if d[i] > .35 * d[REV:].max() and d[i] == d[max(0, i - 5):i + 6].max() and (not out or i - out[-1] > 8): out.append(i)
    return out
MO = 22.0 - REV / F     # the song's drop (22.0 s) lands on the reveal

def video():
    bt = beats(); print('beats', bt, 'reveal', REV / F, 'dur', DUR)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(F), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{WD}/v.mkv'], stdin=subprocess.PIPE)
    for i, (t0, t1, c, o) in enumerate(S):
        n = T[i + 1] - T[i]; cx, cy, w = c; h = w * WH / WW; y0 = max(0, min(cy - h / 2, 1080 - h)); h = min(h, 1080); w = h * WW / WH if h == 1080 else w
        e = lambda v: int(v * 2) // 2 * 2
        A = frames(SRC, t0, n, f'crop={e(w)}:{e(h)}:{e(min(max(cx - w / 2, 0), 1920 - w))}:{e(max(y0, 0))},scale={WW}:{WH}:flags=lanczos', WW, WH)
        if i == 1: A = A.copy(); A[:4] = A[4]          # the source cuts to this shot 0.1 s after the first word starts
        br = None if SAFE else o.get('broll')
        if br: D = frames(DOG, br[0], n, f'yadif,crop=486:480:{br[2]}:0,scale={WW}:{WH}:flags=lanczos,eq=gamma=1.35:contrast=1.1', WW, WH)
        for k in range(n):
            g = T[i] + k; im = grade(A[k])
            if br:
                d = grade(D[k]); a = br[1] * min(1, k / 8, (n - k) / 8) if br[1] < 1 else 1
                im = im * (1 - a) + d * a
            z = 1 + .0016 * k + {1: .16, 2: .30}.get(o.get('punch'), 0) * np.exp(-k / 3.2)
            if o.get('build'): z += .10 * (k / n) ** 2
            if g > REV: z += .07 * max([np.exp(-(g - b) / 2.5) for b in bt if b <= g] or [0])
            amp = {1: 13, 2: 30}.get(o.get('shake'), 0) * np.exp(-k / 8) + (9 * (k / n) if o.get('build') == 2 else 0)
            dx, dy, ro = rng.normal(0, 1, 3) * amp * np.array([1, 1, .05])
            im = warp(im, z, dx, dy, ro)
            if o.get('fire'): f = fire(g, o['fire'] * min(1, k / 5 + .3)); im = 1 - (1 - im) * (1 - f)
            if (o.get('whip') and k < 5):                                    # whip-pan in with motion blur
                L = int(300 * (1 - k / 5)) | 1; im = cv2.blur(np.roll(im, int(420 * (1 - k / 5) ** 2), 1), (L, 1))
            if (o.get('punch') and k < 5) or amp > 12:                       # RGB split
                q = int(14 * np.exp(-k / 3)) + 2; im = np.dstack([np.roll(im[..., 0], q, 1), im[..., 1], np.roll(im[..., 2], -q, 1)])
            if o.get('flash') and k < 9: im = im + (1 - im) * (1 - k / 9) ** 1.5
            elif o.get('punch') and k < 3: im = np.clip(im * (1.7 - .23 * k), 0, 1)
            C = np.zeros((1920, 1080, 3), np.float32); C[WY:WY + WH] = im
            H, k0 = (H2, REV) if g >= REV else (H1, -99); s = 1 + .35 * np.exp(-(g - k0) / 2.5)
            for j, l in enumerate(H): paste(C, l, 540, 205 + j * 98, s)
            if o.get('pip'): paste(C, PIP, 1080 - 182, WY + 225, 1 + .5 * np.exp(-(g - PIP0) / 2.5))
            ts = t0 + k / F
            for im2, a, b in CP:
                if a <= ts < b and i > 0: paste(C, im2, 540, WY + WH - 190, 1 - .3 * np.exp(-(ts - a) * 22))
            enc.stdin.write((C.clip(0, 1) * 255).astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0

def audio():
    fx = [('m_mg-boom.mp3', 0, -7)]; at = lambda i: T[i] / F
    fx += [('m_mg-boom.mp3', at(2), -9), ('m_meme-jet.mp3', at(2), -20), ('m_vine-boom.mp3', at(4), -6), ('m_paper-tear.mp3', at(5) + .05, -6), ('m_whoosh.mp3', at(5) - .1, -11),
           ('m_heartbeat-loud.mp3', at(6), -7), ('m_cinematic-suspense-riser.mp3', at(6), -12), ('m_bass-boosted-vine-boom.mp3', at(8), -10), ('m_cha-ching.mp3', at(8) + .15, -9),
           ('m_fast-whoosh.mp3', at(9) - .1, -11), ('m_camera-shutter.mp3', at(10), -9), ('m_mg-boom.mp3', at(11), -10), ('m_crowd-cheer.mp3', at(8) + .2, -15), ('m_whoosh.mp3', at(14) - .1, -11)]
    if SAFE: fx = [f for f in fx if f[0] not in ('m_camera-shutter.mp3',)]
    inp, fl = [], []
    for i, s in enumerate(S):
        d = (T[i + 1] - T[i]) / F; inp += ['-ss', f'{s[0]:.3f}', '-t', f'{d:.4f}', '-i', SRC]
        fl.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,apad,atrim=0:{d:.4f},afade=t=in:d=0.012,afade=t=out:st={d - .012:.4f}:d=0.012[a{i}]')
    n = len(S); fl.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2.2,asplit=2[sp][sc]')
    inp += ['-ss', f'{MO:.3f}', '-t', f'{DUR:.3f}', '-i', f'{R}/footage/modo/broll/xcool.mp3']; rv = REV / F
    fl.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume='if(lt(t,{rv:.3f}),0.16,0.40)':eval=frame,afade=t=out:st={DUR - .35:.2f}:d=0.35[mu];[mu][sc]sidechaincompress=threshold=0.06:ratio=3:attack=15:release=220[md]")
    mx = '[sp][md]'
    for j, (f, t, g) in enumerate(fx):
        inp += ['-i', f'{RES}/{f}']; ms = max(0, int(t * 1000)); lim = ',atrim=0:%.2f' % (rv - t) if 'heartbeat' in f or 'riser' in f else ''
        fl.append(f'[{n + 1 + j}:a]aresample=48000,aformat=channel_layouts=stereo{lim},volume={g}dB,adelay={ms}|{ms}[x{j}]'); mx += f'[x{j}]'
    fl.append(f'{mx}amix=inputs={2 + len(fx)}:normalize=0:duration=first,alimiter=limit=0.85:attack=4:release=60:level=0[o]')
    sh('ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', '[o]', '-c:a', 'pcm_s16le', f'{WD}/a.wav')

def final():
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{WD}/a.wav', '-af', 'asetrate=50400,aresample=48000', f'{WD}/a2.wav')
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{WD}/a2.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1]); os.makedirs(f'{R}/out/final', exist_ok=True)
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{WD}/v.mkv', '-i', f'{WD}/a2.wav', '-vf', 'setpts=PTS/1.05', '-r', '30', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-af',
       f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', f'{R}/out/final/{VID}.mp4')

video(); audio(); final(); print('DONE', VID)
