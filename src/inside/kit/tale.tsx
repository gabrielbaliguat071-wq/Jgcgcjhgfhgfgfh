// Dark-fairytale kit: moonlit stairs + castle, glass/gold slipper (with blood), hazel tree that grows, doves, crows,
// stepsister silhouettes, candle hall, film grain. All procedural (ours).
import {useThree} from '@react-three/fiber';
import {useMemo} from 'react';
import {AbsoluteFill, random} from 'remotion';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {clamp01, lerp, noiseTex, type V3} from './three';

export const useEnvMap = () => {
  const {gl} = useThree();
  return useMemo(() => { const p = new THREE.PMREMGenerator(gl); const t = p.fromScene(new RoomEnvironment(), 0.04).texture; p.dispose(); return t; }, [gl]);
};
export const stoneMat = () => new THREE.MeshStandardMaterial({color: '#3c4252', roughness: 0.9, bumpMap: noiseTex('stone', 512, 10, [2, 2]), bumpScale: 0.03});
const bloodMat = () => new THREE.MeshPhysicalMaterial({color: '#6a0008', roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.05, emissive: '#2a0002', emissiveIntensity: 0.6});

const slipperGeo = () => {
  const sh = new THREE.Shape();
  sh.moveTo(0.16, 0.0); sh.bezierCurveTo(0.2, 0.0, 0.2, 0.05, 0.15, 0.065);
  sh.bezierCurveTo(0.08, 0.085, 0.02, 0.09, -0.04, 0.1);
  sh.lineTo(-0.1, 0.13); sh.bezierCurveTo(-0.14, 0.17, -0.17, 0.17, -0.17, 0.14);
  sh.lineTo(-0.165, 0.1); sh.lineTo(-0.155, 0.0); sh.lineTo(-0.145, -0.0);
  sh.lineTo(-0.13, 0.085); sh.bezierCurveTo(-0.06, 0.06, 0.0, 0.01, 0.06, 0.0);
  sh.lineTo(0.16, 0.0);
  const g = new THREE.ExtrudeGeometry(sh, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.014, bevelSegments: 6, curveSegments: 32});
  g.translate(0, 0, -0.025);
  return g;
};
/** gold < 0.5 → glass, ≥ 0.5 → gold. blood 0..1 fills the opening, drips down the side, pools on the floor. */
export const Slipper = ({position, rotY = 0, env, gold = 0, blood = 0, o = 0}: {position: V3; rotY?: number; env: THREE.Texture; gold?: number; blood?: number; o?: number}) => {
  const m = useMemo(() => ({
    geo: slipperGeo(),
    glass: new THREE.MeshPhysicalMaterial({color: '#bfe2ff', roughness: 0, transmission: 1, attenuationColor: new THREE.Color('#7fc4ff'), attenuationDistance: 0.4, emissive: new THREE.Color('#1d4a7a'),
      emissiveIntensity: 0.25, thickness: 0.3, ior: 1.52, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.6, iridescence: 0.6, iridescenceIOR: 1.3, envMap: env}),
    gold: new THREE.MeshPhysicalMaterial({color: '#e2b04a', metalness: 0.85, roughness: 0.16, clearcoat: 0.6, envMap: env, envMapIntensity: 1.5, emissive: '#3a2000', emissiveIntensity: 0.25}),
    hole: new THREE.MeshBasicMaterial({color: '#0b0a10', transparent: true, opacity: 0.8}),
    blood: bloodMat(),
  }), [env]);
  const b = clamp01(blood);
  return <group position={position} rotation={[0, rotY, 0]} scale={1.15}>
    <mesh geometry={m.geo} material={gold >= 0.5 ? m.gold : m.glass} />
    <mesh material={m.hole} position={[-0.075, 0.118, 0]} rotation={[-Math.PI / 2, 0, -0.35]} scale={[0.07, 0.028, 1]}><circleGeometry args={[1, 32]} /></mesh>
    {b > 0 && <>
      <mesh material={m.blood} position={[-0.075, 0.12, 0]} rotation={[-Math.PI / 2, 0, -0.35]} scale={[0.066 * Math.min(1, b * 2), 0.026 * Math.min(1, b * 2), 1]}><circleGeometry args={[1, 32]} /></mesh>
      {[[-0.05, 0.03], [-0.1, 0.0], [-0.02, 0.05]].map(([x, d], i) => { const L = clamp01(b * 1.6 - 0.3 - d * 4) * 0.09; const z = 0.048;
        return L > 0.002 && <group key={i}><mesh material={m.blood} position={[x, 0.115 - L / 2, z]}><cylinderGeometry args={[0.006, 0.004, L, 8]} /></mesh>
          <mesh material={m.blood} position={[x, 0.115 - L, z]}><sphereGeometry args={[0.008, 10, 8]} /></mesh></group>; })}
      <mesh material={m.blood} position={[-0.02, 0.002, 0.03]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 0.75 + 0.05 * Math.sin(o / 400), 1]}><circleGeometry args={[0.2 * clamp01(b * 1.4 - 0.4), 40]} /></mesh>
    </>}
  </group>;
};

