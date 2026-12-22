"""NicoIsCold Zoom-trolling clips (2026-12-22). Footage: ONLY NicoIsCold's long-form "Best Zoom Class Trolling Compilation of 2023!"
(the Drive copy of "Trolling Zoom Classes....But ITS OFFENSIVE!" carries a Hindi auto-dub track, so it is not used).
Layout: blurred fill, hook text on top, the call (burned-in subs cropped off) in the middle, "NicoIsCold" tag, our own
word-by-word captions below. Cold open on the funniest line, profanity muted + never captioned, light music under the call.
Speed + pitch 1.05x, loudnorm -14 LUFS. Usage: python3 nico.py id [id ...]"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = f'{ROOT}/../footage/nico/comp23.mp4'
W = json.load(open(f'{ROOT}/../footage/nico/comp23.words.json'))
RES = f'{ROOT}/public/res'
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
BAD = re.compile(r"^(f\W*k\w*|fuck\w*|shit\w*|damn\w*|dammit|bitch\w*|ass|asshole|goddamn|dick\w*|twat|puss\w*|hell)$", re.I)
GRADE = "eq=contrast=1.05:saturation=1.12,unsharp=5:5:0.9:5:5:0"
VY, VH = 650, 683          # video band (1080 x 683) top edge
YL, YC = 1380, 1525        # NicoIsCold tag, captions
YLAB = 470                 # italic labels sit on the top edge of the band
GD, RD, GN, BL = '&H3CD7FF&', '&H4A4AFF&', '&H5CE65C&', '&HFFB04A&'

# seg: (src t0, src t1, opts) opts: cx (crop centre in 854px source), punch, boom, label=(text, colour), nocap, end=(text, emoji)
V = {
 'nmeditate': dict(top="they got called \"emotional invertebrates\" in a meditation class 😭", music=('chess_n', 4.0),
    hl={'INVERTEBRATES': RD, 'MEAN?': GD, 'KNOW': GD, 'GRADUATE': RD, 'ME': GN, 'MEDITATE': BL, 'PERFECT': GN, 'SERIOUS': RD, 'LAST': RD, 'OFF': BL},
    fix={'musical': 'emotional'}, segs=[
     (189.0, 195.95, dict(punch=1)),
     (97.2, 101.95, dict(label=('*MOMENTS EARLIER*', GD))),
     (140.2, 142.5, {}),
     (157.2, 159.55, dict(boom=1)),
     (224.0, 229.5, dict(punch=1, boom=1)),
     (237.8, 239.85, dict(end=('*KICKED OUT*', '1f480')))]),
 'nbrag': dict(top="JJ made up a \"no bragging\" rule in a stranger's Zoom call 😭", music=('funkabn_n', 6.0),
    hl={'BRAGGING': RD, 'BRAGGING?': RD, 'ME': GD, 'DECIDES': GD, 'ANNOY': BL, 'NEEDS?': GN, 'MATTER': RD, 'FREE': GN, 'BUDDY': GD},
    segs=[
     (942.2, 943.95, dict(punch=1, boom=1)),
     (807.0, 816.4, dict(label=('*HOW IT STARTED*', GD))),
     (829.7, 835.8, {}),
     (928.4, 935.0, dict(boom=1, end=('*NO BRAGGING*', '1f480')))]),
 'nreal': dict(top="Nico made a guy prove he's real on Zoom 😭", music=('kungfu_n', 3.0),
    hl={'REAL?': GD, 'REAL': GD, 'PUSHUP': RD, 'BARK': RD, 'ALIEN': GN, 'FAKE': RD, 'PROVE': GD},
    segs=[
     (2232.7, 2238.4, dict(punch=1)),
     (2239.8, 2244.0, {}),
     (2245.1, 2250.0, dict(punch=1, boom=1, label=('*HE BARKED*', RD))),
     (2253.5, 2256.95, dict(end=('*CONFIRMED FAKE*', '1f480')))]),
 'nproverb': dict(top="they asked the group to make a proverb one word at a time 😭", music=('chess_n', 30.0),
    hl={'GRAPEFRUIT': GD, 'GRAPE': GD, 'CANOODLING': RD, 'CANARY': BL, 'MUTE': GN, 'INFERNUS': RD, 'COAL': GD, 'MINE': GD, 'CLEARLY': BL},
    fix={'rape': 'grape', 'fruit': 'fruit', 'canudling': 'canoodling', 'furnace': 'infernus', 'canoe': 'canoodling', 'link': ''},
    segs=[
     (452.5, 459.1, dict(punch=1, label=('*ONE WORD AT A TIME*', GD))),
     (459.8, 464.4, dict(boom=1)),
     (465.1, 471.6, {}),
     (472.3, 477.2, dict(end=('*TRANSLATED*', '1f4af')))]),
 'nvegan': dict(top="Nico brought ground beef to a vegan cooking class 😭", music=('funkabn_n', 40.0),
    hl={'BEEF': RD, 'VEGAN': GN, 'VEGAN.': GN, 'ANIMAL': RD, 'HAM': RD, 'LIFE': RD, 'JOKE': GD, 'CHILD': GD, 'BUDDY': GD, 'SAFE': BL},
    segs=[
     (1884.9, 1891.15, dict(punch=1, boom=1)),
     (1869.7, 1874.0, dict(label=('*MOMENTS EARLIER*', GD))),
     (1874.5, 1878.95, dict(boom=1)),
     (1891.4, 1897.45, {}),
     (1923.8, 1930.05, dict(end=('*SAFE SPACE*', '1f480')))]),
}


def sh(*a): subprocess.run(a, check=True)


def mutes(t0, t1):
    return [(w['start'] - 0.05, w['end'] + 0.05) for w in W if BAD.match(w['text'].strip('.,!?').lower()) and t0 - 0.3 < w['start'] < t1]


def segment(i, s, wd):
    t0, t1, o = s
    n = round((t1 - t0) * 30)
    cx = o.get('cx', 427); cw, ch = 620, 392
    x = min(max(cx - cw // 2, 0), 854 - cw)
    z = "1+0.0006*on" + ("+0.14*max(0,1-on/9)" if o.get('punch') else '')
    endv = ''
    if o.get('end'): endv = f",fade=out:st={max(0, t1 - t0 - 0.4):.2f}:d=0.4:color=black@0.55"
    fc = (f"[0:v]split=2[a][b];"
          f"[a]crop=600:392:127:0,scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.22:saturation=0.8[bg];"
          f"[b]crop={cw}:{ch}:{x}:0,scale=1620:1024:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x{VH}:fps=30,{GRADE}{endv}[fg];"
          f"[bg][fg]overlay=0:{VY},format=yuv420p[vout]")
    ms = [(max(a, t0) - t0, min(b, t1) - t0) for a, b in mutes(t0, t1) if b > t0 and a < t1]
    af = ','.join(["highpass=f=70", "afftdn=nf=-25"] + [f"volume=0:enable='between(t,{a:.2f},{b:.2f})'" for a, b in ms]) + ",aresample=48000"
    out = f'{wd}/s{i:02d}.mkv'
    if os.environ.get('REUSE') and os.path.exists(out): return out, n / 30
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', SRC, '-filter_complex', fc,
       '-map', '[vout]', '-map', '0:a', '-af', af, '-frames:v', str(n), '-r', '30', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast',
       '-c:a', 'pcm_s16le', '-ac', '2', '-t', f'{n / 30:.3f}', out)
    return out, n / 30


def emoji_img(code, size):
    return Image.open(f'{RES}/emoji/{code}.png').convert('RGBA').resize((size, size))


def text_png(text, size, wd, name, maxw=960, stroke=7):
    em = {'😳': '1f633', '😭': '1f62d', '💀': '1f480'}
    code = next((em[c] for c in em if c in text), None)
    for c in em: text = text.replace(c, '')
    text = text.strip(); f = ImageFont.truetype(FONT, size); lines, cur = [], []
    for w in text.split():
        if f.getlength(' '.join(cur + [w])) > maxw and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur); lh = int(size * 1.24)
    im = Image.new('RGBA', (1080, 30 + lh * len(lines)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        s = ' '.join(ln); last = li == len(lines) - 1
        tw = f.getlength(s) + (size + 10 if last and code else 0); x = (1080 - tw) / 2; y = 10 + li * lh
        d.text((x, y), s, font=f, fill='white', stroke_width=stroke, stroke_fill='black')
        if last and code: im.alpha_composite(emoji_img(code, size + 2), (int(x + f.getlength(s) + 10), int(y + 4)))
    out = f'{wd}/{name}.png'; im.save(out); return out, im.height


def ass_time(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(cfg, starts, wd):
    fx, hl = cfg.get('fix', {}), cfg.get('hl', {})
    ev = []
    for (t0, t1, o), st in zip(cfg['segs'], starts):
        d = t1 - t0
        for key, a0, dur in (('label', 0, min(d, 2.2)), ('end', max(0, d - 1.6), d)):
            if o.get(key):
                txt, col = o[key]; col = col if key == 'label' else GD
                ev.append((st + a0, st + dur, r"{\an2\pos(540," + str(VY - 8) + r")\fs76\i1\c" + col + r"\bord7\shad3\fscx60\fscy60\t(0,100,\fscx100\fscy100)}" + txt))
        if o.get('nocap'): continue
        ws = []
        for w in W:
            a, b = w['start'], w['end']
            if not (t0 - 0.05 <= a < t1 - 0.05): continue
            t = w['text'].strip()
            if BAD.match(t.strip('.,!?').lower()): continue
            t = fx.get(t.lower().strip('.,!?'), t)
            if t: ws.append([st + a - t0, min(st + b - t0 + 0.3, st + d), t.upper().strip(',.')])
        # glue split words ("GRAPE" + "FRUIT")
        for k in range(len(ws) - 1, 0, -1):
            if ws[k - 1][2] == 'GRAPE' and ws[k][2] == 'FRUIT': ws[k - 1][2] = 'GRAPEFRUIT'; ws[k - 1][1] = ws[k][1]; del ws[k]
        chunks = []
        for wv in ws:
            if chunks and len(chunks[-1]) < 4 and wv[0] - chunks[-1][-1][1] < 0.5 and not chunks[-1][-1][2].endswith(('!', '?')): chunks[-1].append(wv)
            else: chunks.append([wv])
        for chn in chunks:
            for k, wv in enumerate(chn):
                end = chn[k + 1][0] if k + 1 < len(chn) else wv[1]
                shown = chn[:k + 1]
                parts = [r'{\c' + hl.get(x[2], hl.get(x[2].strip('!?'), '&HFFFFFF&')) + '}' + x[2] for x in shown]
                if len(shown) > 2: parts.insert(2, r'\N')
                pop = r"\fscx85\fscy85\t(0,70,\fscx100\fscy100)"
                ev.append((wv[0], max(end, wv[0] + 0.1), r"{\an5\pos(540," + str(YC) + ")" + pop + "}" + ' '.join(parts).replace(r' \N ', r'\N')))
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Inter Black,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,4,5,40,40,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lab = [e for e in ev if r'\i1' in e[2]]; cap = sorted(e for e in ev if e not in lab)
    cap = [(a, min(b, cap[i + 1][0]) if i + 1 < len(cap) else b, t) for i, (a, b, t) in enumerate(cap)]
    out = f'{wd}/cap.ass'
    open(out, 'w').write(hdr + ''.join(f"Dialogue: {1 if r'\i1' in t else 0},{ass_time(a)},{ass_time(b)},C,,0,0,0,,{t}\n" for a, b, t in sorted(lab + cap)))
    return out


def build(vid):
    cfg = V[vid]; wd = f'{ROOT}/out/nicowork/{vid}'; os.makedirs(wd, exist_ok=True)
    files, starts, t = [], [], 0.0
    for i, s in enumerate(cfg['segs']):
        f, d = segment(i, s, wd); files.append(f); starts.append(t); t += d
    dur = t
    open(f'{wd}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/base.mkv')
    hook, hh = text_png(cfg['top'], 54, wd, 'hook')
    tag, th = text_png('NicoIsCold', 40, wd, 'tag', stroke=5)
    ass = captions(cfg, starts, wd)
    l0, l1, lo = cfg['segs'][-1]
    endst = starts[-1] + max(0, l1 - l0 - 1.6) if lo.get('end') else None
    lp = ['-loop', '1', '-framerate', '30', '-t', f'{dur:.3f}', '-i']
    inputs = ['-i', f'{wd}/base.mkv', *lp, hook, *lp, tag]
    fc = [f"[0:v][1:v]overlay=0:{VY - hh - 95}:eof_action=pass[v0]", f"[v0][2:v]overlay=0:{YL - th // 2}:eof_action=pass[v1]"]; last = 'v1'
    if endst is not None:
        emoji_img(cfg['segs'][-1][2]['end'][1], 150).save(f'{wd}/end_emoji.png')
        inputs += [*lp, f'{wd}/end_emoji.png']
        fc.append(f"[{last}][3:v]overlay=905:{VY + 25}:enable='gte(t,{endst:.2f})':eof_action=pass[v2]"); last = 'v2'
    fc.append(f"[{last}]subtitles='{ass}':fontsdir=/usr/share/fonts/opentype/inter[vout]")
    sh('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]',
       '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', f'{wd}/vid.mkv')
    sfx = [('m_mg-boom.mp3', 0.0, -13)]
    for (t0, t1, o), st in zip(cfg['segs'], starts):
        if st > 0: sfx.append(('m_fast-whoosh.mp3', max(0, st - 0.12), -18))
        if o.get('boom') and st > 0: sfx.append(('m_vine-boom.mp3', st + 0.05, -15))
        if o.get('end'): sfx.append(('pop.mp3', st + max(0, t1 - t0 - 1.6), -13))
    song, off = cfg['music']
    a_in = ['-ss', str(off), '-i', f'{RES}/{song}.mp3'] + sum((['-i', f'{RES}/{f}'] for f, _, _ in sfx), [])
    fa = ["[0:a]acompressor=threshold=0.08:ratio=3.5:attack=8:release=180:makeup=2.5,asplit=2[sp][sc]",
          f"[1:a]atrim=0:{dur + 0.5:.2f},afade=t=out:st={dur - 0.8:.2f}:d=0.8,volume=-17dB[mu]",
          "[mu][sc]sidechaincompress=threshold=0.02:ratio=8:attack=10:release=350:makeup=1[md]"]
    mix = ['[sp]', '[md]']
    for j, (f, at, g) in enumerate(sfx):
        fa.append(f"[{2 + j}:a]volume={g}dB,adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]"); mix.append(f'[x{j}]')
    fa.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=60[aout]")
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/base.mkv', *a_in, '-filter_complex', ';'.join(fa), '-map', '[aout]',
       '-t', f'{dur:.3f}', '-c:a', 'pcm_s16le', f'{wd}/aud.wav')
    raw = f'{wd}/comp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/vid.mkv', '-i', f'{wd}/aud.wav', '-map', '0:v', '-map', '1:a', '-c', 'copy', raw)
    sp = f'{wd}/sp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-i', raw, '-vf', 'setpts=PTS/1.05', '-af', 'asetrate=50400,aresample=48000', '-r', '30',
       '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'pcm_s16le', sp)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', sp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    fin = f'{ROOT}/out/final/{vid}.mp4'
    sh('ffmpeg', '-v', 'error', '-y', '-i', sp, '-c:v', 'copy', '-af',
       f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-map_metadata', '-1', fin)
    print('DONE', vid, round(dur / 1.05, 2), flush=True)


if __name__ == '__main__':
    for v in sys.argv[1:]: build(v)
