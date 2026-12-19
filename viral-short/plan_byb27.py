"""Trevor stream re-edits (2026-12-19, user: re-use the clips like the NBA goat Dellavedova one and the 20k to 500 one).
Human-style lowercase hooks, new songs, BYB editing guideline (vp.py)."""
from vp import *

SRC = '../footage/src'
TT, TL, T, W = (960, 1.8, 465), (715, 1.15, 450), (960, 1.6, 510), (960, 1.0, 540)
TN, NW, NG = (1000, 1.6, 470), (960, 1.15, 520), (640, 1.35, 430)
EDITS = {
 'tvgoat3': ('nba_goat', (0, 18.8), {'del': 'Dellavedova', 'vadova.': ''}, [
     ('hook', 13.15, 15.45, [(13.15, TT)]),
     ('c1', 0.00, 7.20, [(0.00, TL), (4.40, T)], 'm'),
     ('c2', 8.00, 15.45, [(8.00, T), (11.2, TT), (13.15, TT)]),
     ('c3', 15.45, 18.80, [(15.45, W), (17.0, TT)])]),
 'tvredeem3': ('u3_redemptions', (0, 34), {'a,': ''}, [
     ('hook', 2.05, 5.95, [(2.05, (975, 1.75, 430)), (4.95, (700, 1.1, 400))]),
     ('c1', 0.00, 2.05, [(0.00, (680, 1.15, 360))]),
     ('c2', 6.95, 13.10, [(6.95, (975, 1.6, 430)), (9.55, (600, 1.12, 440))], 'm'),
     ('c3', 17.05, 20.35, [(17.05, (600, 1.12, 440))]),
     ('c4', 24.15, 28.40, [(24.15, (975, 1.45, 430)), (27.15, (975, 1.85, 420))], 'm')]),
 'tvneck3': ('davis', (0, 16.85), {'nashaun,': 'Nashaun,'}, [
     ('hook', 7.05, 11.95, [(7.05, TN), (8.85, NW), (11.10, TN)]),
     ('c1', 0.00, 7.05, [(0.00, NW), (3.50, NG), (5.85, NG)], 'm'),
     ('c2', 11.95, 16.85, [(11.95, TN), (14.20, NW)])]),
}
CFG = {
 'tvgoat3': dict(top="we asked trevor lawrence who his nba goat is", hl={'goat': GN}, music=['brevis_n', 36.0],
   capHl={'goat?': GN, 'nba': GD, 'dellavedova': GN, 'matthew': GN, 'no': RD, 'tension': RD, 'greatest': GD},
   tints=[[['hook', 'Matthew'], G], [['c2', 'Matthew'], G], [['c2', 'no'], R]], rizz=[['hook', 'Matthew']],
   punch=[['hook', 'Matthew'], ['hook', 'Dellavedova'], ['c1', 'NBA'], ['c1', 'goat?'], ['c1', 'Greatest'], ['c2', 'Dellavedova'], ['c2', 'no'], ['c3', 'tension']],
   blowouts=[['hook', 'Dellavedova']], blackFlash=[], streaks=[['c3'], ['c1', 'Greatest']],
   extras=[sfx(['hook', 'Dellavedova'], 'm_mg-boom.mp3', 0.3),
           sfx(['c2'], 'm_cinematic-suspense-riser.mp3', 0.3), sfx(['c2'], 'm_heartbeat-loud.mp3', 0.35),
           ov(['c2', 'Dellavedova'], 'greenflash2.mp4', 26), png(['c2', 'Dellavedova'], 'cut/delly1.png', 540, 1230, 520),
           sfx(['c2', 'Dellavedova'], 'm_cha-ching.mp3', 0.3), sfx(['c2', 'Dellavedova'], 's_correct.mp3', 0.3),
           pop(['c2', 'no'], E('1f62d'), 's_ding.mp3', 0.3), sfx(['c3', 'tension'], 'm_record-scratch.mp3', 0.25)]),
 'tvredeem3': dict(top="he said this card was $20,000 and now it's maybe $500", hl={'$500': RD}, music=['sentamento_n', 57.5],
   capHl={'$20,000': GN, '$500': RD, 'redeem': GD, 'time?': GD, 'time': GD, 'dislike': RD, 'really?': GD},
   tints=[[['hook', '$500'], R], [['c1', '$20,000'], G], [['c4', 'dislike'], R]], rizz=[['c1', '$20,000']],
   punch=[['hook', 'now?'], ['hook', '$500'], ['c1', '$20,000'], ['c2', 'redeem'], ['c2', 'time?'], ['c3', 'finish'], ['c4', 'dislike'], ['c4', 'really?']],
   blowouts=[['hook', '$500']], blackFlash=[['c3']], streaks=[['c2'], ['c4']],
   extras=[sfx(['hook', '$500'], 'm_meme-trombone.mp3', 0.3), pop(['hook', '$500'], E('1f4c9'), 's_fahhh.mp3', 0.25),
           sfx(['c1', '$20,000'], 'm_cha-ching.mp3', 0.3), pop(['c1', '$20,000'], E('1f4b0'), 's_ding.mp3', 0.25),
           pop(['c2', 'time?'], E('23f0'), 's_whoosh.mp3', 0.3),
           pop(['c4', 'really?'], E('1f633'), 'pop.mp3', 0.3)]),
 'tvneck3': dict(top="they pulled a davis mills card and roasted his neck", hl={'neck': RD}, music=['empire_n', 18.8],
   capHl={'ew!': RD, 'neck': RD, 'longer': GD, 'glennon': GD, 'davis': GN, 'mills': GN, 'trevor': GN},
   tints=[[['hook', 'Ew!'], R], [['c1', 'Davis'], G]], rizz=[['c1', 'Davis']],
   punch=[['hook', 'Ew!'], ['hook', 'neck'], ['hook', 'Glennon'], ['hook', 'Trevor'], ['c1', 'Red'], ['c1', 'Davis'], ['c2', 'guys'], ['c2', 'nothing']],
   blowouts=[['hook', 'neck']], blackFlash=[['c1']], streaks=[['c2']],
   extras=[sfx(['hook', 'Ew!'], 's_fahhh.mp3', 0.3), pop(['hook', 'neck'], E('1f480'), 'shock.mp3', 0.3),
           pop(['c1', 'Davis'], E('1f440'), 's_whoosh.mp3', 0.3),
           pop(['c2', 'guys'], E('1f602'), 's_ding.mp3', 0.25)]),
}
build(EDITS, CFG, SRC)
