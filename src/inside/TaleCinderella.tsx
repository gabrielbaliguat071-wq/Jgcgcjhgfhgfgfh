// Tales #001 — "The original Cinderella" (Grimm, Aschenputtel, 1857). 1080x1920, 30 fps, ~33 s. Facts: inside-impossible/videos/tales-001-cinderella/SCRIPT.md
// Shots hang off the narration's word timestamps. Gore is implied only (blood in a shoe, birds diving, cut to black).
import {ThreeCanvas} from '@remotion/three';
import {useMemo} from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import '../mgFonts';
import {chunks, loadWords, wordAt, type Word} from './kit/overlay';
import {Cam, Env, Post, clamp01, gradientTex, lerp, lerp3, noiseTex, prog, smoother, type V3} from './kit/three';
import {Crows, Doves, FogCards, Grain, Grave, Hall, Moon, PerchedDove, Sister, Slipper, Sparkles, Stairs, Tears, Tree, useEnvMap} from './kit/tale';
import raw from './vo_cind.words.json';

const FPS = 30, OFF = 300;
const W = loadWords(raw, OFF);
const at = (w: string, n = 0) => wordAt(W, w, n);
const T = {in: at('In'), godmother: at('godmother'), she: at('She'), waters: at('waters'), until: at('until'), grows: at('grows'), birds: at('the', 1), gold: at('the', 2), goldW: at('gold'),
  tar: at('the', 3), then: at('Then'), one: at('One'), toe: at('toe'), other: at('other') - 120, heel: at('heel'), and1: at('and', 1), call: at('call'), blood: at('blood'), shoe: at('shoe'),
  wed: at('At'), those: at('those'), peck: at('peck'), eyes: at('eyes'), still: at('Still'), story: at('story')};
export const CIND_MS = T.story + 1300;
const SH: [string, number][] = [['hook', 0], ['magic', T.in], ['grave', T.she], ['tears', T.waters], ['birds', T.birds], ['gold', T.gold], ['tar', T.tar], ['sisters', T.then],
  ['toe', T.one], ['heel', T.other], ['call', T.and1], ['wed', T.wed], ['end', T.still]];
const shotAt = (o: number) => { let i = 0; SH.forEach(([, a], j) => { if (o >= a) i = j; }); return {id: SH[i][0], a: SH[i][1], b: SH[i + 1]?.[1] ?? CIND_MS}; };

const Night = ({top = '#050814', bottom = '#28345a', fog = ['#1a2240', 8, 60] as [string, number, number] | null, moon = 1.1}) => {
  const bg = useMemo(() => gradientTex(top, bottom), [top, bottom]);
  return <>
    <Env bg={bg} fog={fog} />
    <ambientLight intensity={0.08} />
    <hemisphereLight args={['#6f86c8', '#0a0a12', 0.35]} />
    <directionalLight position={[-6, 12, -20]} intensity={moon} color="#a9c2ff" />
  </>;
};

