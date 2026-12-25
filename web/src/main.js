import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { material, setzeAniso } from './material.js';
import { himmel } from './himmel.js';
import { kollision } from './laufen.js';

const $ = i => document.getElementById(i), BASIS = import.meta.env.BASE_URL, AUGE = 1.62;
const SONNE = [235, 42];                        // Azimut, Hoehe: gleicher Wert wie tools/licht.py
// Pruefkameras: Ost, Nord, Blickrichtung (Grad ab Nord im Uhrzeigersinn), Neigung
const KAMERAS = [[-207, -52, 62, 7], [-186, -38, 292, 8], [-206, -24, 170, 6], [-186, -30, 8, 7], [-154.9, -53, 335, 6], [-160, -76, 62, 5],
  [-183, -27, 92, 14], [-179.5, -9, 95, 19], [-172.5, -29.5, 95, 14], [-178, -42, 100, 16], [-171.3, -10.5, 92, 8], [-172, -20, 60, 24], [-190, -36, 72, 8]];
const wahl = new URLSearchParams(location.search).get('kamera');

const r = new THREE.WebGLRenderer({ canvas: $('bild'), antialias: true, powerPreference: 'high-performance' });
r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1;
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; setzeAniso(r.capabilities.getMaxAnisotropy());
const szene = new THREE.Scene(), kam = new THREE.PerspectiveCamera(68, 1, .08, 1500); kam.rotation.order = 'YXZ';
szene.fog = new THREE.FogExp2('#c3cfd8', .0016);
const az = THREE.MathUtils.degToRad(SONNE[0]), el = THREE.MathUtils.degToRad(SONNE[1]), ri = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
const kuppel = himmel(ri); szene.add(kuppel);
const sonne = new THREE.DirectionalLight('#ffe6bd', 3.6), mitte = new THREE.Vector3(-175, 0, 38); sonne.position.copy(mitte).addScaledVector(ri, 220); sonne.target.position.copy(mitte);
sonne.castShadow = true; sonne.shadow.mapSize.setScalar(Math.min(4096, r.capabilities.maxTextureSize)); Object.assign(sonne.shadow.camera, { left: -105, right: 105, top: 85, bottom: -85, near: 20, far: 420 }); sonne.shadow.bias = -.0004; sonne.shadow.normalBias = .04; sonne.shadow.radius = 1.5;
const nah = sonne.clone(); nah.intensity = 0; nah.shadow.mapSize.setScalar(Math.min(matchMedia('(pointer: coarse)').matches ? 2048 : 4096, r.capabilities.maxTextureSize)); Object.assign(nah.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 60, far: 300 }); nah.shadow.bias = -.00025; nah.shadow.normalBias = .012; nah.shadow.radius = 1.8;   // feine Schatten um den Betrachter
szene.add(sonne, sonne.target, nah, nah.target); r.shadowMap.autoUpdate = true; for (const l of [sonne, nah]) { l.shadow.autoUpdate = false; l.shadow.camera.updateProjectionMatrix(); }
function schatten() {                          // Feinkarte wandert in 5-m-Schritten mit
  const x = p.x - Math.sin(p.gier) * 13, z = p.z - Math.cos(p.gier) * 13; if (Math.hypot(x - nah.target.position.x, z - nah.target.position.z) < 5) return;
  nah.target.position.set(x, 4, z); nah.position.copy(nah.target.position).addScaledVector(ri, 160); nah.shadow.needsUpdate = true;
}
const uz = new THREE.Scene(); uz.add(himmel(ri)); const pm = new THREE.PMREMGenerator(r), umwelt = pm.fromScene(uz, 0, .1, 100).texture;

const p = { x: -207, z: 52, gier: 0, nick: 0, weg: 0 }, taste = {}, finger = {}; let welt, an = false, zuletzt = 0, ortZeit = 0, blende = 0;
function stelle([e, n, g, k]) { p.x = e; p.z = -n; p.gier = -THREE.MathUtils.degToRad(g); p.nick = THREE.MathUtils.degToRad(k); blende = 0; }
stelle(KAMERAS[+wahl || 0]);
function groesse() { r.setSize(innerWidth, innerHeight, false); kam.aspect = innerWidth / innerHeight; kam.fov = kam.aspect < 1 ? 82 : 68; kam.updateProjectionMatrix(); }
addEventListener('resize', groesse); groesse();

