// Dark-fairytale look test ("The original Cinderella"): 3 short procedural shots, no narration. Own assets only.
import {ThreeCanvas} from '@remotion/three';
import {useMemo} from 'react';
import {AbsoluteFill, random, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {useThree} from '@react-three/fiber';
import '../mgFonts';
import {Cam, Env, Post, gradientTex, lerp3, noiseTex, prog, smoother, type V3} from './kit/three';

export const TALE_MS = 7500;
const S = {slipper: 0, tree: 2600, clock: 5000};

const useEnvMap = () => {
  const {gl} = useThree();
  const env = useMemo(() => { const p = new THREE.PMREMGenerator(gl); const t = p.fromScene(new RoomEnvironment(), 0.04).texture; p.dispose(); return t; }, [gl]);
  return env;
};

const stoneMat = () => {
  const n = noiseTex('stone', 512, 10, [2, 2]);
  return new THREE.MeshStandardMaterial({color: '#3c4252', roughness: 0.9, bumpMap: n, bumpScale: 0.03});
};

// glass slipper: side profile of a high-heeled pump, extruded and bevelled, plus a dark opening
const Slipper = ({position, rotY = 0, env}: {position: V3; rotY?: number; env: THREE.Texture}) => {
  const {glass, geo, hole} = useMemo(() => {
    const sh = new THREE.Shape();
    sh.moveTo(0.16, 0.0); sh.bezierCurveTo(0.2, 0.0, 0.2, 0.05, 0.15, 0.065);            // toe
    sh.bezierCurveTo(0.08, 0.085, 0.02, 0.09, -0.04, 0.1);                               // vamp
    sh.lineTo(-0.1, 0.13); sh.bezierCurveTo(-0.14, 0.17, -0.17, 0.17, -0.17, 0.14);      // heel cup
    sh.lineTo(-0.165, 0.1); sh.lineTo(-0.155, 0.0); sh.lineTo(-0.145, -0.0);             // stiletto back
    sh.lineTo(-0.13, 0.085); sh.bezierCurveTo(-0.06, 0.06, 0.0, 0.01, 0.06, 0.0);        // arch
    sh.lineTo(0.16, 0.0);
    const geo = new THREE.ExtrudeGeometry(sh, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.014, bevelSegments: 6, curveSegments: 32});
    geo.translate(0, 0, -0.025);
    const glass = new THREE.MeshPhysicalMaterial({color: '#bfe2ff', metalness: 0, roughness: 0.0, transmission: 1, attenuationColor: new THREE.Color('#7fc4ff'), attenuationDistance: 0.4, emissive: new THREE.Color('#1d4a7a'), emissiveIntensity: 0.25, thickness: 0.3, ior: 1.52,
      clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.6, iridescence: 0.6, iridescenceIOR: 1.3, specularIntensity: 1, envMap: env});
    const hole = new THREE.MeshBasicMaterial({color: '#0b1428', transparent: true, opacity: 0.75});
    return {glass, geo, hole};
  }, [env]);
  return <group position={position} rotation={[0, rotY, 0]} scale={1.15}>
    <mesh geometry={geo} material={glass} />
    <mesh material={hole} position={[-0.075, 0.118, 0]} rotation={[-Math.PI / 2, 0, -0.35]} scale={[0.07, 0.028, 1]}><circleGeometry args={[1, 32]} /></mesh>
  </group>;
};

const Crows = ({o, n, center, spread, seed, size = 0.35}: {o: number; n: number; center: V3; spread: V3; seed: string; size?: number}) => {
  const {geo, mat} = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.5, -1.2, 0.2, -0.1, -0.15, 0, -0.3, 0, 0, 0.5, 1.2, 0.2, -0.1, 0.15, 0, -0.3], 3)); g.computeVertexNormals();
    return {geo: g, mat: new THREE.MeshBasicMaterial({color: '#07070b', side: THREE.DoubleSide, fog: true})};
  }, []);
  return <>{Array.from({length: n}, (_, i) => {
    const ph = random(`${seed}p${i}`) * 6.28, r = spread[0] * (0.4 + random(`${seed}r${i}`) * 0.6), a = ph + o / (1400 + 500 * random(`${seed}s${i}`));
    const fl = Math.sin(o / 75 + i * 1.9);
    return <group key={i} position={[center[0] + Math.cos(a) * r, center[1] + (random(`${seed}y${i}`) - 0.5) * spread[1] + 0.2 * fl, center[2] + Math.sin(a) * r * (spread[2] / spread[0])]} rotation={[0, -a, 0]}>
      <mesh geometry={geo} material={mat} scale={[size, size * (0.3 + 0.9 * Math.abs(fl)), size]} rotation={[0, 0, 0.3 * fl]} />
    </group>;
  })}</>;
};