const birdGeo = () => { const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.5, -1.2, 0.2, -0.1, -0.15, 0, -0.3, 0, 0, 0.5, 1.2, 0.2, -0.1, 0.15, 0, -0.3], 3)); g.computeVertexNormals(); return g; };
export const Crows = ({o, n, center, spread, seed, size = 0.35}: {o: number; n: number; center: V3; spread: V3; seed: string; size?: number}) => {
  const {geo, mat} = useMemo(() => ({geo: birdGeo(), mat: new THREE.MeshBasicMaterial({color: '#07070b', side: THREE.DoubleSide})}), []);
  return <>{Array.from({length: n}, (_, i) => {
    const r = spread[0] * (0.4 + random(`${seed}r${i}`) * 0.6), a = random(`${seed}p${i}`) * 6.28 + o / (1400 + 500 * random(`${seed}s${i}`)), fl = Math.sin(o / 75 + i * 1.9);
    return <group key={i} position={[center[0] + Math.cos(a) * r, center[1] + (random(`${seed}y${i}`) - 0.5) * spread[1] + 0.2 * fl, center[2] + Math.sin(a) * r * (spread[2] / spread[0])]} rotation={[0, -a, 0]}>
      <mesh geometry={geo} material={mat} scale={[size, size * (0.3 + 0.9 * Math.abs(fl)), size]} rotation={[0, 0, 0.3 * fl]} /></group>;
  })}</>;
};
/** white doves circling a point; dive 0..1 sends them at `target` (the camera) */
export const Doves = ({o, n = 8, center = [0, 5.3, 0], r = [1.4, 3.8], size = 0.2, seed = 'd', dive = 0, target = [0, 0, 0]}: {o: number; n?: number; center?: V3; r?: [number, number]; size?: number; seed?: string; dive?: number; target?: V3}) => {
  const {geo, mat} = useMemo(() => ({geo: birdGeo(), mat: new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.6, 1.7), side: THREE.DoubleSide, toneMapped: false})}), []);
  return <>{Array.from({length: n}, (_, i) => {
    const a = random(`${seed}${i}`) * 6.28 + o / (1600 + 400 * random(`${seed}s${i}`)), rr = r[0] + random(`${seed}r${i}`) * (r[1] - r[0]), fl = Math.sin(o / (dive > 0 ? 40 : 70) + i * 2.1);
    const p: V3 = [center[0] + Math.cos(a) * rr, center[1] + (random(`${seed}y${i}`) - 0.5) * 2.2 + 0.15 * fl, center[2] + Math.sin(a) * rr * 0.6];
    const k = clamp01(dive * (1.1 + random(`${seed}k${i}`) * 0.5) - random(`${seed}k${i}`) * 0.3), q: V3 = [lerp(p[0], target[0] + (random(`${seed}tx${i}`) - 0.5) * 0.6, k), lerp(p[1], target[1] + (random(`${seed}ty${i}`) - 0.5) * 0.6, k), lerp(p[2], target[2], k)];
    const yaw = k > 0 ? Math.atan2(target[0] - p[0], target[2] - p[2]) : -a;
    return <group key={i} position={q} rotation={[k > 0 ? -0.2 : 0, yaw, 0]}><mesh geometry={geo} material={mat} scale={[size, size * (0.3 + 0.9 * Math.abs(fl)), size]} /></group>;
  })}</>;
};
/** a single perched dove, close-up; bob 0..1 = calling */
export const PerchedDove = ({position, o, bob = 0, rotY = 0}: {position: V3; o: number; bob?: number; rotY?: number}) => {
  const m = useMemo(() => ({w: new THREE.MeshStandardMaterial({color: '#eeeeee', roughness: 0.85, emissive: '#30343c', emissiveIntensity: 0.4}),
    k: new THREE.MeshStandardMaterial({color: '#050505', roughness: 0.2}), b: new THREE.MeshStandardMaterial({color: '#c9a9a0', roughness: 0.5})}), []);
  const head = 0.25 * bob * Math.abs(Math.sin(o / 110)), tilt = 0.25 * Math.sin(o / 900);
  return <group position={position} rotation={[0, rotY, 0]}>
    <mesh material={m.w} scale={[0.11, 0.1, 0.18]} rotation={[-0.35, 0, 0]}><sphereGeometry args={[1, 32, 24]} /></mesh>
    <mesh material={m.w} position={[0, -0.02, -0.2]} rotation={[-0.5, 0, 0]} scale={[0.07, 0.015, 0.12]}><sphereGeometry args={[1, 16, 12]} /></mesh>
    {[1, -1].map((s) => <mesh key={s} material={m.w} position={[0.085 * s, 0.01, -0.03]} rotation={[-0.35, 0.1 * s, 0.25 * s]} scale={[0.03, 0.08, 0.17]}><sphereGeometry args={[1, 16, 12]} /></mesh>)}
    <group position={[0, 0.1, 0.13]} rotation={[-head, tilt, 0]}>
      <mesh material={m.w} scale={0.07}><sphereGeometry args={[1, 24, 18]} /></mesh>
      <mesh material={m.b} position={[0, -0.005, 0.08]} rotation={[Math.PI / 2, 0, 0]}><coneGeometry args={[0.014, 0.05, 12]} /></mesh>
      {[1, -1].map((s) => <mesh key={s} material={m.k} position={[0.05 * s, 0.015, 0.035]}><sphereGeometry args={[0.012, 12, 8]} /></mesh>)}
    </group>
    {[1, -1].map((s) => <mesh key={s} material={m.b} position={[0.03 * s, -0.11, 0.02]}><cylinderGeometry args={[0.005, 0.005, 0.06, 6]} /></mesh>)}
  </group>;
};
export const Castle = ({z = -40}: {z?: number}) => {
  const {dark, win} = useMemo(() => ({dark: new THREE.MeshStandardMaterial({color: '#0d1020', roughness: 1}), win: new THREE.MeshBasicMaterial({color: '#ffb35a'})}), []);
  const towers: [number, number, number][] = [[-9, 14, 1.6], [-4, 20, 2], [1, 26, 2.4], [6, 18, 1.8], [11, 12, 1.4]];
  return <group position={[0, -2, z]}>
    <mesh material={dark} position={[0, 4, 0]}><boxGeometry args={[26, 8, 4]} /></mesh>
    {towers.map(([x, h, r], i) => <group key={i} position={[x, 0, 0.5]}>
      <mesh material={dark} position={[0, h / 2, 0]}><cylinderGeometry args={[r, r * 1.1, h, 16]} /></mesh>
      <mesh material={dark} position={[0, h + r * 1.4, 0]}><coneGeometry args={[r * 1.3, r * 2.8, 16]} /></mesh>
      {[0.45, 0.7].map((k, j) => <mesh key={j} material={win} position={[0, h * k, r + 0.01]}><planeGeometry args={[0.35, 0.7]} /></mesh>)}
    </group>)}
    {Array.from({length: 9}, (_, i) => <mesh key={i} material={win} position={[-11 + i * 2.7, 3 + (i % 2), 2.01]}><planeGeometry args={[0.4, 0.8]} /></mesh>)}
  </group>;
};
export const Moon = ({p, r = 3}: {p: V3; r?: number}) => <mesh position={p}><sphereGeometry args={[r, 48, 32]} /><meshBasicMaterial color={[2.2, 2.3, 2.6]} toneMapped={false} fog={false} /></mesh>;
export const FogCards = ({n, y, area, seed, o, color = '#8ea2c8', opacity = 0.18}: {n: number; y: number; area: [number, number, number]; seed: string; o: number; color?: string; opacity?: number}) => {
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }, []);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({map: tex, color, transparent: true, opacity, depthWrite: false}), [tex, color, opacity]);
  return <>{Array.from({length: n}, (_, i) => <mesh key={i} material={mat} rotation={[-Math.PI / 2, 0, 0]}
    position={[(random(`${seed}x${i}`) - 0.5) * area[0] + Math.sin(o / 3000 + i) * 1.2, y + random(`${seed}y${i}`) * 0.3, area[2] + (random(`${seed}z${i}`) - 0.5) * area[1]]}><planeGeometry args={[8, 8]} /></mesh>)}</>;
};
/** the moonlit castle staircase (step i top at y = -0.01 + i*0.18, z = -i*0.42); tar 0..1 coats the steps from the top down */
export const Stairs = ({tar = 0}: {tar?: number}) => {
  const m = useMemo(() => ({stone: stoneMat(), tar: new THREE.MeshPhysicalMaterial({color: '#030303', roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.02, metalness: 0})}), []);
  return <>
    {Array.from({length: 22}, (_, i) => <mesh key={i} material={m.stone} position={[0, -0.1 + i * 0.18, -i * 0.42]}><boxGeometry args={[4.2, 0.18, 0.42]} /></mesh>)}
    {[-2.2, 2.2].map((x) => Array.from({length: 7}, (_, i) => <mesh key={`${x}${i}`} material={m.stone} position={[x, 0.5 + i * 0.54, -i * 1.26 - 0.4]}><boxGeometry args={[0.35, 1.2, 0.35]} /></mesh>))}
    {tar > 0 && Array.from({length: 10}, (_, j) => { const i = 9 - j, k = clamp01(tar * 10 - j); return k > 0 &&
      <mesh key={`t${i}`} material={m.tar} position={[0, -0.009 + i * 0.18 + 0.004, -i * 0.42 + 0.01]} scale={[k, 1, 1]}><boxGeometry args={[3.6, 0.012, 0.44]} /></mesh>; })}
    <mesh position={[0, 4.9, -9.4]}><planeGeometry args={[1.8, 2.8]} /><meshBasicMaterial color={[2.4, 1.4, 0.6]} toneMapped={false} /></mesh>
    <pointLight position={[0, 4.6, -8.6]} intensity={14} distance={9} color="#ff9a40" />
    <Castle z={-26} />
  </>;
};
/** a stepsister: dark backlit silhouette */
export const Sister = ({position, o, seed = 0}: {position: V3; o: number; seed?: number}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({color: '#040406', roughness: 1}), []);
  const sway = 0.03 * Math.sin(o / 700 + seed * 2);
  return <group position={position} rotation={[0, 0, sway]}>
    <mesh material={mat} position={[0, 0.5, 0]}><coneGeometry args={[0.38, 1.0, 24]} /></mesh>
    <mesh material={mat} position={[0, 1.15, 0]}><capsuleGeometry args={[0.13, 0.35, 6, 12]} /></mesh>
    <mesh material={mat} position={[0, 1.55, 0]}><sphereGeometry args={[0.11, 16, 12]} /></mesh>
    <mesh material={mat} position={[0, 1.62, -0.05]}><sphereGeometry args={[0.09, 12, 10]} /></mesh>
    {[1, -1].map((s) => <mesh key={s} material={mat} position={[0.18 * s, 1.05, 0]} rotation={[0, 0, 0.15 * s]}><capsuleGeometry args={[0.04, 0.45, 4, 8]} /></mesh>)}
  </group>;
};