function zustand(v) { an = v; $('start').classList.toggle('weg', v); if (!v) { for (const k in taste) taste[k] = false; $('los').textContent = 'Weitergehen'; } }
const grob = matchMedia('(pointer: coarse)').matches;
$('los').onclick = () => { zustand(true); if (!grob) $('bild').requestPointerLock?.()?.catch?.(() => {}); };
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && an) zustand(false); });
addEventListener('keydown', e => { taste[e.code] = true; if (an && /Arrow|Space/.test(e.code)) e.preventDefault(); if (e.code === 'Escape' && an) zustand(false); });
addEventListener('keyup', e => { taste[e.code] = false; }); addEventListener('blur', () => { for (const k in taste) taste[k] = false; });
const drehen = (dx, dy, f) => { p.gier -= dx * f; p.nick = Math.max(-1.45, Math.min(1.45, p.nick - dy * f)); };
addEventListener('mousemove', e => { if (document.pointerLockElement) drehen(e.movementX, e.movementY, .0021); });
const cv = $('bild');
cv.addEventListener('pointerdown', e => { if (!an || document.pointerLockElement) return; const links = e.pointerType !== 'mouse' && e.clientX < innerWidth / 2; /* ohne Mausfang: Ziehen dreht */ finger[e.pointerId] = { links, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY }; if (links) { $('stab').hidden = false; $('stab').style.cssText = `left:${e.clientX}px;top:${e.clientY}px`; } });
cv.addEventListener('pointermove', e => { const f = finger[e.pointerId]; if (!f) return; if (!f.links) drehen(e.clientX - f.x, e.clientY - f.y, .005); f.x = e.clientX; f.y = e.clientY; });
for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, e => { if (finger[e.pointerId]?.links) $('stab').hidden = true; delete finger[e.pointerId]; });

function bewegen(dt) {
  let v = (taste.KeyW || taste.ArrowUp ? 1 : 0) - (taste.KeyS || taste.ArrowDown ? 1 : 0), s = (taste.KeyD || taste.ArrowRight ? 1 : 0) - (taste.KeyA || taste.ArrowLeft ? 1 : 0);
  for (const f of Object.values(finger)) if (f.links) { s += Math.max(-1, Math.min(1, (f.x - f.x0) / 55)); v -= Math.max(-1, Math.min(1, (f.y - f.y0) / 55)); }
  const l = Math.hypot(v, s); if (l < .05) return; const t = (taste.ShiftLeft || taste.ShiftRight ? 4.6 : 1.9) * Math.min(1, l) / l * dt, S = Math.sin(p.gier), C = Math.cos(p.gier);
  const [x, z] = welt.schritt(p.x, p.z, (-S * v + C * s) * t, (-C * v - S * s) * t); p.weg += Math.hypot(x - p.x, z - p.z); p.x = x; p.z = z;
}
function bild(jetzt) {
  const dt = Math.min(.1, (jetzt - zuletzt) / 1000); zuletzt = jetzt; if (an && welt) bewegen(dt);
  kam.position.set(p.x, AUGE + Math.sin(p.weg * 4.2) * .018, p.z); kam.rotation.set(p.nick, p.gier, 0);
  if (an && jetzt - ortZeit > 200) { ortZeit = jetzt; const h = welt.blick(p.x, p.z, -Math.sin(p.gier), -Math.cos(p.gier)); $('ort').textContent = h?.adr ? [h.adr, h.name].filter(Boolean).join(' · ') : ''; }
  if (welt) { const ziel = 1 + 1.1 * welt.enge(p.x, p.z); blende += (ziel - blende) * (blende ? Math.min(1, dt * 1.5) : 1); r.toneMappingExposure = blende; }   // Auge gewoehnt sich an dunkle Gassen
  schatten(); r.render(szene, kam);
}
try {
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  const [g, d] = await Promise.all([l.loadAsync(BASIS + 'stadt.glb', e => { if (e.total) $('los').textContent = `Lädt … ${Math.min(99, Math.round(e.loaded / e.total * 100))} %`; }), fetch(BASIS + 'haeuser.json').then(a => { if (!a.ok) throw Error(a.status); return a.json(); })]);
  g.scene.traverse(o => { if (o.isMesh) { o.material = material(o.material.name, umwelt); o.castShadow = !/pflaster|wasser|scheibe/.test(o.material.name); o.receiveShadow = true; o.material.shadowSide = THREE.DoubleSide; } });
  szene.add(g.scene); welt = kollision(d); sonne.shadow.needsUpdate = true; nah.target.position.set(1e4, 0, 0);
  await new Promise(ok => { const m = THREE.DefaultLoadingManager; let z = setTimeout(ok, 8000); m.onLoad = () => { clearTimeout(z); ok(); }; });
  r.setAnimationLoop(bild); $('los').textContent = 'Losgehen'; $('los').disabled = false;
  window.ffm = { p, taste, welt, r, stelle, KAMERAS, start: () => zustand(true) };
} catch (e) { console.error(e); $('los').textContent = 'Laden fehlgeschlagen – bitte neu laden'; }