const Castle = ({z = -40}: {z?: number}) => {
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

const Moon = ({p, r = 3}: {p: V3; r?: number}) => <mesh position={p}><sphereGeometry args={[r, 48, 32]} /><meshBasicMaterial color={[2.2, 2.3, 2.6]} toneMapped={false} fog={false} /></mesh>;

const FogCards = ({n, y, area, seed, o, color = '#8ea2c8', opacity = 0.18}: {n: number; y: number; area: [number, number, number]; seed: string; o: number; color?: string; opacity?: number}) => {
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); }, []);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({map: tex, color, transparent: true, opacity, depthWrite: false}), [tex, color, opacity]);
  return <>{Array.from({length: n}, (_, i) => <mesh key={i} material={mat} rotation={[-Math.PI / 2, 0, 0]}
    position={[(random(`${seed}x${i}`) - 0.5) * area[0] + Math.sin(o / 3000 + i) * 1.2, y + random(`${seed}y${i}`) * 0.3, area[2] + (random(`${seed}z${i}`) - 0.5) * area[1]]}>
    <planeGeometry args={[8, 8]} /></mesh>)}</>;
};

// 1: glass slipper left on the moonlit castle stairs, crows overhead
const SlipperShot = ({o}: {o: number}) => {
  const env = useEnvMap();
  const stone = useMemo(stoneMat, []);
  const bg = useMemo(() => gradientTex('#050814', '#28345a'), []);
  const t = smoother(prog(o, S.slipper, S.tree));
  return <>
    <Env bg={bg} fog={['#1a2240', 8, 60]} />
    <ambientLight intensity={0.08} />
    <hemisphereLight args={['#6f86c8', '#0a0a12', 0.35]} />
    <directionalLight position={[-6, 12, -20]} intensity={1.1} color="#a9c2ff" />
    <pointLight position={[0.5, 0.5, 0.5]} intensity={0.8} distance={1.6} color="#bcd2ff" />
        <Cam p={lerp3([0.4, 0.42, 2.0], [0.28, 0.32, 1.35], t)} l={[-0.12, 0.5, -2.5]} fov={48} />
    {Array.from({length: 22}, (_, i) => <mesh key={i} material={stone} position={[0, -0.1 + i * 0.18, -i * 0.42]}><boxGeometry args={[4.2, 0.18, 0.42]} /></mesh>)}
    {[-2.2, 2.2].map((x) => Array.from({length: 7}, (_, i) => <mesh key={`${x}${i}`} material={stone} position={[x, 0.5 + i * 0.54, -i * 1.26 - 0.4]}><boxGeometry args={[0.35, 1.2, 0.35]} /></mesh>))}
    <mesh position={[0, 4.9, -9.4]}><planeGeometry args={[1.8, 2.8]} /><meshBasicMaterial color={[2.4, 1.4, 0.6]} toneMapped={false} /></mesh>
    <pointLight position={[0, 4.6, -8.6]} intensity={14} distance={9} color="#ff9a40" />
    <Slipper position={[0.05, 0.0, 0.02]} rotY={0.55} env={env} />
    {Array.from({length: 26}, (_, i) => { const ph = (o / 1000 + random(`sp${i}`) * 3) % 3, k = Math.sin((ph / 3) * Math.PI);
      return <mesh key={`sp${i}`} position={[(random(`sx${i}`) - 0.5) * 0.45, 0.04 + ph * 0.1, (random(`sz${i}`) - 0.5) * 0.5]} scale={0.0025 + 0.003 * k}>
        <sphereGeometry args={[1, 8, 6]} /><meshBasicMaterial color={[3 * k, 3.6 * k, 4.5 * k]} toneMapped={false} /></mesh>; })}
    <Castle z={-26} />
    <Moon p={[-8, 16, -60]} r={4} />
    <Crows o={o} n={9} center={[-1, 7.5, -16]} spread={[7, 3, 4]} seed="c1" size={0.5} />
    <Post focus={[0.05, 0.15, 0.02]} bokeh={3.5} bloom={0.8} />
  </>;
};

