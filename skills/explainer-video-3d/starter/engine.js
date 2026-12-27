// Engine: camera, per-size framing, sub-frame motion blur, finishing pass. Nothing here is specific to one film.
import * as THREE from "three";

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const smooth = (t, a, b) => { const u = seg(t, a, b); return u * u * (3 - 2 * u); };
export const easeOut = (t, a, b, p = 3) => 1 - (1 - seg(t, a, b)) ** p;
export const easeIn = (t, a, b, p = 3) => seg(t, a, b) ** p;
export const mix = (a, b, u) => a + (b - a) * u;
export const rand = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/** One continuous camera path. keys: [t, camX,camY,camZ, lookX,lookY,lookZ, fov, roll]. Never stops between keys. */
export function path(keys, t) {
  const n = keys.length;
  let i = 0; while (i < n - 2 && t > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[i + 1], h = b[0] - a[0], u = clamp((t - a[0]) / h);
  const slope = (j, k) => {
    if (j === 0) return (keys[1][k] - keys[0][k]) / (keys[1][0] - keys[0][0]);
    if (j === n - 1) return (keys[j][k] - keys[j - 1][k]) / (keys[j][0] - keys[j - 1][0]);
    const [p, c, x] = [keys[j - 1], keys[j], keys[j + 1]], w = (c[0] - p[0]) / (x[0] - p[0]);
    return ((c[k] - p[k]) / (c[0] - p[0])) * (1 - w) + ((x[k] - c[k]) / (x[0] - c[0])) * w;
  };
  const u2 = u * u, u3 = u2 * u;
  return a.map((_, k) => k === 0 ? t
    : a[k] * (2 * u3 - 3 * u2 + 1) + h * slope(i, k) * (u3 - 2 * u2 + u) + b[k] * (3 * u2 - 2 * u3) + h * slope(i + 1, k) * (u3 - u2));
}

const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

export function makeEngine({ W, H, scale, sub, fps, framing }) {
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(w, h, false);
  renderer.autoClear = false; renderer.localClippingEnabled = true;
  renderer.shadowMap.enabled = true;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, W / H, 0.5, 6000);
  const look = { exposure: 1, foot: 0.75, fade: 0, grain: 0.018, fadeColor: new THREE.Color(0.02, 0.008, 0.012) };

  const target = (depthBuffer) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer });
  const frameRT = target(true), sumRT = target(false);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false;
  const flat = new THREE.Scene(); flat.add(quad);
  const flatCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const shader = (fragmentShader, uniforms, extra = {}) => new THREE.ShaderMaterial({
    vertexShader: "varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }",
    fragmentShader: "varying vec2 v;" + fragmentShader, uniforms, depthTest: false, depthWrite: false, ...extra });
  const add = shader("uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(texture2D(t, v).rgb, vec3(12.)) * k, 1.); }",
    { t: { value: frameRT.texture }, k: { value: 1 } },
    { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
  // Finish: filmic curve, vignette, dark foot under the subtitles, fine grain (also hides banding in skies)
  const finish = shader(`uniform sampler2D t; uniform float exposure, foot, fade, seed, grain; uniform vec3 fadeColor;
    float r(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec3 x = texture2D(t, v).rgb * exposure;
      x = clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.);
      x = pow(x, vec3(1. / 2.2));
      x *= 1. - .32 * smoothstep(.35, .95, length((v - .5) * vec2(.8, 1.)));
      float f = smoothstep(.32, 0., v.y); x = mix(x, vec3(.035, .018, .022), f * f * foot);
      x = mix(x, fadeColor, fade);
      x += (r(gl_FragCoord.xy + seed) - .5) * grain;
      gl_FragColor = vec4(x, 1.); }`,
    { t: { value: sumRT.texture }, exposure: { value: 1 }, foot: { value: 0 }, fade: { value: 0 }, seed: { value: 0 }, grain: { value: 0 }, fadeColor: { value: look.fadeColor } });
  const pass = (m, rt) => { quad.material = m; renderer.setRenderTarget(rt); renderer.render(flat, flatCam); };

  const keys = framing && framing.length ? framing : [[0, 1, 0, 0]];
  function frameFor(t) {
    let i = 0; while (i < keys.length - 1 && t >= keys[i + 1][0]) i++;
    const a = keys[i], b = keys[i + 1]; if (!b) return a;
    const u = smooth(t, a[0], b[0]); return a.map((x, k) => mix(x, b[k], u));
  }

  return {
    THREE, scene, camera, look, canvas: renderer.domElement, renderer,
    setCamera(k) {
      camera.position.set(k[1], k[2], k[3]); camera.fov = k[7]; camera.up.set(0, 1, 0);
      camera.lookAt(k[4], k[5], k[6]); camera.rotateZ(((k[8] || 0) * Math.PI) / 180);
    },
    /** Averages `sub` moments inside a half-open shutter: real motion blur and anti-aliasing in one go. */
    render(t, update) {
      renderer.setRenderTarget(sumRT); renderer.setClearColor(0, 1); renderer.clear();
      const fr = frameFor(t);
      for (let s = 0; s < sub; s++) {
        update(t + ((s / sub) * 0.5) / fps);
        camera.fov = (2 * Math.atan(Math.tan((camera.fov * Math.PI) / 360) * fr[1]) * 180) / Math.PI;
        camera.setViewOffset(w, h, halton(s + 1, 2) - 0.5 + fr[2] * w, halton(s + 1, 3) - 0.5 + fr[3] * h, w, h);
        camera.updateProjectionMatrix();
        renderer.setRenderTarget(frameRT); renderer.clear(); renderer.render(scene, camera);
        add.uniforms.k.value = 1 / sub; pass(add, sumRT);
      }
      finish.uniforms.exposure.value = look.exposure; finish.uniforms.foot.value = look.foot;
      finish.uniforms.fade.value = look.fade; finish.uniforms.grain.value = look.grain; finish.uniforms.seed.value = (Math.round(t * fps) * 91.7) % 53;
      pass(finish, null);
    },
  };
}
