// "The Clue Is On Screen" #2: the Cottingley fairy photo (1917). Facts and sources in inside-impossible/videos/clue-002-fairies/SCRIPT.md
// The historical photo and pages are shown as scanned; only cropping, zooms and highlights are added. The filmed-looking scenes are Blender Cycles
// recreations (inside-impossible/real/fairy.py -> public/inside/clue2/real_*.mp4) that use the real cover, photo and fairy outlines.
import {useMemo, type ReactNode} from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, random, staticFile, useCurrentFrame} from 'remotion';
import '../mgFonts';
import {Captions, chunks, fr, loadWords, wordAt} from './kit/overlay';
import {clamp01, lerp, prog, smoother} from './kit/three';
import rawA from './vo_clue2v2a.words.json';
import rawB from './vo_clue2b.words.json';

type R = {text: string; startMs: number}[];
const OFF = 60, A = loadWords(rawA as R, OFF), COUNT = A[A.length - 1].at + 480, OFFB = COUNT + 5000, B = loadWords(rawB as R, OFFB);
const a = (w: string, n = 0) => wordAt(A, w, n), b = (w: string, n = 0) => wordAt(B, w, n);
export const CLUE2_MS = B[B.length - 1].at + 1700;
const S = {
  hook: 0, who: a('yes') - 100, saw: a('in') - 80, told: a('told') - 100, miss: a('but') - 120, beck: a('it') - 150, cam: a('borrow') - 120, snap: a('with') - 60, dance: a('tiny') - 120, dark: a('the', 3) - 120,
  expert: a('a', 3) - 120, book: a('so') - 120, turn: a('now', 1) - 120, odd: a('one', 2) - 120, count: COUNT,
  seen: b('did') - 100, water: b('look') - 60, sharp: b('now') - 120, still: b('they', 1) - 100, warn: b('someone') - 120, belief: b('and') - 100, truth: b('the', 4) - 120, pins: b('held') - 200, gift: b('the', 6) - 120, back: b('now', 1) - 120,
};
type K = keyof typeof S;
const KEYS = Object.keys(S) as K[];
const T1 = (k: K) => S[KEYS[KEYS.indexOf(k) + 1]] ?? CLUE2_MS;
const PW = 1912, PH = 1362;
const big = {position: 'absolute', left: 30, right: 30, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, color: '#fff', textShadow: '0 5px 22px rgba(0,0,0,.9), 0 0 5px rgba(0,0,0,.85)'} as const;

// ---- real material ----------------------------------------------------------------------------------------------------------------
const Dark = ({src, children}: {src: string; children: ReactNode}) => <AbsoluteFill style={{background: '#0d0b09', overflow: 'hidden'}}>
  <Img src={staticFile(`inside/clue2/${src}`)} style={{position: 'absolute', left: -500, top: -200, width: 2080, height: 2320, objectFit: 'cover', filter: 'blur(46px) brightness(.32)'}} />{children}</AbsoluteFill>;
/** the photo, framed: cx,cy = the photo point (0..1) placed at the window centre; s = screen px per photo px */
const Photo = ({cx, cy, s, top = 360, h = 1180, tint, children}: {cx: number; cy: number; s: number; top?: number; h?: number; tint?: string; children?: ReactNode}) => <Dark src="photo.jpg">
  <div style={{position: 'absolute', left: 0, top, width: 1080, height: h, overflow: 'hidden', boxShadow: '0 0 0 6px #e9e2cf, 0 30px 80px rgba(0,0,0,.8)'}}>
    <div style={{position: 'absolute', left: 540 - cx * PW * s, top: h / 2 - cy * PH * s, width: PW * s, height: PH * s}}><Img src={staticFile('inside/clue2/photo.jpg')} style={{width: '100%', height: '100%'}} />{children}</div>
    {tint && <AbsoluteFill style={{background: tint, mixBlendMode: 'multiply'}} />}</div></Dark>;
const Ring = ({x, y, w, h, k, c = '#FFD84A'}: {x: number; y: number; w: number; h: number; k: number; c?: string}) => <div style={{position: 'absolute', left: `${(x - w / 2) * 100}%`, top: `${(y - h / 2) * 100}%`, width: `${w * 100}%`, height: `${h * 100}%`,
  border: `9px solid ${c}`, borderRadius: '50%', opacity: k, transform: `scale(${1.35 - 0.35 * k})`, boxShadow: '0 0 26px rgba(0,0,0,.7)'}} />;
