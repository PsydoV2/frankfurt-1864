// Bewegung und Kollision in der Ebene. Koordinaten: x = Ost, z = -Nord, in Metern.
export function kollision(daten) {
  const alle = [...daten.haeuser.map(h => ({ ...h, fest: true })), ...daten.sperren.map(p => ({ p }))].map(h => {
    const p = h.p.map(([e, n]) => [e, -n]), x = p.map(q => q[0]), z = p.map(q => q[1]);
    return { ...h, p, b: [Math.min(...x), Math.min(...z), Math.max(...x), Math.max(...z)] };
  });
  const innen = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
  const R = .38, G = [-243, -38, -102, 124];
  const Z = 4, gitter = new Map();              // Raster: nur Haeuser in der Naehe pruefen
  for (const h of alle) for (let i = Math.floor((h.b[0] - 1) / Z); i <= (h.b[2] + 1) / Z; i++) for (let j = Math.floor((h.b[1] - 1) / Z); j <= (h.b[3] + 1) / Z; j++) { const k = i * 1e4 + j; gitter.has(k) ? gitter.get(k).push(h) : gitter.set(k, [h]); }
  const um = (x, z) => gitter.get(Math.floor(x / Z) * 1e4 + Math.floor(z / Z)) ?? [];
  const nah = (p, x, z) => {
    let best = null;
    for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
      const [ax, az] = p[j], dx = p[i][0] - ax, dz = p[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
      const qx = ax + dx * t, qz = az + dz * t, d = Math.hypot(x - qx, z - qz); if (!best || d < best.d) best = { d, qx, qz };
    }
    return best;
  };
  function schieben(x, z) {
    for (let k = 0; k < 4; k++) for (const h of um(x, z)) {
      if (x < h.b[0] - R || z < h.b[1] - R || x > h.b[2] + R || z > h.b[3] + R) continue;
      const drin = innen(h.p, x, z), q = nah(h.p, x, z); if (!drin && q.d >= R) continue;
      const s = drin ? -1 : 1, l = q.d || 1e-6; x = q.qx + s * (x - q.qx) / l * R * 1.001; z = q.qz + s * (z - q.qz) / l * R * 1.001;
    }
    return [Math.max(G[0], Math.min(G[2], x)), Math.max(G[1], Math.min(G[3], z))];
  }
  const frei = (x, z) => !um(x, z).some(h => innen(h.p, x, z) || nah(h.p, x, z).d < R - .02);
  function schritt(x, z, dx, dz) {              // kleine Teilschritte, damit niemand durch Waende springt
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .15));
    for (let i = 0; i < n; i++) { const [a, b] = schieben(x + dx / n, z + dz / n); if (!frei(a, b)) break; x = a; z = b; }
    return [x, z];
  }
  function blick(x, z, dx, dz, weit = 25) {     // welches Haus liegt vor mir?
    for (let t = .5; t < weit; t += .4) for (const h of um(x + dx * t, z + dz * t)) if (h.fest && innen(h.p, x + dx * t, z + dz * t)) return h;
    return null;
  }
  function enge(x, z) {                          // 0 = Platz, 1 = enge Gasse: mittlere freie Sicht in 12 Richtungen
    let s = 0; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; let t = 1; while (t < 25 && !um(x + Math.cos(a) * t, z + Math.sin(a) * t).some(h => h.fest && innen(h.p, x + Math.cos(a) * t, z + Math.sin(a) * t))) t++; s += t / 300; }
    return Math.max(0, Math.min(1, (.72 - s) / .5));
  }
  return { schritt, frei, blick, enge };
}