const branches = (seed: string) => {
  const out: {p: THREE.Vector3; q: THREE.Quaternion; len: number; r: number; d: number}[] = [];
  const grow = (p: THREE.Vector3, dir: THREE.Vector3, len: number, r: number, d: number) => {
    out.push({p: p.clone().addScaledVector(dir, len / 2), q: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir), len, r, d});
    const end = p.clone().addScaledVector(dir, len);
    if (d >= 6) return;
    const k = d === 0 ? 3 : 2 + Math.floor(random(`${seed}${d}${out.length}`) * 2);
    for (let i = 0; i < k; i++) {
      const a = random(`${seed}a${d}${out.length}${i}`) * Math.PI * 2, tilt = 0.45 + random(`${seed}t${d}${out.length}${i}`) * 0.5;
      grow(end, dir.clone().applyAxisAngle(new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), tilt).normalize(), len * (0.62 + 0.15 * random(`${seed}l${out.length}${i}`)), r * 0.62, d + 1);
    }
  };
  grow(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.08, 1, 0).normalize(), 1.9, 0.26, 0);
  return out;
};
/** hazel tree; grow 0 = a planted twig, 1 = full tree */
export const Tree = ({position, grow = 1}: {position: V3; grow?: number}) => {
  const {list, bark} = useMemo(() => ({list: branches('hazel'), bark: new THREE.MeshStandardMaterial({color: '#1b1612', roughness: 1, bumpMap: noiseTex('bark', 256, 40, [1, 4]), bumpScale: 0.05})}), []);
  const g = clamp01(grow), depth = g * 6.99;
  return <group position={position} scale={lerp(0.12, 1, Math.pow(g, 0.8))}>{list.filter((b) => b.d <= depth).map((b, i) => {
    const k = b.d === 0 ? 1 : clamp01(depth - b.d + 0.3);
    return <mesh key={i} material={bark} position={b.p} quaternion={b.q} scale={[1, k, 1]}><cylinderGeometry args={[b.r * 0.65, b.r, b.len, 10]} /></mesh>; })}</group>;
};
export const Grave = ({o}: {o: number}) => {
  const stone = useMemo(stoneMat, []);
  return <>
    <mesh material={stone} position={[0.9, 0.45, 0.9]} rotation={[0, -0.3, 0.06]}><boxGeometry args={[0.7, 0.9, 0.16]} /></mesh>
    <mesh material={stone} position={[0.9, 0.9, 0.9]} rotation={[Math.PI / 2, 0, -0.3]}><cylinderGeometry args={[0.35, 0.35, 0.16, 24, 1, false, 0, Math.PI]} /></mesh>
    {[-0.3, 0.25].map((x, i) => <mesh key={i} position={[x + 1.2, 0.15, 1.6]}><cylinderGeometry args={[0.05, 0.05, 0.22, 12]} /><meshStandardMaterial color="#e8dcc0" emissive="#ff9a3a" emissiveIntensity={0.25} /></mesh>)}
    {[-0.3, 0.25].map((x, i) => <mesh key={`f${i}`} position={[x + 1.2, 0.3 + 0.01 * Math.sin(o / 60 + i), 1.6]} scale={[1, 1.6 + 0.2 * Math.sin(o / 45 + i * 2), 1]}><sphereGeometry args={[0.03, 12, 8]} /><meshBasicMaterial color={[4, 2.2, 0.8]} toneMapped={false} /></mesh>)}
    <pointLight position={[1.1, 0.5, 1.9]} intensity={1.6} distance={4} color="#ffb060" />
  </>;
};
/** falling tears onto the grave soil at (x, z) */
export const Tears = ({o, at, from = 1.8}: {o: number; at: V3; from?: number}) => <>{Array.from({length: 6}, (_, i) => {
  const per = 900, ph = ((o + i * 150 + random(`te${i}`) * 400) % per) / per, y = from * (1 - ph * ph);
  return <mesh key={i} position={[at[0] + (random(`tx${i}`) - 0.5) * 0.25, at[1] + y, at[2] + (random(`tz${i}`) - 0.5) * 0.2]} scale={[0.012, 0.03, 0.012]}>
    <sphereGeometry args={[1, 10, 8]} /><meshBasicMaterial color={[1.2, 1.8, 2.6]} toneMapped={false} /></mesh>; })}</>;