// stairs + slipper; used by hook / gold / tar / sisters / toe / heel / end
const StairShot = ({o, t, cam, look, fov = 48, gold = 0, blood = 0, tar = 0, slip = [0.05, 0, 0.02] as V3, rotY = 0.55, sisters = 0, dust = false, burst = 0, red = 0, focus}: {o: number; t: number; cam: [V3, V3]; look: V3 | [V3, V3]; fov?: number;
  gold?: number; blood?: number; tar?: number; slip?: V3; rotY?: number; sisters?: number; dust?: boolean; burst?: number; red?: number; focus?: V3}) => {
  const env = useEnvMap();
  const l: V3 = Array.isArray(look[0]) ? lerp3((look as [V3, V3])[0], (look as [V3, V3])[1], t) : (look as V3);
  return <>
    <Night />
    <pointLight position={[slip[0] + 0.5, slip[1] + 0.5, slip[2] + 0.5]} intensity={0.8} distance={1.6} color="#bcd2ff" />
    {gold >= 0.5 && <pointLight position={[slip[0] - 0.4, slip[1] + 0.6, slip[2] + 0.6]} intensity={1.6} distance={2.2} color="#ffd38a" />}
    {red > 0 && <pointLight position={[slip[0] + 0.3, slip[1] + 0.4, slip[2] + 0.5]} intensity={2.5 * red} distance={1.6} color="#ff2020" />}
    <Cam p={lerp3(cam[0], cam[1], t)} l={l} fov={fov} />
    <Stairs tar={tar} />
    <Slipper position={slip} rotY={rotY} env={env} gold={gold} blood={blood} o={o} />
    {dust && <group position={slip}><Sparkles o={o} /></group>}
    {burst > 0 && <group position={[slip[0], slip[1] + 0.12, slip[2]]}><Sparkles o={o} n={40} spread={0.5 + burst} swirl k={burst} seed="bu" size={0.004} /></group>}
    {sisters > 0 && <><Sister position={[-0.55, -0.01 + 6 * 0.18 - sisters * 0.36, -6 * 0.42 + sisters * 0.84]} o={o} /><Sister position={[0.6, -0.01 + 7 * 0.18 - sisters * 0.36, -7 * 0.42 + sisters * 0.84]} o={o} seed={1} /></>}
    <Moon p={[-8, 16, -60]} r={4} />
    <Crows o={o} n={9} center={[-1, 7.5, -16]} spread={[7, 3, 4]} seed="c1" size={0.5} />
    <Post focus={focus ?? [slip[0], slip[1] + 0.12, slip[2]]} bokeh={3.5} bloom={0.8} />
  </>;
};

const MagicShot = ({o, t}: {o: number; t: number}) => {
  const k = smoother(prog(o, T.godmother - 100, T.she - 250));
  return <>
    <Night top="#020308" bottom="#0c1020" fog={null} />
    <Cam p={lerp3([0, 0, 2.6], [0, 0, 2.0], t)} l={[0, 0, 0]} fov={42} />
    <Sparkles o={o} n={90} spread={0.9} swirl k={k} seed="mg" size={0.007} />
    <pointLight position={[0, 0, 0.5]} intensity={3 * (1 - k)} distance={3} color="#9fc4ff" />
    <Post focus={[0, 0, 0]} bokeh={1.5} bloom={1.2} />
  </>;
};

const GraveShot = ({o, t, grow, cam, look, tears = false}: {o: number; t: number; grow: number; cam: [V3, V3]; look: [V3, V3]; tears?: boolean}) => {
  const ground = useMemo(() => new THREE.MeshStandardMaterial({color: '#141a14', roughness: 1, bumpMap: noiseTex('soil', 512, 30, [8, 8]), bumpScale: 0.08}), []);
  const l = lerp3(look[0], look[1], t);
  return <>
    <Night top="#03050c" bottom="#1e2a44" fog={['#141c30', 6, 40]} moon={2.2} />
    <Cam p={lerp3(cam[0], cam[1], t)} l={l} fov={46} />
    <mesh material={ground} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[80, 80]} /></mesh>
    <mesh material={ground} position={[0, 0.02, 0.2]} scale={[0.9, 0.12, 1.4]}><sphereGeometry args={[1, 32, 16]} /></mesh>
    <Tree position={[0, 0.05, 0]} grow={grow} />
    <Grave o={o} />
    {tears && <Tears o={o} at={[0.05, 0.12, 0.15]} />}
    {grow > 0.7 && <Doves o={o} n={Math.round(8 * clamp01((grow - 0.7) / 0.3))} />}
    <Moon p={[-1.5, 13, -40]} r={7} />
    <FogCards n={14} y={0.05} area={[18, 14, -2]} seed="f2" o={o} opacity={0.06} />
    <Post focus={l} bokeh={2} bloom={0.9} />
  </>;
};

