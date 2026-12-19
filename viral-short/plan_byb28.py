"""BYB x7 from the 'EDITING RESOURCES / BYB' Drive clips (2026-12-19, user: use the drive clips + resources, 10 BYB vids total).
Sources are BYB's own vertical shorts: their hook banner (first ~3 s) is never used; it_burns has burned word captions -> blurred band.
BYB editing guideline via vp.py (captions vanish in silence, awkward SFX on questions, mirrored segment, 1.05x speed/pitch in master)."""
from vp import *

SRC = '../footage/bybres'
C = lambda y, z=1.8: (960, z, round(y * 0.84375))  # y in source px (720x1280 vertical source)
V = {'vert': True}
EDITS = {
 'bbpapa': ('it_burns', (4.9, 67), {'papa': 'Papa'}, [
     ('hook', 31.96, 35.93, [(31.96, C(620))]),
     ('c1', 5.06, 12.10, [(5.06, C(600))]),
     ('c2', 17.56, 20.95, [(17.56, C(560))]),
     ('c3', 24.60, 26.05, [(24.60, C(560))], 'm'),
     ('c4', 28.58, 31.75, [(28.58, C(560))]),
     ('c5', 63.84, 66.45, [(63.84, C(440))])], dict(V, blur=[(830, 950, 0, 99)])),
 'bbsuper': ('rise_up_and_bring_the_earth_down', (4.9, 56), {'fertile': 'free', 'super': 'Superfractor', 'fractor': ''}, [
     ('hook', 31.62, 35.25, [(31.62, C(480))]),
     ('c1', 4.96, 13.50, [(4.96, C(560)), (9.6, C(520, 2.1))]),
     ('c2', 13.55, 22.45, [(13.55, C(540)), (18.6, C(520, 2.1))], 'm'),
     ('c3', 52.16, 55.70, [(52.16, C(420))])], V),
 'bbmora': ('no_way_he_did_it_', (6.9, 47), {'turned': 'called', 'be': '', '101': '1/1'}, [
     ('hook', 33.52, 37.95, [(33.52, C(580, 1.5))]),
     ('c1', 9.40, 11.95, [(9.40, C(800))]),
     ('c2', 18.82, 22.95, [(18.82, C(760)), (20.47, C(480))]),
     ('c3', 24.04, 29.35, [(24.04, C(480)), (25.57, C(540)), (27.77, C(520))]),
     ('c4', 40.60, 46.10, [(40.60, C(580, 1.5))], 'm')], V),
 'bbdebut': ('thats_the_goat', (5.5, 45), {}, [
     ('hook', 16.74, 20.60, [(16.74, C(800, 1.6))]),
     ('c1', 5.64, 12.05, [(5.64, C(860)), (8.10, C(800, 1.6))]),
     ('c2', 20.94, 25.65, [(20.94, C(420))], 'm'),
     ('c3', 36.44, 44.15, [(36.44, C(440))])], V),
 'bbbrady': ('holy_scream', (6.4, 36), {}, [
     ('hook', 20.30, 23.05, [(20.30, C(700, 1.4))]),
     ('c1', 6.60, 14.05, [(6.60, C(680))]),
     ('c2', 23.70, 30.75, [(23.70, C(760)), (25.97, C(420, 1.3))]),
     ('c3', 31.52, 35.35, [(31.52, C(460))], 'm')], V),
 'bballen': ('this_product_is_unbelievable', (11, 34), {'guard!': 'card!'}, [
     ('hook', 23.70, 28.25, [(23.70, C(780))]),
     ('c1', 11.16, 15.05, [(11.16, C(800))]),
     ('c2', 16.52, 23.65, [(16.52, C(800)), (19.27, C(560))], 'm'),
     ('c3', 29.20, 33.25, [(29.20, C(780)), (31.60, C(560))])], V),
 'bbwemby': ('the_greatest_player', (3.5, 39), {'women': 'Wembanyama', 'yama.': '', 'yama': '', 'wimpy': 'Wemby'}, [
     ('hook', 23.54, 26.05, [(23.54, C(420))]),
     ('c1', 3.68, 9.25, [(3.68, C(760)), (5.57, C(440)), (8.43, C(500))], 'm'),
     ('c2', 14.02, 20.45, [(14.02, C(500))]),
     ('c3', 26.72, 28.85, [(26.72, C(480))]),
     ('c4', 32.40, 34.55, [(32.40, C(560))]),
     ('c5', 36.50, 38.60, [(36.50, C(560))])], V),
}
GOOD = lambda at: [ov(at, 'greenflash2.mp4', 26), sfx(at, 'm_cha-ching.mp3', 0.3), sfx(at, 's_ding.mp3', 0.25)]
CFG = {
 'bbpapa': dict(top="a random viewer got a free box and it hit a 1/1", hl={'1/1': GN}, music=['phonk_n', 22.4],
   capHl={'papa': GD, 'free': GN, '$1850': GN, 'reason': RD, 'obi': BL, 'kenobi': BL},
   tints=[[['hook', 'Papa'], G], [['c4', 'Papa'], G]], rizz=[['c4', 'Papa']],
   punch=[['hook', 'Papa'], ['hook', 'reason'], ['c1', 'randomize'], ['c1', 'free'], ['c2', 'Obi'], ['c3', 'Papa'], ['c4', 'Papa'], ['c4', 'tell'], ['c5', 'congratulations']],
   blowouts=[['hook', 'Papa']], blackFlash=[['c2']], streaks=[['c3'], ['c5']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c4', 'Papa']), pop(['c1', 'free'], E('1f381'), 's_whoosh.mp3', 0.3),
           pop(['c2', 'Obi'], E('1f440'), 'pop.mp3', 0.3), pop(['c5', 'congratulations'], E('1f525'), 's_ding.mp3', 0.25)]),
 'bbsuper': dict(top="2 chatters got a free box and it hit a superfractor", hl={'superfractor': GD}, music=['montagem_n', 24.0],
   capHl={'superfractor': GD, 'free': GN, 'positive': GN, 'helping': GN, 'never': RD, 'insane': RD, 'rookie': BL, 'harper': BL},
   tints=[[['hook', 'Superfractor'], G], [['c1', 'free'], G]], rizz=[['c1', 'free']],
   punch=[['hook', 'insane'], ['hook', 'Superfractor'], ['c1', 'first'], ['c1', 'Superfractor'], ['c2', 'never'], ['c2', 'positive'], ['c2', 'free'], ['c3', 'Harper']],
   blowouts=[['hook', 'Superfractor']], blackFlash=[['c2']], streaks=[['c3']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c1', 'Superfractor']), pop(['c2', 'positive'], E('1f64f'), 's_ding.mp3', 0.25),
           pop(['c2', 'free'], E('1f381'), 's_whoosh.mp3', 0.3), pop(['c3', 'Harper'], E('1f92f'), 'shock.mp3', 0.3)]),
 'bbmora': dict(top="first time on stream and he pulled a mora 1/1", hl={'1/1': GN}, music=['funkabn_n', 0.5],
   capHl={'mora': GN, 'mora!': GN, 'disgusting!': RD, 'called': GD, 'shot!': GD, 'fourth': GN, 'mexico!': GN, 'first': BL},
   tints=[[['hook', 'called'], G], [['c3', 'Mora'], G]], rizz=[['c3', 'Mora']],
   punch=[['hook', 'No'], ['hook', 'called'], ['c1', 'fourth'], ['c2', 'guy'], ['c2', 'Rookie'], ['c3', 'Mora'], ['c3', 'disgusting'], ['c4', 'first'], ['c4', 'Viva']],
   blowouts=[['hook', 'called']], blackFlash=[['c2']], streaks=[['c4']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c3', 'Mora']), pop(['c1', 'fourth'], E('1f4af'), 's_ding.mp3', 0.25),
           pop(['c3', 'disgusting'], E('1f92f'), 'shock.mp3', 0.3), pop(['c4', 'Viva'], E('1f3c6'), 's_whoosh.mp3', 0.3)]),
 'bbdebut': dict(top="he said this could be a million dollar card", hl={'million': GN}, music=['empire_n', 18.8],
   capHl={'million': GN, 'dollar': GN, 'debut': GD, 'debut!': GD, 'goosebumps!': RD, 'auto': BL, 'patch': BL},
   tints=[[['hook', 'million'], G], [['c1', 'debut!'], G]], rizz=[['c1', 'debut!']],
   punch=[['hook', 'goosebumps'], ['hook', 'million'], ['c1', 'did'], ['c1', 'debut!'], ['c2', 'middle'], ['c2', 'auto'], ['c3', 'grown'], ['c3', 'Rookie'], ['c3', 'live']],
   blowouts=[['hook', 'million']], blackFlash=[['c2']], streaks=[['c3']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c1', 'debut!']), pop(['c2', 'middle'], E('1f440'), 'pop.mp3', 0.3),
           pop(['c3', 'Rookie'], E('1f525'), 's_ding.mp3', 0.25)]),
 'bbbrady': dict(top="only 10 of these exist and they pulled one", hl={'10': GN}, music=['brevis_n', 36.0],
   capHl={'10': GN, 'first': GD, 'goat!': GD, 'sp': GN, 'earth': GN, 'best': GN, 'serious?': RD, 'kidding': RD, 'joking?': RD},
   tints=[[['hook', 'GOAT'], G], [['c1', 'only'], G]], rizz=[['c1', 'only']],
   punch=[['hook', 'GOAT'], ['c1', 'first'], ['c1', '10'], ['c1', 'most'], ['c1', 'earth'], ['c2', 'best'], ['c2', 'entire'], ['c3', 'serious'], ['c3', 'kidding'], ['c3', 'joking']],
   blowouts=[['hook', 'GOAT']], blackFlash=[['c3']], streaks=[['c2']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c1', '10']), pop(['c1', 'earth'], E('1f30d') if False else E('1f48e'), 's_whoosh.mp3', 0.3),
           pop(['c3', 'kidding'], E('1f631'), 's_fahhh.mp3', 0.25)]),
 'bballen': dict(top="they thought it was herbert and it was josh allen", hl={'allen': GN}, music=['sentamento_n', 57.5],
   capHl={'allen!': GN, 'allen': GN, 'joshua': GN, 'herbert': BL, 'unbelievable': GD, 'quarterback': GD},
   tints=[[['hook', 'Allen'], G], [['c2', 'Allen'], G]], rizz=[['c2', 'Allen']],
   punch=[['hook', 'Allen'], ['hook', 'Joshua'], ['c1', 'auto'], ['c2', 'Quarterback'], ['c2', 'Herbert'], ['c2', 'Allen'], ['c3', 'unbelievable']],
   blowouts=[['hook', 'Joshua']], blackFlash=[['c1']], streaks=[['c3']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), GOOD(['c2', 'Allen']), pop(['c2', 'Herbert'], E('1f914'), 'pop.mp3', 0.3),
           pop(['c3', 'unbelievable'], E('1f92f'), 's_ding.mp3', 0.25)]),
 'bbwemby': dict(top="first auto of the box was wemby on wemby friday", hl={'wemby': GD}, music=['chess_n', 2.0],
   capHl={'wembanyama': GD, 'greatest': GN, 'him': GN, 'missile': RD, 'sweat': RD, 'free': GN, 'wemby': GD},
   tints=[[['hook', 'him'], G], [['c3', 'Victor'], G]], rizz=[['c3', 'Victor']],
   punch=[['hook', 'him'], ['c1', 'missile'], ['c1', 'sweat'], ['c2', 'Victor'], ['c2', 'greatest'], ['c3', 'first'], ['c4', '3,500'], ['c5', 'free']],
   blowouts=[['hook', 'him']], blackFlash=[['c1']], streaks=[['c4']],
   extras=[sfx(['hook'], 'm_mg-boom.mp3', 0.3), sfx(['c1', 'sweat'], 'm_heartbeat-loud.mp3', 0.3), GOOD(['c2', 'Victor']),
           pop(['c2', 'greatest'], E('1f410'), 's_ding.mp3', 0.25), pop(['c4', '3,500'], E('1f4b0'), 's_whoosh.mp3', 0.3)]),
}
build(EDITS, CFG, SRC)
