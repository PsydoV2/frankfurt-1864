// Laufpruefung ohne Browser: node test.mjs
import { readFileSync } from 'node:fs'; import assert from 'node:assert/strict'; import { kollision } from './src/laufen.js';
const w = kollision(JSON.parse(readFileSync('public/haeuser.json'))), START = [-207, 52];
assert(w.frei(...START), 'Startpunkt frei');
// Flutfuellung in 0,5-m-Schritten: welche Orte sind zu Fuss erreichbar?
const seen = new Map([[START.join(), START]]), q = [START], K = (x, z) => `${Math.round(x * 2) / 2},${Math.round(z * 2) / 2}`; seen.set(K(...START), START);
while (q.length) { const [x, z] = q.pop(); for (const [a, b] of [[.5, 0], [-.5, 0], [0, .5], [0, -.5]]) { const n = w.schritt(x, z, a, b), k = K(...n); assert(w.frei(...n), 'steckt in Wand ' + n); if (!seen.has(k)) { seen.set(k, n); q.push(n); } } }
const da = (n, e, no) => assert([...seen.values()].some(([x, z]) => Math.hypot(x - e, z + no) < 1), n + ' nicht erreichbar');
da('Roemer', -221, -20); da('Markt', -130, -5); da('Bendergasse', -140, -72); da('Saalgasse', -148.5, -98); da('Rapunzelgasse', -156.9, -30); da('Drachengasse', -136, -33); da('Fahrtor', -205.5, -112);
const h = w.blick(-180, 28, 1, 0); assert.equal(h.adr, 'Römerberg 22');
console.log('ok,', seen.size, 'Orte erreichbar');
