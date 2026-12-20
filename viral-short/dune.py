"""ClipFarm x Dune: Awakening (2026-12-20). Official game footage only (+ official Dune: Part Three trailer shots < 30% of runtime).
Starts on a strong game moment (sandworm), no offer in the clip, no 'free to play', no spoilers. Full-height 9:16 crops of the 1080p
sources, bold caps top hook (one red word + emoji), big labels, SFX on cuts; music bed = the official game trailer score (no VO part),
gameplay sound kept under it; limiter + two-pass loudnorm -14 LUFS / -1.5 dBTP; speed + pitch 1.05x.
Usage: python3 dune.py id [id ...]"""
import json, os, subprocess, sys
from modo2 import top_png, ass_time, sh, GRADE, RES

ROOT = os.path.dirname(os.path.abspath(__file__))
D = f'{ROOT}/footage/dune'
GP = f'{D}/game/ESRB_AllPlatforms_DuneAwakening_7min_ConsoleGameplay_4K_ProRes.mp4'
CRT = f'{D}/game/DA_CRT_MainTrailer_FinalDelivery_3840x2160_ProRes_ESRB.mp4'
FT = f'{D}/trl/uJqaGLmZpGo_Dune-Part-Three-Final-Trailer_003_1080p.mp4'
GAME, MOVIE = 'GAME', 'MOVIE'

# segment: (src, t0, t1, (cx, cy, z) in 1080p coords, opts) opts: punch, flash, label, boom
V = {
 'dsworm': dict(top='YOU CAN ACTUALLY GET EATEN BY A SANDWORM IN THIS GAME', red='SANDWORM', emoji='1f631', bed=(CRT, 44.0), segs=[
     (GP, 172.30, 175.30, (1000, 540, 1.0), dict(punch=1, boom=1)),
     (GP, 157.80, 159.40, (960, 540, 1.0), dict(label='ON A BUGGY? STILL NOT SAFE')),
     (GP, 159.40, 160.70, (1120, 520, 1.15), dict(label='ON A BUGGY? STILL NOT SAFE')),
     (GP, 160.70, 162.20, (1150, 540, 1.0), dict(punch=1, boom=1)),
     (GP, 162.40, 163.80, (800, 560, 1.0), dict(flash=1)),
     (CRT, 51.60, 53.80, (1050, 540, 1.0), dict(punch=1, boom=1)),
     (CRT, 93.40, 94.90, (960, 540, 1.0), dict(label='OR FLY RIGHT OVER IT')),
     (GP, 381.60, 384.40, (900, 540, 1.0), dict(label='OR FLY RIGHT OVER IT')),
     (CRT, 113.00, 114.00, (1050, 540, 1.0), dict(label='AND FIGHT FOR ARRAKIS')),
     (CRT, 116.40, 118.00, (900, 540, 1.0), dict(punch=1, label='AND FIGHT FOR ARRAKIS')),
     (GP, 169.40, 172.30, (1000, 540, 1.0), dict(boom=1))]),
 'dfilm': dict(top='THE DUNE MOVIE IS ALSO A GAME YOU CAN PLAY', red='GAME', emoji='1f92f', bed=(CRT, 88.0), segs=[
     (GP, 172.30, 175.30, (1000, 540, 1.0), dict(punch=1, boom=1, label=GAME)),
     (FT, 70.70, 72.10, (960, 540, 1.36), dict(punch=1, label=MOVIE)),
     (GP, 162.40, 163.90, (800, 560, 1.0), dict(flash=1, label=GAME)),
     (FT, 59.90, 61.20, (1150, 540, 1.36), dict(label=MOVIE)),
     (CRT, 93.40, 94.90, (960, 540, 1.0), dict(label=GAME)),
     (GP, 380.60, 382.60, (960, 560, 1.0), dict(label=GAME)),
     (FT, 64.05, 64.95, (1000, 540, 1.36), dict(label=MOVIE)),
     (GP, 383.60, 386.10, (900, 540, 1.0), dict(label=GAME)),
     (FT, 111.00, 112.20, (1000, 540, 1.36), dict(label=MOVIE)),
     (CRT, 116.20, 118.00, (900, 540, 1.0), dict(punch=1, label=GAME)),
     (GP, 169.40, 172.30, (1000, 540, 1.0), dict(boom=1, label=GAME))]),
}


