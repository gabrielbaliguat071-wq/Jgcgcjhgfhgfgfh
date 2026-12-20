"""ClipFarm x Modo Rips x5 (2026-12-20). Brief: only the official Modo Rips video; every clip shows a rip, the pull and the hype.
One video per big pull (values read off the app panel): Haunter PSA 10 $2,337 / Pikachu ex $1,267 / Alakazam $1,698 / Mega Gengar ex $1,286 / Mew ex $1,299.
Source is 4K 16:9 with the Modo Rips app panel on the left (x 0-560 in 1080p coords); crops switch between the panel and the faces.
Profanity is muted in the audio and dropped from captions. No mirror on scenes that show the panel (the logo would flip)."""
from vp import *

SRC = 'footage/modo'
P = (280, 1.9, 470)   # app panel: revealed card + value
PL = (280, 1.9, 330)  # app panel: logo + card stack
WIDE = (1300, 1.0, 540)
FIX = {'shit!': '', 'shit?': '', 'shit': '', 'wire': '', 'united': '', 'bleu!': '', 'carolyn,': '', 'first': '', 'out': '', 'there.': ''}
MUTE = [(22.78, 23.0), (32.86, 33.3), (33.92, 34.35), (35.06, 35.5), (40.58, 41.25), (41.62, 41.95)]
O = dict(res='2560:1440', mute=MUTE)
EDITS = {
 'mrhaunter': ('modo', (26.5, 48), dict(FIX, oh=''), [
     ('hook', 35.45, 37.90, [(35.45, P)]),
     ('c1', 26.90, 35.45, [(26.90, PL), (29.90, WIDE), (31.90, PL)]),
     ('c2', 35.45, 40.20, [(35.45, P), (37.00, (1000, 1.3, 650)), (39.40, P)]),
     ('c3', 42.30, 47.50, [(42.30, (920, 1.2, 400)), (43.60, (650, 1.2, 450)), (44.50, (1050, 1.0, 540))], 'm')], O),
 'mrpika': ('modo', (6.8, 23.0), dict(FIX, that='that?'), [
     ('hook', 18.40, 21.70, [(18.40, P), (20.40, (900, 1.4, 450))]),
     ('c0', 7.00, 10.40, [(7.00, (1200, 1.0, 540))], 'm'),
     ('c1', 10.40, 17.20, [(10.40, PL), (13.60, WIDE), (15.40, PL)]),
     ('c2', 17.20, 20.40, [(17.20, PL), (18.40, P)]),
     ('c3', 20.40, 22.76, [(20.40, (900, 1.4, 450)), (21.00, (720, 1.2, 350)), (21.75, (1150, 1.4, 560))])], O),
 'mralaka': ('modo', (48.7, 74.0), FIX, [
     ('hook', 58.70, 61.80, [(58.70, P), (60.75, (1150, 1.0, 540))]),
     ('c1', 48.80, 57.20, [(48.80, (1100, 1.0, 540)), (50.00, PL), (53.00, WIDE), (55.00, PL)]),
     ('c2', 57.20, 62.90, [(57.20, PL), (58.70, P), (60.75, (1150, 1.0, 540)), (62.10, (1000, 1.0, 540))]),
     ('c3', 72.10, 73.80, [(72.10, (880, 1.2, 400))], 'm')], O),
 'mrgengar': ('modo', (73.5, 90.0), FIX, [
     ('hook', 84.20, 86.60, [(84.20, P)]),
     ('c1', 73.80, 83.00, [(73.80, (1000, 1.0, 600)), (78.60, PL), (81.00, WIDE), (82.20, PL)]),
     ('c2', 83.00, 89.50, [(83.00, PL), (84.20, P), (86.70, (1250, 1.0, 540))])], O),
 'mrmew': ('modo', (102.8, 121.2), FIX, [
     ('hook', 115.00, 117.40, [(115.00, P), (116.30, (1000, 1.4, 380))]),
     ('c1', 103.00, 113.70, [(103.00, (800, 1.1, 400)), (106.40, PL)]),
     ('c2', 113.70, 120.90, [(113.70, PL), (115.00, P), (116.50, (1000, 1.4, 380)), (117.30, (1100, 1.2, 380)), (119.30, (1000, 1.1, 400))])], O),
}
def at(e, off): e = e if isinstance(e, list) else [e]; return [dict(x, off=off) for x in e]
def GOOD(r, off=0): return at([ov(r, 'greenflash2.mp4', 26), sfx(r, 'm_cha-ching.mp3', 0.3), sfx(r, 's_ding.mp3', 0.25)], off)
TEAR = lambda r, off: at(sfx(r, 'm_paper-tear.mp3', 0.5), off)
BUILD = lambda r, off: at([sfx(r, 'm_cinematic-suspense-riser.mp3', 0.3), sfx(r, 'm_heartbeat-loud.mp3', 0.35)], off)
UP = dict(x=820, y=640, size=220)
CFG = {
 'mrhaunter': dict(top="they ripped packs in a movie theater and hit a $2,337 card", hl={'$2,337': GN}, music=['phonk_n', 22.4],
   capHl={'got': GN, 'you!': GN, 'spinning!': GD, 'go!': GN, 'like': GD},
   tints=[[['hook', 'got'], G]], rizz=[], punch=[['hook', 'got'], ['c1', 'spinning'], ['c1', 'got'], ['c3', 'got']],
   blowouts=[['hook']], blackFlash=[['c3']], streaks=[['c2']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['hook']), BUILD(['c1'], 150), GOOD(['c2']),
           at(pop(['c2'], E('1f4b0'), 'm_cha-ching.mp3', 0.25, **UP), 40), pop(['c3', 'got'], E('1f525'), 's_whoosh.mp3', 0.3)]),
 'mrpika': dict(top="a whole theater screamed over this $1,267 card", hl={'$1,267': GN}, music=['montagem_n', 24.0],
   capHl={'god!': GN, 'come': GD, 'on!': GD, 'that?': RD},
   tints=[[['hook', 'god'], G]], rizz=[], punch=[['hook', 'god'], ['c1', 'come'], ['c3', 'god'], ['c3', 'see']],
   blowouts=[['hook']], blackFlash=[['c0']], streaks=[['c2']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['hook']), TEAR(['c1'], 4), BUILD(['c1'], 120), GOOD(['c2'], 36),
           at(pop(['c2'], E('1f631'), 'shock.mp3', 0.3, **UP), 50)]),
 'mralaka': dict(top="he grabbed his head when this $1,698 card came out", hl={'$1,698': GN}, music=['funkabn_n', 0.5],
   capHl={'alakazam!': GD, 'man!': GN, 'go!': GN, 'come': GD, 'on!': GD},
   tints=[[['hook', 'go'], G]], rizz=[], punch=[['hook', 'go'], ['c1', 'come'], ['c2', 'go'], ['c3', 'Alakazam'], ['c3', 'man']],
   blowouts=[['hook']], blackFlash=[['c3']], streaks=[['c1']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['hook']), TEAR(['c1'], 36), BUILD(['c1'], 170), GOOD(['c2'], 46),
           at(pop(['c2'], E('1f92f'), 'shock.mp3', 0.3, **UP), 100), pop(['c3', 'Alakazam'], E('1f525'), 's_whoosh.mp3', 0.3)]),
 'mrgengar': dict(top="he asked what happens if they hit another one and they did", hl={'did': GN}, music=['brevis_n', 36.0],
   capHl={'another': GD, 'burn': RD, 'burn!': RD, 'city!': GN, 'go!': GN},
   tints=[[['hook', 'Burn'], G]], rizz=[], punch=[['hook', 'Burn'], ['c1', 'another'], ['c1', 'Burn'], ['c1', 'city'], ['c2', 'Burn'], ['c2', 'city']],
   blowouts=[['hook']], blackFlash=[['c1']], streaks=[['c2']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['hook']), BUILD(['c1'], 200), GOOD(['c2'], 36),
           at(pop(['c2'], E('1f525'), 'm_cha-ching.mp3', 0.25, **UP), 60), pop(['c1', 'Burn'], E('1f525'), 's_whoosh.mp3', 0.3)]),
 'mrmew': dict(top="they yelled spin it and it pulled exactly what he wanted", hl={'wanted': GN}, music=['empire_n', 18.8],
   capHl={'spin': GD, 'spin!': GD, 'mind!': RD, 'exactly': GN, 'wanted!': GN, 'love': GN, 'game!': GN},
   tints=[[['hook', 'Exactly'], G]], rizz=[], punch=[['hook', 'Exactly'], ['c1', 'Spin'], ['c1', 'mind'], ['c2', 'Exactly'], ['c2', 'love']],
   blowouts=[['hook']], blackFlash=[['c1']], streaks=[['c2']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['hook']), TEAR(['c1'], 102), BUILD(['c1'], 230), GOOD(['c2'], 39),
           at(pop(['c2', 'love'], E('1f3c6'), 's_ding.mp3', 0.25, **UP), 0)]),
}
for c in CFG.values(): c['capY'] = 1540
build(EDITS, CFG, SRC)
