// "The Clue Is On Screen" #1: the sickle (Song Ci, 洗冤集錄, 1247). Full episode; facts in inside-impossible/videos/clue-001-sickle/SCRIPT.md
import {ThreeCanvas} from '@remotion/three';
import {useMemo} from 'react';
import {AbsoluteFill, Audio, Img, Sequence, random, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import '../mgFonts';
import {Flies, useSickle, Villager, World, dirtTex, hot, onBlade, toWorld} from './ClueSickle';
import {Captions, chunks, fr, loadWords, wordAt} from './kit/overlay';
import {useEnvMap} from './kit/tale';
import {Cam, Env, Post, clamp01, gradientTex, lerp, lerp3, noiseTex, prog, smoother, type V3} from './kit/three';
import rawA from './vo_clue1v2a.words.json';
import rawB from './vo_clue1v2b.words.json';

type R = {text: string; startMs: number}[];
const OFF = 200, A = loadWords(rawA as R, OFF), endA = A[A.length - 1].at + 420;
const COUNT = endA + 60, OFFB = COUNT + 5000, HOLD = 900, B0 = loadWords(rawB as R, OFFB), NOWI = B0.map((w) => w.t.toLowerCase()).lastIndexOf('now'), B = B0.map((w, i) => (i >= NOWI ? {...w, at: w.at + HOLD} : w));
const a = (w: string, n = 0) => wordAt(A, w, n), b = (w: string, n = 0) => wordAt(B, w, n);
export const CLUE1_MS = B[B.length - 1].at + 1300;
const S = {
  wide: 0, low: a('and') - 100, china: a('this') - 200, road: a('a', 2) - 200, closer: a('but') - 120, stolen: a('his') - 150, wounds: a('and', 1) - 100, hatred: a('this', 1) - 120, hut: a('so') - 150, shadow: a('but', 1) - 100,
  every: a('and', 3) - 100, order: a('so', 1) - 120, bring: a('bring') - 150, hide: a('hide') - 120, heat: a('over') - 150, five: a('they', 1) - 120, count: COUNT,
  seen: b('did') - 200, flies: b('flies') - 60, asks: b('the') - 120, owner: b("it's") - 120, deny: b('even') - 120, look: b('so') - 120, others: b('no') - 120, only: b('only') - 120, kneel: b('he', 1) - 150, page: b('this', 1) - 200, back: b('now', 1) - 150,
};
const KEYS = Object.keys(S) as (keyof typeof S)[];
const T0 = (k: keyof typeof S) => S[k], T1 = (k: keyof typeof S) => S[KEYS[KEYS.indexOf(k) + 1]] ?? CLUE1_MS;
const c0 = toWorld(onBlade(0.42));
const OWNER = 8, OX = 0.62;

const useStraw = () => useMemo(() => new THREE.MeshStandardMaterial({color: '#a98a52', roughness: 1, bumpMap: noiseTex('straw', 512, 16, [14, 2]), bumpScale: 3, side: THREE.DoubleSide}), []);

// ---- 2: the road ------------------------------------------------------------------------------------------------------------------
const Road = ({o, id}: {o: number; id: string}) => {
  const close = id === 'stolen';
  const straw = useStraw();
  const m = useMemo(() => {
    const mat = new THREE.PlaneGeometry(0.95, 2.0, 60, 100); mat.rotateX(-Math.PI / 2); const q = mat.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < q.count; i++) { const x = q.getX(i), z = q.getZ(i), g = (cx: number, cz: number, sx: number, sz: number, hh: number) => hh * Math.exp(-(((x - cx) / sx) ** 2) - ((z - cz) / sz) ** 2);
      q.setY(i, Math.max(g(0, -0.72, 0.14, 0.15, 0.2), g(0, -0.25, 0.26, 0.4, 0.24), g(0.09, 0.5, 0.12, 0.5, 0.13), g(-0.1, 0.5, 0.12, 0.5, 0.13)) + 0.012 + 0.006 * Math.sin(z * 46) + 0.004 * Math.sin(x * 60)); }
    mat.computeVertexNormals();
    const coin = new THREE.Shape(); coin.absarc(0, 0, 0.026, 0, Math.PI * 2, false); const hole = new THREE.Path(); hole.moveTo(-0.007, -0.007); hole.lineTo(-0.007, 0.007); hole.lineTo(0.007, 0.007); hole.lineTo(0.007, -0.007); hole.closePath(); coin.holes.push(hole);
    const cg = new THREE.ExtrudeGeometry(coin, {depth: 0.003, bevelEnabled: true, bevelSize: 0.0015, bevelThickness: 0.001, bevelSegments: 2, curveSegments: 28}); cg.rotateX(-Math.PI / 2);
    return {mat, cg, dirt: new THREE.MeshStandardMaterial({color: '#7d7263', roughness: 1, map: dirtTex(), bumpMap: noiseTex('dirt', 512, 30, [26, 26]), bumpScale: 9}), rut: new THREE.MeshStandardMaterial({color: '#4a4036', roughness: 1, transparent: true, opacity: 0.5}),
      grass: new THREE.MeshStandardMaterial({color: '#5d6238', roughness: 1, side: THREE.DoubleSide}), bark: new THREE.MeshStandardMaterial({color: '#39452c', roughness: 1, flatShading: true}), bronze: new THREE.MeshStandardMaterial({color: '#a8792f', metalness: 0.6, roughness: 0.4}),
      cloth: new THREE.MeshStandardMaterial({color: '#7a2f22', roughness: 0.95, bumpMap: noiseTex('cloth', 512, 60, [4, 6]), bumpScale: 1}), bg: gradientTex('#51657e', '#e3c3a0')};
  }, []);
  const t = close ? smoother(prog(o, T0('stolen') - 300, T1('stolen') + 200)) : smoother(prog(o, T0(id as keyof typeof S) - 400, T1(id as keyof typeof S) + 300));
  return <>
    <Env bg={m.bg} fog={['#c4b3a2', 8, 60]} />
    <hemisphereLight args={['#cfd8e6', '#6a5a4a', 1.35]} />
    <directionalLight position={[-6, 3.2, -5]} intensity={2.8} color="#ffd2a0" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-camera-left={-4} shadow-camera-right={4} shadow-camera-top={4} shadow-camera-bottom={-4} />
    <directionalLight position={[3, 4, 5]} intensity={0.5} color="#bcd0ee" />
    <mesh material={m.dirt} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /></mesh>
    {[-1.75, -0.95].map((x) => <mesh key={x} material={m.rut} position={[x, 0.003, -4]} rotation={[-Math.PI / 2, 0, 0.05]}><planeGeometry args={[0.13, 26]} /></mesh>)}
    <group position={[0.35, 0, 0]} rotation={[0, 0.5, 0]}><mesh geometry={m.mat} material={straw} castShadow receiveShadow /></group>
    <mesh material={straw} position={[-0.42, 0.09, 0.62]} rotation={[0.12, 0, 0.2]} castShadow><coneGeometry args={[0.3, 0.19, 36, 1, true]} /></mesh>
    <group position={[-0.28, 0, 1.12]}><mesh material={m.cloth} position={[0, 0.045, 0]} scale={[0.09, 0.055, 0.075]} castShadow><sphereGeometry args={[1, 28, 20]} /></mesh><mesh material={m.cloth} position={[0.09, 0.05, 0.02]} rotation={[0, 0, -1.3]} castShadow><coneGeometry args={[0.04, 0.09, 18]} /></mesh>
      {Array.from({length: 13}, (_, i) => <mesh key={i} geometry={m.cg} material={m.bronze} castShadow position={[0.15 + random(`cx${i}`) * 0.19, 0.003 + (i % 4 === 0 ? 0.006 : 0), -0.07 + random(`cz${i}`) * 0.2]} rotation={[(random(`cr${i}`) - 0.5) * 0.25, i, 0]} />)}</group>
    {Array.from({length: 240}, (_, i) => { const L = random(`gs${i}`) > 0.5, x = L ? 1.5 + random(`gx${i}`) * 3 : -2.3 - random(`gx${i}`) * 3, z = 1.6 - random(`gz${i}`) * 9, hh = 0.14 + random(`gh${i}`) * 0.32;
      return <mesh key={i} material={m.grass} position={[x, hh / 2, z]} rotation={[0, i, 0.18 * Math.sin(i) + 0.05 * Math.sin(o / 500 + i)]}><coneGeometry args={[0.018, hh, 4]} /></mesh>; })}
    {[[-3.6, -7, 1], [-2.6, -12, 1.3], [3.4, -8, 1.2], [4.6, -13, 1.5], [1.4, -17, 1.4]].map(([x, z, s], i) => <group key={i} position={[x, 0, z]} scale={s}><mesh material={m.bark} position={[0, 1.4, 0]}><cylinderGeometry args={[0.07, 0.15, 2.8, 8]} /></mesh>
      {Array.from({length: 7}, (_, k) => <mesh key={k} material={m.bark} position={[Math.sin(k * 2.4) * 0.55, 2.6 + (k % 3) * 0.42, Math.cos(k * 2.4) * 0.5]} scale={[0.75, 0.42, 0.65]}><icosahedronGeometry args={[1, 1]} /></mesh>)}</group>)}
    {!close && <><Villager i={40} o={o} h={1.04} official p={[-0.75, 0, -1.35]} pose={{rot: 0.55, face: true, lean: 0.06}} /><Villager i={3} o={o} h={1} p={[0.35, 0, -2.0]} pose={{rot: 0}} /><Villager i={7} o={o} h={0.96} p={[1.3, 0, -1.75]} pose={{rot: -0.5}} /></>}
    {close ? <><Cam p={lerp3([-0.05, 0.5, 2.05], [-0.1, 0.3, 1.68], t)} l={lerp3([-0.06, 0.03, 0.9], [-0.06, 0.05, 1.02], t)} fov={36} /><Post focus={[-0.1, 0.03, 1.12]} bokeh={3} bloom={0.15} /></>
      : id === 'closer' ? <><Cam p={lerp3([-0.05, 1.05, 0.35], [-0.2, 1.2, -0.05], t)} l={lerp3([-0.72, 1.45, -1.3], [-0.72, 1.55, -1.3], t)} fov={40} /><Post focus={[-0.72, 1.6, -1.2]} bokeh={2} bloom={0.25} /></>
      : id === 'wounds' ? <><Cam p={lerp3([1.35, 0.85, 1.6], [0.9, 0.95, 1.25], t)} l={lerp3([0.25, 0.15, 0], [0.3, 0.15, -0.2], t)} fov={42} /><Post focus={[0.3, 0.2, 0]} bokeh={2} bloom={0.25} /></>
      : id === 'hatred' ? <><Cam p={lerp3([-0.55, 0.5, 0.9], [-0.6, 0.62, 0.45], t)} l={lerp3([-0.7, 1.2, -1.35], [-0.72, 1.4, -1.35], t)} fov={44} /><Post focus={[-0.72, 1.5, -1.25]} bokeh={2} bloom={0.25} /></>
      : <><Cam p={lerp3([-0.5, 1.75, 4.3], [-0.2, 1.3, 3.5], t)} l={[0.12, 0.82, -0.6]} fov={44} /><Post focus={[0.2, 0.3, -0.2]} bokeh={1.6} bloom={0.25} /></>}
  </>;
};

