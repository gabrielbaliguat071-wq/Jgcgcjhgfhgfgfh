"""Shared VverPaldo build step for BYB plans (2026-12-19), following the BYB EDITING GUIDELINE doc:
- captions vanish in silences (end held only across gaps <= GAP frames; template holds +3 frames)
- awkward SFX at the start of every question (auto)
- anti view-jail: smooth mirror on chosen scenes (scene tuple 5th item 'm'), applied at a cut; crops mirrored to match
- pop-ups centred and big, each with one of: swoosh / ding / pop / awkward / money SFX
Speed + pitch up (1.05x) and light denoise happen in the master step (.work/render_byb27.sh).

EDITS = {id: (source, (xa, xb), fix_map, [(scene, a, b, [(t, (cx, cz, cy)), ...], 'm'?), ...], opts)}
opts: {'res': '2560:1440'} renders the excerpt bigger (sharper zooms; crops stay in 1920x1080 coords), 'mute': [(t0, t1)] source s (profanity), {'vert': True} for 9:16 sources (scaled to 608x1080 and padded into the 1920x1080 canvas), 'blur': [(y0, y1, t0, t1)] source px.
"""
import json, os, re, subprocess

G67 = ("split[ga][gb];[gb]gblur=sigma=14[gg];[ga][gg]blend=all_mode=softlight:all_opacity=0.245,unsharp=5:5:1.74:5:5:0,"
       "eq=contrast=1.113:saturation=1.26:gamma=0.98,curves=all='0/0 0.25/0.21 0.75/0.81 1/1',unsharp=3:3:0.79,format=yuv420p")
GAP = 8
G, R = 'G', 'R'
GN, RD, GD, BL, OR, PK = '#58EE28', '#FF2A2A', '#FFD23A', '#3CE0FF', '#FF9A3C', '#FF5FB0'
E = lambda n: 'emoji/' + n + '.png'


def png(at, f, x=540, y=1290, size=280): return dict(at=at, kind='png', file=f, x=x, y=y, size=size)
def sfx(at, f, v=0.4): return dict(at=at, kind='sfx', file=f, v=v)
def ov(at, f, dur=34): return dict(at=at, kind='ov', file=f, dur=dur)
def pop(at, f, s='pop.mp3', v=0.35, **k): return [png(at, f, **k), sfx(at, s, v)]


