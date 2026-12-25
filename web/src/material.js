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
  sandstein: ['sandstein', 2.1, '#fff0e4', .92, .8], sandstein_dunkel: ['sandstein', 2.6, '#c9b0a4', .95, .8], sandstein_grau: ['sandstein', 2.3, '#c9e0d8', .95, .8],
  pflaster: ['pflaster', 1.95, '#f2ece2', .82, 1], platten: ['platten', 1.9, '#efe8dc', .9, .7],
  balken: ['holz', 1.1, '#6b5442', .9, .6], balken_hell: ['holz', 1.1, '#cfc4ab', .8, .5], tor: ['holz', 1.1, '#6d4428', .7, 1], tor2: ['holz', 1.1, '#3f5a48', .7, 1],
  laden_gruen: ['holz', .5, '#5d7a62', .8, .8], laden_grau: ['holz', .5, '#8e958f', .8, .8],
};
['#efe3c6', '#e4d2ae', '#ded8c8', '#e8cfae', '#d9d3b6', '#e6dccb', '#d5bd98', '#cfd2c4'].forEach((c, i) => { T['putz' + i] = ['putz', 4.2, c, .95, .55]; });
const E = { eisen: ['#1c1f20', .5, .6], gold: ['#d8a63c', .3, 1], dunkel: ['#0b0b0c', .9, 0], laterne: ['#c9d3cf', .1, 0], wasser: ['#2c3b36', .06, 0] };

export function material(name, umwelt) {
  let m;
  if (['fenster', 'laden', 'kirche'].includes(name)) {
    const mr = tex(name + '_m', false);
    m = new THREE.MeshStandardMaterial({ map: tex(name), roughnessMap: mr, metalnessMap: mr, metalness: 1, roughness: 1, envMap: umwelt, envMapIntensity: .9 });
  } else if (E[name]) {
    const [c, r, k] = E[name]; m = new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: k, envMap: umwelt });
  } else {
    const [t, g, c, r, n] = T[name] ?? T.putz0;
    m = new THREE.MeshStandardMaterial({ map: tex(t).clone(), normalMap: tex(t + '_n', false).clone(), color: c, roughness: r, normalScale: new THREE.Vector2(n, n) });
    m.map.repeat.setScalar(1 / g); m.normalMap.repeat.setScalar(1 / g);
  }
  m.name = name; m.vertexColors = true;
  // Eckpunktfarbe = vorberechnetes Himmelslicht (Wurzel, 0..2), nicht Oberflaechenfarbe.
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWelt;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvWelt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    if (umwelt && m.envMap) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      { float offen = clamp(dot(vColor.rgb*vColor.rgb*2., vec3(.4)) * 1.5, .06, 1.); radiance *= offen; }  // enge Gassen spiegeln keinen freien Himmel`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWelt;
      float h3(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
      float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
        return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
      .replace('#include <color_fragment>', /fenster|laden$|kirche|wasser/.test(name) ? '' : `
        float gross = n3(vWelt*.23)*.6 + n3(vWelt*.9)*.4;
        diffuseColor.rgb *= .8 + .36*gross;
        float schmutz = (1.-smoothstep(.0,1.5,vWelt.y+n3(vWelt*2.)*.7)) * step(.05,vWelt.y);
        diffuseColor.rgb *= mix(vec3(1.), vec3(.66,.62,.56), schmutz*.7);`)
      .replace('#include <lights_fragment_end>', 'irradiance += vColor.rgb*vColor.rgb*2.4*PI;\n#include <lights_fragment_end>');
  };
  m.customProgramCacheKey = () => (/fenster|laden$|kirche|wasser/.test(name) ? 'glatt' : 'rau') + !!m.envMap;
  return m;
}