// ---- 3: the wife, and the man she remembers ------------------------------------------------------------------------------------------
const HutInside = ({o, shadow}: {o: number; shadow: boolean}) => {
  const m = useMemo(() => {
    const g = (pts: [number, number][]) => { const s = new THREE.Shape(); s.moveTo(...pts[0]); pts.slice(1).forEach((q) => s.lineTo(...q)); s.closePath(); return new THREE.ShapeGeometry(s); };
    const arc = new THREE.Shape(); arc.absarc(0, 0, 0.3, -0.2, 2.5, false); arc.absarc(0.05, -0.02, 0.24, 2.4, -0.1, true); arc.closePath();
    return {wall: new THREE.MeshStandardMaterial({color: '#8d6a47', roughness: 1, bumpMap: noiseTex('mud', 512, 12, [2, 2]), bumpScale: 4}), floor: new THREE.MeshStandardMaterial({color: '#4a3524', roughness: 1, bumpMap: noiseTex('dirt', 512, 30, [6, 6]), bumpScale: 4}),
      wood: new THREE.MeshStandardMaterial({color: '#3d2716', roughness: 0.8, bumpMap: noiseTex('grain', 256, 8, [1, 9]), bumpScale: 2}), sh: new THREE.MeshBasicMaterial({color: '#0d0603', transparent: true, opacity: 0.8, depthWrite: false}),
      body: g([[-0.42, 0], [0.42, 0], [0.3, 1.0], [0.26, 1.36], [0.08, 1.46], [0.08, 1.52], [0.42, 1.55], [0, 1.86], [-0.42, 1.55], [-0.08, 1.52], [-0.08, 1.46], [-0.26, 1.36], [-0.3, 1.0]]), arm: g([[0.2, 1.24], [0.27, 1.38], [0.76, 1.7], [0.82, 1.62]]), blade: new THREE.ShapeGeometry(arc, 30), handle: g([[0.76, 1.55], [0.82, 1.53], [0.885, 1.96], [0.83, 1.97]])};
  }, []);
  const fl = 1 + 0.08 * Math.sin(o / 47) + 0.06 * Math.sin(o / 113), k = smoother(prog(o, T0('shadow') - 100, T1('shadow'))), t = shadow ? k : smoother(prog(o, T0('hut') - 300, T1('hut') + 200));
  return <>
    <Env bg="#0a0604" fog={null} />
    <hemisphereLight args={['#4a5a78', '#1a0f08', 0.9]} />
    <pointLight position={[0.62, 0.95, 0.75]} intensity={5.5 * fl} distance={7} color="#ff9b45" castShadow shadow-bias={-0.002} />
    <mesh material={m.wall} position={[0, 1.5, -1.6]} receiveShadow><planeGeometry args={[7, 4]} /></mesh>
    <mesh material={m.wall} position={[-2.2, 1.5, 0]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[7, 4]} /></mesh>
    <mesh material={m.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[8, 8]} /></mesh>
    {[-1.55, 1.75].map((x) => <mesh key={x} material={m.wood} position={[x, 1.5, -1.52]}><boxGeometry args={[0.13, 3.2, 0.13]} /></mesh>)}<mesh material={m.wood} position={[0, 2.95, -1.5]}><boxGeometry args={[6, 0.14, 0.14]} /></mesh>
    <mesh material={m.wood} position={[0.62, 0.36, 0.7]} castShadow><boxGeometry args={[0.6, 0.72, 0.45]} /></mesh>
    <mesh position={[0.62, 0.76, 0.7]}><cylinderGeometry args={[0.07, 0.045, 0.05, 24]} /><meshStandardMaterial color="#5a3a24" roughness={0.5} /></mesh>
    <mesh position={[0.62, 0.835, 0.7]} scale={[0.016 * fl, 0.045 * fl, 0.016]}><sphereGeometry args={[1, 14, 12]} /><meshBasicMaterial color={[3.2, 1.7, 0.55]} toneMapped={false} /></mesh>
    <Villager i={52} o={o} h={0.93} p={[-0.45, 0, 0.1]} pose={{bun: true, face: true, color: '#c9bfae', rot: 0.55, lean: 0.1, armR: [-0.95, 0, 0.3], armL: [-0.95, 0, -0.3]}} />
    <group position={[lerp(0.3, 0.32, k), 0.1, -1.52]} scale={shadow ? lerp(0.85, 1.05, k) * (1 + 0.012 * Math.sin(o / 47)) : 0.0001}>
      <mesh geometry={m.body} material={m.sh} /><mesh geometry={m.arm} material={m.sh} position={[0, 0, 0.001]} /><mesh geometry={m.blade} material={m.sh} position={[0.575, 1.99, 0.001]} /><mesh geometry={m.handle} material={m.sh} position={[0, 0, 0.002]} /></group>
    {shadow ? <Cam p={lerp3([0.0, 1.35, 3.6], [0.12, 1.45, 3.0], t)} l={lerp3([0.15, 1.2, -1], [0.38, 1.3, -1], t)} fov={48} /> : <Cam p={lerp3([0.55, 1.4, 2.6], [0.25, 1.42, 1.95], t)} l={[-0.3, 1.22, 0]} fov={42} />}
    <Post focus={shadow ? [0.4, 1.2, -1.5] : [-0.45, 1.45, 0.1]} bokeh={2} bloom={0.4} />
  </>;
};

