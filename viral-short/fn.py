"""Reach x TimTheTatman Fortnite First-Person (2026-12-20). Source: Dec 18 Twitch VOD 2962112970 only (brief).
Style copied from the user's reference (tim-read-mix): facecam on top, gameplay below, white sentence-case hook on the seam with an emoji,
word-by-word ALL CAPS captions with coloured keywords, *ACTION* italic labels, punch zooms, end card dim + emoji. No logos (facecam crop
skips the channel logo), profanity muted, stream audio first with music kept under it. Speed + pitch 1.05x, loudnorm -14 LUFS.
Usage: python3 fn.py id [id ...]"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FD = f'{ROOT}/footage/fn'
RES = f'{ROOT}/public/res'
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
W = json.load(open(f'{FD}/vod.words.json'))
SRC = {b: f'{FD}/clip{b}.mp4' for b in (7820, 5450, 3590, 3750, 2590, 2980)}
LEN = {7820: 180, 5450: 160, 3590: 110, 3750: 50, 2590: 50, 2980: 50}


def src_for(t):
    return next(b for b in SRC if b <= t < b + LEN[b] - 0.5)
BAD = re.compile(r"^(fuck\w*|shit\w*|damn\w*|dammit|bitch\w*|ass|asshole|goddamn)$", re.I)
FIX = {}
FACE = (150, 438, 324, 224)  # facecam crop in 1080p (below the channel logo, right of the donation box)
GRADE = "eq=contrast=1.06:saturation=1.18,unsharp=5:5:0.7:5:5:0"
HL = {'COME': '&H3C3CFF&', 'GOD': '&H3C3CFF&', 'TALKING': '&H4AE1FF&', 'DOPE': '&H5CE65C&', '34': '&H4AE1FF&', 'WIN': '&H5CE65C&',
      'STREAK': '&H5CE65C&', 'SEVEN': '&H4AE1FF&', '31': '&H4AE1FF&', 'NEVER': '&H3C3CFF&', 'AGAIN': '&H3C3CFF&', 'FAST': '&H3C3CFF&',
      'RIGHT': '&HFFD54A&', 'GOOD': '&H5CE65C&', 'JOB': '&H5CE65C&', 'GO': '&H4AE1FF&', 'FRONT': '&HFFD54A&', 'GROUND': '&HFFD54A&'}

# seg: (vod t0, vod t1, game cx, opts) opts: punch, label=(text, colour), flash, end, nocap
V = {
 'fn34': dict(top="Tim's 34th win in a row came down to the last fight 😳", base=7820, music=('phonk_n', 22.4), segs=[
     (7929.6, 7935.3, 980, dict(punch=1, label=('*FINAL FIGHT*', '&H4AE1FF&'))),
     (7935.3, 7939.2, 980, {}),
     (7944.6, 7948.0, 960, {}),
     (7952.6, 7955.3, 960, dict(punch=1, flash=1, label=('*#1 VICTORY*', '&H5CE65C&'))),
     (7956.7, 7962.7, 960, {}),
     (7989.0, 7990.7, 960, dict(end=('*34 IN A ROW*', '1f3c6')))]),
 'fn31': dict(top="Tim hit 31 wins in a row and said he'll never see this again 😭", base=5450, music=('montagem_n', 24.0), fix={'30': '31', 'one': ''}, segs=[
     (5584.1, 5587.3, 960, dict(punch=1)),
     (5552.6, 5557.4, 960, dict(label=('*THE LAST FIGHT*', '&H4AE1FF&'), nocap=1)),
     (5562.6, 5567.6, 960, dict(punch=1, nocap=1)),
     (5569.0, 5571.2, 960, dict(nocap=1)),
     (5572.0, 5576.0, 960, dict(punch=1, flash=1, label=('*#1 VICTORY*', '&H5CE65C&'))),
     (5576.0, 5581.3, 960, {}),
     (5584.1, 5587.3, 960, dict(end=('*31 IN A ROW*', '1f3c6')))]),
'fnantelope': dict(top="Tim explained why he froze in the last fight 😭", base=0, music=('chess_n', 8.0),
     fix={"it's": '', 'baby': ''}, segs=[
     (3777.4, 3778.6, 960, dict(g=3666.0, punch=1)),
     (3779.8, 3782.3, 960, dict(g=3667.6)),
     (3782.3, 3785.8, 960, dict(g=3670.4, punch=1, label=('*PACK OF LIONS*', '&H3C3CFF&'))),
     (3647.2, 3651.3, 960, dict(g=3650.6, label=('*MOMENTS EARLIER*', '&H4AE1FF&'))),
     (3655.4, 3660.4, 960, dict(g=3655.4, nocap=1, label=('*THE FREEZE*', '&HFFFFFF&'))),
     (3790.9, 3793.0, 960, dict(g=3673.0, end=('*NO WAY OUT*', '1f480'), bw=1))]),
 'fndad': dict(top="Tim thinks he's on the biggest dad win streak in Fortnite 😭", base=0, music=('brevis_n', 36.0), segs=[
     (2624.0, 2625.6, 960, dict(g=2980.1, punch=1, label=('*28 FOR 28*', '&H4AE1FF&'))),
     (2625.6, 2627.5, 960, dict(g=5572.2, flash=1)),
     (2627.8, 2629.1, 960, dict(g=7953.0, flash=1, label=('*WORLD RECORD?*', '&H5CE65C&'))),
     (2629.7, 2631.0, 960, {}),
     (2590.2, 2592.6, 960, dict(punch=1)),
     (2615.5, 2622.5, 960, {}),
     (7989.0, 7990.8, 960, dict(g=7952.6, end=('*IT HIT 34*', '1f3c6')))]),
}


def sh(*a): subprocess.run(a, check=True)


def mutes(t0, t1):
    return [(w['startMs'] / 1000 - 0.05, w['endMs'] / 1000 + 0.05) for w in W
            if BAD.match(w['text'].strip('.,!?').lower()) and t0 - 0.3 < w['startMs'] / 1000 < t1]


def segment(i, s, base, wd):
    t0, t1, cx, o = s
    n = round((t1 - t0) * 60)
    fx, fy, fw, fh = FACE
    gx = min(max(cx - 496, 0), 1920 - 992)
    z = "1+0.0005*on" + ("+0.12*max(0,1-on/14)" if o.get('punch') else '')
    endv = ''
    if o.get('end'):
        endv = (",hue=s=0" if o.get('bw') else '') + f",fade=out:st={max(0, t1 - t0 - 0.45):.2f}:d=0.45:color=black@0.6"
    g = o.get('g', t0); gb = src_for(g); fb = src_for(t0)
    fc = (f"[0:v]fps=60[a];[1:v]fps=60[b];"
          f"[a]crop={fw}:{fh}:{fx}:{fy},scale=1080:744:flags=lanczos,unsharp=7:7:1.1:5:5:0,{GRADE}[face];"
          f"[b]crop=992:1080:{gx}:0,scale=1620:1764:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1176:fps=60,{GRADE}"
          + (",fade=in:st=0:d=0.18:color=white" if o.get('flash') else '') + "[game];"
          f"[face][game]vstack[v0];[v0]format=yuv420p{endv}[vout]")
    ms = [(max(a, t0) - t0, min(b, t1) - t0) for a, b in mutes(t0, t1) if b > t0 and a < t1]
    af = ','.join(["highpass=f=60"] + [f"volume=0:enable='between(t,{a:.2f},{b:.2f})'" for a, b in ms]) + ",aresample=48000"
    out = f'{wd}/s{i:02d}.mkv'
    if os.environ.get('REUSE') and os.path.exists(out): return out, n / 60
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0 - fb:.3f}', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', SRC[fb],
       '-ss', f'{g - gb:.3f}', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', SRC[gb], '-filter_complex', fc,
       '-map', '[vout]', '-map', '0:a', '-af', af, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-preset', 'fast',
       '-c:a', 'pcm_s16le', '-ac', '2', '-t', f'{n / 60:.3f}', out)
    return out, n / 60


def emoji_img(code, size):
    return Image.open(f'{RES}/emoji/{code}.png').convert('RGBA').resize((size, size))


def hook_png(text, wd):
    em = {'😳': '1f633', '😭': '1f62d'}
    code = next((em[c] for c in em if c in text), None); text = text.replace('😳', '').replace('😭', '').strip()
    f = ImageFont.truetype(FONT, 50); words = text.split(); lines, cur = [], []
    for w in words:
        if f.getlength(' '.join(cur + [w])) > 900 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    im = Image.new('RGBA', (1080, 40 + 62 * len(lines)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        s = ' '.join(ln); last = li == len(lines) - 1
        tw = f.getlength(s) + (60 if last and code else 0); x = (1080 - tw) / 2; y = 10 + li * 62
        d.text((x, y), s, font=f, fill='white', stroke_width=7, stroke_fill='black')
        if last and code: im.alpha_composite(emoji_img(code, 52), (int(x + f.getlength(s) + 10), int(y + 4)))
    out = f'{wd}/hook.png'; im.save(out); return out, im.height


def ass_time(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(segs, starts, wd, fix=None):
    fx = dict(FIX, **(fix or {}))
    ev = []
    for (t0, t1, cx, o), st in zip(segs, starts):
        d = t1 - t0
        if o.get('label'):
            txt, col = o['label']
            ev.append((st, st + min(d, 2.2), r"{\an5\pos(540,1560)\fs84\i1\c" + col + r"\bord8\shad4\fscx60\fscy60\t(0,100,\fscx100\fscy100)}" + txt))
        if o.get('end'):
            txt, _ = o['end']
            ev.append((st, st + d, r"{\an5\pos(540,1560)\fs96\i1\c&H4AE1FF&\bord8\shad4\fscx60\fscy60\t(0,100,\fscx100\fscy100)}" + txt))
        if o.get('nocap'): continue
        ws = []
        for w in W:
            a, b = w['startMs'] / 1000, w['endMs'] / 1000
            if not (t0 - 0.05 <= a < t1 - 0.05): continue
            t = w['text'].strip()
            if BAD.match(t.strip('.,!?').lower()): continue
            t = fx.get(t.lower().strip('.,!?'), t)
            if t: ws.append([st + a - t0, min(st + b - t0 + 0.3, st + d), t.upper().strip(',.')])
        chunks = []
        for wv in ws:
            if chunks and len(chunks[-1]) < 4 and wv[0] - chunks[-1][-1][1] < 0.5 and not chunks[-1][-1][2].endswith(('!', '?')): chunks[-1].append(wv)
            else: chunks.append([wv])
        for ch in chunks:
            for k, wv in enumerate(ch):
                end = ch[k + 1][0] if k + 1 < len(ch) else wv[1]
                shown = ch[:k + 1]  # words build up like the reference
                parts = []
                for j, x in enumerate(shown):
                    key = x[2].strip('!?')
                    col = HL.get(key, '&HFFFFFF&')
                    parts.append(r'{\c' + col + '}' + x[2])
                if len(shown) > 2: parts.insert(2, r'\N')
                pop = r"\fscx85\fscy85\t(0,70,\fscx100\fscy100)"
                ev.append((wv[0], max(end, wv[0] + 0.1), r"{\an5\pos(540,1290)" + pop + "}" + ' '.join(parts).replace(r' \N ', r'\N')))
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Inter Black,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,4,5,40,40,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lab = [e for e in ev if r'\i1' in e[2]]; cap = sorted(e for e in ev if e not in lab)
    cap = [(a, min(b, cap[i + 1][0]) if i + 1 < len(cap) else b, t) for i, (a, b, t) in enumerate(cap)]
    out = f'{wd}/cap.ass'
    open(out, 'w').write(hdr + ''.join(f"Dialogue: {1 if r'\i1' in t else 0},{ass_time(a)},{ass_time(b)},C,,0,0,0,,{t}\n" for a, b, t in sorted(lab + cap)))
    return out


def build(vid):
    cfg = V[vid]; wd = f'{ROOT}/out/fnwork/{vid}'; os.makedirs(wd, exist_ok=True)
    files, starts, t = [], [], 0.0
    for i, s in enumerate(cfg['segs']):
        f, d = segment(i, s, cfg['base'], wd); files.append(f); starts.append(t); t += d
    dur = t
    open(f'{wd}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/base.mkv')
    hook, hh = hook_png(cfg['top'], wd)
    ass = captions(cfg['segs'], starts, wd, cfg.get('fix'))
    endst = starts[-1] if cfg['segs'][-1][3].get('end') else None
    inputs = ['-i', f'{wd}/base.mkv', '-loop', '1', '-framerate', '60', '-t', f'{dur:.3f}', '-i', hook]
    fc = [f"[0:v][1:v]overlay=0:{744 - hh // 2}:eof_action=pass[v0]"]; last = 'v0'
    if endst is not None:
        emoji_img(cfg['segs'][-1][3]['end'][1], 170).save(f'{wd}/end_emoji.png')
        inputs += ['-loop', '1', '-framerate', '60', '-t', f'{dur:.3f}', '-i', f'{wd}/end_emoji.png']
        fc.append(f"[{last}][2:v]overlay=455:1180:enable='gte(t,{endst:.2f})':eof_action=pass[v1]"); last = 'v1'
    fc.append(f"[{last}]subtitles='{ass}':fontsdir=/usr/share/fonts/opentype/inter[vout]")
    sfx = [('m_mg-boom.mp3', 0.0, -12)]
    for (t0, t1, cx, o), st in zip(cfg['segs'], starts):
        if st > 0: sfx.append(('m_fast-whoosh.mp3', max(0, st - 0.1), -16))
        if o.get('flash'): sfx += [('m_mg-boom.mp3', st, -12), ('s_ding.mp3', st + 0.05, -14)]
        if o.get('end'): sfx.append(('pop.mp3', st, -12))
    song, off = cfg['music']
    nv = len(inputs) // 2 if endst is None else 3
    nv = 3 if endst is not None else 2
    a_in = ['-ss', str(off), '-i', f'{RES}/{song}.mp3'] + sum((['-i', f'{RES}/{f}'] for f, _, _ in sfx), [])
    fa = ["[0:a]acompressor=threshold=0.1:ratio=3:attack=10:release=200:makeup=2,asplit=2[sp][sc]",
          f"[{nv}:a]atrim=0:{dur + 0.5:.2f},afade=t=out:st={dur - 0.8:.2f}:d=0.8,volume=-12dB[mu]",
          "[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300:makeup=1[md]"]
    mix = ['[sp]', '[md]']
    for j, (f, at, g) in enumerate(sfx):
        fa.append(f"[{nv + 1 + j}:a]volume={g}dB,adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]"); mix.append(f'[x{j}]')
    fa.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=60[aout]")
    raw = f'{wd}/comp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]',
       '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', f'{wd}/vid.mkv')
    fa = [x.replace(f'[{nv}:a]', '[1:a]') for x in fa]
    fa = [re.sub(r'^\[(\d+):a\]volume', lambda m: f'[{int(m.group(1)) - nv + 1}:a]volume', x) for x in fa]
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/base.mkv', *a_in, '-filter_complex', ';'.join(fa), '-map', '[aout]',
       '-t', f'{dur:.3f}', '-c:a', 'pcm_s16le', f'{wd}/aud.wav')
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/vid.mkv', '-i', f'{wd}/aud.wav', '-map', '0:v', '-map', '1:a', '-c', 'copy', raw)
    sp = f'{wd}/sp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-i', raw, '-vf', 'setpts=PTS/1.05', '-af', 'asetrate=50400,aresample=48000', '-r', '60',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'pcm_s16le', sp)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', sp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    fin = f'{ROOT}/out/final/{vid}.mp4'
    sh('ffmpeg', '-v', 'error', '-y', '-i', sp, '-c:v', 'copy', '-af',
       f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-map_metadata', '-1', fin)
    print('DONE', vid, round(dur / 1.05, 2), flush=True)


if __name__ == '__main__':
    for v in sys.argv[1:]: build(v)
