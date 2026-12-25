import * as THREE from 'three';
const lader = new THREE.TextureLoader(), speicher = {};
let aniso = 8;
export const setzeAniso = a => { aniso = Math.min(8, a); };
function tex(name, farbe = true) {
  return speicher[name] ??= Object.assign(lader.load(`${import.meta.env.BASE_URL}tex/${name}.webp`), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: aniso, colorSpace: farbe ? THREE.SRGBColorSpace : THREE.NoColorSpace });
}
// name: [Textur, Kachelgroesse in m, Farbe, Rauheit, Normalstaerke]
const T = {
  schiefer: ['schiefer', 2.6, '#c4ccd6', .62, 1], schieferwand: ['schiefer', 2.2, '#ffffff', .75, .8], ziegel: ['sandstein', .9, '#a98c7c', .95, 1],
  sandstein: ['sandstein', 2.1, [.86, 1.02, 1.08], .92, .8], sandstein_dunkel: ['sandstein', 2.6, '#c9b0a4', .95, .8], sandstein_grau: ['sandstein', 2.3, '#c9e0d8', .95, .8],
  pflaster: ['pflaster', 1.95, '#f2ece2', .82, 1], platten: ['platten', 1.9, '#efe8dc', .9, .7],
  balken: ['holz', 1.1, '#6b5442', .9, .6], balken_hell: ['holz', 1.1, '#cfc4ab', .8, .5], tor: ['holz', 1.1, '#6d4428', .7, 1], tor2: ['holz', 1.1, '#3f5a48', .7, 1],
  laden_gruen: ['holz', .5, '#5d7a62', .8, .8], laden_grau: ['holz', .5, '#8e958f', .8, .8],
};
['#efe3c6', '#e4d2ae', '#ded8c8', '#e8cfae', '#d9d3b6', '#e6dccb', '#d5bd98', '#cfd2c4'].forEach((c, i) => { T['putz' + i] = ['putz', 4.2, c, .95, .55]; });
// Haeuser in Endqualitaet
Object.assign(T, {
  schuppen: ['schuppen', 1.55, '#d9dee4', .6, 1], schuppenwand: ['schuppen', 1.35, '#e6e8ea', .66, .9], werkstein: ['werkstein', 1.7, '#e6dad4', .92, .8], quader_hell: ['sandstein', 2.5, [1.8, 2.95, 3.5], .92, .7], sandplatten: ['sandplatten', 2.6, '#e6dccf', .9, .8],
  engel: ['engel', 1, '#ffffff', .7, 1], markise: ['markise', 1.1, '#f4ead4', .95, .5], innen: ['kalk', 3, '#3a3128', .95, .3], sack: ['kalk', .9, '#b39b72', .98, .8],
});
Object.entries({ weiss: '#f6efdf', warm: '#efe0c6', grau: '#d2ccc0', ocker: '#dcc49c', gruen: '#c3cbb2', rot: '#97695a' }).forEach(([k, c]) => { T['kalk_' + k] = ['kalk', 3.4, c, .95, .6]; });
Object.entries({ weiss: '#f3eee0', ocker: '#cdb48a', grau: '#a9a698', gruen: '#5f7360', braun: '#5a4231', rotbraun: '#80604c', haut: '#dcbf9c', tuer: '#6b4a33', schnitz: '#8b6a4c' }).forEach(([k, c]) => { T['lack_' + k] = ['lack', .9, c, .62, .6]; });
const E = { eisen: ['#1c1f20', .5, .6], gold: ['#d8a63c', .3, 1], dunkel: ['#0b0b0c', .9, 0], laterne: ['#c9d3cf', .1, 0], wasser: ['#2c3b36', .06, 0], blei: ['#6d7170', .75, .1], ton: ['#a65f3e', .85, 0], laub: ['#4c6a2c', .8, 0], bluete: ['#b8433f', .7, 0], ware1: ['#d8cfb4', .4, 0], ware2: ['#6f4a2a', .5, 0], ware3: ['#7f8f7a', .3, 0], ware4: ['#b98a45', .5, 0] };