// ---- square shots ---------------------------------------------------------------------------------------------------------------------
const Owner = ({o}: {o: number}) => {
  const env = useEnvMap(), w = smoother(prog(o, S.owner, S.owner + 1250)), kn = smoother(prog(o, S.kneel - 50, S.kneel + 650)), z = lerp(-3.35, -2.45, w), steps = w < 1 ? w * 2.5 : 0;
  const den = o >= S.deny && o < S.look ? Math.sin((o - S.deny) / 75) * 0.13 * clamp01((S.look - o) / 300) : 0, hat = clamp01((o - S.kneel - 250) / 420);
  const straw = useStraw(), id = o < S.owner ? 'asks' : o < S.deny ? 'step' : o < S.look ? 'deny' : o < S.others ? 'look' : 'kneel';
  const cam: [V3, V3, V3, V3, number, V3] = id === 'step' ? [[0.55, 0.2, 2.3], [0.55, 0.26, 1.9], [0.6, 0.75, -2], [0.6, 0.8, -2], 40, [OX, 0.9, -2.8]]
    : id === 'asks' ? [[-0.1, 1.15, -0.55], [-0.2, 1.3, -0.95], [-0.55, 1.45, -2.45], [-0.55, 1.58, -2.45], 42, [-0.55, 1.6, -2.4]]
    : id === 'deny' ? [[0.3, 1.2, -1.2], [0.4, 1.28, -1.4], [OX, 1.52, z], [OX, 1.56, z], 44, [OX, 1.55, z]]
    : id === 'look' ? [[c0[0] - 0.02, 0.27, c0[2] + 0.72], [c0[0], 0.22, c0[2] + 0.56], [OX - 0.03, 0.42, -2.45], [OX - 0.03, 0.5, -2.45], 54, [c0[0], 0.05, c0[2]]]
    : [[1.0, 1.25, 1.3], [0.85, 0.8, 0.7], [0.4, 0.75, -2.3], [0.45, 0.5, -2.3], 40, [OX, 0.5, z]];
  const t = smoother(prog(o, S[id === 'step' ? 'owner' : id] - 200, (id === 'asks' ? S.owner : id === 'step' ? S.deny : id === 'deny' ? S.look : id === 'look' ? S.others : S.page) + 200));
  return <><World env={env} o={o} skip={OWNER} official={false} /><Flies o={o + 9000} env={env} s={0.017} />
    <Villager i={40} o={o} h={1.04} official p={[-0.55, 0, -2.45]} pose={{rot: id === 'asks' ? 0.25 : 1.35, face: true, armL: id === 'step' || id === 'asks' ? [-0.35, 0, 0.16] : [-1.3, 0, 0.1]}} />
    <group position={[OX, lerp(0, -0.42, kn), z]} rotation={[0, 0, 0]}><Villager i={OWNER} o={o} h={1.02} p={[0, 0, 0]} pose={{rot: den, lean: kn * 0.95, walk: steps, face: true, tilt: id === 'deny' ? 0.02 : 0.2, hatOff: hat > 0, armR: kn > 0.05 ? [-1.3 * kn, 0, -0.1] : undefined, armL: kn > 0.05 ? [-1.3 * kn, 0, 0.1] : undefined}} /></group>
    {(id === 'deny') && <pointLight position={[OX + 0.4, 1.3, z + 0.9]} intensity={1.6} distance={2.6} color="#ffe2bd" />}
    {hat > 0 && <mesh material={straw} position={[OX + 0.1 + hat * 0.5, lerp(1.15, 0.1, hat * hat), z + 0.7 + hat * 0.5]} rotation={[hat * 6.4, 0, 0.2]} castShadow><coneGeometry args={[0.34, 0.22, 36, 1, true]} /></mesh>}
    <Cam p={lerp3(cam[0], cam[1], t)} l={lerp3(cam[2], cam[3], t)} fov={cam[4]} near={0.02} /><Post focus={cam[5]} bokeh={id === 'step' ? 2.5 : 2} bloom={0.25} /></>;
};
const EveryRow = ({o, env}: {o: number; env: THREE.Texture}) => { const g = useSickle(env); return <>{Array.from({length: 7}, (_, i) => { const x = -2.4 + i * 0.8, h = 0.95 + 0.1 * random(`ev${i}`); return <group key={i}>
  <Villager i={i + 20} o={o} h={h} p={[x, 0, -1.6 - 0.25 * (i % 2)]} pose={{rot: 0.15 * Math.sin(i * 3), armR: [-0.95, 0, -0.1], face: true, tilt: 0.22}} />
  <group position={[x - 0.235, 0.93 * h, -1.12 - 0.25 * (i % 2)]} rotation={[Math.PI / 2 - 0.25, 0, 0.35 + 0.2 * Math.sin(i * 2 + o / 700)]}><mesh geometry={g.blade} material={g.steel[i % g.steel.length]} castShadow /><mesh geometry={g.handle} material={g.wood[i % 3]} castShadow /></group></group>; })}</>; };
