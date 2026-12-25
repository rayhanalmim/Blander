// Cartoon kit: smooth bodies grown from bones, two-tone light, ink outline. All our own code; three.js (MIT) draws it.
import * as THREE from "three";
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const INK = new THREE.Color("#17142b");
export const sun = V(-.55, .75, .62).normalize();
const shade = { value: new THREE.Color("#8f8fd8") }, res = { value: new THREE.Vector2(1, 1) };
export const setRes = (w, h) => res.value.set(w, h);
export const setShade = c => shade.value.set(c);
// the mood of a shot: colour of the shadows, fire light from one side, coloured air far away
const fire = { value: V(0, 1, 0) }, fireC = { value: new THREE.Color("#ff7a2a") }, fireK = { value: 0 }, fogC = { value: new THREE.Color("#8fb4ff") }, fogD = { value: 0 }, tint = { value: new THREE.Color("#ffffff") };
export function mood(o = {}) { shade.value.set(o.shade ?? "#8f8fd8"); fire.value.copy(o.fire ?? V(0, 1, 0)).normalize(); fireC.value.set(o.fireC ?? "#ff7a2a"); fireK.value = o.fireK ?? 0; fogC.value.set(o.fogC ?? "#8fb4ff"); fogD.value = o.fog ?? 0; tint.value.set(o.tint ?? "#ffffff"); }

export function toon(col, o = {}) {
  return new THREE.ShaderMaterial({
    lights: true, side: o.side ?? THREE.FrontSide,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), col: { value: new THREE.Color(col) }, sh: shade, amt: { value: o.shade ?? .62 }, cut: { value: o.cut ?? .12 }, rim: { value: o.rim ?? .0 }, face: { value: o.face ?? null }, useFace: { value: o.face ? 1 : 0 }, R: { value: o.R ?? 1 }, col2: { value: new THREE.Color(o.col2 ?? col) }, sun: { value: sun }, haze: { value: o.haze ?? 0 }, hazeC: { value: new THREE.Color(o.hazeC ?? "#cfeaff") }, fire, fireC, fireK, fogC, fogD, tint, streak: { value: o.streak ?? 0 }, lines: { value: o.lines ?? 0 } },
    vertexShader: `#include <common>
#include <shadowmap_pars_vertex>
varying vec3 vN,vP,vW,vV; attribute float crease,edge; varying float vC,vE; void main(){ vP=position; vC=crease; vE=edge;
#ifdef USE_INSTANCING
 vec4 worldPosition=modelMatrix*instanceMatrix*vec4(position,1.); vec3 transformedNormal=normalMatrix*mat3(instanceMatrix)*normal;
#else
 vec4 worldPosition=modelMatrix*vec4(position,1.); vec3 transformedNormal=normalMatrix*normal;
#endif
 vW=worldPosition.xyz; vN=normalize(inverseTransformDirection(transformedNormal,viewMatrix)); vV=normalize(cameraPosition-vW);
 #include <shadowmap_vertex>
 gl_Position=projectionMatrix*viewMatrix*worldPosition; }`,
    fragmentShader: `#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
uniform vec3 col,col2,sh,sun,hazeC,fire,fireC,fogC; uniform vec3 tint; uniform float fireK,fogD; uniform float amt,cut,rim,useFace,R,haze,streak,lines; uniform sampler2D face; varying float vC,vE; varying vec3 vN,vP,vW,vV;
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; float d=dot(n,sun); float w=fwidth(d)*.8+.004; float lit=smoothstep(cut-w,cut+w,d)*smoothstep(.45,.55,getShadowMask());
 vec3 c=col; if(streak>0.) c=mix(col,col2,smoothstep(.52,.56,vn(vW.xz*vec2(.9,2.2)*streak)));
 if(useFace>.5&&vP.z>0.) c=texture2D(face,vP.xy/(2.*R)+.5).rgb;
 vec3 dark=c*mix(vec3(1.),sh,amt); vec3 o=mix(dark,c,lit);
 float f=1.-max(dot(n,normalize(vV)),0.); float r=smoothstep(.72,.76,f)*step(.0,dot(n,normalize(vec3(.9,.35,-.6)))); o=mix(o,mix(c,vec3(1.,.97,.86),.75),r*rim);
 o*=tint; if(fireK>0.){ float q=dot(n,fire), e=smoothstep(.42,.50,f)*step(.05,q), a=smoothstep(.40,.46,q)*.42+e*.45; o=mix(o,min(o*.45+fireC*(.10+.32*e+.95*c),vec3(1.)),clamp(a*fireK,0.,.92)); }
 if(lines>0.) o=mix(o,vec3(.0086,.007,.024),smoothstep(lines,lines+.10,vC));
 if(vE>.0) o=mix(o,vec3(.0086,.007,.024),smoothstep(.40,.52,vE));
 o=mix(o,hazeC,haze); if(fogD>0.) o=mix(o,fogC,1.-exp(-fogD*max(0.,distance(cameraPosition,vW)-6.))); gl_FragColor=vec4(o,1.);
 #include <colorspace_fragment>
}` });
}
const hulls = {};
export function hullMat(px) {
  return hulls[px] ??= new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { px: { value: px }, res, ink: { value: INK } },
    vertexShader: `uniform float px; uniform vec2 res; void main(){ 
#ifdef USE_INSTANCING
 vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*mat3(instanceMatrix)*normal);
#else
 vec4 p=modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*normal);
#endif
  vec4 c=projectionMatrix*p; vec2 s=(projectionMatrix*vec4(n,0.)).xy*vec2(res.x/res.y,1.); float l=length(s); s=l>1e-5?s/l:vec2(0.); c.xy+=s*vec2(res.y/res.x,1.)*px/960.*c.w*min(1.,length(n.xy)*1.6); c.z+=.00025*c.w; gl_Position=c; }`,
    fragmentShader: `uniform vec3 ink; void main(){ gl_FragColor=vec4(ink,1.);
 #include <colorspace_fragment>
}` });
}
export function add(parent, g, m, px = 4.2) {
  const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; parent.add(o);
  if (px) { const h = new THREE.Mesh(g, hullMat(px)); o.add(h); } return o;
}