// recursive twisted hazel tree
const branches = (seed: string) => {
  const out: {p: THREE.Vector3; q: THREE.Quaternion; len: number; r: number}[] = [];
  const grow = (p: THREE.Vector3, dir: THREE.Vector3, len: number, r: number, d: number) => {
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
    out.push({p: p.clone().addScaledVector(dir, len / 2), q, len, r});
    const end = p.clone().addScaledVector(dir, len);
    if (d >= 6) return;
    const k = d === 0 ? 3 : 2 + Math.floor(random(`${seed}${d}${out.length}`) * 2);
    for (let i = 0; i < k; i++) {
      const a = random(`${seed}a${d}${out.length}${i}`) * Math.PI * 2, tilt = 0.45 + random(`${seed}t${d}${out.length}${i}`) * 0.5;
      const nd = dir.clone().applyAxisAngle(new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), tilt).normalize();
      grow(end, nd, len * (0.62 + 0.15 * random(`${seed}l${out.length}${i}`)), r * 0.62, d + 1);
    }
  };
  grow(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.08, 1, 0).normalize(), 1.9, 0.26, 0);
  return out;
};
const Tree = ({position}: {position: V3}) => {
  const {list, bark} = useMemo(() => ({list: branches('hazel'), bark: new THREE.MeshStandardMaterial({color: '#1b1612', roughness: 1, bumpMap: noiseTex('bark', 256, 40, [1, 4]), bumpScale: 0.05})}), []);
  return <group position={position}>{list.map((b, i) => <mesh key={i} material={bark} position={b.p} quaternion={b.q}><cylinderGeometry args={[b.r * 0.65, b.r, b.len, 10]} /></mesh>)}</group>;
};

const Doves = ({o}: {o: number}) => {
  const {geo, mat} = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.5, -1.2, 0.2, -0.1, -0.15, 0, -0.3, 0, 0, 0.5, 1.2, 0.2, -0.1, 0.15, 0, -0.3], 3)); g.computeVertexNormals();
    return {geo: g, mat: new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.6, 1.7), side: THREE.DoubleSide, toneMapped: false})};
  }, []);
  return <>{Array.from({length: 8}, (_, i) => {
    const a = random(`d${i}`) * 6.28 + o / (1600 + 400 * random(`ds${i}`)), r = 1.4 + random(`dr${i}`) * 2.4, fl = Math.sin(o / 70 + i * 2.1);
    return <group key={i} position={[Math.cos(a) * r, 4.2 + random(`dy${i}`) * 2.2 + 0.15 * fl, Math.sin(a) * r * 0.6]} rotation={[0, -a, 0]}>
      <mesh geometry={geo} material={mat} scale={[0.2, 0.2 * (0.3 + 0.9 * Math.abs(fl)), 0.2]} /></group>;
  })}</>;
};