const Square = ({o, id}: {o: number; id: string}) => {
  const env = useEnvMap(), k = id as keyof typeof S, t = smoother(prog(o, T0(k) - 300, T1(k) + 300)), lin = prog(o, T0(k), T1(k));
  if (id === 'order') return <><World env={env} o={o} sickles={false} official={false} /><Villager i={40} o={o} h={1.06} official p={[0, 0, -1.2]} pose={{rot: 0.12, face: true, armR: [lerp(-0.35, -2.55, smoother(prog(o, S.order + 500, S.order + 1000))), 0, lerp(-0.12, -0.3, smoother(prog(o, S.order + 500, S.order + 1000)))]}} />
    <Cam p={lerp3([0.35, 0.85, 1.35], [0.2, 0.95, 0.85], t)} l={lerp3([0, 1.35, -1.2], [0, 1.5, -1.2], t)} fov={44} /><Post focus={[0, 1.6, -1.1]} bokeh={2} bloom={0.25} /></>;
  if (id === 'bring') return <><World env={env} o={o} fall={o - S.bring - 60} official={false} /><Villager i={40} o={o} h={1.04} official p={[-0.35, 0, -2.75]} pose={{rot: 0, face: true}} />
    <Cam p={lerp3([-0.5, 0.42, 3.3], [0.15, 0.6, 3.0], t)} l={[0, 0.55, -1.5]} fov={50} /><Post focus={[0, 0.1, 0.8]} bokeh={1.6} bloom={0.25} /></>;
  if (id === 'hide') return <><World env={env} o={o} official={false} sickles={false} />
    <Cam p={[lerp(-1.9, 0.9, lin), 1.62, -0.75]} l={[lerp(-1.6, 1.3, lin), 1.45, -3.6]} fov={40} /><Post focus={[lerp(-1.6, 1.3, lin), 1.5, -3.3]} bokeh={1.6} bloom={0.25} /></>;
  if (id === 'every') return <><World env={env} o={o} official={false} sickles={false} crowd={false} /><EveryRow o={o} env={env} /><Cam p={[lerp(-1.3, 0.7, lin), 1.12, 0.75]} l={[lerp(-1.0, 1.0, lin), 1.12, -1.6]} fov={46} /><Post focus={[lerp(-1, 1, lin), 1.1, -1.3]} bokeh={1.4} bloom={0.25} /></>;
  if (id === 'others') return <><World env={env} o={o} /><Cam p={[lerp(-1.5, -0.7, lin), 0.42, 2.0]} l={[lerp(-1.35, -0.55, lin), 0, 1.15]} fov={42} /><Post focus={[lerp(-1.35, -0.55, lin), 0.02, 1.2]} bokeh={2} bloom={0.1} /></>;
  if (id === 'flies' || id === 'only') { const s = id === 'only';
    return <><World env={env} o={o} /><Flies o={o - S.flies + 4000} env={env} s={0.0125} />
      <Cam p={s ? [c0[0] + lerp(-0.1, -0.03, t), lerp(0.075, 0.05, t), c0[2] + lerp(0.14, 0.11, t)] : [c0[0] + lerp(0.12, 0.05, t), lerp(0.2, 0.062, t), c0[2] + lerp(0.3, 0.135, t)]} l={[c0[0] + 0.01, 0.022, c0[2] - 0.01]} fov={38} near={0.005} />
      <Post focus={[c0[0], 0.02, c0[2]]} bokeh={3.5} bloom={0} /></>; }
  // hook, low glide, five-second search and the replay all show the flies on the same blade
  const cams: Record<string, [V3, V3, V3, V3, number]> = {
    wide: [[0, 1.5, 4.5], [0.25, 1.15, 3.6], [0, 0.62, -1.2], [0.3, 0.7, -0.8], 48],
    low: [[1.35, 1.0, 3.9], [0.75, 0.85, 3.35], [0.35, 0.72, -0.6], [0.45, 0.66, -0.6], 50],
    five: [[-0.9, 2.7, 4.05], [-0.55, 2.55, 3.85], [0.05, 0, 0.05], [0.2, 0, 0.15], 46],
    heat: [[-1.5, 0.95, 3.2], [-0.3, 0.85, 3.3], [-0.9, 0.35, -0.5], [0.1, 0.35, -0.5], 46],
    count: [[-0.55, 2.55, 3.85], [-0.5, 2.4, 3.65], [0.2, 0, 0.15], [0.25, 0, 0.2], 46],
    seen: [[-0.5, 2.4, 3.65], [c0[0], 0.75, c0[2] + 1.0], [0.25, 0, 0.2], [c0[0], 0, c0[2]], 46],
    back: [[0.25, 1.3, 3.75], [0, 1.5, 4.5], [0.3, 0.6, -0.8], [0, 0.62, -1.2], 48]};
  const C = cams[id], q = id === 'count' ? lin : t;
  return <><World env={env} o={o} /><Flies o={o + 20000} env={env} s={0.0125} n={id === 'seen' ? 8 : 5} /><Cam p={lerp3(C[0], C[1], q)} l={lerp3(C[2], C[3], q)} fov={C[4]} /><Post focus={[hot.x, 0.1, id === 'wide' ? lerp(-0.6, hot.z, t) : hot.z]} bokeh={id === 'count' ? 0.6 : 1.4} bloom={0.3} /></>;
};

