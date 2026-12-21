"""BYB x3 (2026-12-21): unused Drive clips. Cold open on the loudest moment (vault 3-second rule: hook text + visual + audio),
cards shown only at the reveal, burned-in banners cropped out, unique hooks."""
from vp import *

SRC = '../footage/bybres'
C = lambda y, z=1.8: (960, z, round(y * 0.84375))
V = {'vert': True}
EDITS = {
 'bbmindboggle': ('trip_mind_boggling', (0, 65), {'econ!': 'Kon!', 'conda': 'Kon', 'to': '/', '10.': '10', 'mind': 'mind-boggling', '-boggling.': '', '-boggling': ''}, [
     ('hook', 1.30, 3.00, [(1.30, C(450, 1.7))]),
     ('c1', 3.60, 8.00, [(3.60, C(940, 1.9)), (4.20, C(420)), (6.80, C(940, 1.9))]),
     ('c2', 9.50, 13.50, [(9.50, C(500))]),
     ('c3', 20.80, 23.50, [(20.80, C(640, 1.5)), (21.90, C(480))], 'm'),
     ('c4', 24.10, 27.30, [(24.10, C(420))]),
     ('c5', 47.60, 52.20, [(47.60, C(520)), (50.70, C(560, 1.6))]),
     ('c6', 55.30, 59.40, [(55.30, C(640))])], V),
 'bbredauto': ('funny_scream', (0, 54), {'mojo': ''}, [
     ('hook', 0.00, 1.40, [(0.00, C(430, 1.7))]),
     ('c1', 2.60, 6.00, [(2.60, C(760))]),
     ('c2', 8.00, 11.50, [(8.00, C(760, 1.9))]),
     ('c3', 22.00, 25.50, [(22.00, C(520, 1.6))], 'm'),
     ('c4', 30.50, 34.20, [(30.50, C(480))]),
     ('c5', 40.60, 45.40, [(40.60, C(580, 1.6))])], V),
 'bbrigged': ('theyre_gonna_say_its_rigged_', (0, 80), {'ring.': 'rigged.', 'rain': 'rigged', 'scribes': 'inscribed', 'doable.': 'Duval.', 'doable': 'Duval', 'duvall': 'Duval'}, [
     ('hook', 0.00, 3.00, [(0.00, C(560))]),
     ('c1', 12.40, 14.90, [(12.40, C(600))]),
     ('c2', 22.00, 24.00, [(22.00, C(560))]),
     ('c3', 25.70, 29.50, [(25.70, C(600))], 'm'),
     ('c4', 30.30, 32.00, [(30.30, C(600))]),
     ('c5', 41.90, 46.40, [(41.90, C(640, 1.6)), (44.00, C(560))]),
     ('c6', 47.40, 49.60, [(47.40, C(560))]),
     ('c7', 76.30, 79.60, [(76.30, C(560))])], V),
}
GOOD = lambda at, off=0: [dict(x, off=off) for x in [ov(at, 'greenflash2.mp4', 26), sfx(at, 'm_cha-ching.mp3', 0.3), sfx(at, 's_ding.mp3', 0.25)]]
CFG = {
 'bbmindboggle': dict(top="he said if they hit a double people would call it juice", hl={'double': GN, 'juice': OR}, music=['funkabn_n', 0.5], musicVol=0.28,
   capHl={'mind-boggling.': OR, 'mind-boggling': OR, 'black': BL, 'auto': GN, 'kon': GD, 'kon!': GD, 'double': GN, 'double?': GN, 'juice': OR, 'slab': GN, '10!': BL},
   tints=[[['hook'], G], [['c6'], G]], rizz=[],
   punch=[['hook', 'mind-boggling'], ['c1', 'god'], ['c3', 'Kon!'], ['c4', 'juice'], ['c5', 'process'], ['c6', 'Double']],
   blowouts=[['hook', 'mind-boggling']], blackFlash=[['c4']], streaks=[['c3']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c3'], 0), GOOD(['c6'], 40), sfx(['c2'], 'm_cinematic-suspense-riser.mp3', 0.22),
           pop(['c4', 'juice'], E('1f9c3') if False else E('1f914'), 's_whoosh.mp3', 0.3, x=820, y=640, size=220),
           pop(['c6', 'Double'], E('1f92f'), 'shock.mp3', 0.3, x=820, y=640, size=220)]),
 'bbredauto': dict(top="the last spot in the break just hit a 5 figure red auto", hl={'last': RD, 'red': RD}, music=['phonk_n', 22.4], musicVol=0.26,
   capHl={'red': RD, 'auto': GN, 'spot': GD, 'last': RD, 'kidding': OR, 'one': BL, 'telling': OR, 'tried': OR},
   tints=[[['hook'], G], [['c3'], G]], rizz=[],
   punch=[['c1', 'red'], ['c2', 'auto'], ['c4', 'kidding'], ['c4', 'last'], ['c5', 'doing']],
   blowouts=[['c3']], blackFlash=[['c3']], streaks=[['c1']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c3'], 0), sfx(['c2'], 'm_heartbeat-loud.mp3', 0.3),
           pop(['c4', 'last'], E('1f631'), 'shock.mp3', 0.3, x=820, y=640, size=220),
           pop(['c5', 'doing'], E('1f62d'), 's_whoosh.mp3', 0.3, x=820, y=640, size=220)]),
 'bbrigged': dict(top="he knew people would call this giveaway rigged", hl={'rigged': RD}, music=['empire_n', 18.8], musicVol=0.27,
   capHl={'rigged': RD, 'rigged.': RD, 'goat': GD, 'chosen': GD, 'prince': GD, 'one': BL, 'pick': BL, 'duval': BL, 'duval.': BL, '325': GN, 'free': GN},
   tints=[[['hook'], R], [['c3'], G]], rizz=[],
   punch=[['hook', 'rigged'], ['c2', 'goat'], ['c3', 'chosen'], ['c4', 'pick'], ['c5', 'rigged'], ['c6', '325'], ['c7', 'Duval']],
   blowouts=[['hook', 'rigged']], blackFlash=[['c3']], streaks=[['c5']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c3'], 20), sfx(['c1'], 'm_cinematic-suspense-riser.mp3', 0.22),
           pop(['c2', 'goat'], E('1f410'), 's_whoosh.mp3', 0.3, x=820, y=640, size=220),
           pop(['c6', '325'], E('1f4b8'), 'm_cha-ching.mp3', 0.3, x=820, y=640, size=220),
           pop(['c7', 'Duval'], E('1f3c6'), 'pop.mp3', 0.3, x=820, y=640, size=220)]),
}
build(EDITS, CFG, SRC)