// 2: the hazel tree on her mother's grave, white birds in the branches
const TreeShot = ({o}: {o: number}) => {
  const stone = useMemo(stoneMat, []);
  const ground = useMemo(() => new THREE.MeshStandardMaterial({color: '#141a14', roughness: 1, bumpMap: noiseTex('soil', 512, 30, [8, 8]), bumpScale: 0.08}), []);
  const bg = useMemo(() => gradientTex('#03050c', '#1e2a44'), []);
  const t = smoother(prog(o, S.tree, S.clock));
  return <>
    <Env bg={bg} fog={['#141c30', 6, 40]} />
    <hemisphereLight args={['#5d74b0', '#050505', 0.3]} />
    <directionalLight position={[-8, 10, -12]} intensity={2.2} color="#a8c0ff" />
    <pointLight position={[1.5, 0.6, 2.2]} intensity={1.6} distance={5} color="#ffb060" />
    <Cam p={lerp3([0.6, 0.9, 10.5], [0.2, 1.2, 8.6], t)} l={[0, 3.2, 0]} fov={46} />
    <mesh material={ground} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[80, 80]} /></mesh>
    <Tree position={[0, 0, 0]} />
    <mesh material={stone} position={[0.9, 0.45, 0.9]} rotation={[0, -0.3, 0.06]}><boxGeometry args={[0.7, 0.9, 0.16]} /></mesh>
    <mesh material={stone} position={[0.9, 0.9, 0.9]} rotation={[Math.PI / 2, 0, -0.3]}><cylinderGeometry args={[0.35, 0.35, 0.16, 24, 1, false, 0, Math.PI]} /></mesh>
    {[-0.3, 0.25].map((x, i) => <mesh key={i} position={[x + 1.2, 0.15, 1.6]}><cylinderGeometry args={[0.05, 0.05, 0.22, 12]} /><meshStandardMaterial color="#e8dcc0" emissive="#ff9a3a" emissiveIntensity={0.25} /></mesh>)}
    {[-0.3, 0.25].map((x, i) => <mesh key={`f${i}`} position={[x + 1.2, 0.3 + 0.01 * Math.sin(o / 60 + i), 1.6]} scale={[1, 1.6 + 0.2 * Math.sin(o / 45 + i * 2), 1]}><sphereGeometry args={[0.03, 12, 8]} /><meshBasicMaterial color={[4, 2.2, 0.8]} toneMapped={false} /></mesh>)}
    <Doves o={o} />
    <Moon p={[-1.5, 13, -40]} r={7} />
    <FogCards n={14} y={0.05} area={[18, 14, -2]} seed="f2" o={o} opacity={0.06} />
    <Post focus={[0, 2.2, 0]} bokeh={2} bloom={0.9} />
  </>;
};

// 3: the clock about to strike midnight
const ClockShot = ({o}: {o: number}) => {
  const stone = useMemo(stoneMat, []);
  const face = useMemo(() => {
    const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d')!;
    x.fillStyle = '#d9cfb4'; x.beginPath(); x.arc(512, 512, 500, 0, 7); x.fill(); x.strokeStyle = '#2a2216'; x.lineWidth = 18; x.stroke();
    x.fillStyle = '#2a2216'; x.font = 'bold 120px serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach((r, i) => { const a = (i / 12) * Math.PI * 2; x.save(); x.translate(512 + Math.sin(a) * 390, 512 - Math.cos(a) * 390); x.rotate(a); x.fillText(r, 0, 0); x.restore(); });
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }, []);
  const brass = useMemo(() => new THREE.MeshStandardMaterial({color: '#1a120a', roughness: 0.5, metalness: 0.2}), []);
  const bg = useMemo(() => gradientTex('#03050c', '#1b2440'), []);
  const t = smoother(prog(o, S.clock, TALE_MS));
  const min = -((59 + prog(o, S.clock, TALE_MS - 800)) / 60) * Math.PI * 2;
  return <>
    <Env bg={bg} fog={['#10162a', 10, 50]} />
    <hemisphereLight args={['#6f86c8', '#050505', 0.25]} />
    <directionalLight position={[4, 6, 8]} intensity={1.4} color="#b8c8ff" />
    <pointLight position={[-1.5, -1, 3]} intensity={5} distance={7} color="#ff9a40" />
    <Cam p={lerp3([0.5, -2.2, 10.5], [0.1, -1.2, 8], t)} l={[0, 0.4, 0]} fov={40} roll={0.03 * (1 - t)} />
    <mesh material={stone} position={[0, -2, -0.6]}><boxGeometry args={[4.6, 14, 1]} /></mesh>
    <mesh material={stone} position={[0, 6.2, -0.6]}><coneGeometry args={[3.4, 4, 4]} /></mesh>
    {[-2.5, 2.5].map((x) => <mesh key={x} material={stone} position={[x, -1, -0.3]}><boxGeometry args={[0.5, 16, 1.2]} /></mesh>)}
    <mesh position={[0, -3.4, -0.08]}><planeGeometry args={[0.7, 1.4]} /><meshBasicMaterial color={[2.4, 1.3, 0.5]} toneMapped={false} /></mesh>
    <Moon p={[7, 9, -40]} r={3} />
    <mesh position={[0, 0, 0]}><circleGeometry args={[1.6, 64]} /><meshStandardMaterial map={face} roughness={0.7} emissive="#ffcf8a" emissiveIntensity={0.12} emissiveMap={face} /></mesh>
    <mesh material={brass} position={[0, 0, 0.02]}><torusGeometry args={[1.65, 0.1, 16, 64]} /></mesh>
    <mesh material={brass} position={[0, 0, 0.04]} rotation={[0, 0, -(11.98 / 12) * Math.PI * 2]}><boxGeometry args={[0.07, 0.9, 0.02]} /><meshStandardMaterial color="#120c06" /></mesh>
    <group position={[0, 0, 0.06]} rotation={[0, 0, min]}><mesh material={brass} position={[0, 0.65, 0]}><boxGeometry args={[0.045, 1.3, 0.02]} /></mesh></group>
    <mesh material={brass} position={[0, 0, 0.08]}><cylinderGeometry args={[0.08, 0.08, 0.04, 24]} /></mesh>
    <Crows o={o} n={7} center={[0, 3.2, 1]} spread={[4, 1.5, 2]} seed="c3" size={0.32} />
    <Post focus={[0, 0, 0]} bokeh={1.5} bloom={0.8} />
  </>;
};

