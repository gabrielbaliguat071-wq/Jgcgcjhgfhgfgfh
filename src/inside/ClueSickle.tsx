// "The Clue Is On Screen" #1 look test: 72 sickles on a village square; flies gather on one (Song Ci, 1247). Ends on the real page.
import {ThreeCanvas} from '@remotion/three';
import {useMemo} from 'react';
import {AbsoluteFill, Audio, Img, Sequence, random, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import '../mgFonts';
import {Captions, chunks, fr, loadWords, wordAt} from './kit/overlay';
import {useEnvMap} from './kit/tale';
import {Cam, Env, Post, clamp01, gradientTex, lerp, lerp3, noiseTex, prog, smoother, type V3} from './kit/three';
import raw from './vo_clue_look.words.json';

const OFF = 250;
const W = loadWords(raw as {text: string; startMs: number}[], OFF);
const S = {macro: wordAt(W, 'clue') - 150, page: wordAt(W, 'real') - 350};
export const CLUE_MS = W[W.length - 1].at + 1500;

// ---- sickles -----------------------------------------------------------------------------------------------------------------
const bladeGeo = () => {
  const sh = new THREE.Shape(), out: [number, number][] = [], inn: [number, number][] = [];
  for (let i = 0; i <= 110; i++) { const u = i / 110, a = lerp(-0.15, 2.5, u), w = 0.05 * Math.pow(1 - u, 0.6) * (0.75 + 0.5 * u) + 0.001;
    out.push([0.2 - 0.2 * Math.cos(a), 0.2 * Math.sin(a)]); inn.push([0.2 - (0.2 - w) * Math.cos(a), (0.2 - w) * Math.sin(a)]); }
  sh.moveTo(...out[0]); out.slice(1).forEach((p) => sh.lineTo(...p)); inn.reverse().forEach((p) => sh.lineTo(...p)); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, {depth: 0.003, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.004, bevelSegments: 2, curveSegments: 8});
  g.rotateX(-Math.PI / 2); return g;
};
export const useSickle = (env: THREE.Texture) => useMemo(() => ({
  blade: bladeGeo(), handle: (() => { const g = new THREE.CylinderGeometry(0.014, 0.018, 0.3, 14, 6); const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) + 0.006 * Math.sin(p.getY(i) * 14)); g.rotateX(Math.PI / 2); g.translate(0.03, 0.008, 0.15); g.computeVertexNormals(); return g; })(),
  steel: [0, 1, 2].map((i) => new THREE.MeshStandardMaterial({color: ['#7c8286', '#6a625a', '#747a7c'][i], metalness: 0.75, roughness: 0.42, roughnessMap: noiseTex('steel', 512, 14, [5, 5]),
    envMap: env, envMapIntensity: 0.75})),
  wood: ['#6b4526', '#543519', '#7d5733'].map((c) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, bumpMap: noiseTex('grain', 256, 8, [1, 9]), bumpScale: 1.2})),
  ring: new THREE.MeshStandardMaterial({color: '#3a3733', metalness: 0.7, roughness: 0.5, envMap: env}),
}), [env]);
export const COLS = 9, ROWS = 8, HOT = {c: 5, r: 5};
const spot = (c: number, r: number) => ({x: (c - 4) * 0.52 + (random(`x${c}-${r}`) - 0.5) * 0.09, z: -2.1 + r * 0.62 + (random(`z${c}-${r}`) - 0.5) * 0.1, a: (random(`a${c}-${r}`) - 0.5) * 0.7});
export const hot = spot(HOT.c, HOT.r);
/** a point on the blade's flat face, sickle-local; u along the blade */
export const onBlade = (u: number): V3 => { const a = lerp(-0.15, 2.5, u), R = 0.18; return [0.2 - R * Math.cos(a), 0.006, -R * Math.sin(a)]; };
export const toWorld = ([x, y, z]: V3): V3 => { const c = Math.cos(hot.a), s = Math.sin(hot.a); return [hot.x + x * c + z * s, y + 0.012, hot.z - x * s + z * c]; };