const CallShot = ({o, t}: {o: number; t: number}) => {
  const bark = useMemo(() => new THREE.MeshStandardMaterial({color: '#1b1612', roughness: 1, bumpMap: noiseTex('bark', 256, 40, [1, 4]), bumpScale: 0.05}), []);
  const bob = [T.call, T.blood, T.shoe].some((w) => o > w - 80 && o < w + 450) ? 1 : 0;
  return <>
    <Night top="#03050c" bottom="#1e2a44" fog={['#141c30', 6, 60]} moon={2.6} />
    <pointLight position={[0.4, 0.4, 0.8]} intensity={1.2} distance={2.5} color="#c8d6ff" />
    <Cam p={lerp3([0.25, 0.05, 1.0], [0.12, 0.08, 0.72], t)} l={[0, 0.03, 0]} fov={40} />
    <mesh material={bark} position={[0, -0.13, 0]} rotation={[0, 0, Math.PI / 2 - 0.12]}><cylinderGeometry args={[0.03, 0.045, 2.4, 12]} /></mesh>
    <mesh material={bark} position={[-0.5, 0.1, -0.3]} rotation={[0.3, 0, 0.9]}><cylinderGeometry args={[0.015, 0.025, 1.2, 10]} /></mesh>
    <PerchedDove position={[0, 0.0, 0]} o={o} bob={bob} rotY={0.6} />
    <PerchedDove position={[-0.55, 0.06, -0.6]} o={o + 400} bob={bob} rotY={1.2} />
    <Moon p={[-6, 4, -40]} r={7} />
    <Post focus={[0, 0.05, 0]} bokeh={3} bloom={0.9} />
  </>;
};

const WedShot = ({o, t}: {o: number; t: number}) => {
  const camP = lerp3([0, 1.5, 3], [0, 1.45, 1.6], t);
  const dive = smoother(prog(o, T.those, T.eyes + 150));
  return <>
    <Night top="#020308" bottom="#120e18" fog={['#0e0a12', 6, 34]} moon={0.4} />
    <Cam p={camP} l={[0, 2.0, -20]} fov={46} roll={0.02 * Math.sin(o / 500)} />
    <Hall o={o} />
    <Doves o={o} n={34} center={[0, 3.6, -16]} r={[0.6, 2.4]} size={0.18} seed="wd" dive={dive} target={[camP[0], camP[1], camP[2] - 0.4]} />
    <Post focus={[0, 2, -14]} bokeh={1.5} bloom={1} />
  </>;
};