const Hook = ({o}: {o: number}) => {
  if (o > 2500) return null;
  const k = Math.min(1, o / 180);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 300, textAlign: 'center', opacity: k, transform: `scale(${0.92 + 0.08 * k})`,
    fontFamily: 'Inter', fontWeight: 800, fontSize: 78, lineHeight: 1.1, color: '#fff', textShadow: '0 6px 24px rgba(0,0,0,.9)'}}>
    The original <span style={{color: '#ff4a4a'}}>Cinderella</span> was never for kids
  </div>;
};
const Cap = ({o}: {o: number}) => {
  const L: [number, number, string, string][] = [[2700, 3900, 'her mother\'s', 'grave'], [3900, 5000, 'the birds', 'watched'], [5100, 6300, 'midnight', 'was the'], [6300, 7500, 'least of it', '']];
  const c = L.find(([a, b]) => o >= a && o < b);
  if (!c) return null;
  const k = Math.min(1, (o - c[0]) / 70);
  return <div style={{position: 'absolute', left: 40, right: 40, top: 1240, textAlign: 'center', opacity: k, transform: `scale(${0.9 + 0.1 * k})`, fontFamily: 'Inter', fontWeight: 800, fontSize: 70, color: '#fff', textShadow: '0 4px 18px rgba(0,0,0,.8)'}}>
    {c[2]} <span style={{color: '#ff4a4a'}}>{c[3]}</span>
  </div>;
};
const Grain = ({o}: {o: number}) => <AbsoluteFill style={{pointerEvents: 'none', opacity: 0.07, mixBlendMode: 'overlay',
  backgroundImage: 'url("data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22200%22><filter id=%22n%22><feTurbulence baseFrequency=%220.9%22 seed=%22' + (Math.floor(o / 33) % 50) + '%22/></filter><rect width=%22200%22 height=%22200%22 filter=%22url(%23n)%22/></svg>")'}} />;

export const TaleTest = () => {
  const f = useCurrentFrame(), o = (f / 30) * 1000;
  const id = o < S.tree ? 'slipper' : o < S.clock ? 'tree' : 'clock';
  const flash = Math.max(0, 1 - Math.min(Math.abs(o - S.tree), Math.abs(o - S.clock)) / 120);
  return <AbsoluteFill style={{background: '#000'}}>
    <ThreeCanvas width={1080} height={1920} linear={false} gl={{antialias: true}}>
      {id === 'slipper' && <SlipperShot o={o} />}
      {id === 'tree' && <TreeShot o={o} />}
      {id === 'clock' && <ClockShot o={o} />}
    </ThreeCanvas>
    <AbsoluteFill style={{background: '#000', opacity: flash * 0.8}} />
    <Grain o={o} />
    <Hook o={o} />
    <Cap o={o} />
  </AbsoluteFill>;
};