export const Sickles = ({env, fall}: {env: THREE.Texture; fall?: number}) => {
  const m = useSickle(env);
  return <>{Array.from({length: COLS * ROWS}, (_, i) => { const c = i % COLS, r = Math.floor(i / COLS), p = spot(c, r), k = Math.floor(random(`k${i}`) * 3);
    const q = fall === undefined ? 1 : clamp01((fall - (r * 150 + random(`fl${i}`) * 420)) / 260), up = 1.5 * (1 - q * q); if (q <= 0) return null;
    return <group key={i} position={[p.x, 0.012 + up, p.z]} rotation={[up * 2.2, p.a + up * 1.5, up]}>
      <mesh geometry={m.blade} material={m.steel[k]} castShadow receiveShadow />
      <mesh geometry={m.handle} material={m.wood[k]} castShadow receiveShadow />
      <mesh material={m.ring} position={[0.03, 0.008, 0.012]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.0185, 0.0185, 0.022, 14]} /></mesh>
    </group>; })}</>;
};

// ---- flies -------------------------------------------------------------------------------------------------------------------
const useFly = (env: THREE.Texture) => useMemo(() => {
  const wing = new THREE.Shape(); wing.moveTo(0, 0); wing.bezierCurveTo(0.25, 0.35, 0.95, 0.42, 1.15, 0.12); wing.bezierCurveTo(1.15, -0.12, 0.5, -0.16, 0, 0);
  const wg = new THREE.ShapeGeometry(wing, 20); wg.rotateX(-Math.PI / 2);
  return {wg, body: new THREE.MeshPhysicalMaterial({color: '#0b3d25', metalness: 0.8, roughness: 0.3, envMap: env, envMapIntensity: 0.8, bumpMap: noiseTex('fly', 256, 30, [2, 2]), bumpScale: 0.5}),
    thx: new THREE.MeshPhysicalMaterial({color: '#0c2c2b', metalness: 0.7, roughness: 0.38, envMap: env, envMapIntensity: 0.7, bumpMap: noiseTex('fly', 256, 30, [2, 2]), bumpScale: 0.8}),
    eye: new THREE.MeshPhysicalMaterial({color: '#4a0d0a', roughness: 0.3, clearcoat: 1, bumpMap: noiseTex('eye', 256, 60, [2, 2]), bumpScale: 0.6}), dark: new THREE.MeshStandardMaterial({color: '#0e0d0c', roughness: 0.55}),
    wing: new THREE.MeshStandardMaterial({color: '#8f9a9e', transparent: true, opacity: 0.3, roughness: 0.15, side: THREE.DoubleSide, depthWrite: false, envMap: env})};
}, [env]);
/** unit fly ≈ 2 long, facing +z, feet at y = 0 */
const Fly = ({f, o, p, yaw, s, flying, seed}: {f: ReturnType<typeof useFly>; o: number; p: V3; yaw: number; s: number; flying: number; seed: number}) => {
  const rub = Math.sin(o / 38 + seed * 3) * (Math.sin(o / 420 + seed) > 0.2 ? 1 : 0), beat = Math.sin(o * 1.7 + seed) * 0.8;
  return <group position={p} rotation={[flying * -0.25, yaw, 0]} scale={s}>
    <mesh material={f.body} position={[0, 0.36, -0.52]} rotation={[0.12, 0, 0]} scale={[0.36, 0.31, 0.56]} castShadow><sphereGeometry args={[1, 28, 20]} /></mesh>
    <mesh material={f.thx} position={[0, 0.44, 0.2]} scale={[0.34, 0.33, 0.4]} castShadow><sphereGeometry args={[1, 28, 20]} /></mesh>
    <mesh material={f.dark} position={[0, 0.4, 0.68]} scale={[0.25, 0.22, 0.17]}><sphereGeometry args={[1, 20, 14]} /></mesh>
    {[-1, 1].map((k) => <group key={k}>
      <mesh material={f.eye} position={[k * 0.19, 0.45, 0.69]} scale={[0.15, 0.2, 0.17]}><sphereGeometry args={[1, 24, 18]} /></mesh>
      <mesh material={f.dark} position={[k * 0.06, 0.4, 0.87]} rotation={[0.5, 0, 0]}><cylinderGeometry args={[0.012, 0.02, 0.12, 6]} /></mesh>
      <group position={[k * 0.14, 0.68, 0.12]} rotation={[0, k > 0 ? 1.05 : Math.PI - 1.05, flying ? k * beat : 0]}><mesh geometry={f.wg} material={f.wing} scale={[1.15, 1, k > 0 ? 1 : -1]} rotation={[k * 0.12, 0, 0]} /></group>
      {[0.42, 0.16, -0.12].map((z, i) => { const fr0 = i === 0 && !flying, sp = [0.35, 0.05, -0.45][i], kx = k * (0.42 + 0.07 * i), fx = fr0 && rub ? k * (0.07 + 0.04 * rub) : k * (0.62 + 0.09 * i), fz = fr0 && rub ? 0.98 : z + sp, fy = fr0 && rub ? 0.2 : flying ? 0.02 : 0;
        const seg = (a: V3, b: V3, r: number, key: string) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length();
          return <mesh key={key} material={f.dark} position={A.clone().addScaledVector(d, 0.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())}><cylinderGeometry args={[r * 0.7, r, L, 6]} /></mesh>; };
        const knee: V3 = [kx, 0.5, z + sp * 0.4];
        return <group key={i}>{seg([k * 0.2, 0.3, z], knee, 0.034, 'a')}{seg(knee, [fx, fy, fz], 0.024, 'b')}</group>; })}
    </group>)}
  </group>;
};
const FLIES = Array.from({length: 11}, (_, i) => ({u: [0.3, 0.44, 0.56, 0.16, 0.67, 0.38, 0.5, 0.24, 0.6, 0.78, 0.1][i], land: i < 4 ? -1 : 700 + i * 520 - 2000 * (i % 2), yaw: random(`fy${i}`) * 6.28, side: (random(`fs${i}`) - 0.5) * 0.022}));
export const Flies = ({o, env, s, n = 11}: {o: number; env: THREE.Texture; s: number; n?: number}) => {
  const f = useFly(env);
  return <>{FLIES.slice(0, n).map((q, i) => {
    const b = onBlade(q.u + 0.012 * Math.sin(o / 900 + i * 2)), t = toWorld([b[0] + q.side, b[1], b[2] + q.side * 0.5]), k = smoother(clamp01((o - q.land + 900) / 900)), a = o / 190 + i * 1.9, R = (1 - k) * (0.16 + 0.06 * (i % 3));
    const fly = k < 1;
    return <Fly key={i} f={f} o={o} seed={i} s={s} flying={fly ? 1 : 0} yaw={fly ? -a : q.yaw + 0.25 * Math.sin(o / 700 + i) + (Math.floor(o / 640 + i * 0.37) % 3) * 0.35}
      p={[t[0] + Math.cos(a) * R, t[1] + (1 - k) * (0.12 + 0.05 * Math.sin(a * 1.3)), t[2] + Math.sin(a) * R]} />;
  })}</>;
};