const RED = /^(disney|lied|grimm|godmother|grave|tears|gold|tar|trap|toe|heel|blood|eyes|kids)/i;
const Captions = ({o, C}: {o: number; C: ReturnType<typeof chunks>}) => {
  let c = -1; C.forEach((x, i) => { if (o >= x.a) c = i; });
  if (c < 0) return null;
  const ch = C[c], next = C[c + 1]?.a ?? ch.w[ch.w.length - 1].at + 900;
  if (o > next || o > ch.w[ch.w.length - 1].at + 1100) return null;
  const k = (o - ch.a) / 70;
  return <div style={{position: 'absolute', left: 40, right: 40, top: 1240, textAlign: 'center', transform: `scale(${k < 1 ? 0.9 + 0.1 * k : 1})`, opacity: Math.min(1, k)}}>
    {ch.w.map((w: Word, i: number) => <span key={i} style={{fontFamily: 'Inter', fontWeight: 800, fontSize: 74, color: RED.test(w.t.replace(/[.,!?']/g, '')) ? '#ff3b3b' : '#fff', margin: '0 10px',
      textShadow: '0 4px 18px rgba(0,0,0,.85), 0 0 2px rgba(0,0,0,.9)', opacity: o >= w.at - 40 ? 1 : 0}}>{w.t.replace(/[.,!]$/, '')}</span>)}
  </div>;
};
const Hook = ({o}: {o: number}) => {
  if (o > T.in) return null;
  const k = Math.min(1, o / 150);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 290, textAlign: 'center', opacity: k, transform: `scale(${0.92 + 0.08 * k})`,
    fontFamily: 'Inter', fontWeight: 800, fontSize: 80, lineHeight: 1.1, color: '#fff', textShadow: '0 6px 24px rgba(0,0,0,.9)'}}>
    The original <span style={{color: '#ff3b3b'}}>Cinderella</span> was never for kids
  </div>;
};
const Chip = ({o, a, b, text}: {o: number; a: number; b: number; text: string}) => {
  if (o < a || o > b) return null;
  const k = clamp01((o - a) / 200) * clamp01((b - o) / 150);
  return <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', opacity: k}}>
    <div style={{background: 'rgba(10,6,8,.8)', border: '2px solid rgba(255,80,80,.5)', borderRadius: 40, padding: '14px 30px', fontFamily: 'Inter', fontWeight: 800, fontSize: 40, color: '#fff', letterSpacing: 1}}>{text}</div>
  </div>;
};

const fr = (ms: number) => Math.round((ms / 1000) * FPS);
const FX: [string, number, number][] = [
  ['sparkle', 0, 0.35], ['whoosh_in', T.in - 150, 0.3], ['shimmer', T.in, 0.4], ['whoosh_in', T.she - 150, 0.25], ['drip', T.waters + 300, 0.5], ['drip', T.waters + 900, 0.4], ['drip', T.waters + 1500, 0.4],
  ['grow', T.until, 0.5], ['flap', T.birds + 100, 0.5], ['whoosh_in', T.gold - 150, 0.3], ['shimmer', T.goldW - 100, 0.6], ['squelch', T.tar + 600, 0.4], ['squelch', T.tar + 1600, 0.3],
  ['steps', T.then, 0.45], ['thud', T.toe, 0.55], ['whoosh_in', T.other - 150, 0.25], ['thud', T.heel, 0.55], ['flap', T.and1 + 100, 0.45], ['bell', T.wed, 0.55], ['flap', T.those, 0.6],
  ['swarm', T.those + 300, 0.5], ['boom', T.eyes + 200, 0.6], ['riser', T.still - 900, 0.25], ['bell', T.story, 0.4]];
const BEDS: [string, number, number, number][] = [['wind', 0, T.in, 0.25], ['wind', T.she, T.gold, 0.3], ['wind', T.gold, T.wed, 0.18], ['wind', T.still, CIND_MS, 0.25]];
const Sound = () => <>
  <Sequence from={fr(OFF)}><Audio src={staticFile('inside/vo_cind.wav')} volume={1} /></Sequence>
  <Audio src={staticFile('inside/sfx/drone_dark.wav')} volume={(f) => { const ms = (f / FPS) * 1000; return (ms > T.eyes + 250 && ms < T.still ? 0.02 : 0.22) * Math.min(1, (CIND_MS - ms) / 600); }} />
  {FX.map(([file, t, v], i) => <Sequence key={i} from={Math.max(0, fr(t))}><Audio src={staticFile(`inside/sfx/${file}.wav`)} volume={v} /></Sequence>)}
  {BEDS.map(([file, a, b, v], i) => <Sequence key={`b${i}`} from={fr(a)} durationInFrames={Math.max(1, fr(b) - fr(a))}>
    <Audio src={staticFile(`inside/sfx/${file}.wav`)} loop volume={(f) => v * Math.min(1, f / 8, (fr(b) - fr(a) - f) / 8)} /></Sequence>)}
</>;

const HOOK_CAM: [V3, V3] = [[0.4, 0.42, 2.0], [0.28, 0.32, 1.35]];
const Scene = ({o}: {o: number}) => {
  const {id, a, b} = shotAt(o), t = smoother(prog(o, a, b));
  const STEP1: V3 = [0.1, 0.17, -0.42];
  switch (id) {
    case 'hook': return <StairShot o={o} t={t} cam={HOOK_CAM} look={[-0.12, 0.5, -2.5]} dust />;
    case 'magic': return <MagicShot o={o} t={t} />;
    case 'grave': return <GraveShot o={o} t={t} grow={0} cam={[[0.8, 1.0, 6.5], [0.5, 0.8, 4.6]]} look={[[0, 0.6, 0], [0, 0.4, 0]]} />;
    case 'tears': return <GraveShot o={o} t={t} grow={smoother(prog(o, T.until - 200, T.grows + 500))} tears={o < T.grows} cam={[[0.5, 0.45, 2.0], [0.4, 1.3, 9.5]]} look={[[0, 0.2, 0], [0, 3.0, 0]]} />;
    case 'birds': return <GraveShot o={o} t={t} grow={1} cam={[[-0.6, 2.4, 6.5], [-0.2, 3.4, 5.0]]} look={[[0, 4.2, 0], [0, 4.8, 0]]} />;
    case 'gold': { const g = o >= T.goldW + 150 ? 1 : 0; return <StairShot o={o} t={t} cam={[[0.8, 0.4, 1.15], [0.62, 0.32, 0.88]]} look={[0.05, 0.1, 0.0]} fov={40} gold={g} burst={g ? clamp01((o - T.goldW - 150) / 900) : 0} />; }
    case 'tar': return <StairShot o={o} t={t} cam={[[1.4, 1.5, 1.4], [1.0, 1.1, 1.0]]} look={[[0, 0.4, -1.2], [0, 0.2, -0.6]]} gold={1} tar={smoother(prog(o, a, b - 400))} slip={STEP1} rotY={0.9} fov={46} />;
    case 'sisters': return <StairShot o={o} t={t} cam={[[0.3, 0.55, 2.9], [0.3, 0.6, 2.4]]} look={[0, 1.15, -2]} gold={1} tar={1} slip={STEP1} rotY={0.4} sisters={smoother(t)} focus={[0, 1.2, -2.2]} />;
    case 'toe': return <StairShot o={o} t={t} cam={[[1.15, 1.1, 0.6], [0.98, 0.95, 0.45]]} look={[0.08, 0.25, -0.42]} fov={50} gold={1} tar={1} slip={STEP1} rotY={0.9} blood={0.55 * smoother(prog(o, T.toe - 300, T.toe + 500))} red={smoother(prog(o, T.toe, T.toe + 300))} />;
    case 'heel': return <StairShot o={o} t={t} cam={[[-0.95, 1.15, -1.2], [-0.8, 1.0, -1.05]]} look={[0.08, 0.25, -0.42]} fov={50} gold={1} tar={1} slip={STEP1} rotY={0.9} blood={lerp(0.5, 1, smoother(prog(o, T.heel - 200, b)))} red={1 - 0.4 * t} />;
    case 'call': return <CallShot o={o} t={t} />;
    case 'wed': return <WedShot o={o} t={t} />;
    default: return <StairShot o={o} t={t} cam={[[0.22, 0.3, 1.2], [0.4, 0.42, 2.0]]} look={[-0.12, 0.5, -2.5]} gold={1} blood={1} />;
  }
};

export const TaleCinderella = () => {
  const f = useCurrentFrame(), o = (f / FPS) * 1000;
  const C = useMemo(() => chunks(W), []);
  const cut = Math.max(0, ...SH.slice(1).map(([, a]) => 1 - Math.abs(o - a) / 90));
  const black = o > T.eyes + 250 && o < T.still - 60 ? 1 : 0;
  return <AbsoluteFill style={{background: '#000'}}>
    <ThreeCanvas width={1080} height={1920} linear={false} gl={{antialias: true}}><Scene o={o} /></ThreeCanvas>
    <AbsoluteFill style={{background: '#000', opacity: Math.max(cut * 0.7, black)}} />
    {shotAt(o).id === 'toe' && <AbsoluteFill style={{background: '#a00', mixBlendMode: 'multiply', opacity: 0.25 * clamp01(1 - Math.abs(o - T.toe) / 400)}} />}
    <Grain o={o} />
    <Hook o={o} />
    <Chip o={o} a={T.in + 100} b={T.she - 100} text="Brothers Grimm · 1857" />
    <Captions o={o} C={C} />
    <Sound />
  </AbsoluteFill>;
};
