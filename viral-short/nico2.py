"""NicoIsCold clips v2 (2026-12-22), style copied from Nico's own Short (yTgVsycxBpM "IF ONLY THEY KNEW"):
soft blurred backdrop, the funniest quote in a white rounded box with emoji on top, the call big in the middle
(1080p source, burned-in subs cropped off), plain lowercase subtitles at the bottom of the video, "NicoIsCold" tag.
No music (like Nico's shorts); a few meme SFX on punchlines, quick cuts, punch-ins. Profanity muted and never captioned.
Footage: ONLY NicoIsCold's long-form "I Hosted the Most Offensive Game Show" (1080p, from the user's Drive).
Usage: python3 nico2.py id [id ...]"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = f'{ROOT}/../footage/nico/gameshow.mp4'
W = json.load(open(f'{ROOT}/../footage/nico/gameshow.words.json'))
_S = json.load(open(f'{ROOT}/../footage/nico/gameshow.small.json'))  # small.en re-transcription of the picked windows
_S2 = json.load(open(f'{ROOT}/../footage/nico/gameshow.small2.json'))
_S3 = json.load(open(f'{ROOT}/../footage/nico/gameshow.small3.json'))
_wins = _S['wins'] + _S2['wins'] + _S3['wins']
W = [w for w in W if not any(a <= w['start'] < b for a, b in _wins)] + _S['words'] + [w for w in _S2['words'] if not any(a <= w['start'] < b for a, b in _S['wins'])] + [w for w in _S3['words'] if not any(a <= w['start'] < b for a, b in _S['wins'] + _S2['wins'])]
W.sort(key=lambda w: w['start'])
NAMES = {'rony': 'roni', 'ronin': 'roni', 'ronnie': 'roni', 'babe': 'baby', 'niko': 'nico', 'nikko': 'nico', "niko's": "nico's"}
RES = f'{ROOT}/public/res'
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
BAD = re.compile(r"^(\*+|f\W*k\w*|fuck\w*|shit\w*|damn\w*|dammit|bitch\w*|ass|asshole|goddamn|dick\w*|hell|\w*\*\*+\w*)$", re.I)
GRADE = "eq=contrast=1.04:saturation=1.1,unsharp=5:5:0.6:5:5:0"
VY, VW, VH = 560, 1080, 810   # video band
YC = VY + VH - 70             # subtitles sit on the bottom of the video, like Nico's
DEF = (380, 60, 1200, 900)    # speaker-view crop in the 1920x1080 source (above the burned-in subs)
EM = {'💔': '1f494', '🥀': '1f940', '💀': '1f480', '😭': '1f62d', '👀': '1f440', '😂': '1f602', '⚡': '26a1'}

# seg: (t0, t1, opts) opts: crop=(x,y,w,h), punch, boom (vine boom), sfx=(file, dB), label (yellow text on top of the video)
V = {
 'gsmouces': dict(top='"it\'s m-o-u-c-e-s" 💀🥀', fix={'mooses': 'mouces', 'mouse?': 'mouse?'}, segs=[
     (257.0, 302.7, dict(crop2=(259.7, DEF), crop=(0, 0, 960, 720), spell=1, skip=[(278.0, 280.9)],
                         fx=[(285.5, 'm_vine-boom.mp3', -15), (290.6, 'm_meme-tada.mp3', -14), (302.0, 'm_spongebob-boowomp.mp3', -13)]))]),
 'gsalphabet': dict(top='how many letters are in "the alphabet"? 🥀', fix={'thanks': '26'}, segs=[
     (507.9, 534.05, dict(reframe=[(527.5, (0, 0, 1920, 1080)), (529.8, DEF)], fx=[(508.0, 'm_vine-boom.mp3', -16)])),
     (543.8, 566.5, dict(reframe=[(551.5, (0, 0, 1920, 1080)), (553.75, DEF), (555.9, (0, 0, 1920, 1080)), (558.0, DEF)], fx=[(552.0, 'm_record-scratch.mp3', -16), (564.4, 'm_meme-tada.mp3', -13)]))]),
 'gsbabyoil': dict(top='"why did you have baby oil so close to you?" 💔🥀', fix={'maybe': 'baby', 'door': 'door', "you're": "you're"}, segs=[
     (815.8, 847.6, dict(fx=[(820.3, 'm_vine-boom.mp3', -16), (831.0, 'm_vine-boom.mp3', -15), (839.0, 'm_vine-boom.mp3', -15)]))]),
 'gsbabyoil2': dict(top='Charles\' face when the item was baby oil 💀🥀', fix={'maybe': 'baby', 'babe': 'baby', 'niko,': 'nico,'}, segs=[
     (822.5, 866.4, dict(reframe=[(851.7, (0, 0, 1920, 1080)), (854.6, DEF)], fx=[(826.5, 'm_vine-boom.mp3', -15), (831.0, 'm_vine-boom.mp3', -15), (857.2, 'm_vine-boom.mp3', -14), (864.0, 'm_spongebob-boowomp.mp3', -14)]))]),
 'gsfast': dict(top='"how did you get that one so fast?" 👀🥀', segs=[
     (384.0, 394.0, dict(crop=(0, 0, 1920, 1080), reframe=[(389.2, DEF)], fx=[(391.0, 'm_vine-boom.mp3', -16)])),
     (397.4, 437.0, dict(fx=[(401.0, 'm_vine-boom.mp3', -15), (433.6, 'm_record-scratch.mp3', -16)]))]),
 'gsrecount': dict(top='"I\'m just trying to get not zero points" 😭🥀', segs=[
     (600.0, 643.05, dict(skip=[(612.1, 613.9), (637.3, 638.2)], fx=[(606.2, 'm_vine-boom.mp3', -16), (638.4, 'm_record-scratch.mp3', -16)])),
     (647.35, 655.0, {}),
     (659.9, 670.2, dict(fx=[(669.0, 'm_vine-boom.mp3', -14)]))]),
 'gslag': dict(top='"I lagged a little bit but I saw Nico\'s first" 💀🥀', segs=[
     (336.0, 383.1, dict(reframe=[(340.0, DEF)], crop=(0, 0, 1920, 1080), fx=[(349.0, 'm_vine-boom.mp3', -15), (376.0, 'm_vine-boom.mp3', -14)]))]),
 'gstyping': dict(top='"Greg, what are you typing there?" 😭🥀', segs=[
     (438.3, 466.8, dict(crop=(0, 0, 1920, 1080), reframe=[(440.9, DEF), (461.4, (0, 0, 1920, 1080)), (462.9, DEF)], fx=[(448.2, 'm_keyboard-typing.mp3', -20), (458.5, 'm_vine-boom.mp3', -15)]))]),
 'gsmath': dict(top='"answers all over the board" 💀🥀', segs=[
     (467.0, 494.8, dict(crop=(0, 0, 1920, 1080), reframe=[(469.5, DEF), (490.2, (0, 0, 1920, 1080)), (491.9, DEF)], fx=[(484.0, 'm_vine-boom.mp3', -15), (492.5, 'm_spongebob-boowomp.mp3', -13)]))]),
 'gsspoon': dict(top='"hey, that\'s a ladle" 😭🥀', segs=[
     (743.6, 772.6, dict(reframe=[(744.5, (0, 0, 1920, 1080)), (746.7, DEF)], fx=[(762.0, 'm_vine-boom.mp3', -14)]))]),
 'gsrolex': dict(top='"I\'m frugal" 💀🥀', segs=[
     (139.6, 156.1, dict(fx=[(152.0, 'm_vine-boom.mp3', -15)])),
     (216.7, 229.8, dict(fx=[(229.3, 'm_spongebob-boowomp.mp3', -14)]))]),
 'gstaser': dict(top='"something that could be used as a weapon" 💀', segs=[
     (856.6, 859.15, dict(punch=1, sfx=('m_metal-pipe-clang.mp3', -16))),
     (696.0, 703.0, dict(label='final round')),
     (849.3, 851.25, {}),
     (852.7, 854.45, {}),
     (859.8, 860.35, {}),
     (863.0, 866.35, dict(boom=1))]),
 'gs10k': dict(top='"I would split it if Roni wasn\'t cheating" 💔🥀', fix={'ramen': 'raymond'}, segs=[
     (1020.5, 1024.25, dict(punch=1)),
     (888.9, 901.75, dict(label='nico "won" $10,000')),
     (917.7, 923.4, {}),
     (952.8, 958.45, {}),
     (960.85, 961.75, dict(boom=1)),
     (970.7, 975.65, {}),
     (982.2, 983.3, dict(boom=1)),
     (1036.35, 1040.45, {}),
     (1094.4, 1105.75, dict(label='2 weeks later'))]),
}


def sh(*a): subprocess.run(a, check=True)


def mutes(t0, t1):
    return [(w['start'] - 0.05, w['end'] + 0.05) for w in W if BAD.match(w['text'].strip('.,!?').lower()) and t0 - 0.3 < w['start'] < t1]


def segment(i, s, wd):
    t0, t1, o = s
    n = round((t1 - t0) * 30)
    x, y, w, h = o.get('crop', DEF)
    z = "1+0.0005*on" + ("+0.12*max(0,1-on/8)" if o.get('punch') else '')
    fc = (f"[0:v]fps=30,split=2[a][b];"
          f"[a]crop={w}:{h}:{x}:{y},scale=-2:1920,crop=1080:1920,boxblur=40:3,eq=brightness=-0.04:saturation=0.9[bg];"
          f"[b]crop={w}:{h}:{x}:{y},scale={VW * 3 // 2}:{VH * 3 // 2}:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={VW}x{VH}:fps=30,{GRADE}[fg];"
          f"[bg][fg]overlay=0:{VY},format=yuv420p[vout]")
    if (w, h) == (1920, 1080):  # full slide: fit the whole 16:9 frame inside the band, blurred band behind it
        fc = (f"[0:v]fps=30,split=3[a][b][c];"
              f"[a]crop=1200:900:380:60,scale=-2:1920,crop=1080:1920,boxblur=40:3,eq=brightness=-0.04:saturation=0.9[bg];"
              f"[c]crop=1440:1080:240:0,scale={VW}:{VH},boxblur=30:2[bb];[bg][bb]overlay=0:{VY}[bg2];"
              f"[b]crop=1920:940:0:0,scale=1080:528:flags=lanczos,{GRADE}[fg];[bg2][fg]overlay=0:{VY + (VH - 528) // 2},format=yuv420p[vout]")
    ms = [(max(a, t0) - t0, min(b, t1) - t0) for a, b in mutes(t0, t1) if b > t0 and a < t1]
    af = ','.join(["highpass=f=70"] + [f"volume=0:enable='between(t,{a:.2f},{b:.2f})'" for a, b in ms]) + ",aresample=48000"
    out = f'{wd}/s{i:02d}.mkv'
    if os.environ.get('REUSE') and os.path.exists(out): return out, n / 30
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', SRC, '-filter_complex', fc,
       '-map', '[vout]', '-map', '0:a', '-af', af, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast',
       '-c:a', 'pcm_s16le', '-ac', '2', '-t', f'{n / 30:.3f}', out)
    return out, n / 30


def hook_png(text, wd):
    """Nico-style hook: black text in a white rounded box, emoji at the end."""
    codes = [EM[c] for c in text if c in EM]
    for c in EM: text = text.replace(c, '')
    text = text.strip(); size = 50; f = ImageFont.truetype(FB, size); ew = len(codes) * (size + 4)
    words, lines, cur = text.split(), [], []
    for w in words:
        if f.getlength(' '.join(cur + [w])) > 860 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    widths = [f.getlength(' '.join(l)) + (ew + 8 if i == len(lines) - 1 and codes else 0) for i, l in enumerate(lines)]
    lh = 60; padx, pady = 30, 18
    bw = int(max(widths)) + 2 * padx; bh = lh * len(lines) + 2 * pady
    im = Image.new('RGBA', (1080, bh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx = (1080 - bw) // 2
    d.rounded_rectangle((bx + 3, 6, bx + bw + 3, bh + 6), 18, fill=(0, 0, 0, 70))
    d.rounded_rectangle((bx, 2, bx + bw, bh + 2), 18, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        s = ' '.join(l); x = (1080 - widths[i]) / 2; y = 2 + pady + i * lh + 2
        d.text((x, y), s, font=f, fill=(0, 0, 0))
        if i == len(lines) - 1:
            ex = x + f.getlength(s) + 8
            for c in codes:
                e = Image.open(f'{RES}/emoji/{c}.png').convert('RGBA').resize((size, size), Image.LANCZOS)
                im.alpha_composite(e, (int(ex), int(y + 4))); ex += size + 4
    out = f'{wd}/hook.png'; im.save(out); return out, im.height


def tag_png(wd):
    f = ImageFont.truetype(FB, 30); s = 'NicoIsCold'
    im = Image.new('RGBA', (1080, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text(((1080 - f.getlength(s)) / 2, 10), s, font=f, fill=(255, 255, 255, 230), stroke_width=3, stroke_fill=(0, 0, 0, 200))
    out = f'{wd}/tag.png'; im.save(out); return out


def ass_time(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(cfg, starts, wd):
    fx = cfg.get('fix', {})
    ev = []
    for (t0, t1, o), st in zip(cfg['segs'], starts):
        d = t1 - t0
        if o.get('label'):
            ev.append((st, st + min(d, 2.4), r"{\an8\pos(540," + str(VY + 22) + r")\fnInter\b1\fs44\c&H3CE6FF&\bord4\shad2\fscx80\fscy80\t(0,90,\fscx100\fscy100)}" + o['label']))
        ws = []
        for w in W:
            a, b = w['start'], w['end']
            if not (t0 - 0.05 <= a < t1 - 0.05): continue
            if any(x <= a < y for x, y in o.get('skip', [])): continue
            t = w['text'].strip()
            if BAD.match(t.strip('.,!?').lower()): continue
            t = fx.get(t.lower().strip('.,'), NAMES.get(t.lower().strip('.,!?'), t))
            if t: ws.append([st + a - t0, min(st + b - t0 + 0.35, st + d), t.lower().strip(',.')])
        if o.get('spell'):  # "M -O -U -C -E -S" -> one spelled word that builds up letter by letter
            out = []
            for wv in ws:
                if out and re.fullmatch(r'-[a-z]', wv[2]): out[-1][2] += wv[2]; out[-1][1] = wv[1]
                else: out.append(wv)
            ws = out
        chunks = []
        for wv in ws:
            if chunks and len(chunks[-1]) < 5 and wv[0] - chunks[-1][-1][1] < 0.45 and not chunks[-1][-1][2].endswith(('!', '?')) \
                    and len(' '.join(x[2] for x in chunks[-1] + [wv])) < 26:
                chunks[-1].append(wv)
            else: chunks.append([wv])
        for ch in chunks:
            ev.append((ch[0][0], max(ch[-1][1], ch[0][0] + 0.25), r"{\an2\pos(540," + str(YC + 40) + r")}" + ' '.join(x[2] for x in ch)))
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Inter,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,1,4.5,2,2,40,40,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lab = [e for e in ev if r'\an8' in e[2]]; cap = sorted(e for e in ev if e not in lab)
    cap = [(a, min(b, cap[i + 1][0]) if i + 1 < len(cap) else b, t) for i, (a, b, t) in enumerate(cap)]
    out = f'{wd}/cap.ass'
    open(out, 'w').write(hdr + ''.join(f"Dialogue: {1 if r'\an8' in t else 0},{ass_time(a)},{ass_time(b)},C,,0,0,0,,{t}\n" for a, b, t in sorted(lab + cap)))
    return out


def tighten(segs, gap=0.9, pre=0.2, post=0.35):
    """Cut only dead air: split a take where nobody talks for > gap s, keep every spoken word whole."""
    out = []
    for t0, t1, o in segs:
        ws = [w for w in W if t0 <= w['start'] < t1]
        if not ws: out.append((t0, t1, o)); continue
        groups = [[ws[0]]]
        for w in ws[1:]:
            if w['start'] - groups[-1][-1]['end'] > gap: groups.append([w])
            else: groups[-1].append(w)
        for k, g in enumerate(groups):
            a = t0 if k == 0 and not o.get('trimlead') else max(t0, g[0]['start'] - pre)
            b = t1 if k == len(groups) - 1 else min(t1, g[-1]['end'] + post)
            oo = {kk: v for kk, v in o.items() if kk not in ('fx', 'label', 'punch')}
            if k == 0: oo.update({kk: o[kk] for kk in ('label', 'punch') if kk in o})
            oo['fx'] = [f for f in o.get('fx', []) if a <= f[0] < b]
            out.append((a, b, oo))
    return out


def build(vid):
    cfg = dict(V[vid]); wd = f'{ROOT}/out/nicowork2/{vid}'; os.makedirs(wd, exist_ok=True)
    segs = []  # crop2=(t, crop): same continuous take, just reframed at t (e.g. slide -> speaker); no time is cut
    for t0, t1, o in cfg['segs']:
        rf = list(o.get('reframe', [])) + ([o['crop2']] if o.get('crop2') else [])
        base = {k: v for k, v in o.items() if k not in ('crop2', 'reframe')}
        cuts = [t0] + [t for t, _ in rf] + [t1]; crops = [o.get('crop', DEF)] + [c for _, c in rf]
        for k in range(len(cuts) - 1):
            oo = dict(base, crop=crops[k])
            if k: oo['trimlead'] = 1; oo.pop('label', None); oo.pop('punch', None)
            oo['fx'] = [f for f in base.get('fx', []) if cuts[k] <= f[0] < cuts[k + 1]]
            segs.append((cuts[k], cuts[k + 1], oo))
    cfg['segs'] = tighten(segs)
    files, starts, t = [], [], 0.0
    for i, s in enumerate(cfg['segs']):
        f, d = segment(i, s, wd); files.append(f); starts.append(t); t += d
    dur = t
    open(f'{wd}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/base.mkv')
    hook, hh = hook_png(cfg['top'], wd); tag = tag_png(wd)
    ass = captions(cfg, starts, wd)
    lp = ['-loop', '1', '-framerate', '30', '-t', f'{dur:.3f}', '-i']
    fc = [f"[0:v][1:v]overlay=0:{VY - hh - 28}:eof_action=pass[v0]", f"[v0][2:v]overlay=0:{VY + VH + 14}:eof_action=pass[v1]",
          f"[v1]subtitles='{ass}':fontsdir=/usr/share/fonts/opentype/inter[vout]"]
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/base.mkv', *lp, hook, *lp, tag, '-filter_complex', ';'.join(fc), '-map', '[vout]',
       '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', f'{wd}/vid.mkv')
    sfx = []
    for (t0, t1, o), st in zip(cfg['segs'], starts):
        if st > 0 and o.get('label'): sfx.append(('m_fast-whoosh.mp3', max(0, st - 0.1), -20))
        if o.get('boom'): sfx.append(('m_vine-boom.mp3', st + 0.03, -15))
        for ft, f, g in o.get('fx', []): sfx.append((f, st + ft - t0, g))
        if o.get('sfx'): f, g = o['sfx']; sfx.append((f, st + max(0, t1 - t0 - 1.2) if f in ('m_spongebob-boowomp.mp3', 'm_meme-tada.mp3', 'm_vine-boom.mp3') else st, g))
    a_in = sum((['-i', f'{RES}/{f}'] for f, _, _ in sfx), [])
    fa = ["[0:a]acompressor=threshold=0.08:ratio=3:attack=8:release=180:makeup=2[sp]"]; mix = ['[sp]']
    for j, (f, at, g) in enumerate(sfx):
        fa.append(f"[{1 + j}:a]volume={g}dB,adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]"); mix.append(f'[x{j}]')
    fa.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=60[aout]")
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/base.mkv', *a_in, '-filter_complex', ';'.join(fa), '-map', '[aout]',
       '-t', f'{dur:.3f}', '-c:a', 'pcm_s16le', f'{wd}/aud.wav')
    raw = f'{wd}/comp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/vid.mkv', '-i', f'{wd}/aud.wav', '-map', '0:v', '-map', '1:a', '-c', 'copy', raw)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    fin = f'{ROOT}/out/final/{vid}.mp4'
    sh('ffmpeg', '-v', 'error', '-y', '-i', raw, '-c:v', 'copy', '-af',
       f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-map_metadata', '-1', fin)
    print('DONE', vid, round(dur, 2), flush=True)


if __name__ == '__main__':
    for v in sys.argv[1:]: build(v)