// ---- people and place -------------------------------------------------------------------------------------------------------------
export type Pose = {rot?: number; lean?: number; armR?: V3; armL?: V3; walk?: number; hatOff?: boolean; bun?: boolean; tilt?: number; face?: boolean; color?: string};
const Face = ({beard}: {beard?: boolean}) => <group position={[0, 1.62, 0]}>
  {[-1, 1].map((k) => <group key={k}><mesh position={[k * 0.036, 0.018, 0.1]} scale={[0.016, 0.0075, 0.01]}><sphereGeometry args={[1, 14, 10]} /><meshStandardMaterial color="#17100c" roughness={0.2} /></mesh>
    <mesh position={[k * 0.037, 0.044, 0.1]} rotation={[0, 0, k * -0.2]}><boxGeometry args={[0.046, 0.009, 0.014]} /><meshStandardMaterial color="#15100d" /></mesh></group>)}
  <mesh position={[0, -0.012, 0.112]} rotation={[-0.25, 0, 0]} scale={[0.016, 0.036, 0.022]}><sphereGeometry args={[1, 14, 10]} /><meshStandardMaterial color="#8a5a3c" roughness={0.7} /></mesh>
  <mesh position={[0, -0.063, 0.096]} scale={[0.026, 0.005, 0.008]}><sphereGeometry args={[1, 12, 8]} /><meshStandardMaterial color="#4a2018" /></mesh>
  {beard && <><mesh position={[0, -0.17, 0.085]} rotation={[Math.PI - 0.15, 0, 0]} scale={[1, 1, 0.5]}><coneGeometry args={[0.032, 0.19, 14]} /><meshStandardMaterial color="#1a1613" roughness={1} /></mesh>
    {[-1, 1].map((k) => <mesh key={k} position={[k * 0.026, -0.052, 0.104]} rotation={[0, 0, k * -0.45]}><boxGeometry args={[0.042, 0.009, 0.01]} /><meshStandardMaterial color="#1a1613" /></mesh>)}</>}