// ---- soft shapes: list of round bones melted together
export const bone = (a, b, ra, rb, k = .03) => ({ a, b, ra, rb: rb ?? ra, k });
export const egg = (c, r, k = .03, q) => ({ c, r, k, q: q ? q.clone().invert() : null });
// distance to one shape, in plain numbers (this runs millions of times)
function dst(x, y, z, s) {
  if (s.c) { let a = x - s.c.x, b = y - s.c.y, c = z - s.c.z; const q = s.q; if (q) { const tx = 2 * (q.y * c - q.z * b), ty = 2 * (q.z * a - q.x * c), tz = 2 * (q.x * b - q.y * a), a1 = a + q.w * tx + q.y * tz - q.z * ty, b1 = b + q.w * ty + q.z * tx - q.x * tz, c1 = c + q.w * tz + q.x * ty - q.y * tx; a = a1; b = b1; c = c1; } const r = s.r; a /= r.x; b /= r.y; c /= r.z; const k0 = Math.sqrt(a * a + b * b + c * c), a2 = a / r.x, b2 = b / r.y, c2 = c / r.z, k1 = Math.sqrt(a2 * a2 + b2 * b2 + c2 * c2); return k1 < 1e-9 ? -Math.min(r.x, r.y, r.z) : k0 * (k0 - 1) / k1; }
  const A = s.a, B = s.b, bx = B.x - A.x, by = B.y - A.y, bz = B.z - A.z, px = x - A.x, py = y - A.y, pz = z - A.z, h = Math.max(0, Math.min(1, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz + 1e-12))), u = px - bx * h, v = py - by * h, w = pz - bz * h; return Math.sqrt(u * u + v * v + w * w) - (s.ra + (s.rb - s.ra) * h);
}
const melt = (x, y, z, L) => { let d = 1e3; for (let i = 0; i < L.length; i++) { const s = L[i], e = dst(x, y, z, s), k = s.k, h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - h * h * k * .25; } return d; };
const dist = (p, s) => dst(p.x, p.y, p.z, s);
export function field(parts, cuts = []) {
  return p => { let d = melt(p.x, p.y, p.z, parts); for (const s of cuts) d = Math.max(d, typeof s === "function" ? s(p) : -dist(p, s)); return d; };
}
export function skinOf(parts, vox, cuts) {      // surface nets. Every block of 5 x 5 x 5 cells only looks at the shapes near it
  const f = field(parts, cuts), cl = cuts ?? [], lo = V(9, 9, 9), hi = V(-9, -9, -9); for (const s of parts) for (const [c, r] of s.c ? [[s.c, Math.max(s.r.x, s.r.y, s.r.z)]] : [[s.a, s.ra], [s.b, s.rb]]) { lo.min(V(c.x - r, c.y - r, c.z - r)); hi.max(V(c.x + r, c.y + r, c.z + r)); }
  lo.addScalar(-3 * vox); hi.addScalar(3 * vox); const N = [0, 1, 2].map(i => Math.ceil((hi.getComponent(i) - lo.getComponent(i)) / vox) + 1), [nx, ny, nz] = N, D = new Float32Array(nx * ny * nz), p = V(0, 0, 0), B = 5, km = Math.max(...parts.map(s => s.k)), LX = lo.x, LY = lo.y, LZ = lo.z, bx = Math.ceil(nx / B), by = Math.ceil(ny / B), near = [], full = (x, y, z, L, skip) => { let d = melt(x, y, z, L); if (d < skip) { p.set(x, y, z); for (const s of cl) { const e = typeof s === "function" ? s(p) : -dst(x, y, z, s); if (e > d) d = e; } } return d; };
  for (let z = 0; z < nz; z += B) for (let y = 0; y < ny; y += B) for (let x = 0; x < nx; x += B) {   // skip far blocks
    const X = LX + (x + 2) * vox, Y = LY + (y + 2) * vox, Z = LZ + (z + 2) * vox, c = f(p.set(X, Y, Z)), far = Math.abs(c) > vox * B * 1.6; let L = null;
    if (!far) { const e = parts.map(s => dst(X, Y, Z, s)), m = Math.min(...e) + vox * 11 + km; L = parts.filter((_, i) => e[i] < m); } near.push(L);
    for (let k = z; k < Math.min(z + B, nz); k++) for (let j = y; j < Math.min(y + B, ny); j++) for (let i = x, skip = 0, v = c; i < Math.min(x + B, nx); i++) { if (!far) { if (skip > 0) skip--; else { v = full(LX + i * vox, LY + j * vox, LZ + k * vox, L, vox * 4); skip = Math.floor(Math.abs(v) / (vox * 1.6)) - 2; } } D[i + nx * (j + ny * k)] = v; } }
  const id = new Int32Array(nx * ny * nz).fill(-1), P = [], I = [], W = [], C = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], nq = nx * ny, g = new Float64Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const q = i + nx * (j + ny * k), m = (D[q] < 0) + (D[q + 1] < 0) + (D[q + nx] < 0) + (D[q + nx + 1] < 0) + (D[q + nq] < 0) + (D[q + nq + 1] < 0) + (D[q + nq + nx] < 0) + (D[q + nq + nx + 1] < 0); if (!m || m === 8) continue; for (let c = 0; c < 8; c++) g[c] = D[q + (c & 1) + nx * ((c >> 1 & 1) + ny * (c >> 2))]; let n = 0, X = 0, Y = 0, Z = 0; for (const [a, b] of C) if (g[a] < 0 !== g[b] < 0) { const t = g[a] / (g[a] - g[b]); X += (a & 1) + t * ((b & 1) - (a & 1)); Y += (a >> 1 & 1) + t * ((b >> 1 & 1) - (a >> 1 & 1)); Z += (a >> 2) + t * ((b >> 2) - (a >> 2)); n++; } id[q] = P.length / 3; W.push(q); P.push(LX + (i + X / n) * vox, LY + (j + Y / n) * vox, LZ + (k + Z / n) * vox); }
  const S = [1, nx, nq]; for (const q of W) { const i = q % nx, j = Math.floor(q / nx) % ny, k = Math.floor(q / nq); if (!i || !j || !k) continue; const a = D[q] < 0; for (let e = 0; e < 3; e++) { if (a === D[q + S[e]] < 0) continue; const u = S[(e + 1) % 3], v = S[(e + 2) % 3], w = [id[q], id[q - u], id[q - u - v], id[q - v]]; if (w[0] < 0 || w[1] < 0 || w[2] < 0 || w[3] < 0) continue; a ? I.push(w[0], w[1], w[2], w[0], w[2], w[3]) : I.push(w[0], w[2], w[1], w[0], w[3], w[2]); } }
  const n = W.length, Nn = new Float32Array(P.length), Cr = new Float32Array(n), Ed = new Float32Array(n), h = vox * .8, hh = .008, cut = (x, y, z, d) => { if (!cl.length) return d; p.set(x, y, z); for (const s of cl) { const e = typeof s === "function" ? s(p) : -dst(x, y, z, s); if (e > d) d = e; } return d; };
  for (let i = 0; i < n; i++) { const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], q = W[i], a = q % nx, b = Math.floor(q / nx) % ny, c = Math.floor(q / nq), L = near[Math.floor(a / B) + bx * (Math.floor(b / B) + by * Math.floor(c / B))] ?? parts; let e0 = -1; p.set(x, y, z); if (cuts) for (const s of cl) { const e = typeof s === "function" ? s(p) : -dst(x, y, z, s); if (e > e0) e0 = e; } Ed[i] = Math.max(0, 1 + e0 / .0072); if (!cuts) Ed[i] = 0;
    const F = e0 < -.025 ? (X, Y, Z) => melt(X, Y, Z, L) : (X, Y, Z) => cut(X, Y, Z, melt(X, Y, Z, L)); let u = F(x + h, y, z) - F(x - h, y, z), v = F(x, y + h, z) - F(x, y - h, z), w = F(x, y, z + h) - F(x, y, z - h); const l = Math.sqrt(u * u + v * v + w * w) || 1; u /= l; v /= l; w /= l; Nn[i * 3] = u; Nn[i * 3 + 1] = v; Nn[i * 3 + 2] = w; Cr[i] = 1 - F(x + u * hh, y + v * hh, z + w * hh) / hh; }
  const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); G.setAttribute("normal", new THREE.BufferAttribute(Nn, 3)); G.setAttribute("crease", new THREE.BufferAttribute(Cr, 1)); G.setAttribute("edge", new THREE.BufferAttribute(Ed, 1)); G.setIndex(I); G.f = f; return G;
}
// ribbon, spike, stroke: an oval swept along a curve. w(t), h(t) half sizes, up = flat side direction
export function sweep(pts, w, h, up = V(0, 1, 0), n = 60, m = 20) {
  const c = new THREE.CatmullRomCurve3(pts), P = [], N = [], I = []; const u = typeof up === "function" ? up : () => up;
  for (let i = 0; i <= n; i++) { const t = i / n, o = c.getPoint(t), d = c.getTangent(t), b = V().crossVectors(d, u(t)).normalize(), a = V().crossVectors(b, d); const W = w(t), H = h(t); for (let j = 0; j < m; j++) { const q = 2 * Math.PI * j / m, x = Math.cos(q), y = Math.sin(q), v = o.clone().addScaledVector(a, x * W).addScaledVector(b, y * H), nn = V(0, 0, 0).addScaledVector(a, x * H).addScaledVector(b, y * W).normalize(); P.push(v.x, v.y, v.z); N.push(nn.x, nn.y, nn.z); if (i < n) { const e = i * m + j, r = i * m + (j + 1) % m; I.push(e, r, e + m, r, r + m, e + m); } } }
  for (const [e, s] of [[0, -1], [n, 1]]) { const o = c.getPoint(e / n), d = c.getTangent(e / n).multiplyScalar(s), k = P.length / 3; P.push(o.x, o.y, o.z); N.push(d.x, d.y, d.z); for (let j = 0; j < m; j++) { const a = e * m + j, b = e * m + (j + 1) % m; s < 0 ? I.push(k, b, a) : I.push(k, a, b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return g;
}
const flat = new THREE.MeshBasicMaterial({ color: INK });
export function onto(geo, p, up = 0) {   // nearest point on a soft shape, lifted a little
  const f = geo.f, e = .002; p = p.clone(); let n; for (let i = 0; i < 14; i++) { n = V(f(V(p.x + e, p.y, p.z)) - f(V(p.x - e, p.y, p.z)), f(V(p.x, p.y + e, p.z)) - f(V(p.x, p.y - e, p.z)), f(V(p.x, p.y, p.z + e)) - f(V(p.x, p.y, p.z - e))).normalize(); p.addScaledVector(n, -f(p) * .9); } return p.addScaledVector(n, up);
}
export function stroke(parent, geo, pts, w = .0032, col) {   // an ink line lying on a soft shape
  const f = geo.f, e = .002, q = new THREE.CatmullRomCurve3(pts).getPoints(16).map(p => { for (let i = 0; i < 12; i++) { const n = V(f(V(p.x + e, p.y, p.z)) - f(V(p.x - e, p.y, p.z)), f(V(p.x, p.y + e, p.z)) - f(V(p.x, p.y - e, p.z)), f(V(p.x, p.y, p.z + e)) - f(V(p.x, p.y, p.z - e))).normalize(); p.addScaledVector(n, -f(p)); } return p; });
  const o = new THREE.Mesh(sweep(q, t => w * Math.sin(Math.PI * Math.min(1, t * .9 + .08)) + 1e-4, t => w * Math.sin(Math.PI * Math.min(1, t * .9 + .08)) + 1e-4, V(.31, .3, .9), 30, 8), col ? new THREE.MeshBasicMaterial({ color: col }) : flat); parent.add(o);
}
export function ik(a, c, l1, l2, pole) {   // where the elbow or knee goes; also pulls the end in if it is too far
  const d = V().subVectors(c, a); let L = d.length(); if (L > (l1 + l2) * .995) { L = (l1 + l2) * .995; c.copy(a).addScaledVector(d.clone().normalize(), L); } d.normalize(); const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(); return a.clone().addScaledVector(d, x).addScaledVector(p, h);
}