/** sparkles; mode 'dust' rises near origin, 'swirl' circles and collapses with k (1 → gone) */
export const Sparkles = ({o, n = 26, spread = 0.45, k = 0, swirl = false, seed = 'sp', size = 0.003}: {o: number; n?: number; spread?: number; k?: number; swirl?: boolean; seed?: string; size?: number}) => <>{Array.from({length: n}, (_, i) => {
  const ph = (o / 1000 + random(`${seed}${i}`) * 3) % 3, tw = Math.sin((ph / 3) * Math.PI), fade = 1 - clamp01(k);
  const a = random(`${seed}a${i}`) * 6.28 + o / (500 + 300 * random(`${seed}b${i}`)), r = spread * (0.5 + random(`${seed}r${i}`) * 0.5) * (1 - 0.9 * clamp01(k));
  const p: V3 = swirl ? [Math.cos(a) * r, (random(`${seed}y${i}`) - 0.5) * spread * 1.6 * (1 - clamp01(k)), Math.sin(a) * r] : [(random(`${seed}x${i}`) - 0.5) * spread, 0.04 + ph * 0.1, (random(`${seed}z${i}`) - 0.5) * spread];
  const c = 3 * tw * fade;
  return c > 0.01 && <mesh key={i} position={p} scale={size * (0.8 + tw)}><sphereGeometry args={[1, 8, 6]} /><meshBasicMaterial color={[c, c * 1.15, c * 1.4]} toneMapped={false} /></mesh>; })}</>;