</group>;
export const Villager = ({p, h, i, o, official, pose = {}}: {p: V3; h: number; i: number; o: number; official?: boolean; pose?: Pose}) => {
  const m = useMemo(() => {
    const robe = new THREE.LatheGeometry([[0.3, 0], [0.29, 0.15], [0.25, 0.5], [0.2, 0.92], [0.22, 1.1], [0.235, 1.28], [0.2, 1.42], [0.07, 1.5]].map(([x, y]) => new THREE.Vector2(x, y)), 28);
    const pos = robe.attributes.position; for (let j = 0; j < pos.count; j++) { const x = pos.getX(j), z = pos.getZ(j), y = pos.getY(j), a = Math.atan2(z, x), w = 1 + 0.07 * Math.sin(a * 7 + i) * clamp01(1.1 - y); pos.setX(j, x * w); pos.setZ(j, z * w * 0.72); } robe.computeVertexNormals();
    const c = pose.color ?? (official ? '#5a1512' : ['#4a4a44', '#5a4c38', '#3b4652', '#665a46', '#40382c'][i % 5]);
    return {robe, cloth: new THREE.MeshStandardMaterial({color: c, roughness: 0.95, bumpMap: noiseTex('cloth', 512, 60, [4, 6]), bumpScale: 1}), belt: new THREE.MeshStandardMaterial({color: '#1c1712', roughness: 0.8}),
      straw: new THREE.MeshStandardMaterial({color: '#b08d4f', roughness: 0.9, bumpMap: noiseTex('straw', 512, 16, [14, 2]), bumpScale: 3, side: THREE.DoubleSide}), skin: new THREE.MeshStandardMaterial({color: '#8a5a3c', roughness: 0.7}), black: new THREE.MeshStandardMaterial({color: '#0d0c0c', roughness: 0.6})};
  }, [i, official, pose.color]);
  const sway = Math.sin(o / 1100 + i * 1.7) * 0.012;
  return <group position={p} rotation={[pose.lean ?? 0, pose.rot ?? (official ? Math.PI : 0) + (random(`v${i}`) - 0.5) * 0.4, sway + 0.03 * Math.sin((pose.walk ?? 0) * 6.28)]} scale={h}>
    <mesh geometry={m.robe} material={m.cloth} castShadow />
    <mesh material={m.belt} position={[0, 0.96, 0]} scale={[1, 1, 0.72]}><cylinderGeometry args={[0.212, 0.212, 0.07, 28]} /></mesh>
    {[-1, 1].map((k) => <group key={k} position={[k * 0.21, 1.36, 0.01]} rotation={(k > 0 ? pose.armL : pose.armR) ?? [-0.35 + 0.4 * k * Math.sin((pose.walk ?? 0) * 6.28), 0, k * 0.16]}><mesh material={m.cloth} position={[0, -0.27, 0]} castShadow><cylinderGeometry args={[0.07, 0.115, 0.56, 16]} /></mesh>
      <mesh material={m.skin} position={[0, -0.58, 0]}><sphereGeometry args={[0.042, 12, 10]} /></mesh></group>)}
    <mesh material={m.skin} position={[0, 1.62, 0.01]} scale={[0.095, 0.125, 0.105]}><sphereGeometry args={[1, 24, 18]} /></mesh>
    {pose.face && <Face beard={official} />}
    {pose.bun ? <><mesh material={m.black} position={[0, 1.66, -0.025]} scale={[0.106, 0.115, 0.105]}><sphereGeometry args={[1, 24, 18]} /></mesh><mesh material={m.black} position={[0, 1.79, -0.04]}><sphereGeometry args={[0.05, 18, 14]} /></mesh></>
      : pose.hatOff ? <><mesh material={m.black} position={[0, 1.665, -0.02]} scale={[0.1, 0.1, 0.1]}><sphereGeometry args={[1, 24, 18]} /></mesh><mesh material={m.black} position={[0, 1.78, -0.02]}><sphereGeometry args={[0.032, 14, 10]} /></mesh></>
      : official ? <><mesh material={m.black} position={[0, 1.74, -0.01]}><cylinderGeometry args={[0.1, 0.108, 0.13, 24]} /></mesh><mesh material={m.black} position={[0, 1.72, -0.06]}><boxGeometry args={[0.72, 0.035, 0.012]} /></mesh></>
      : <mesh material={m.straw} position={[0, 1.7, 0.05]} rotation={[pose.tilt ?? 0.38, 0, 0]} castShadow><coneGeometry args={[0.34, 0.22, 36, 1, true]} /></mesh>}
  </group>;
};
export const Hut = ({p, r, s}: {p: V3; r: number; s: number}) => {
  const m = useMemo(() => ({mud: new THREE.MeshStandardMaterial({color: '#8a6a48', roughness: 1, bumpMap: noiseTex('mud', 512, 12, [2, 2]), bumpScale: 3}), th: new THREE.MeshStandardMaterial({color: '#6b5430', roughness: 1, bumpMap: noiseTex('thatch', 512, 40, [3, 1]), bumpScale: 5}), d: new THREE.MeshBasicMaterial({color: '#0c0907'})}), []);
  return <group position={p} rotation={[0, r, 0]} scale={s}><mesh material={m.mud} position={[0, 0.9, 0]}><boxGeometry args={[3.4, 1.8, 2.2]} /></mesh>
    <mesh material={m.th} position={[0, 2.35, 0]} rotation={[0, Math.PI / 4, 0]} scale={[1.5, 1, 1.15]}><coneGeometry args={[2, 1.4, 4]} /></mesh><mesh material={m.d} position={[0.3, 0.65, 1.11]}><planeGeometry args={[0.7, 1.3]} /></mesh></group>;
};
export const dirtTex = () => { const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d')!; x.fillStyle = '#cdb594'; x.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2600; i++) { const q = random(`q${i}`), rr = i < 160 ? 40 + 90 * q : 1 + 5 * q; x.fillStyle = random(`w${i}`) > 0.5 ? `rgba(92,68,42,${i < 160 ? 0.07 : 0.3})` : `rgba(255,236,200,${i < 160 ? 0.07 : 0.28})`;
    x.beginPath(); x.ellipse(random(`ex${i}`) * 1024, random(`ey${i}`) * 1024, rr, rr * (0.4 + 0.5 * q), q * 6, 0, 7); x.fill(); }
  x.strokeStyle = 'rgba(214,186,120,.7)'; for (let i = 0; i < 90; i++) { const a = random(`sa${i}`) * 6.28, X = random(`sx2${i}`) * 1024, Y = random(`sy2${i}`) * 1024; x.lineWidth = 1.4; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + Math.cos(a) * 34, Y + Math.sin(a) * 34); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 24); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export const World = ({env, o, fall, skip, official = true, crowd = true, sickles = true}: {env: THREE.Texture; o: number; fall?: number; skip?: number; official?: boolean; crowd?: boolean; sickles?: boolean}) => {
  const g = useMemo(() => ({dirt: new THREE.MeshStandardMaterial({color: '#a89377', roughness: 1, map: dirtTex(), bumpMap: noiseTex('dirt', 512, 30, [26, 26]), bumpScale: 9}),
    hill: new THREE.MeshBasicMaterial({color: '#a88a63'}), bg: gradientTex('#6f9cc0', '#f7dca6'), st: new THREE.MeshStandardMaterial({color: '#7d6a50', roughness: 1})}), []);
  return <>
    <Env bg={g.bg} fog={['#ecca92', 5.5, 34]} />
    <hemisphereLight args={['#ffe6bd', '#7a5530', 0.75]} />
    <directionalLight position={[-5, 6.5, -3.5]} intensity={3.6} color="#ffe2ad" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={6} shadow-camera-bottom={-6} />
    <directionalLight position={[3, 3, 6]} intensity={0.55} color="#ffd9a8" />
    <mesh material={g.dirt} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[60, 60]} /></mesh>
    {Array.from({length: 150}, (_, i) => { const s = 0.004 + random(`ss${i}`) * 0.011; return <mesh key={i} material={g.st} castShadow position={[(random(`sx${i}`) - 0.5) * 6, s * 0.4, 3.2 - random(`sz${i}`) * 6]} rotation={[i, i * 2, 0]} scale={[s, s * 0.7, s]}><icosahedronGeometry args={[1, 0]} /></mesh>; })}
    {sickles && <Sickles env={env} fall={fall} />}
    {crowd && Array.from({length: 15}, (_, i) => i !== skip && <Villager key={i} i={i} o={o} h={0.94 + random(`h${i}`) * 0.12} p={[(i - 7) * 0.56 + (random(`vx${i}`) - 0.5) * 0.2, 0, -3.3 - (i % 2) * 0.62 - random(`vz${i}`) * 0.25]} />)}
    {official && <Villager i={40} o={o} h={1.04} official p={[-0.35, 0, -2.75]} />}
    <Hut p={[-5.2, 0, -9]} r={0.5} s={1.1} /><Hut p={[4.8, 0, -10]} r={-0.45} s={1.2} /><Hut p={[0.4, 0, -14]} r={0.1} s={1.1} />
    {[[-13, 2.6, 12], [3, 3.6, 15], [18, 2.8, 12]].map(([x, y, w], i) => <mesh key={i} material={g.hill} position={[x, 0, -32]} scale={[w, y, 1]}><circleGeometry args={[1, 48]} /></mesh>)}
    {Array.from({length: 40}, (_, i) => <mesh key={`d${i}`} position={[(random(`dx${i}`) - 0.5) * 4 + Math.sin(o / 1700 + i) * 0.2, 0.05 + ((random(`dy${i}`) * 1.6 + o / 9000) % 1.6), 2.6 - random(`dz${i}`) * 4]} scale={0.0028 + random(`dd${i}`) * 0.003}><sphereGeometry args={[1, 6, 5]} /><meshBasicMaterial color={[1.8, 1.5, 1]} transparent opacity={0.5} /></mesh>)}
  </>;
};

