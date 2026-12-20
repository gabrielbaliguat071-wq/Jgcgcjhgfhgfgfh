"""BYB x1 (2026-12-20): 'omg_we_cant_be_hotter' from the Drive BYB folder. Two papa (padparadscha 1/1) hits in one case.
New rule (vault): first 3 s must have an interesting text hook + visual + audio -> cold open on the 'we can't be hotter' scream,
cards are not shown until the reveal. The burned '2 PAPA'S IN ONE CASE' banner (y~1030) is cropped out. Lower music for clear speech."""
from vp import *

SRC = '../footage/bybres'
C = lambda y, z=1.8: (960, z, round(y * 0.84375))
V = {'vert': True}
EDITS = {
 'bbtwopapas': ('omg_we_cant_be_hotter', (0, 69), {'101': '1/1', 'papa': 'Papa', 'papa.': 'Papa', 'papas': 'Papas', 'say': '', 'say,': '', 'drink': '', 'drink,': '', 'drink.': '', 'it': '', 'it.': ''}, [
     ('hook', 0.00, 2.45, [(0.00, C(560, 1.6)), (1.15, C(640, 1.9))]),
     ('c1', 5.70, 11.45, [(5.70, C(420))]),
     ('c2', 12.85, 16.00, [(12.85, C(760)), (14.20, C(700, 2.0))]),
     ('c3', 33.00, 35.90, [(33.00, C(800))], 'm'),
     ('c4', 44.00, 47.60, [(44.00, C(540, 1.9))]),
     ('c5', 48.50, 52.50, [(48.50, C(800)), (50.60, C(820, 2.1))]),
     ('c6', 66.90, 68.95, [(66.90, C(330))])], V),
}
GOOD = lambda at, off=0: [dict(x, off=off) for x in [ov(at, 'greenflash2.mp4', 26), sfx(at, 'm_cha-ching.mp3', 0.3), sfx(at, 's_ding.mp3', 0.25)]]
CFG = {
 'bbtwopapas': dict(top="they hit two 1/1s from the same case", hl={'1/1s': GN}, music=['kungfu_n', 10.0], musicVol=0.28,
   capHl={'papa': GN, 'papas': GN, '1/1': GN, 'rookie': GD, 'disgusting': RD, 'hotter': OR, 'second': BL, '40': BL, 'seven': BL},
   tints=[[['hook', 'hotter'], G], [['c5'], G]], rizz=[],
   punch=[['hook', 'hotter'], ['c1', 'Papa', 1], ['c1', '40'], ['c3', 'Two'], ['c3', 'disgusting'], ['c4', 'rookie'], ['c6', 'Two'], ['c6', 'seven']],
   blowouts=[['hook', 'hotter']], blackFlash=[['c3']], streaks=[['c4']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c2'], 18), GOOD(['c5'], 70),
           sfx(['c3'], 'm_heartbeat-loud.mp3', 0.3), sfx(['c4'], 'm_cinematic-suspense-riser.mp3', 0.25),
           pop(['c1', '40'], E('1f4e6') if False else E('1f381'), 's_whoosh.mp3', 0.3, x=820, y=640, size=220),
           pop(['c6', 'seven'], E('1f92f'), 'shock.mp3', 0.3, x=820, y=640, size=220)]),
}
build(EDITS, CFG, SRC)
