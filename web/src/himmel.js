import * as THREE from 'three';
export function himmel(sonne) {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { sonne: { value: sonne } },
    vertexShader: 'varying vec3 r; void main(){ r = position; vec4 p = projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 r; uniform vec3 sonne;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y); }
      float fbm(vec2 p){ float s=0., a=.5; for(int i=0;i<6;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
      void main(){ vec3 d=normalize(r); float y=max(d.y,0.), s=max(dot(d,sonne),0.);
        vec3 c=mix(vec3(.80,.86,.90), vec3(.16,.36,.74), pow(y,.48)); c+=vec3(1.,.8,.55)*(.28*pow(s,6.)+.5*pow(s,60.));
        vec2 u=d.xz/(d.y+.18)*1.5; float w=fbm(u+vec2(3.1,8.7)), v=fbm(u*1.02+sonne.xz*.1+vec2(3.1,8.7));
        float k=smoothstep(.50,.72,w)*smoothstep(.02,.22,d.y); vec3 wc=mix(vec3(1.35,1.3,1.22), vec3(.72,.77,.85), smoothstep(-.02,.12,v-.52+.06));
        c=mix(c,wc,k*.85); c+=vec3(30.,26.,20.)*smoothstep(.99985,.99995,s); gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), m); o.frustumCulled = false; o.renderOrder = -1; return o;
}