/** wedding hall: aisle of candles toward a glowing rose window */
export const Hall = ({o}: {o: number}) => {
  const m = useMemo(() => ({stone: stoneMat(), wax: new THREE.MeshStandardMaterial({color: '#e8dcc0', emissive: '#ff9a3a', emissiveIntensity: 0.3})}), []);
  return <>
    <mesh material={m.stone} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -10]}><planeGeometry args={[8, 30]} /></mesh>
    {[-2.4, 2.4].map((x) => <mesh key={x} material={m.stone} position={[x, 3, -10]}><boxGeometry args={[0.3, 6, 30]} /></mesh>)}
    {[-2.0, 2.0].map((x) => Array.from({length: 6}, (_, i) => <mesh key={`${x}${i}`} material={m.stone} position={[x, 2.5, -2 - i * 3]}><cylinderGeometry args={[0.22, 0.25, 5, 16]} /></mesh>))}
    {[-1.2, 1.2].map((x) => Array.from({length: 8}, (_, i) => <group key={`c${x}${i}`} position={[x, 0, -1 - i * 2.2]}>
      <mesh material={m.wax} position={[0, 0.5, 0]}><cylinderGeometry args={[0.05, 0.05, 1, 12]} /></mesh>
      <mesh position={[0, 1.06, 0]} scale={[1, 1.7 + 0.2 * Math.sin(o / 50 + i), 1]}><sphereGeometry args={[0.035, 10, 8]} /><meshBasicMaterial color={[4, 2.2, 0.8]} toneMapped={false} /></mesh>
    </group>))}
    {Array.from({length: 4}, (_, i) => <pointLight key={i} position={[0, 1.4, -2 - i * 4.4]} intensity={3} distance={5} color="#ffa050" />)}
    <mesh position={[0, 3.6, -24.8]}><circleGeometry args={[1.6, 48]} /><meshBasicMaterial color={[1.6, 0.4, 0.5]} toneMapped={false} /></mesh>
    <mesh position={[0, 3.6, -24.79]}><ringGeometry args={[0.5, 0.6, 48]} /><meshBasicMaterial color="#000" /></mesh>
  </>;
};
export const Grain = ({o}: {o: number}) => <AbsoluteFill style={{pointerEvents: 'none', opacity: 0.08, mixBlendMode: 'overlay',
  backgroundImage: 'url("data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22200%22><filter id=%22n%22><feTurbulence baseFrequency=%220.9%22 seed=%22' + (Math.floor(o / 33) % 50) + '%22/></filter><rect width=%22200%22 height=%22200%22 filter=%22url(%23n)%22/></svg>")'}} />;