// ---- overlays ------------------------------------------------------------------------------------------------------------------------
const big = {position: 'absolute', left: 30, right: 30, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, color: '#fff', textShadow: '0 5px 22px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.8)'} as const;
const Teaser = ({o}: {o: number}) => { const d = o - S.china, t = d / (S.road - S.china);
  return <AbsoluteFill style={{background: '#14100b'}}><Img src={staticFile('inside/clue/page65.jpg')} style={{position: 'absolute', left: -45, top: -120, width: 1170, height: 2270, transformOrigin: '620px 900px', transform: `translateY(${lerp(40, -120, t)}px) scale(${lerp(1.08, 1.28, t)}) rotate(${lerp(-1.5, 0.3, t)}deg)`}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 40%, rgba(0,0,0,.8) 100%), linear-gradient(rgba(0,0,0,.9) 14%, transparent 27%), linear-gradient(transparent 58%, rgba(0,0,0,.55) 64%, rgba(0,0,0,.55) 69%, transparent 76%)'}} />
    <div style={{...big, top: 210, fontSize: 60}}>REAL murder case<div style={{fontSize: 38, marginTop: 10}}>from a Chinese casebook, written 1247</div></div></AbsoluteFill>; };
const Page = ({o}: {o: number}) => {
  const d = o - S.page, t = smoother(prog(d, 100, 1500)), z = lerp(1.0, 1.62, t), hl = clamp01((d - 1000) / 600), k = clamp01((d - 1450) / 200);
  return <AbsoluteFill style={{background: '#14100b'}}>
    <div style={{position: 'absolute', left: -45, top: -120, width: 1170, height: 2160, transformOrigin: '730px 1060px', transform: `translate(${lerp(0, -140, t)}px,${lerp(0, -170, t)}px) scale(${z * (1 + d / 90000)}) rotate(${lerp(-1.2, 0, t)}deg)`}}>
      <Img src={staticFile('inside/clue/page66.jpg')} style={{width: 1170, height: 2160}} />
      <div style={{position: 'absolute', left: 684, top: 652, width: 96, height: 654 * hl, background: 'rgba(255,214,40,.55)', mixBlendMode: 'multiply', borderRadius: 8}} /></div>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,.75) 100%), linear-gradient(transparent 58%, rgba(0,0,0,.9) 74%)'}} />
    <div style={{position: 'absolute', left: 60, right: 60, top: 1400, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 24}px)`, fontFamily: 'Inter', fontWeight: 800, color: '#fff'}}>
      <div style={{fontSize: 56, lineHeight: 1.15}}>“On <span style={{color: '#FFD84A'}}>one sickle</span>, the flies gathered.”</div>
      <div style={{fontSize: 32, marginTop: 16, opacity: 0.9}}>REAL PAGE · Song Ci’s murder-case book, 1247<br />(later Ming dynasty copy)</div></div>
  </AbsoluteFill>;
};
const Overlays = ({o}: {o: number}) => {
  const n = 5 - Math.floor((o - S.count) / 1000), ph = ((o - S.count) % 1000) / 1000, ring = smoother(prog(o, S.back + 1000, S.back + 1500));
  return <>
    {o < S.china && <div style={{...big, top: 190, fontSize: 70, lineHeight: 1.12, transform: `scale(${1 + 0.12 * Math.exp(-o / 90)})`}}>One of these <span style={{color: '#ff4138'}}>killed a man</span>.<br />The clue is already <span style={{color: '#FFD84A'}}>on screen</span></div>}
    {o >= S.count && o < S.seen && <><div style={{...big, top: 190, fontSize: 84}}>Which <span style={{color: '#ff4138'}}>blade</span>?</div>
      <div style={{...big, top: 1360, fontSize: 230, lineHeight: 1, color: n <= 2 ? '#ff4138' : '#FFD84A', transform: `scale(${1 + 0.45 * Math.exp(-ph * 9)})`, opacity: 1 - 0.35 * ph}}>{Math.max(1, n)}</div></>}
    {o >= S.back && ring > 0 && <div style={{...big, top: 190, fontSize: 66, opacity: ring}}>Did you <span style={{color: '#FFD84A'}}>see them</span> at 0:00?</div>}
  </>;
};

/** audioOnly: sound mix without drawing the shots (fast wav export) */
export const ClueSickleFull = ({audioOnly}: {audioOnly?: boolean}) => {
  const f = useCurrentFrame(), o = (f / 30) * 1000, CA = useMemo(() => chunks(A), []), CB = useMemo(() => chunks(B), []);
  let id: string = 'wide'; KEYS.forEach((k) => { if (o >= S[k]) id = k; });
  const hard = [S.china, S.road, S.hut, S.bring, S.flies, S.page, S.back], fl = hard.reduce((q, t) => Math.max(q, o >= t ? 1 - (o - t) / 120 : 0), 0);
  const heat = (ms: number) => (ms >= S.count && ms < S.flies ? 0.3 : 0);
  return <AbsoluteFill style={{background: '#000'}}>
    {audioOnly ? null : id === 'page' ? <Page o={o} /> : id === 'china' ? <Teaser o={o} /> : <ThreeCanvas width={1080} height={1920} linear={false} shadows gl={{antialias: true}}>
      {['road', 'closer', 'stolen', 'wounds', 'hatred'].includes(id) ? <Road o={o} id={id} /> : id === 'hut' || id === 'shadow' ? <HutInside o={o} shadow={id === 'shadow'} /> : ['asks', 'owner', 'deny', 'look', 'kneel'].includes(id) ? <Owner o={o} /> : <Square o={o} id={id} />}</ThreeCanvas>}
    <AbsoluteFill style={{background: '#fff3d6', opacity: fl * 0.55}} />
    <Overlays o={o} />
    <Captions o={o} C={CA} keyword={/^(killed|clue|real|robbers|belongings|hatred|enemies|loan|proof|killer|sickle|five|same)$/i} />
    {!(o > S.page + 1400 && o < S.back) && <Captions o={o} C={CB} keyword={/^(flies|blood|loan|denies|yours|confesses|1247|real)$/i} />}
    <Sequence from={fr(OFF)}><Audio src={staticFile('inside/vo_clue1v2a.wav')} /></Sequence><Sequence from={fr(OFFB)} durationInFrames={fr(B0[NOWI].at - 120) - fr(OFFB)}><Audio src={staticFile('inside/vo_clue1v2b.wav')} /></Sequence><Sequence from={fr(B0[NOWI].at - 120 + HOLD)}><Audio src={staticFile('inside/vo_clue1v2b.wav')} startFrom={fr(B0[NOWI].at - 120) - fr(OFFB)} /></Sequence>
    <Audio src={staticFile('inside/sfx/drone_dark.wav')} volume={0.2} loop />
    <Audio src={staticFile('music/Investigations.mp3')} volume={(q) => { const ms = (q / 30) * 1000; return heat(ms) ? 0.13 : 0.06; }} />
    {([['wind', 0, S.china, 0.12], ['wind', S.road, S.hut, 0.22], ['wind', S.heat, S.count, 0.14], ['flies', S.count, S.seen, 0.035], ['flies', S.seen, S.flies, 0.15], ['flies', S.flies, S.asks, 0.38], ['flies', S.only, S.kneel, 0.4], ['flies', S.back, CLUE1_MS, 0.12]] as [string, number, number, number][]).map(([n, t0, t1, v], i) =>
      <Sequence key={i} from={fr(t0)} durationInFrames={fr(t1) - fr(t0)}><Audio src={staticFile(`inside/sfx/${n}.wav`)} loop volume={v} /></Sequence>)}
    {([['boom', 0, 0.5], ['paper', S.china, 0.6], ['boom', S.road, 0.45], ['thud', S.hatred, 0.45], ['coins', S.stolen, 0.3], ['whoosh_in', S.hut - 250, 0.3], ['boom', S.shadow, 0.4], ['thud', S.order + 700, 0.4],
      ...Array.from({length: 12}, (_, i) => ['thud', S.bring + 330 + i * 115, 0.2] as [string, number, number]),
      ...[0, 1, 2, 3, 4].flatMap((i) => [['tick', S.count + i * 1000, 0.9], ['boom', S.count + i * 1000, 0.18 + 0.06 * i]] as [string, number, number][]), ['riser', S.seen - 4000, 0.28],
      ['boom', S.flies, 0.65], ['steps', S.owner, 0.4], ['boom', S.deny, 0.4], ['thud', S.kneel + 500, 0.7], ['gasp', S.kneel + 300, 0.3], ['whoosh_in', S.page - 250, 0.35], ['paper', S.page, 0.7], ['scratch', S.page + 1000, 0.25], ['boom', S.back, 0.4]] as [string, number, number][])
      .map(([n, t, v], i) => <Sequence key={`x${i}`} from={Math.max(0, fr(t))} durationInFrames={n === 'steps' ? 40 : n === 'riser' ? 118 : 120}><Audio src={staticFile(`inside/sfx/${n}.wav`)} volume={v} /></Sequence>)}
  </AbsoluteFill>;
};
export const CLUE1_CUTS = S;