const Shots = ({o}: {o: number}) => {
  const env = useEnvMap(), c = toWorld(onBlade(0.42));
  if (o < S.macro) { const t = smoother(prog(o, -400, S.macro + 300)); const f: V3 = [hot.x, 0.1, lerp(-0.6, hot.z, t)];
    return <><World env={env} o={o} /><Flies o={o} env={env} s={0.019} /><Cam p={lerp3([0.0, 1.5, 4.5], [0.4, 0.95, 3.0], t)} l={lerp3([0, 0.62, -1.2], [0.5, 0.74, -0.6], t)} fov={48} /><Post focus={f} bokeh={1.6} bloom={0.35} /></>; }
  const t = smoother(prog(o, S.macro - 300, S.page + 300));
  return <><World env={env} o={o} /><Flies o={o} env={env} s={0.0125} />
    <Cam p={[c[0] + lerp(0.12, 0.05, t), lerp(0.2, 0.062, t), c[2] + lerp(0.3, 0.135, t)]} l={[c[0] + 0.01, 0.022, c[2] - 0.01]} fov={38} near={0.005} /><Post focus={[c[0], 0.02, c[2]]} bokeh={3.5} bloom={0} /></>;
};

// ---- the real page (scan, public domain) -------------------------------------------------------------------------------------------
const Page = ({o}: {o: number}) => {
  const d = o - S.page, t = smoother(prog(d, 0, 1700)), z = lerp(1.0, 1.62, t), hl = clamp01((d - 1050) / 600), k = clamp01((d - 1500) / 200);
  return <AbsoluteFill style={{background: '#14100b'}}>
    <div style={{position: 'absolute', left: -45, top: -120, width: 1170, height: 2160, transformOrigin: '730px 1060px', transform: `translate(${lerp(0, -140, t)}px,${lerp(0, -170, t)}px) scale(${z}) rotate(${lerp(-1.2, 0, t)}deg)`}}>
      <Img src={staticFile('inside/clue/page66.jpg')} style={{width: 1170, height: 2160}} />
      <div style={{position: 'absolute', left: 684, top: 652, width: 96, height: 654 * hl, background: 'rgba(255,214,40,.55)', mixBlendMode: 'multiply', borderRadius: 8}} />
    </div>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,.75) 100%), linear-gradient(transparent 62%, rgba(0,0,0,.88) 78%)'}} />
    <div style={{position: 'absolute', left: 60, right: 60, top: 1420, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 24}px)`, fontFamily: 'Inter', fontWeight: 800, color: '#fff'}}>
      <div style={{fontSize: 62, lineHeight: 1.15, textShadow: '0 4px 18px #000'}}>“On <span style={{color: '#FFD84A'}}>one sickle</span>, the flies gathered.”</div>
      <div style={{fontSize: 33, marginTop: 18, opacity: 0.9, textShadow: '0 3px 12px #000'}}>REAL PAGE · Song Ci’s murder-case book, 1247<br />(later Ming dynasty copy)</div>
    </div>
  </AbsoluteFill>;
};
const Hook = ({o}: {o: number}) => {
  if (o >= S.macro) return null;
  const k = 1 + 0.12 * Math.exp(-o / 90);
  return <div style={{position: 'absolute', left: 30, right: 30, top: 190, textAlign: 'center', transform: `scale(${k})`, fontFamily: 'Inter', fontWeight: 800, fontSize: 70, lineHeight: 1.12, color: '#fff', textShadow: '0 5px 22px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.8)'}}>
    One of these <span style={{color: '#ff4138'}}>killed a man</span>.<br />The clue is already <span style={{color: '#FFD84A'}}>on screen</span></div>;
};

export const ClueSickle = () => {
  const f = useCurrentFrame(), o = (f / 30) * 1000, C = useMemo(() => chunks(W), []);
  const fl = [S.macro, S.page].reduce((a, t) => Math.max(a, o >= t ? 1 - (o - t) / 130 : 0), 0);
  return <AbsoluteFill style={{background: '#000'}}>
    {o < S.page ? <ThreeCanvas width={1080} height={1920} linear={false} shadows gl={{antialias: true}}><Shots o={o} /></ThreeCanvas> : <Page o={o} />}
    <AbsoluteFill style={{background: '#fff3d6', opacity: fl * 0.7}} />
    <Hook o={o} />
    {o < S.page + 1200 && <Captions o={o} C={C} keyword={/^(blades|killed|confessed|clue|screen|real)$/i} />}
    <Sequence from={fr(OFF)}><Audio src={staticFile('inside/vo_clue_look.wav')} /></Sequence>
    <Audio src={staticFile('inside/sfx/drone_dark.wav')} volume={0.22} loop />
    <Sequence durationInFrames={fr(S.page)}><Audio src={staticFile('inside/sfx/flies.wav')} loop volume={(q) => (q >= fr(S.macro) ? 0.4 : 0.1)} /></Sequence>
    {([['boom', 0, 0.5], ['boom', S.macro, 0.6], ['whoosh_in', S.page - 250, 0.4], ['paper', S.page, 0.7], ['scratch', S.page + 1050, 0.25]] as [string, number, number][]).map(([n, t, v], i) => <Sequence key={i} from={fr(t)}><Audio src={staticFile(`inside/sfx/${n}.wav`)} volume={v} /></Sequence>)}
  </AbsoluteFill>;
};
