// "The Clue Is On Screen" #2: the Cottingley fairy photo (1917). Facts and sources in inside-impossible/videos/clue-002-fairies/SCRIPT.md
// The historical photo and pages are shown as scanned; only cropping, zooms and highlights are added. The 3D parts are recreations.
import {ThreeCanvas} from '@remotion/three';
import {useLoader} from '@react-three/fiber';
import {Suspense, useEffect, useMemo, useState, type ReactNode} from 'react';
import {AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, random, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import '../mgFonts';
import {Villager} from './ClueSickle';
import {Captions, chunks, fr, loadWords, wordAt} from './kit/overlay';
import {Cam, Env, Post, clamp01, gradientTex, lerp, lerp3, noiseTex, prog, smoother} from './kit/three';
import rawA from './vo_clue2a.words.json';
import rawB from './vo_clue2b.words.json';

type R = {text: string; startMs: number}[];
const OFF = 200, A = loadWords(rawA as R, OFF), COUNT = A[A.length - 1].at + 480, OFFB = COUNT + 5000, B = loadWords(rawB as R, OFFB);
const a = (w: string, n = 0) => wordAt(A, w, n), b = (w: string, n = 0) => wordAt(B, w, n);
export const CLUE2_MS = B[B.length - 1].at + 1700;
const S = {
  hook: 0, cover: a('the') - 100, miss: a('but') - 120, beck: a('england') - 200, cam: a('less') - 120, snap: a('with') - 60, dance: a('tiny') - 120, dark: a('the', 2) - 120, title: a('then') - 120,
  expert: a('a', 5) - 120, world: a('so') - 120, book: a('he', 2) - 120, odd: a('but', 1) - 120, count: COUNT,
  seen: b('did') - 100, water: b('look') - 60, sharp: b('now') - 120, still: b('they', 1) - 100, warn: b('someone') - 120, belief: b('and') - 100, truth: b('the', 5) - 120, pins: b('held') - 200, gift: b('the', 7) - 120, back: b('now', 1) - 120,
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
const Scan = ({src, w, h, x, y, s, sy, rot = 0, children, dim = 0.55}: {src: string; w: number; h: number; x: number; y: number; s: number; sy: number; rot?: number; children?: ReactNode; dim?: number}) => <Dark src={src}>
  <div style={{position: 'absolute', left: 540 - x * s, top: sy - y * s, width: w * s, height: h * s, transformOrigin: `${x * s}px ${y * s}px`, transform: `rotate(${rot}deg)`, boxShadow: '0 20px 90px rgba(0,0,0,.8)'}}>
    <Img src={staticFile(`inside/clue2/${src}`)} style={{width: '100%', height: '100%'}} /><div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: `scale(${s})`}}>{children}</div></div>
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,${dim}) 100%), linear-gradient(transparent 60%, rgba(0,0,0,.6) 64%, rgba(0,0,0,.6) 69%, transparent 75%)`}} /></Dark>;
const Mark = ({x, y, w, h, k}: {x: number; y: number; w: number; h: number; k: number}) => <div style={{position: 'absolute', left: x, top: y, width: w * clamp01(k), height: h, background: 'rgba(255,212,40,.6)', mixBlendMode: 'multiply', borderRadius: 8}} />;

// ---- 3D recreations ----------------------------------------------------------------------------------------------------------------
const useSet = () => useMemo(() => ({
  bg: gradientTex('#7fa9c4', '#e4ecd8'), grass: new THREE.MeshStandardMaterial({color: '#4f6b30', roughness: 1, bumpMap: noiseTex('grass', 512, 40, [30, 30]), bumpScale: 9}), bank: new THREE.MeshStandardMaterial({color: '#3c4a26', roughness: 1, bumpMap: noiseTex('moss', 512, 24, [6, 6]), bumpScale: 10}),
  blade: new THREE.MeshStandardMaterial({color: '#6f9140', roughness: 0.9, side: THREE.DoubleSide}), rock: new THREE.MeshStandardMaterial({color: '#6d6a62', roughness: 0.95, bumpMap: noiseTex('rock', 512, 10, [2, 2]), bumpScale: 5}), bark: new THREE.MeshStandardMaterial({color: '#4d3a28', roughness: 1}),
  leaf: ['#54762f', '#44652a', '#66883a'].map((c) => new THREE.MeshStandardMaterial({color: c, roughness: 1, flatShading: true})), water: new THREE.MeshStandardMaterial({color: '#6f8f98', roughness: 0.18, metalness: 0.1, bumpMap: noiseTex('ripple', 512, 18, [3, 12]), bumpScale: 3}),
  fall: new THREE.MeshStandardMaterial({color: '#e8f1f2', roughness: 0.5, transparent: true, opacity: 0.75, bumpMap: noiseTex('fall', 512, 8, [9, 1]), bumpScale: 6}), white: new THREE.MeshStandardMaterial({color: '#efe9da', roughness: 0.9}), pin: new THREE.MeshStandardMaterial({color: '#c9ccd0', metalness: 0.8, roughness: 0.25}),
  pearl: new THREE.MeshStandardMaterial({color: '#f4efe4', roughness: 0.2}), cap: new THREE.MeshStandardMaterial({color: '#d9c7a4', roughness: 0.8}), box: new THREE.MeshStandardMaterial({color: '#221b16', roughness: 0.65, bumpMap: noiseTex('leather', 512, 60, [3, 3]), bumpScale: 2}), brass: new THREE.MeshStandardMaterial({color: '#b98d3c', metalness: 0.7, roughness: 0.35}),
  lens: new THREE.MeshStandardMaterial({color: '#0a1016', metalness: 0.4, roughness: 0.08}),
}), []);
type M = ReturnType<typeof useSet>;
const Lights = () => <><hemisphereLight args={['#e6f0ff', '#4b5a32', 1.15]} /><directionalLight position={[-5, 7, 5]} intensity={2.9} color="#ffe6bf" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} /></>;
const Boxy = ({m, flash = 0}: {m: M; flash?: number}) => <group>
  <mesh material={m.box} castShadow><boxGeometry args={[0.17, 0.21, 0.24]} /></mesh>
  {[-0.105, 0.105].map((y) => <mesh key={y} material={m.brass} position={[0, y, 0.121]}><boxGeometry args={[0.172, 0.006, 0.004]} /></mesh>)}
  <mesh material={m.brass} position={[0, -0.02, 0.123]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.046, 0.05, 0.02, 40]} /></mesh><mesh material={m.lens} position={[0, -0.02, 0.128]} scale={[0.034, 0.034, 0.014]}><sphereGeometry args={[1, 32, 20]} /></mesh>
  {[-0.045, 0.045].map((x) => <mesh key={x} material={m.lens} position={[x, 0.07, 0.123]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.016, 0.016, 0.01, 24]} /></mesh>)}
  <mesh material={m.box} position={[0, 0.13, 0]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.05, 0.007, 10, 24, Math.PI]} /></mesh>
  <mesh material={m.brass} position={[0.092, lerp(0.02, -0.02, flash), 0.07]}><boxGeometry args={[0.012, 0.012, 0.04]} /></mesh></group>;
const Beck = ({m, o}: {m: M; o: number}) => { m.water.bumpMap!.offset.y = o / 9000; m.fall.bumpMap!.offset.y = o / 1500; return <>
  <mesh material={m.grass} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[70, 70]} /></mesh>
  <mesh material={m.water} position={[-1.7, 0.015, -4]} rotation={[-Math.PI / 2, 0, 0.09]}><planeGeometry args={[1.7, 22]} /></mesh>
  {Array.from({length: 46}, (_, i) => { const L = i % 2 ? -1 : 1, z = 3 - i * 0.28; return <mesh key={i} material={m.rock} position={[-1.7 + L * (0.92 + 0.2 * random(`rx${i}`)) - 0.09 * (z + 4), 0.02, z]} rotation={[i, i * 2, i * 3]} scale={0.1 + 0.16 * random(`rs${i}`)} castShadow><icosahedronGeometry args={[1, 1]} /></mesh>; })}
  <mesh material={m.rock} position={[-1.2, 0.75, -9]} rotation={[0.2, 0.4, 0]} scale={[2.6, 1.6, 1]}><icosahedronGeometry args={[1, 2]} /></mesh><mesh material={m.fall} position={[-1.35, 0.8, -7.75]}><planeGeometry args={[0.85, 1.7]} /></mesh>
  {Array.from({length: 26}, (_, i) => { const side = i % 2 ? 1 : -1, x = side * (3.2 + 5 * random(`tx${i}`)) + (side > 0 ? 0 : -1.6), z = 0 - i * 0.62, s = 0.9 + 0.8 * random(`ts${i}`); return <group key={i} position={[x, 0, z]} scale={s}><mesh material={m.bark} position={[0, 1.2, 0]} castShadow><cylinderGeometry args={[0.07, 0.13, 2.4, 8]} /></mesh>
    {Array.from({length: 9}, (_, k) => <mesh key={k} material={m.leaf[(i + k) % 3]} position={[Math.sin(k * 2.4) * 0.62, 2.2 + (k % 4) * 0.4, Math.cos(k * 2.4) * 0.6]} rotation={[k, i, 0]} scale={0.55 + 0.25 * random(`tl${i}${k}`)} castShadow><icosahedronGeometry args={[1, 1]} /></mesh>)}</group>; })}
  {Array.from({length: 420}, (_, i) => { const x = (random(`gx${i}`) - 0.35) * 6, z = 3.5 - random(`gz${i}`) * 9, h = 0.07 + 0.17 * random(`gh${i}`); if (Math.abs(x + 1.7 + 0.09 * (z + 4)) < 1.05) return null; return <mesh key={i} material={m.blade} position={[x, h / 2, z]} rotation={[0, i, 0.2 * Math.sin(i) + 0.06 * Math.sin(o / 500 + i)]}><coneGeometry args={[0.012, h, 4]} /></mesh>; })}</>; };
const Walk = ({o, id}: {o: number; id: string}) => { const m = useSet(), t = prog(o, S.beck, S.cam), z = lerp(2.0, -1.2, t), st = (o - S.beck) / 620, c = smoother(prog(o, S.cam - 100, S.snap)), press = clamp01((o - S.snap + 260) / 120);
  if (id === 'cam') return <><Env bg={m.bg} fog={['#d6dfc6', 3, 24]} /><Lights /><Beck m={m} o={o} />
    <group position={[0.35, 1.0, 0]}><Boxy m={m} flash={press} /><mesh position={[0.115, 0.02, 0.06]} scale={[0.024, 0.036, 0.05]}><sphereGeometry args={[1, 20, 14]} /><meshStandardMaterial color="#d9a27e" roughness={0.7} /></mesh><mesh position={[-0.1, -0.05, 0.02]} scale={[0.024, 0.045, 0.06]}><sphereGeometry args={[1, 20, 14]} /><meshStandardMaterial color="#d9a27e" roughness={0.7} /></mesh></group>
    <group position={[0.35, 0, -0.42]}><Villager i={61} o={o} h={0.92} p={[0, 0, 0]} pose={{bun: true, face: true, color: '#d8d2c2', rot: 0, armR: [-1.25, 0, 0.12], armL: [-1.25, 0, -0.12]}} /></group>
    <Cam p={lerp3([0.02, 1.12, 1.15], [0.28, 1.02, 0.72], c)} l={[0.35, lerp(1.08, 1.0, c), 0]} fov={42} near={0.02} /><Post focus={[0.35, 1.0, 0.12]} bokeh={2.4} bloom={0.25} /></>;
  return <><Env bg={m.bg} fog={['#d6dfc6', 5, 26]} /><Lights /><Beck m={m} o={o} />
    <Villager i={61} o={o} h={0.92} p={[0.25, 0, z]} pose={{bun: true, color: '#d8d2c2', rot: Math.PI - 0.1, walk: st, armR: [-0.75, 0, -0.05]}} /><Villager i={66} o={o} h={0.74} p={[0.95, 0, z + 0.25]} pose={{bun: true, color: '#b9c6cf', rot: Math.PI + 0.05, walk: st + 0.45}} />
    <group position={[0.42, 0.72 + 0.012 * Math.sin(st * 12.6), z - 0.33]} scale={0.95}><Boxy m={m} /></group>
    <Cam p={lerp3([1.5, 1.3, 5.1], [0.9, 1.05, 3.2], smoother(t))} l={lerp3([0.0, 0.85, -1], [0.1, 0.8, -3], smoother(t))} fov={48} /><Post focus={[0.6, 0.8, z]} bokeh={1.6} bloom={0.35} /></>; };

const FA = [{n: 0, x: -0.36, z: 0.02, h: 0.46, w: 636 / 930}, {n: 2, x: 0.03, z: -0.05, h: 0.46, w: 616 / 938}, {n: 3, x: 0.38, z: 0.03, h: 0.5, w: 642 / 1026}];
const Paper = ({o, id}: {o: number; id: string}) => { const m = useSet(), tx = useLoader(THREE.TextureLoader, FA.map((f) => staticFile(`inside/clue2/fairy${f.n}.png`)));
  const mats = useMemo(() => tx.map((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return {front: new THREE.MeshStandardMaterial({map: t, alphaTest: 0.5, roughness: 0.95, color: '#f3ecdd'}), back: new THREE.MeshStandardMaterial({alphaMap: undefined, map: t, alphaTest: 0.5, roughness: 1, color: '#d8cdb6', side: THREE.BackSide})}; }), [tx]);
  const t = smoother(prog(o, S.truth + 1500, S.pins)), k = smoother(prog(o, S.pins - 100, S.gift + 200)), an = id === 'pins' ? lerp(2.35, 2.75, k) : lerp(0, 1.45, t), Rr = id === 'pins' ? lerp(1.05, 0.8, k) : lerp(1.75, 1.5, t);
  return <><Env bg={m.bg} fog={['#d6dfc6', 3, 16]} /><Lights /><Beck m={m} o={o} />
    <mesh material={m.bank} position={[0, -0.32, 0]} scale={[1.5, 0.42, 0.75]} receiveShadow castShadow><sphereGeometry args={[1, 60, 40]} /></mesh>
    {FA.map((f, i) => { const y = 0.09 + 0.02 * (i === 1 ? 1 : 0), sw = 0.03 * Math.sin(o / 420 + i * 2); return <group key={i} position={[f.x, y, f.z]} rotation={[0, sw, 0]}>
      <mesh material={mats[i].front} position={[0, f.h / 2, 0]} castShadow><planeGeometry args={[f.h * f.w, f.h]} /></mesh><mesh material={mats[i].back} position={[0, f.h / 2, -0.002]}><planeGeometry args={[f.h * f.w, f.h]} /></mesh>
      <mesh material={m.pin} position={[0.015, f.h * 0.3, -0.012]} rotation={[0.03, 0, 0]} castShadow><cylinderGeometry args={[0.0034, 0.0022, f.h * 0.95, 10]} /></mesh><mesh material={m.pearl} position={[0.015, f.h * 0.78, -0.004]}><sphereGeometry args={[0.013, 20, 14]} /></mesh></group>; })}
    {[[-0.62, 0.16], [0.12, 0.34], [0.66, 0.2]].map(([x, z], i) => <group key={i} position={[x, 0.0, z]} scale={0.8 + 0.3 * (i % 2)}><mesh material={m.white} position={[0, 0.05, 0]}><cylinderGeometry args={[0.012, 0.016, 0.1, 12]} /></mesh><mesh material={m.cap} position={[0, 0.1, 0]} scale={[0.05, 0.034, 0.05]}><sphereGeometry args={[1, 24, 14, 0, 6.3, 0, 1.6]} /></mesh></group>)}
    {Array.from({length: 150}, (_, i) => { const q = random(`fb${i}`) * 6.28, r = 0.55 + 0.75 * random(`fr${i}`), x = Math.cos(q) * r * 1.05, z = Math.sin(q) * r * 0.5, h = 0.05 + 0.1 * random(`fh${i}`), y = -0.32 + 0.42 * Math.sqrt(Math.max(0, 1 - (x / 1.5) ** 2 - (z / 0.75) ** 2)); return <mesh key={i} material={m.blade} position={[x, y + h / 2 - 0.01, z]} rotation={[0, i, 0.3 * Math.sin(i)]}><coneGeometry args={[0.007, h, 4]} /></mesh>; })}
    <Cam p={[Math.sin(an) * Rr + (id === 'pins' ? 0.1 : 0), lerp(0.42, 0.5, t), Math.cos(an) * Rr]} l={[0, 0.3, 0]} fov={id === 'pins' ? 44 : 46} near={0.02} /><Post focus={[0, 0.3, 0]} bokeh={1.8} bloom={0.25} /></>; };
/** hold the frame until the cut-out textures are decoded */
const Ready = ({onReady}: {onReady: () => void}) => { useEffect(() => { onReady(); }, [onReady]); return null; };
const Three = ({id, o}: {id: string; o: number}) => { const [h] = useState(() => delayRender('fairy textures')); return <ThreeCanvas width={1080} height={1920} linear={false} shadows gl={{antialias: true}}>
  <Suspense fallback={null}>{id === 'truth' || id === 'pins' ? <Paper o={o} id={id} /> : <Walk o={o} id={id} />}<Ready onReady={() => continueRender(h)} /></Suspense></ThreeCanvas>; };

// ---- shots ------------------------------------------------------------------------------------------------------------------------
const Shot = ({id, o}: {id: K; o: number}) => {
  const d = o - S[id], l = prog(o, S[id], T1(id)), t = smoother(l), full = 1080 / PW;
  switch (id) {
    case 'hook': return <Photo cx={0.335} cy={0.5} s={lerp(0.845, 0.875, l)} />;
    case 'miss': return <Photo cx={0.335} cy={0.5} s={lerp(0.875, 0.94, l)} />;
    case 'cover': case 'book': case 'belief': { const v = id === 'belief' ? 1 : 0; return <Scan src="cover.jpg" w={1777} h={2705} x={910} y={lerp(1180, 1050, t)} s={lerp(0.62, 0.72, t)} sy={860} rot={lerp(v ? 2.5 : -2.5, v ? 0.6 : -0.6, t)} />; }
    case 'beck': case 'cam': case 'truth': case 'pins': return <Three id={id} o={o} />;
    case 'snap': return <Photo cx={0.5} cy={0.5} s={lerp(full * 1.0, full * 1.04, t)} top={540} h={770} />;
    case 'dance': return <Photo cx={lerp(0.2, 0.62, t)} cy={0.62} s={lerp(1.35, 1.5, l)} />;
    case 'dark': { const dv = clamp01(d / 1900); return <AbsoluteFill style={{background: '#140201'}}><div style={{position: 'absolute', left: 60, top: 440, width: 960, height: 900, background: 'linear-gradient(160deg,#4a100a,#1c0503)', borderRadius: 34, boxShadow: 'inset 0 0 0 16px #2a0a06, inset 0 18px 60px rgba(0,0,0,.9), 0 40px 90px #000'}} />
      <div style={{position: 'absolute', left: 130 + 7 * Math.sin(o / 420), top: 580 + 5 * Math.cos(o / 510), width: 820, height: 584, transform: `rotate(${-2 + 0.7 * Math.sin(o / 600)}deg) scale(${lerp(1, 1.07, t)})`, background: '#efe6d6'}}><Img src={staticFile('inside/clue2/photo.jpg')} style={{width: '100%', height: '100%', opacity: dv, filter: `blur(${(1 - dv) * 7}px)`}} /></div>
      {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 100, top: 520 + i * 260 + 26 * Math.sin(o / 500 + i), width: 880, height: 46, background: 'linear-gradient(transparent, rgba(255,190,160,.13), transparent)', transform: `rotate(${3 * Math.sin(o / 700 + i * 2)}deg)`}} />)}
      <AbsoluteFill style={{background: 'rgba(255,52,26,.72)', mixBlendMode: 'multiply'}} /><AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 35%, rgba(0,0,0,.85) 100%)'}} /></AbsoluteFill>; }
    case 'title': return <Scan src="title.jpg" w={1747} h={2781} x={870} y={lerp(900, 760, t)} s={lerp(0.7, 0.98, t)} sy={820} rot={lerp(1.5, 0, t)}><Mark x={390} y={740} w={970} h={84} k={(d - 700) / 500} /></Scan>;
    case 'expert': return <Scan src="plate.jpg" w={2781} h={1825} x={lerp(760, 1150, t)} y={1560} s={1.02} sy={930}><Mark x={778} y={1546} w={1408} h={32} k={(d - 250) / 700} /><Mark x={272} y={1579} w={1914} h={32} k={(d - 700) / 800} /></Scan>;
    case 'world': return <AbsoluteFill style={{background: '#0d0b09', overflow: 'hidden'}}>{Array.from({length: 24}, (_, i) => { const q = clamp01((d - i * 62) / 200), x = ((i * 7) % 4) * 270 + 135 + (random(`wx${i}`) - 0.5) * 90, y = ((i * 5) % 6) * 320 + 160 + (random(`wy${i}`) - 0.5) * 90;
      return <Img key={i} src={staticFile('inside/clue2/photo.jpg')} style={{position: 'absolute', left: x - 215, top: y - 153, width: 430, height: 306, border: '10px solid #eee6d3', opacity: q, transform: `rotate(${(random(`wr${i}`) - 0.5) * 34}deg) scale(${1.7 - 0.7 * smoother(q)})`, boxShadow: '0 14px 34px rgba(0,0,0,.7)'}} />; })}<AbsoluteFill style={{background: 'linear-gradient(transparent 58%, rgba(0,0,0,.6) 64%, rgba(0,0,0,.6) 69%, transparent 76%)'}} /></AbsoluteFill>;
    case 'odd': return <Photo cx={0.5} cy={0.5} s={full} top={400} h={770} />;
    case 'count': case 'seen': return <Photo cx={0.5} cy={0.5} s={full} top={400} h={770} />;
    case 'water': return <Photo cx={lerp(0.3, 0.12, smoother(clamp01(d / 900)))} cy={0.45} s={lerp(1.0, 1.75, smoother(clamp01(d / 1100))) * (1 + d / 60000)}><Ring x={0.075} y={0.47} w={0.2} h={0.62} k={clamp01((d - 700) / 250)} /></Photo>;
    case 'sharp': return <Photo cx={lerp(0.55, 0.6, t)} cy={0.62} s={lerp(1.5, 2.15, t)} />;
    case 'still': return <Photo cx={0.235} cy={0.6} s={lerp(1.75, 1.95, l)} />;
    case 'warn': return <Scan src="page28.jpg" w={1747} h={2781} x={898} y={lerp(1500, 1790, smoother(clamp01(d / 1300)))} s={lerp(0.62, 0.79, smoother(clamp01(d / 1300)))} sy={800}><Mark x={232} y={1757} w={1330} h={76} k={(d - 1200) / 700} /><Mark x={232} y={1836} w={1330} h={76} k={(d - 1800) / 600} /><Mark x={232} y={1914} w={370} h={76} k={(d - 2300) / 250} /></Scan>;
    case 'gift': return <AbsoluteFill style={{background: '#0d0b09'}}>
      <div style={{position: 'absolute', left: 0, top: 250, width: 1080, height: 690, overflow: 'hidden', background: '#f5ecd8'}}><Img src={staticFile('inside/clue2/gift.jpg')} style={{position: 'absolute', width: 1306 * 1.12, height: 1898 * 1.12, left: 540 - 672 * 1.12, top: 345 - 1090 * 1.12}} /><Ring x={0.55} y={0.55} w={0.42} h={0.95} k={clamp01((d - 1100) / 250)} c="#e2322a" /></div>
      <div style={{position: 'absolute', left: 0, top: 955, width: 1080, height: 690, overflow: 'hidden'}}><Img src={staticFile('inside/clue2/photo.jpg')} style={{position: 'absolute', width: PW * 1.5, height: PH * 1.5, left: 540 - 0.585 * PW * 1.5, top: 345 - 0.62 * PH * 1.5}} /><Ring x={0.64} y={0.5} w={0.42} h={1.0} k={clamp01((d - 1500) / 250)} c="#e2322a" /></div></AbsoluteFill>;
    default: return <Photo cx={0.335} cy={0.5} s={lerp(0.9, 0.845, t)} />;
  }
};
const Tag = ({children, top = 215}: {children: ReactNode; top?: number}) => <div style={{...big, top, fontSize: 38, opacity: 0.95}}><span style={{background: 'rgba(0,0,0,.72)', padding: '10px 24px', borderRadius: 14}}>{children}</span></div>;
const Overlays = ({o, id}: {o: number; id: K}) => { const n = 5 - Math.floor((o - S.count) / 1000), ph = ((o - S.count) % 1000) / 1000, d = o - S[id];
  return <>
    {id === 'hook' && <div style={{...big, top: 170, fontSize: 78, lineHeight: 1.1, transform: `scale(${1 + 0.1 * Math.exp(-o / 90)})`}}>Are these fairies <span style={{color: '#FFD84A'}}>REAL?</span></div>}
    {id === 'cover' && <Tag>His real book, 1922</Tag>}
    {id === 'miss' && <div style={{...big, top: 170, fontSize: 70, lineHeight: 1.1}}>He missed <span style={{color: '#ff4138'}}>one clue</span></div>}
    {(id === 'beck' || id === 'cam') && <Tag>Cottingley, England · 1917 (recreation)</Tag>}
    {id === 'snap' && <Tag top={430}>REAL PHOTO · July 1917</Tag>}
    {id === 'title' && <Tag>Creator of Sherlock Holmes</Tag>}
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

export const ClueFairies = () => {
  const f = useCurrentFrame(), o = (f / 30) * 1000, CA = useMemo(() => chunks(A), []), CB = useMemo(() => chunks(B), []);
  let id: K = 'hook'; KEYS.forEach((k) => { if (o >= S[k]) id = k; });
  const fl = ([S.snap, S.dance, S.beck, S.water, S.truth, S.back]).reduce((q, t, i) => Math.max(q, o >= t ? (i ? 0.45 : 1) * (1 - (o - t) / (i ? 130 : 420)) : 0), 0);
  return <AbsoluteFill style={{background: '#000'}}>
    <Shot id={id} o={o} /><AbsoluteFill style={{background: '#fff8e6', opacity: fl}} /><Overlays o={o} id={id} />
    <Captions o={o} C={CA} keyword={/^(real|sherlock|holmes|clue|1917|camera|fairies|dancing|arthur|conan|doyle|fake|sense|five)$/i} /><Captions o={o} C={CB} keyword={/^(waterfall|blurry|moving|sharp|warned|believed|1983|paper|pins|children's|fairies)$/i} />
    <Sequence from={fr(OFF)}><Audio src={staticFile('inside/vo_clue2a.wav')} /></Sequence><Sequence from={fr(OFFB)}><Audio src={staticFile('inside/vo_clue2b.wav')} /></Sequence>
    <Audio src={staticFile('inside/sfx/drone_dark.wav')} volume={0.13} loop /><Audio src={staticFile('music/Investigations.mp3')} volume={(q) => { const ms = (q / 30) * 1000; return ms > S.count && ms < S.seen ? 0.16 : 0.075; }} />
    <Sequence from={fr(S.beck)} durationInFrames={fr(S.snap) - fr(S.beck)}><Audio src={staticFile('inside/sfx/wind.wav')} loop volume={0.2} /></Sequence>
    {([['boom', 0, 0.45], ['paper', S.cover, 0.6], ['whoosh_in', S.beck - 250, 0.3], ['steps', S.beck + 200, 0.3], ['stamp', S.snap - 40, 0.6], ['paper', S.title, 0.6], ['scratch', S.title + 700, 0.2], ['scratch', S.expert + 300, 0.2],
      ...Array.from({length: 9}, (_, i) => ['paper', S.world + i * 170, 0.28] as [string, number, number]), ['thud', S.book, 0.4], ['boom', S.odd, 0.4],
      ...[0, 1, 2, 3, 4].flatMap((i) => [['tick', S.count + i * 1000, 0.9], ['boom', S.count + i * 1000, 0.18 + 0.05 * i]] as [string, number, number][]), ['riser', S.seen - 4000, 0.26],
      ['boom', S.water + 700, 0.55], ['boom', S.still, 0.45], ['paper', S.warn, 0.6], ['scratch', S.warn + 1200, 0.25], ['thud', S.belief, 0.45], ['whoosh_in', S.truth - 250, 0.35], ['boom', S.pins, 0.45], ['paper', S.gift, 0.6], ['boom', S.back, 0.4]] as [string, number, number][])
      .map(([n, t, v], i) => <Sequence key={i} from={Math.max(0, fr(t))} durationInFrames={n === 'steps' ? 110 : n === 'riser' ? 118 : 120}><Audio src={staticFile(`inside/sfx/${n}.wav`)} volume={v} /></Sequence>)}
  </AbsoluteFill>;
};
export const CLUE2_CUTS = S;
