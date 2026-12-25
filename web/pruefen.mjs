// Pruefbilder: node pruefen.mjs [Kameranummern oder Ost:Nord:Richtung:Neigung, ...] ; braucht laufendes `npx vite preview --port 4173`
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [B, H, S] = (process.env.GROESSE ?? '960x540x1').split('x').map(Number);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), s = await b.newPage({ viewport: { width: B, height: H }, deviceScaleFactor: S });
s.on('console', m => m.type() === 'error' && console.log('FEHLER', m.text())); s.on('pageerror', e => console.log('FEHLER', e.message));
await s.goto('http://localhost:4173/'); await s.waitForFunction(() => window.ffm, null, { timeout: 100000 });
for (const k of (process.argv[2] ?? '0,1,2,3,4,5').split(',')) { await s.evaluate(async k => { ffm.stelle(Array.isArray(k) ? k : ffm.KAMERAS[k]); ffm.start(); await new Promise(o => setTimeout(o, 400)); await new Promise(o => requestAnimationFrame(() => requestAnimationFrame(o))); }, k.includes(':') ? k.split(':').map(Number) : +k); await s.screenshot({ path: `../cache/k${k.replaceAll(':', '_')}.png`, timeout: 90000 }); }
console.log(JSON.stringify(await s.evaluate(() => ffm.r.info.render))); await b.close();
