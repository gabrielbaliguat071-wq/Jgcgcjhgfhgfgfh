"""Modo Rips v2 (2026-12-20): edits in the style of the user's references (full-height 9:16, bold caps top hook with one red word + emoji,
big word-by-word captions, card shown as an inset over reactions), cold open on a reaction (card not shown first), b-roll from the
official footage only (brief: outside clips are rejected), music from the user's Drive (public/res/*_n.mp3).
Audio: source speech kept clear (-3 dB, highpass), music ducked under speech (sidechain), SFX moderate, PCM until the end,
limiter + one two-pass loudnorm to -14 LUFS / -1.5 dBTP. Speed + pitch 1.05x (anti view-jail).
Usage: python3 modo2.py id [id ...]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = f'{ROOT}/footage/modo/modo.mp4'
RES = f'{ROOT}/public/res'
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
W = json.load(open(f'{ROOT}/footage/modo/modo.words.json'))
FIX = {'shit!': '', 'shit?': '', 'shit': '', 'wire': '', 'united': '', 'bleu!': '', 'carolyn,': '', 'first': '', 'out': '', 'there.': '', 'oh': ''}
MUTE = [(22.78, 23.0), (32.86, 33.3), (33.92, 34.35), (35.06, 35.5), (40.58, 41.25), (41.62, 41.95), (127.4, 127.7), (140.1, 141.1)]
P = 'P'

# segment: (t0, t1, crop, opts) crop = 'P' (app panel full screen) or (cx, cy, z) in 1080p coords; opts: pip=<still time>, punch, flash, nocap, label
V = {
 'm2haunter': dict(top='THIS WHOLE THEATER LOST IT OVER ONE CARD', red='CARD', emoji='1f62d', music=('phonk_n', 22.4), segs=[
     (38.15, 39.35, (1040, 700, 1.25), dict(punch=1)),
     (2.10, 3.40, (900, 540, 1.0), {}),
     (64.10, 65.20, (960, 540, 1.0), {}),
     (26.95, 31.90, P, {}),
     (31.90, 35.40, P, dict(build=1)),
     (35.45, 37.95, P, dict(punch=1, flash=1, reveal=1)),
     (42.30, 44.30, (920, 420, 1.2), dict(pip=40.0)),
     (44.60, 46.40, (1240, 540, 1.0), dict(pip=40.0))]),
 'm2alaka': dict(top='HE GRABBED HIS HEAD WHEN HE SAW THIS', red='HEAD', emoji='1f92f', music=('montagem_n', 24.0), segs=[
     (60.85, 61.75, (1150, 540, 1.0), dict(punch=1)),
     (97.20, 98.90, (950, 640, 1.0), {}),
     (48.80, 50.00, (1100, 540, 1.0), {}),
     (50.00, 55.30, P, dict(tear=0.1)),
     (55.30, 58.70, P, dict(build=1)),
     (58.72, 60.85, P, dict(punch=1, flash=1, reveal=1)),
     (60.85, 62.90, (1150, 540, 1.0), dict(pip=61.0)),
     (72.10, 73.85, (900, 420, 1.2), dict(pip=61.0))]),
 'm2gengar': dict(top='HE ASKED WHAT IF WE HIT ANOTHER ONE', red='ANOTHER', emoji='1f633', music=('funkabn_n', 0.5), segs=[
     (73.80, 76.95, (1000, 560, 1.0), dict(punch=1)),
     (90.10, 91.90, (1000, 500, 1.0), dict(nocap=1)),
     (120.30, 122.60, (1000, 540, 1.0), dict(nocap=1)),
     (78.60, 81.30, P, dict(tear=0.4)),
     (81.30, 84.15, P, dict(build=1)),
     (84.20, 86.60, P, dict(punch=1, flash=1, reveal=1)),
     (86.60, 89.50, (1250, 540, 1.0), dict(pip=88.0))]),
 'm2pika': dict(top='THEY ALL DRESSED UP AS THE CARD THEY PULLED', red='PULLED', emoji='1f602', music=('brevis_n', 36.0), segs=[
     (20.40, 21.70, (900, 450, 1.3), dict(punch=1)),
     (2.10, 3.40, (900, 540, 1.0), dict(nocap=1)),
     (65.20, 66.60, (1150, 540, 1.0), {}),
     (90.90, 92.20, (900, 500, 1.0), {}),
     (10.40, 14.60, P, dict(tear=0.1)),
     (14.60, 18.70, P, dict(build=1)),
     (18.72, 20.40, P, dict(punch=1, flash=1, reveal=1)),
     (21.75, 22.76, (1150, 560, 1.4), dict(pip=19.6)),
     (106.00, 107.15, (920, 520, 1.1), dict(pip=19.6))]),
 'm2top5': dict(top='THE 5 BIGGEST PULLS IN ONE MOVIE THEATER', red='BIGGEST', emoji='1f525', music=('empire_n', 18.8), caps=False, segs=[
     (105.95, 107.05, (920, 520, 1.1), dict(punch=1)),
     (2.10, 3.40, (900, 540, 1.0), {}),
     (18.72, 20.10, P, dict(punch=1, flash=1, reveal=1, label='#5  $1,267')),
     (20.40, 21.40, (900, 450, 1.3), dict(label='#5  $1,267')),
     (84.15, 85.50, P, dict(punch=1, flash=1, reveal=1, label='#4  $1,286')),
     (86.70, 87.80, (1250, 540, 1.0), dict(label='#4  $1,286')),
     (114.95, 116.35, P, dict(punch=1, flash=1, reveal=1, label='#3  $1,299')),
     (116.40, 117.40, (1060, 560, 1.15), dict(label='#3  $1,299')),
     (58.65, 60.00, P, dict(punch=1, flash=1, reveal=1, label='#2  $1,698')),
     (60.85, 61.75, (1150, 540, 1.0), dict(label='#2  $1,698')),
     (34.00, 35.40, P, dict(build=1, label='#1  ???')),
     (35.45, 37.45, P, dict(punch=1, flash=1, reveal=1, label='#1  $2,337')),
     (38.15, 39.35, (1040, 700, 1.25), dict(label='#1  $2,337')),
     (42.30, 43.90, (920, 420, 1.2), dict(label='#1  $2,337'))]),
}
GRADE = "eq=contrast=1.08:saturation=1.22:gamma=0.98,unsharp=5:5:0.9:5:5:0"


def sh(*a): subprocess.run(a, check=True)


def crop4k(c):
    if c == P: return 0, 0, 1120, 1991
    cx, cy, z = c
    h = 2160 / z; w = h * 9 / 16
    x = min(max(2 * cx - w / 2, 0), 3840 - w); y = min(max(2 * cy - h / 2, 0), 2160 - h)
    e = lambda v: int(v) // 2 * 2
    return e(x), e(y), e(w), e(h)


def segment(i, s, wd):
    t0, t1, c, o = s
    x, y, w, h = crop4k(c)
    n = round((t1 - t0) * 30)
    z = f"1+0.0012*on" + (f"+0.16*max(0,1-on/7)" if o.get('punch') else '')
    fit = "scale=1296:2304:flags=lanczos,pad=1620:2880:162:520:color=0x070818" if c == P else "scale=1620:2880:flags=lanczos"
    vf = (f"crop={w}:{h}:{x}:{y},{fit},zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,"
          f"{GRADE},format=yuv420p" + (",fade=in:st=0:d=0.22:color=white" if o.get('flash') else ''))
    mutes = [(max(a, t0) - t0, min(b, t1) - t0) for a, b in MUTE if a < t1 and b > t0]
    af = ','.join(["highpass=f=70", "volume=-3dB"] + [f"volume=0:enable='between(t,{a:.2f},{b:.2f})'" for a, b in mutes])
    out = f'{wd}/s{i:02d}.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', SRC, '-vf', vf, '-af', af + ',aresample=48000',
       '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-c:a', 'pcm_s16le', '-ac', '2', out)
    return out, n / 30


def panel_png(t, wd):
    """card + value from the app panel at time t, with a white border, ~440 px wide"""
    out = f'{wd}/pip_{t}.png'
    sh('ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf', 'crop=1000:1250:60:300,scale=330:-1', f'{wd}/raw_pip.png')
    im = Image.open(f'{wd}/raw_pip.png').convert('RGBA'); b = 8
    fr = Image.new('RGBA', (im.width + 2 * b, im.height + 2 * b), (255, 255, 255, 255)); fr.paste(im, (b, b))
    mask = Image.new('L', fr.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 26, fill=255)
    fr.putalpha(mask); fr.save(out); return out


def top_png(text, red, emoji, wd):
    f = ImageFont.truetype(FONT, 66); words = text.split(); lines = []; cur = []
    for w in words:
        if f.getlength(' '.join(cur + [w])) > 960 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    im = Image.new('RGBA', (1080, 120 + 82 * len(lines)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    em = Image.open(f'{RES}/emoji/{emoji}.png').convert('RGBA').resize((66, 66))
    for li, ln in enumerate(lines):
        last = li == len(lines) - 1
        tw = f.getlength(' '.join(ln)) + (74 if last else 0); x = (1080 - tw) / 2; y = 20 + li * 82
        for w in ln:
            d.text((x, y), w, font=f, fill='#FF2A2A' if w.strip('.,!?') == red else 'white', stroke_width=8, stroke_fill='black')
            x += f.getlength(w + ' ')
        if last: im.alpha_composite(em, (int(x + 4), int(y + 6)))
    out = f'{wd}/top.png'; im.save(out); return out


def ass_time(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(segs, starts, caps, wd):
    ev = []
    for (t0, t1, c, o), st in zip(segs, starts):
        if o.get('label'):
            ev.append((st, st + (t1 - t0), r"{\an5\pos(540,1745)\fs118\c&H4AE1FF&\fscx70\fscy70\t(0,90,\fscx100\fscy100)}" + o['label']))
        if not caps or o.get('nocap'): continue
        ws = []
        for w in W:
            a, b = w['startMs'] / 1000, w['endMs'] / 1000
            if not (t0 - 0.05 <= a < t1 - 0.05): continue
            t = FIX.get(w['text'].lower(), w['text'])
            if t: ws.append([st + a - t0, min(st + b - t0 + 0.25, st + t1 - t0), t.upper().strip(',.')])
        chunks = []
        for wv in ws:
            if chunks and len(chunks[-1]) < 3 and wv[0] - chunks[-1][-1][1] < 0.45 and not chunks[-1][-1][2].endswith(('!', '?')): chunks[-1].append(wv)
            else: chunks.append([wv])
        for ch in chunks:
            for k, wv in enumerate(ch):
                end = ch[k + 1][0] if k + 1 < len(ch) else wv[1]
                txt = ' '.join(('{\\c&H4AE1FF&}' + x[2] + '{\\c&HFFFFFF&}') if j == k else x[2] for j, x in enumerate(ch))
                pop = r"\fscx82\fscy82\t(0,80,\fscx100\fscy100)" if k == 0 else ''
                ev.append((wv[0], max(end, wv[0] + 0.12), r"{\an5\pos(540,1250)" + pop + "}" + txt))
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Inter Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,3,5,40,40,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev.sort()
    lab = [e for e in ev if '#' in e[2][:60] and 'fs118' in e[2]]; cap = [e for e in ev if e not in lab]
    cap = [(a, min(b, cap[i + 1][0]) if i + 1 < len(cap) else b, t) for i, (a, b, t) in enumerate(cap)]
    ev = lab + cap
    out = f'{wd}/cap.ass'
    open(out, 'w').write(hdr + ''.join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},C,,0,0,0,,{t}\n" for a, b, t in sorted(ev)))
    return out


def build(vid):
    cfg = V[vid]; wd = f'{ROOT}/out/m2work/{vid}'; os.makedirs(wd, exist_ok=True)
    files, starts, t = [], [], 0.0
    for i, s in enumerate(cfg['segs']):
        f, d = segment(i, s, wd); files.append(f); starts.append(t); t += d
    dur = t
    open(f'{wd}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/base.mkv')
    top = top_png(cfg['top'], cfg['red'], cfg['emoji'], wd)
    ass = captions(cfg['segs'], starts, cfg.get('caps', True), wd)
    # overlays: PiP card stills on reaction shots
    inputs = ['-i', f'{wd}/base.mkv', '-loop', '1', '-i', top]
    fc = ["[0:v][1:v]overlay=0:150:shortest=1[v0]"]; last = 'v0'; k = 2
    sfx = []  # (file, at, gain dB)
    for (t0, t1, c, o), st in zip(cfg['segs'], starts):
        d = t1 - t0
        if st > 0: sfx.append(('m_fast-whoosh.mp3', max(0, st - 0.12), -14))
        if o.get('pip'):
            inputs += ['-loop', '1', '-i', panel_png(o['pip'], wd)]
            fc.append(f"[{last}][{k}:v]overlay=W-w-34:470:enable='between(t,{st:.2f},{st + d:.2f})':shortest=1[v{k}]"); last = f'v{k}'; k += 1
        if o.get('tear') is not None: sfx.append(('m_paper-tear.mp3', st + o['tear'], -6))
        if o.get('build'): sfx += [('m_cinematic-suspense-riser.mp3', st, -10), ('m_heartbeat-loud.mp3', st + 0.2, -8)]
        if o.get('reveal'): sfx += [('m_cha-ching.mp3', st + 0.05, -9), ('s_ding.mp3', st + 0.05, -10), ('m_mg-boom.mp3', st, -10)]
    pips = [i for i, s in enumerate(cfg['segs']) if s[3].get('pip')]
    seen = set()
    for i in pips:
        p = cfg['segs'][i][3]['pip']
        if p not in seen: sfx.append(('pop.mp3', starts[i], -10)); seen.add(p)
    sfx.append(('m_mg-boom.mp3', 0.0, -8))
    assp = ass.replace(':', r'\:')
    fc.append(f"[{last}]subtitles='{assp}':fontsdir=/usr/share/fonts/opentype/inter[vout]")
    # audio
    song, off = cfg['music']
    ai = len(inputs) // 2  # not used; compute indexes explicitly below
    a_inputs = ['-ss', str(off), '-i', f'{RES}/{song}.mp3'] + sum((['-i', f'{RES}/{f}'] for f, _, _ in sfx), [])
    na = k  # first audio-only input index
    fa = [f"[0:a]asplit=2[sp][sc]", f"[{na}:a]atrim=0:{dur + 0.5:.2f},afade=t=out:st={dur - 0.8:.2f}:d=0.8,volume=-4dB[mu]",
          "[mu][sc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350:makeup=1[md]"]
    mix = ['[sp]', '[md]']
    for j, (f, at, g) in enumerate(sfx):
        fa.append(f"[{na + 1 + j}:a]volume={g}dB,adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]"); mix.append(f'[x{j}]')
    fa.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=60[aout]")
    raw = f'{wd}/comp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', *inputs, *a_inputs, '-filter_complex', ';'.join(fc + fa), '-map', '[vout]', '-map', '[aout]',
       '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'pcm_s16le', raw)
    sp = f'{wd}/sp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-i', raw, '-vf', 'setpts=PTS/1.05,hqdn3d=1:1:3:3', '-af', 'asetrate=50400,aresample=48000', '-r', '30',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'pcm_s16le', sp)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', sp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    os.makedirs(f'{ROOT}/out/final', exist_ok=True); fin = f'{ROOT}/out/final/{vid}.mp4'
    sh('ffmpeg', '-v', 'error', '-y', '-i', sp, '-c:v', 'copy', '-af',
       f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-map_metadata', '-1', fin)
    print('DONE', vid, round(dur / 1.05, 2), flush=True)


if __name__ == '__main__':
    for v in sys.argv[1:]: build(v)