// Sonne mit zwei Schattenkarten: 1 = fein um den Betrachter, 0 = grob fuer den ganzen Platz
const LICHT = (() => {
  const c = THREE.ShaderChunk.lights_fragment_begin, a = c.indexOf('#pragma unroll_loop_start', c.indexOf('NUM_DIR_LIGHTS > 0')), e = c.indexOf('#pragma unroll_loop_end', a) + 23;
  return c.slice(0, a) + `directionalLight = directionalLights[0]; getDirectionalLightInfo(directionalLight, directLight);
    #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 1
      if (receiveShadow) {
        vec2 rand = abs(vDirectionalShadowCoord[1].xy - .5); float fern = smoothstep(.45, .495, max(rand.x, rand.y)), s0 = 1., s1 = 1.; DirectionalLightShadow q;
        if (fern < 1.) { q = directionalLightShadows[1]; s1 = getShadow(directionalShadowMap[1], q.shadowMapSize, q.shadowIntensity, q.shadowBias, q.shadowRadius, vDirectionalShadowCoord[1]); }
        if (fern > 0.) { q = directionalLightShadows[0]; s0 = getShadow(directionalShadowMap[0], q.shadowMapSize, q.shadowIntensity, q.shadowBias, q.shadowRadius, vDirectionalShadowCoord[0]); }
        directLight.color *= mix(s1, s0, fern);
      }
    #endif
    RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
` + c.slice(e);
})();
const GLATT = /^(zimmer|scheibe|schild)$/;

export function material(name, umwelt) {
  let m;
  if (GLATT.test(name)) {
    const n = tex('glas_n', false).clone(); n.repeat.setScalar(name === 'zimmer' ? 1 : .8);
    m = new THREE.MeshStandardMaterial({ map: name === 'scheibe' ? null : tex(name), roughness: name === 'schild' ? .45 : .06, metalness: 0, envMap: umwelt, envMapIntensity: name === 'schild' ? .6 : 1.6, normalMap: name === 'schild' ? null : n, normalScale: new THREE.Vector2(.12, .12) });
    if (name === 'scheibe') Object.assign(m, { color: new THREE.Color('#10150f'), transparent: true, opacity: .28, depthWrite: false });
  } else if (['fenster', 'laden', 'kirche'].includes(name)) {
    const mr = tex(name + '_m', false);
    m = new THREE.MeshStandardMaterial({ map: tex(name), roughnessMap: mr, metalnessMap: mr, metalness: 1, roughness: 1, envMap: umwelt, envMapIntensity: .9 });
  } else if (E[name]) {
    const [c, r, k] = E[name]; m = new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: k, envMap: umwelt });
  } else {
    const [t, g, c, r, n] = T[name] ?? T.putz0;
    m = new THREE.MeshStandardMaterial({ map: tex(t).clone(), normalMap: tex(t + '_n', false).clone(), color: Array.isArray(c) ? new THREE.Color(...c) : c, roughness: r, normalScale: new THREE.Vector2(n, n) });
    m.map.repeat.setScalar(1 / g); m.normalMap.repeat.setScalar(1 / g);
  }
  m.name = name; m.vertexColors = true;
  // Eckpunktfarbe = vorberechnetes Himmelslicht (Wurzel, 0..2), nicht Oberflaechenfarbe.
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWelt;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    if (umwelt && m.envMap) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', '') + `
      { float offen = clamp(dot(vColor.rgb*vColor.rgb*2., vec3(.4)) * 1.5, .06, 1.); radiance *= offen; }  // enge Gassen spiegeln keinen freien Himmel`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWelt;
      float h3(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
      float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
        return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
      .replace('#include <color_fragment>', /fenster|laden$|kirche|wasser|zimmer|scheibe|schild/.test(name) ? '' : `
        float gross = n3(vWelt*.23)*.6 + n3(vWelt*.9)*.4;
        diffuseColor.rgb *= .8 + .36*gross;
        float schmutz = (1.-smoothstep(.0,1.5,vWelt.y+n3(vWelt*2.)*.7)) * step(.05,vWelt.y);
        diffuseColor.rgb *= mix(vec3(1.), vec3(.66,.62,.56), schmutz*.7);`)
      .replace('#include <lights_fragment_begin>', LICHT).replace('#include <lights_fragment_end>', 'irradiance += vColor.rgb*vColor.rgb*2.4*PI;\n#include <lights_fragment_end>');
  };
  m.customProgramCacheKey = () => (/fenster|laden$|kirche|wasser|zimmer|scheibe|schild/.test(name) ? 'glatt' : 'rau') + !!m.envMap;
  return m;
}