def crop(c):
    cx, cy, z = c
    h = 1080 / z; w = h * 9 / 16
    x = min(max(cx - w / 2, 0), 1920 - w); y = min(max(cy - h / 2, 0), 1080 - h)
    e = lambda v: int(v) // 2 * 2
    return e(x), e(y), e(w), e(h)


def segment(i, s, wd):
    src, t0, t1, c, o = s
    x, y, w, h = crop(c)
    n = round((t1 - t0) * 30)
    z = "1+0.0010*on" + ("+0.14*max(0,1-on/7)" if o.get('punch') else '')
    vf = (f"fps=30,crop={w}:{h}:{x}:{y},scale=1620:2880:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,"
          f"{GRADE},format=yuv420p" + (",fade=in:st=0:d=0.2:color=white" if o.get('flash') else ''))
    af = "highpass=f=60,volume=-5dB" if src == GP else "volume=0"
    out = f'{wd}/s{i:02d}.mkv'
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', src, '-vf', vf, '-af', af + ',aresample=48000',
       '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-c:a', 'pcm_s16le', '-ac', '2', '-t', f'{n / 30:.3f}', out)
    return out, n / 30


def labels(segs, starts, wd):
    ev = []; prev = None
    for (src, t0, t1, c, o), st in zip(segs, starts):
        lab = o.get('label')
        if not lab: prev = None; continue
        if lab == prev: ev[-1][1] = st + t1 - t0; continue
        col = {GAME: r'\c&H5CE65C&', MOVIE: r'\c&H4AE1FF&'}.get(lab, r'\c&HFFFFFF&')
        fs = 150 if lab in (GAME, MOVIE) else 82
        ev.append([st, st + t1 - t0, r"{\an5\pos(540,1520)" + col + rf"\fs{fs}\fscx70\fscy70\t(0,90,\fscx100\fscy100)" + "}" + lab]); prev = lab
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Inter Black,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,4,5,50,50,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    out = f'{wd}/cap.ass'
    open(out, 'w').write(hdr + ''.join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},C,,0,0,0,,{t}\n" for a, b, t in ev))
    return out


def build(vid):
    cfg = V[vid]; wd = f'{ROOT}/out/dunework/{vid}'; os.makedirs(wd, exist_ok=True)
    files, starts, t = [], [], 0.0
    for i, s in enumerate(cfg['segs']):
        f, d = segment(i, s, wd); files.append(f); starts.append(t); t += d
    dur = t
    film = sum(s[2] - s[1] for s in cfg['segs'] if s[0] == FT)
    print(vid, 'dur', round(dur, 2), 'film share', round(film / dur * 100, 1), '%', flush=True)
    open(f'{wd}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/base.mkv')
    top = top_png(cfg['top'], cfg['red'], cfg['emoji'], wd)
    ass = labels(cfg['segs'], starts, wd)
    fc = ["[0:v][1:v]overlay=0:150:shortest=1[v0]", f"[v0]subtitles='{ass}':fontsdir=/usr/share/fonts/opentype/inter[vout]"]
    sfx = [('m_mg-boom.mp3', 0.0, -6), ('m_cinematic-suspense-riser.mp3', 0.0, -14)]
    for (src, t0, t1, c, o), st in zip(cfg['segs'], starts):
        if st > 0: sfx.append(('m_fast-whoosh.mp3', max(0, st - 0.12), -15))
        if o.get('boom') and st > 0: sfx.append(('m_mg-boom.mp3', st, -10))
    bsrc, boff = cfg['bed']
    inputs = ['-i', f'{wd}/base.mkv', '-loop', '1', '-i', top, '-ss', str(boff), '-i', bsrc] + sum((['-i', f'{RES}/{f}'] for f, _, _ in sfx), [])
    fa = [f"[2:a]atrim=0:{dur + 0.5:.2f},aresample=48000,volume=-3dB,afade=t=out:st={dur - 0.9:.2f}:d=0.9[bed]"]
    mix = ['[0:a]', '[bed]']
    for j, (f, at, g) in enumerate(sfx):
        fa.append(f"[{3 + j}:a]volume={g}dB,adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]"); mix.append(f'[x{j}]')
    fa.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=60[aout]")
    raw = f'{wd}/comp.mkv'
    sh('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc + fa), '-map', '[vout]', '-map', '[aout]',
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