def build(EDITS, CFG, SRC):
    gen = json.load(open('src/edits.gen.json'))
    for eid, spec in EDITS.items():
        src, (xa, xb), fix, plan = spec[:4]
        opts = spec[4] if len(spec) > 4 else {}
        mir = [(a - xa, b - xa) for sc in plan if len(sc) > 4 and sc[4] == 'm' for a, b in [(sc[1], sc[2])]]
        out = f'public/g67_{eid}.mp4'
        if not os.path.exists(out):
            pre = ''
            if opts.get('blur'):
                pre += ''.join(f"split[bx{i}][by{i}];[by{i}]crop=iw:{y1 - y0}:0:{y0},boxblur=22:2[bz{i}];[bx{i}][bz{i}]overlay=0:{y0}:enable='between(t,{max(0, t0 - xa):.2f},{t1 - xa:.2f})',"
                               for i, (y0, y1, t0, t1) in enumerate(opts['blur']))
            if opts.get('vert'): pre += 'scale=608:1080:flags=lanczos,pad=1920:1080:656:0:black,'
            if opts.get('res'): pre += f"scale={opts['res']}:flags=lanczos,"
            af = ','.join(f"volume=0:enable='between(t,{a - xa:.2f},{b - xa:.2f})'" for a, b in opts.get('mute', [])) or 'anull'
            vf = pre + G67
            if mir:
                en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in mir)
                vf += f",split[m0][m1];[m1]hflip[mf];[m0][mf]overlay=0:0:enable='{en}'"
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(xa), '-to', str(xb), '-i', f'{SRC}/{src}.mp4', '-filter_complex', f'[0:v]{vf}[vo]', '-map', '[vo]', '-map', '0:a', '-af', af,
                            '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', out], check=True)
        Wd = json.load(open(f'{SRC}/{src}.words.json'))
        scenes = []
        for sc in plan:
            sid, a, b, crops = sc[:4]
            m = len(sc) > 4 and sc[4] == 'm'
            n = round((b - a) * 30); words = []
            for w in Wd:
                ws, we, t = w['startMs'] / 1000, w['endMs'] / 1000, w['text']
                if not (a - 0.05 <= ws < b - 0.05): continue
                t2 = fix.get(t.lower(), t)
                if words and t2.startswith('.') and t2[1:2].isdigit(): words[-1]['word'] += t2; continue
                if not t2: continue
                if words and (t2.startswith('-') or (t2[:1] == ',' and t2[1:2].isdigit())): words[-1]['word'] += t2.rstrip('.'); continue
                q = t2.endswith('?')
                t2 = t2.strip(',.') if not q else t2
                f0 = max(0, round((ws - a) * 30)); f1 = min(n, max(f0 + 4, round((we - a) * 30) + 2))
                words.append({'word': t2, 'startFrame': f0, 'endFrame': f1, 'q': q, 'raw': t})
            for i in range(len(words) - 1):
                if words[i + 1]['startFrame'] - words[i]['endFrame'] <= GAP: words[i]['endFrame'] = max(words[i]['endFrame'], words[i + 1]['startFrame'])
            scenes.append({'id': sid, 'videoStartSec': round(a - xa, 3), 'durationInFrames': n, 'cropX': 960,
                           'crops': [[max(0, round((t - a) * 30)), (1920 - x) if m else x, z, y] for t, (x, z, y) in crops], 'words': words})
        # awkward SFX at the start of each question
        aw = []
        for s in scenes:
            st = 0; ws = s['words']
            for i, w in enumerate(ws):
                if w['q']:
                    first = ws[st]['word']
                    nth = sum(1 for x in ws[:st] if x['word'].lower().startswith(first.lower()))
                    aw.append(sfx([s['id'], first, nth] if nth else [s['id'], first], 's_awk.mp3', 0.3))
                if re.search(r'[.?!]$', w['raw']): st = i + 1
                if st >= len(ws): break
            for w in ws: w.pop('q'); w.pop('raw')
        gen[eid] = scenes
        CFG[eid].setdefault('extras', []).extend(aw)
        print(eid, round(sum(s['durationInFrames'] for s in scenes) / 30, 1), 's |', ' / '.join(s['id'] + ': ' + ' '.join(w['word'] for w in s['words']) for s in scenes))
    json.dump(gen, open('src/edits.gen.json', 'w'))
    allc = json.load(open('src/yv.cfg.json'))
    for eid, c in CFG.items():
        c.setdefault('cta', ''); c.setdefault('musicVol', 0.4)
        c.update(track='none', calls=[], intro=True, hardcut=True, cutSfx='s_camflash.mp3', src=f'g67_{eid}.mp4', blurBg=True)
        c['extras'] = [x for e in c['extras'] for x in (e if isinstance(e, list) else [e])]
        sc = {s['id']: s for s in gen[eid]}
        c.setdefault('ctaAt', [gen[eid][-1]['id']])
        refs = [r for r, _ in c['tints']] + [r for k in ('rizz', 'punch', 'blowouts', 'blackFlash', 'streaks') for r in c[k]] + [c['ctaAt']] + [e['at'] for e in c['extras']]
        for r in refs:
            if len(r) == 1: continue
            ws = [w for w in sc[r[0]]['words'] if w['word'].lower().startswith(r[1].lower())]
            assert len(ws) > (r[2] if len(r) > 2 else 0), (eid, r, [w['word'] for w in sc[r[0]]['words']])
        allc[eid] = c
    json.dump(allc, open('src/yv.cfg.json', 'w'), indent=1); print('cfg ok')