/** a scanned page; the point (x,y) in scan px is placed at (540, sy) */
const Scan = ({src, w, h, x, y, s, sy, rot = 0, children, dim = 0.55, band}: {band?: boolean; src: string; w: number; h: number; x: number; y: number; s: number; sy: number; rot?: number; children?: ReactNode; dim?: number}) => <Dark src={src}>
  <div style={{position: 'absolute', left: 540 - x * s, top: sy - y * s, width: w * s, height: h * s, transformOrigin: `${x * s}px ${y * s}px`, transform: `rotate(${rot}deg)`, boxShadow: '0 20px 90px rgba(0,0,0,.8)'}}>
    <Img src={staticFile(`inside/clue2/${src}`)} style={{width: '100%', height: '100%'}} /><div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: `scale(${s})`}}>{children}</div></div>
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,${dim}) 100%), linear-gradient(transparent 60%, rgba(0,0,0,.6) 64%, rgba(0,0,0,.6) 69%, transparent 75%)${band ? ', linear-gradient(rgba(0,0,0,.92) 17%, transparent 27%)' : ''}`}} /></Dark>;
const Mark = ({x, y, w, h, k}: {x: number; y: number; w: number; h: number; k: number}) => <div style={{position: 'absolute', left: x, top: y, width: w * clamp01(k), height: h, background: 'rgba(255,212,40,.6)', mixBlendMode: 'multiply', borderRadius: 8}} />;

// ---- shots ------------------------------------------------------------------------------------------------------------------------
const Shot = ({id, o}: {id: K; o: number}) => {
  const d = o - S[id], l = prog(o, S[id], T1(id)), t = smoother(l), full = 1080 / PW;
  switch (id) {
    case 'hook': case 'who': case 'beck': case 'cam': case 'dark': case 'book': case 'turn': case 'truth': case 'pins': return null; // filmed clips, see CLIPS
    case 'saw': return <Photo cx={lerp(0.5, 0.45, t)} cy={0.52} s={lerp(0.81, 0.94, t)} top={330} h={1100} />;
    case 'told': return <Photo cx={lerp(0.56, 0.6, t)} cy={0.6} s={lerp(1.35, 1.6, l)} top={330} h={1100} />;
    case 'miss': return <Photo cx={0.335} cy={0.5} s={lerp(0.845, 0.92, l)} />;
    case 'belief': return <Scan src="cover.jpg" w={1777} h={2705} x={910} y={lerp(1180, 1050, t)} s={lerp(0.62, 0.72, t)} sy={860} rot={lerp(2.5, 0.6, t)} />;
    case 'snap': return <Photo cx={0.5} cy={0.5} s={lerp(full * 1.0, full * 1.04, t)} top={540} h={770} />;
    case 'dance': return <Photo cx={lerp(0.2, 0.62, t)} cy={0.62} s={lerp(1.35, 1.5, l)} />;
    case 'expert': return <Scan band src="plate.jpg" w={2781} h={1825} x={lerp(760, 1150, t)} y={1560} s={1.02} sy={930}><Mark x={778} y={1546} w={1408} h={32} k={(d - 250) / 700} /><Mark x={272} y={1579} w={1914} h={32} k={(d - 700) / 800} /></Scan>;
    case 'odd': return <Photo cx={0.5} cy={0.5} s={full} top={400} h={770} />;
    case 'count': case 'seen': return <Photo cx={0.5} cy={0.5} s={full} top={400} h={770} />;
    case 'water': return <Photo cx={lerp(0.3, 0.12, smoother(clamp01(d / 900)))} cy={0.45} s={lerp(1.0, 1.75, smoother(clamp01(d / 1100))) * (1 + d / 60000)}><Ring x={0.088} y={0.47} w={0.165} h={0.62} k={clamp01((d - 700) / 250)} /></Photo>;
    case 'sharp': return <Photo cx={lerp(0.55, 0.6, t)} cy={0.62} s={lerp(1.5, 2.15, t)} />;
    case 'still': return <Photo cx={0.235} cy={0.6} s={lerp(1.75, 1.95, l)} />;
    case 'warn': return <Scan band src="page28.jpg" w={1747} h={2781} x={898} y={lerp(1500, 1790, smoother(clamp01(d / 1300)))} s={lerp(0.62, 0.79, smoother(clamp01(d / 1300)))} sy={800}><Mark x={232} y={1757} w={1330} h={76} k={(d - 1200) / 700} /><Mark x={232} y={1836} w={1330} h={76} k={(d - 1800) / 600} /><Mark x={232} y={1914} w={370} h={76} k={(d - 2300) / 250} /></Scan>;
    case 'gift': return <AbsoluteFill style={{background: '#0d0b09'}}>
      <div style={{position: 'absolute', left: 0, top: 250, width: 1080, height: 690, overflow: 'hidden', background: '#f5ecd8'}}><Img src={staticFile('inside/clue2/gift.jpg')} style={{position: 'absolute', width: 1306 * 1.12, height: 1898 * 1.12, left: 540 - 672 * 1.12, top: 345 - 1090 * 1.12}} /><Ring x={0.55} y={0.55} w={0.42} h={0.95} k={clamp01((d - 1100) / 250)} c="#e2322a" /></div>
      <div style={{position: 'absolute', left: 0, top: 955, width: 1080, height: 690, overflow: 'hidden'}}><Img src={staticFile('inside/clue2/photo.jpg')} style={{position: 'absolute', width: PW * 1.5, height: PH * 1.5, left: 540 - 0.585 * PW * 1.5, top: 345 - 0.62 * PH * 1.5}} /><Ring x={0.64} y={0.5} w={0.42} h={1.0} k={clamp01((d - 1500) / 250)} c="#e2322a" /></div></AbsoluteFill>;
    default: return <Photo cx={0.335} cy={0.5} s={lerp(0.9, 0.845, t)} />;
  }
};
/** clip name, seconds into the clip */
const CLIPS: Partial<Record<K, [string, number]>> = {hook: ['lens', 0.9], turn: ['lens', 2.1], who: ['book', 0], beck: ['beck', 0], cam: ['cam', 0], dark: ['dark', 0], book: ['book2', 0], truth: ['truth', 0], pins: ['pins', 0]};
const Tag = ({children, top = 215}: {children: ReactNode; top?: number}) => <div style={{...big, top, fontSize: 38, opacity: 0.95}}><span style={{background: 'rgba(0,0,0,.72)', padding: '10px 24px', borderRadius: 14}}>{children}</span></div>;
const Overlays = ({o, id}: {o: number; id: K}) => { const n = 5 - Math.floor((o - S.count) / 1000), ph = ((o - S.count) % 1000) / 1000, d = o - S[id];
  return <>
    {id === 'hook' && <div style={{...big, top: 165, fontSize: 60, lineHeight: 1.18}}>The creator of Sherlock Holmes<br />believed <span style={{color: '#FFD84A'}}>THIS was real</span></div>}
    {id === 'who' && <Tag>His real book cover, 1922 (scene recreated)</Tag>}
    {(id === 'saw' || id === 'told') && <Tag>REAL PHOTO · 1917</Tag>}
    {id === 'miss' && <div style={{...big, top: 170, fontSize: 70, lineHeight: 1.1}}>He missed <span style={{color: '#ff4138'}}>one clue</span></div>}
    {(id === 'beck' || id === 'cam') && <Tag>Cottingley, England · 1917 (recreation)</Tag>}
    {id === 'turn' && <div style={{...big, top: 170, fontSize: 78}}>Your turn, <span style={{color: '#FFD84A'}}>Sherlock</span></div>}
    {id === 'snap' && <Tag top={430}>REAL PHOTO · July 1917</Tag>}
    {id === 'expert' && <div style={{...big, top: 200, fontSize: 54, lineHeight: 1.16}}>“…not the slightest trace of… <span style={{color: '#FFD84A'}}>retouching</span>”<div style={{fontSize: 34, marginTop: 12}}>REAL caption printed under the photo</div></div>}
    {(id === 'count' || id === 'odd') && <div style={{...big, top: 200, fontSize: 78}}>Find the <span style={{color: '#ff4138'}}>clue</span></div>}
    {id === 'count' && <div style={{...big, top: 1370, fontSize: 230, lineHeight: 1, color: n <= 2 ? '#ff4138' : '#FFD84A', transform: `scale(${1 + 0.45 * Math.exp(-ph * 9)})`, opacity: 1 - 0.3 * ph}}>{Math.max(1, n)}</div>}
    {id === 'water' && d > 900 && <div style={{...big, top: 190, fontSize: 80}}>BLURRY <span style={{color: '#7fd0ff'}}>= moving</span></div>}
    {(id === 'sharp' && d > 1500 || id === 'still') && <div style={{...big, top: 190, fontSize: 80}}>SHARP <span style={{color: '#ff4138'}}>= not moving</span></div>}
    {id === 'warn' && <div style={{...big, top: 190, fontSize: 52, lineHeight: 1.15}}>“the <span style={{color: '#FFD84A'}}>waterfall</span> in the background is <span style={{color: '#FFD84A'}}>blurred</span>”<div style={{fontSize: 34, marginTop: 12}}>REAL page 28 of his own book</div></div>}
    {(id === 'truth' || id === 'pins') && <Tag>Recreation, using the photo’s real fairies</Tag>}
    {id === 'gift' && <div style={{...big, top: 165, fontSize: 40}}>Children’s book, 1914 ↓ the photo, 1917</div>}
    {id === 'back' && <div style={{...big, top: 170, fontSize: 74}}>Fairies… or <span style={{color: '#FFD84A'}}>paper?</span></div>}
  </>; };

/** audioOnly: sound mix without drawing the shots (fast wav export) */
export const ClueFairies = ({audioOnly}: {audioOnly?: boolean}) => {
  const f = useCurrentFrame(), o = (f / 30) * 1000, CA = useMemo(() => chunks(A), []), CB = useMemo(() => chunks(B), []);
  let id: K = 'hook'; KEYS.forEach((k) => { if (f >= fr(S[k])) id = k; });
  const fl = ([S.snap, S.dance, S.saw, S.beck, S.water, S.back]).reduce((q, t, i) => Math.max(q, o >= t ? (i ? 0.45 : 1) * (1 - (o - t) / (i ? 130 : 420)) : 0), 0);
  return <AbsoluteFill style={{background: '#000'}}>
    {!audioOnly && <Shot id={id} o={o} />}
    {!audioOnly && KEYS.map((k) => { const c = CLIPS[k]; return c ? <Sequence key={k} from={fr(S[k])} durationInFrames={fr(T1(k)) - fr(S[k])}><OffthreadVideo muted src={staticFile(`inside/clue2/real_${c[0]}.mp4`)} startFrom={Math.round(c[1] * 30)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></Sequence> : null; })}
    {!audioOnly && CLIPS[id] && <AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 9% at 50% 66.5%, rgba(0,0,0,.42), transparent 100%), linear-gradient(rgba(0,0,0,.5), transparent 20%)'}} />}<AbsoluteFill style={{background: '#fff8e6', opacity: fl}} /><Overlays o={o} id={id} />
    <Captions o={o} C={CA} keyword={/^(real|sherlock|holmes|detective|clue|1917|1920|camera|fairies|dancing|arthur|conan|doyle|fake|mysteries|sense|five)$/i} /><Captions o={o} C={CB} keyword={/^(waterfall|blurry|moving|sharp|warned|believed|1983|paper|pins|children's|fairies)$/i} />
    <Sequence from={fr(OFF)}><Audio src={staticFile('inside/vo_clue2v2a.wav')} /></Sequence><Sequence from={fr(OFFB)}><Audio src={staticFile('inside/vo_clue2b.wav')} /></Sequence>
    <Audio src={staticFile('inside/sfx/drone_dark.wav')} volume={0.13} loop /><Audio src={staticFile('music/Investigations.mp3')} volume={(q) => { const ms = (q / 30) * 1000; return ms > S.count && ms < S.seen ? 0.16 : 0.075; }} />
    <Sequence from={fr(S.beck)} durationInFrames={fr(S.snap) - fr(S.beck)}><Audio src={staticFile('inside/sfx/wind.wav')} loop volume={0.2} /></Sequence>
    {([['boom', 0, 0.45], ['paper', 250, 0.35], ['paper', S.who, 0.6], ['stamp', S.saw, 0.45], ['boom', S.told + 900, 0.35], ['whoosh_in', S.beck - 250, 0.3], ['steps', S.beck + 200, 0.28], ['stamp', S.snap - 40, 0.65], ['paper', S.dark, 0.35], ['scratch', S.expert + 300, 0.2],
      ['thud', S.book + 100, 0.45], ['paper', S.turn, 0.35], ['boom', S.odd, 0.4],
      ...[0, 1, 2, 3, 4].flatMap((i) => [['tick', S.count + i * 1000, 0.9], ['boom', S.count + i * 1000, 0.18 + 0.05 * i]] as [string, number, number][]), ['riser', S.seen - 4000, 0.26],
      ['boom', S.water + 700, 0.55], ['boom', S.still, 0.45], ['paper', S.warn, 0.6], ['scratch', S.warn + 1200, 0.25], ['thud', S.belief, 0.45], ['whoosh_in', S.truth - 250, 0.35], ['boom', S.pins, 0.45], ['paper', S.gift, 0.6], ['boom', S.back, 0.4]] as [string, number, number][])
      .map(([n, t, v], i) => <Sequence key={i} from={Math.max(0, fr(t))} durationInFrames={n === 'steps' ? 110 : n === 'riser' ? 118 : 120}><Audio src={staticFile(`inside/sfx/${n}.wav`)} volume={v} /></Sequence>)}
  </AbsoluteFill>;
};
export const CLUE2_CUTS = S;
