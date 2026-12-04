/*! Pocket 1.0 - a tiny mobile-first 2D game framework for WebGL and Canvas2D.
 *
 * QUICK START
 *   const { Game, Scene, Sprite } = Pocket;
 *   const game = new Game({ width: 360, height: 640, mode: 'expand' });
 *   class Main extends Scene {
 *     enter() { this.add(new Hero(100, 100)); }
 *     update(dt) {}
 *     draw(r) { r.fillRect(0, 0, 50, 50, '#f55'); }      // world space
 *     drawUI(r) { r.drawText('Hello', 10, 10); }         // screen space
 *   }
 *   game.start(new Main());
 *
 * COORDINATES
 *   You always draw in "virtual" units (game.width x game.height). Pocket scales
 *   that to the real screen, handles devicePixelRatio, letterboxing, and rotation.
 *
 * COLLISION & EVENTS
 *   hero.setCollider({ w: 10, h: 6, ox: -5, oy: -6, layer: LAYER.PLAYER, mask: LAYER.NPC | LAYER.PROP });
 *   scene.world.map = tilemap;  scene.world.move(hero, dx, dy);       // slides, never tunnels
 *   scene.add(new Zone({ x, y, r: 10, pad: 28, interact: true, onInteract: (who, zone) => ... }));
 *   Zone area = exact trigger (enter/stay/exit); area + pad = wider interact range and tap target.
 *   Interact via key (input.bind('interact', ['KeyE'])), a button (world.interactButton) or a tap.
 *
 * RENDERER API (identical for WebGL and Canvas2D)
 *   r.drawImage(tex, sx, sy, sw, sh, x, y, w, h, opts)
 *   r.drawTexture(tex, x, y, opts)
 *   r.fillRect(x, y, w, h, color, opts)   r.strokeRect(...)   r.line(...)
 *   r.drawText(str, x, y, opts)
 *   opts: { alpha, rotation, ax, ay, flipX, flipY, tint }   (tint is WebGL-only)
 */
(function (root, factory) {
  var P = factory();
  if (typeof module === 'object' && module.exports) module.exports = P;
  else root.Pocket = P;
})(typeof self !== 'undefined' ? self : this, function () {
'use strict';

/* ------------------------------------------------------------------ utils */
const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const rand = (a, b) => a + Math.random() * (b - a);
const pick = (arr) => arr[(Math.random() * arr.length) | 0];
const rng = (v) => (Array.isArray(v) ? rand(v[0], v[1]) : v);
const val = (v, g) => (typeof v === 'function' ? v(g) : v);

const ease = {
  linear: (t) => t,
  quadIn: (t) => t * t,
  quadOut: (t) => t * (2 - t),
  quadInOut: (t) => (t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t),
  cubicOut: (t) => { t -= 1; return t * t * t + 1; },
  backOut: (t) => { const c = 1.70158; t -= 1; return t * t * ((c + 1) * t + c) + 1; },
  bounceOut: (t) => {
    if (t < 1 / 2.75) return 7.5625 * t * t;
    if (t < 2 / 2.75) { t -= 1.5 / 2.75; return 7.5625 * t * t + 0.75; }
    if (t < 2.5 / 2.75) { t -= 2.25 / 2.75; return 7.5625 * t * t + 0.9375; }
    t -= 2.625 / 2.75; return 7.5625 * t * t + 0.984375;
  },
  elasticOut: (t) => (t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t - 0.075) * TAU / 0.3) + 1),
};

const hit = {
  rects: (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y,
  circles: (ax, ay, ar, bx, by, br) => (ax - bx) * (ax - bx) + (ay - by) * (ay - by) <= (ar + br) * (ar + br),
  point: (px, py, r) => px >= r.x && px <= r.x + r.w && py >= r.y && py <= r.y + r.h,
};

class Emitter {
  constructor() { this._h = {}; }
  on(e, fn) { (this._h[e] || (this._h[e] = [])).push(fn); return this; }
  off(e, fn) { const l = this._h[e]; if (l) { const i = l.indexOf(fn); if (i >= 0) l.splice(i, 1); } return this; }
  emit(e, ...a) { const l = this._h[e]; if (l) for (const fn of l.slice()) fn(...a); return this; }
}

/* ------------------------------------------------------------------ color */
const WHITE = [1, 1, 1, 1];
const _colorCache = new Map();
let _colorCtx = null;
function parseColor(c) {
  if (c === undefined || c === null) return WHITE;
  if (Array.isArray(c)) return c;
  if (typeof c === 'number') return [((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255, 1];
  let v = _colorCache.get(c);
  if (v) return v;
  const m = /^#([0-9a-f]{3,8})$/i.exec(c);
  if (m) {
    let h = m[1];
    if (h.length === 3 || h.length === 4) h = h.split('').map((x) => x + x).join('');
    v = [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255,
      h.length >= 8 ? parseInt(h.substr(6, 2), 16) / 255 : 1];
  } else {
    if (!_colorCtx) { const cv = document.createElement('canvas'); cv.width = cv.height = 1; _colorCtx = cv.getContext('2d'); }
    _colorCtx.clearRect(0, 0, 1, 1); _colorCtx.fillStyle = c; _colorCtx.fillRect(0, 0, 1, 1);
    const d = _colorCtx.getImageData(0, 0, 1, 1).data;
    v = [d[0] / 255, d[1] / 255, d[2] / 255, d[3] / 255];
  }
  _colorCache.set(c, v);
  return v;
}
const _cssCache = new Map();
function cssColor(c) {
  if (typeof c === 'string') return c;
  let s = _cssCache.get(c);
  if (!s) {
    const p = parseColor(c);
    s = 'rgba(' + Math.round(p[0] * 255) + ',' + Math.round(p[1] * 255) + ',' + Math.round(p[2] * 255) + ',' + p[3] + ')';
    _cssCache.set(c, s);
  }
  return s;
}

/* ---------------------------------------------------------------- texture */
class Texture {
  constructor(source, opts) {
    opts = opts || {};
    this.source = source;
    this.width = source.naturalWidth || source.width;
    this.height = source.naturalHeight || source.height;
    this.pixelArt = opts.pixelArt !== false;
    this.scale = opts.scale || 1; // physical pixels per logical unit (used by drawTexture)
    this._gl = null; this._glEpoch = -1; this._glr = null;
  }
  static fromCanvas(w, h, fn, opts) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    fn(c.getContext('2d'), w, h);
    return new Texture(c, opts);
  }
}

let _measureCtx = null;
function measureText(str, font) {
  if (!_measureCtx) _measureCtx = document.createElement('canvas').getContext('2d');
  _measureCtx.font = font;
  return _measureCtx.measureText(str).width;
}
function fontPx(font) { const m = /(\d+(?:\.\d+)?)px/.exec(font); return m ? parseFloat(m[1]) : 16; }

/* ------------------------------------------- shared renderer helper methods */
const rendererCommon = {
  drawTexture(tex, x, y, o) {
    o = o || {};
    const w = o.w !== undefined ? o.w : tex.width / tex.scale;
    const h = o.h !== undefined ? o.h : tex.height / tex.scale;
    this.drawImage(tex, 0, 0, tex.width, tex.height, x, y, w, h, o);
  },
  strokeRect(x, y, w, h, color, lw, o) {
    lw = lw || 1;
    this.fillRect(x, y, w, lw, color, o);
    this.fillRect(x, y + h - lw, w, lw, color, o);
    this.fillRect(x, y + lw, lw, h - lw * 2, color, o);
    this.fillRect(x + w - lw, y + lw, lw, h - lw * 2, color, o);
  },
  line(x1, y1, x2, y2, width, color, o) {
    const dx = x2 - x1, dy = y2 - y1;
    this.fillRect(x1, y1, Math.sqrt(dx * dx + dy * dy), width || 1, color,
      { rotation: Math.atan2(dy, dx), ay: 0.5, alpha: o && o.alpha });
  },
  measureText(str, font) { return measureText(str, font || this.font); },
};

/* ------------------------------------------------------ Canvas2D renderer */
class Renderer2D {
  constructor(game, canvas, ctx) {
    this.game = game; this.canvas = canvas; this.ctx = ctx;
    this.type = 'canvas'; this.calls = 0; this.k = 1;
    this.view = { x: 0, y: 0, w: 0, h: 0 };
    this.font = '16px system-ui, sans-serif';
  }
  resize() { this.k = this.canvas.width / this.game.width; }
  begin(bg) {
    const c = this.ctx;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = 1;
    c.imageSmoothingEnabled = !this.game.pixelArt;
    c.fillStyle = cssColor(bg);
    c.fillRect(0, 0, this.canvas.width, this.canvas.height);
    this.calls = 0;
    this.resetCamera();
  }
  end() {}
  setCamera(x, y, z) {
    const g = this.game, k = this.k;
    this.ctx.setTransform(k * z, 0, 0, k * z, k * (g.width / 2 - x * z), k * (g.height / 2 - y * z));
    const w = g.width / z, h = g.height / z;
    this.view.x = x - w / 2; this.view.y = y - h / 2; this.view.w = w; this.view.h = h;
  }
  resetCamera() { this.setCamera(this.game.width / 2, this.game.height / 2, 1); }
  drawImage(tex, sx, sy, sw, sh, x, y, w, h, o) {
    const c = this.ctx; this.calls++;
    if (!o) { c.drawImage(tex.source, sx, sy, sw, sh, x, y, w, h); return; }
    const a = o.alpha === undefined ? 1 : o.alpha;
    const rot = o.rotation || 0, ax = o.ax || 0, ay = o.ay || 0;
    if (!rot && !o.flipX && !o.flipY) {
      if (a !== 1) c.globalAlpha = a;
      c.drawImage(tex.source, sx, sy, sw, sh, x - ax * w, y - ay * h, w, h);
      if (a !== 1) c.globalAlpha = 1;
      return;
    }
    c.save();
    c.globalAlpha = a;
    c.translate(x, y);
    if (rot) c.rotate(rot);
    c.translate(-ax * w + w / 2, -ay * h + h / 2);
    if (o.flipX || o.flipY) c.scale(o.flipX ? -1 : 1, o.flipY ? -1 : 1);
    c.drawImage(tex.source, sx, sy, sw, sh, -w / 2, -h / 2, w, h);
    c.restore();
  }
  fillRect(x, y, w, h, color, o) {
    const c = this.ctx; this.calls++;
    c.fillStyle = cssColor(color);
    if (!o) { c.fillRect(x, y, w, h); return; }
    c.globalAlpha = o.alpha === undefined ? 1 : o.alpha;
    const ax = o.ax || 0, ay = o.ay || 0;
    if (o.rotation) {
      c.save(); c.translate(x, y); c.rotate(o.rotation);
      c.fillRect(-ax * w, -ay * h, w, h);
      c.restore();
    } else c.fillRect(x - ax * w, y - ay * h, w, h);
    c.globalAlpha = 1;
  }
  drawText(str, x, y, o) {
    o = o || {};
    const c = this.ctx; this.calls++;
    c.font = o.font || this.font;
    c.textAlign = o.align || 'left';
    c.textBaseline = o.baseline || 'top';
    c.globalAlpha = o.alpha === undefined ? 1 : o.alpha;
    const s = o.scale || 1;
    c.save(); c.translate(x, y); if (s !== 1) c.scale(s, s);
    if (o.outline) {
      c.lineJoin = 'round'; c.lineWidth = (o.outlineWidth || 3) * 2; c.strokeStyle = cssColor(o.outline);
      c.strokeText(str, 0, 0);
    }
    c.fillStyle = cssColor(o.color || '#fff');
    c.fillText(str, 0, 0);
    c.restore();
    c.globalAlpha = 1;
  }
  free() {}
}
Object.assign(Renderer2D.prototype, rendererCommon);

/* ------------------------------------------------------- WebGL renderer */
const VS = 'attribute vec2 aPos;attribute vec2 aUV;attribute vec4 aCol;uniform vec2 uScale;uniform vec2 uOff;' +
  'varying vec2 vUV;varying vec4 vCol;void main(){gl_Position=vec4(aPos*uScale+uOff,0.,1.);vUV=aUV;vCol=aCol;}';
const FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n' +
  'uniform sampler2D uTex;varying vec2 vUV;varying vec4 vCol;void main(){gl_FragColor=texture2D(uTex,vUV)*vCol;}';
const MAXQ = 4000, FPQ = 32; // max quads per batch, floats per quad

class RendererGL {
  constructor(game, canvas, gl) {
    this.game = game; this.canvas = canvas; this.gl = gl;
    this.type = 'webgl'; this.calls = 0; this.epoch = 0; this.lost = false;
    this.view = { x: 0, y: 0, w: 0, h: 0 };
    this.font = '16px system-ui, sans-serif';
    this.data = new Float32Array(MAXQ * FPQ);
    this._n = 0; this._tex = null;
    this._text = new Map();
    this.white = Texture.fromCanvas(1, 1, (c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, 1, 1); }, { pixelArt: true });
    this._init();
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; });
    canvas.addEventListener('webglcontextrestored', () => { this.epoch++; this._init(); this.lost = false; });
  }
  _shader(type, src) {
    const gl = this.gl, s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('Shader: ' + gl.getShaderInfoLog(s));
    return s;
  }
  _init() {
    const gl = this.gl;
    const p = gl.createProgram();
    gl.attachShader(p, this._shader(gl.VERTEX_SHADER, VS));
    gl.attachShader(p, this._shader(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('Program: ' + gl.getProgramInfoLog(p));
    gl.useProgram(p);
    this.prog = p;
    this.uScale = gl.getUniformLocation(p, 'uScale');
    this.uOff = gl.getUniformLocation(p, 'uOff');
    gl.uniform1i(gl.getUniformLocation(p, 'uTex'), 0);
    const idx = new Uint16Array(MAXQ * 6);
    for (let i = 0, v = 0; i < MAXQ; i++, v += 4) idx.set([v, v + 1, v + 2, v, v + 2, v + 3], i * 6);
    this.ibuf = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.ibuf);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    this.vbuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.vbuf);
    gl.bufferData(gl.ARRAY_BUFFER, this.data.byteLength, gl.DYNAMIC_DRAW);
    const attr = (name, size, off) => {
      const l = gl.getAttribLocation(p, name);
      gl.enableVertexAttribArray(l);
      gl.vertexAttribPointer(l, size, gl.FLOAT, false, 32, off);
    };
    attr('aPos', 2, 0); attr('aUV', 2, 8); attr('aCol', 4, 16);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); // premultiplied alpha
    gl.disable(gl.DEPTH_TEST);
    this._n = 0; this._tex = null;
  }
  resize() {}
  _glTex(t) {
    if (t._glr === this && t._glEpoch === this.epoch) return t._gl;
    const gl = this.gl, h = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, h);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, t.source);
    const f = t.pixelArt ? gl.NEAREST : gl.LINEAR;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    t._gl = h; t._glr = this; t._glEpoch = this.epoch;
    return h;
  }
  free(t) {
    if (t._glr === this && t._glEpoch === this.epoch && t._gl) { this.gl.deleteTexture(t._gl); t._gl = null; t._glEpoch = -1; }
  }
  begin(bg) {
    if (this.lost) return;
    const gl = this.gl, c = parseColor(bg);
    gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    gl.clearColor(c[0], c[1], c[2], 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    this.calls = 0; this._n = 0; this._tex = null;
    this.resetCamera();
  }
  end() { if (!this.lost) this.flush(); }
  flush() {
    if (!this._n || !this._tex) { this._n = 0; return; }
    const gl = this.gl;
    const h = this._glTex(this._tex);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, h);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.vbuf);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.data.subarray(0, this._n * FPQ));
    gl.drawElements(gl.TRIANGLES, this._n * 6, gl.UNSIGNED_SHORT, 0);
    this._n = 0; this.calls++;
  }
  setCamera(x, y, z) {
    if (this.lost) return;
    this.flush();
    const g = this.game, sx = (2 * z) / g.width, sy = (-2 * z) / g.height;
    this.gl.uniform2f(this.uScale, sx, sy);
    this.gl.uniform2f(this.uOff, -x * sx, -y * sy);
    const w = g.width / z, h = g.height / z;
    this.view.x = x - w / 2; this.view.y = y - h / 2; this.view.w = w; this.view.h = h;
  }
  resetCamera() { this.setCamera(this.game.width / 2, this.game.height / 2, 1); }
  _quad(tex, u0, v0, u1, v1, x, y, w, h, r, g, b, a, rot, ax, ay) {
    if (this.lost) return;
    if (tex !== this._tex || this._n >= MAXQ) { this.flush(); this._tex = tex; }
    const x0 = -ax * w, y0 = -ay * h, x1 = x0 + w, y1 = y0 + h;
    let X0, Y0, X1, Y1, X2, Y2, X3, Y3;
    if (rot) {
      const c = Math.cos(rot), s = Math.sin(rot);
      X0 = x + x0 * c - y0 * s; Y0 = y + x0 * s + y0 * c;
      X1 = x + x1 * c - y0 * s; Y1 = y + x1 * s + y0 * c;
      X2 = x + x1 * c - y1 * s; Y2 = y + x1 * s + y1 * c;
      X3 = x + x0 * c - y1 * s; Y3 = y + x0 * s + y1 * c;
    } else {
      X0 = x + x0; Y0 = y + y0; X1 = x + x1; Y1 = Y0; X2 = X1; Y2 = y + y1; X3 = X0; Y3 = Y2;
    }
    const d = this.data;
    let i = this._n * FPQ;
    d[i++] = X0; d[i++] = Y0; d[i++] = u0; d[i++] = v0; d[i++] = r; d[i++] = g; d[i++] = b; d[i++] = a;
    d[i++] = X1; d[i++] = Y1; d[i++] = u1; d[i++] = v0; d[i++] = r; d[i++] = g; d[i++] = b; d[i++] = a;
    d[i++] = X2; d[i++] = Y2; d[i++] = u1; d[i++] = v1; d[i++] = r; d[i++] = g; d[i++] = b; d[i++] = a;
    d[i++] = X3; d[i++] = Y3; d[i++] = u0; d[i++] = v1; d[i++] = r; d[i++] = g; d[i++] = b; d[i++] = a;
    this._n++;
  }
  drawImage(tex, sx, sy, sw, sh, x, y, w, h, o) {
    let r = 1, g = 1, b = 1, a = 1, rot = 0, ax = 0, ay = 0, fx = false, fy = false;
    if (o) {
      if (o.alpha !== undefined) a = o.alpha;
      if (o.tint !== undefined) { const t = parseColor(o.tint); r = t[0]; g = t[1]; b = t[2]; a *= t[3]; }
      rot = o.rotation || 0; ax = o.ax || 0; ay = o.ay || 0; fx = !!o.flipX; fy = !!o.flipY;
    }
    let u0 = sx / tex.width, v0 = sy / tex.height, u1 = (sx + sw) / tex.width, v1 = (sy + sh) / tex.height, t;
    if (fx) { t = u0; u0 = u1; u1 = t; }
    if (fy) { t = v0; v0 = v1; v1 = t; }
    this._quad(tex, u0, v0, u1, v1, x, y, w, h, r * a, g * a, b * a, a, rot, ax, ay);
  }
  fillRect(x, y, w, h, color, o) {
    const c = parseColor(color);
    let a = c[3], rot = 0, ax = 0, ay = 0;
    if (o) { if (o.alpha !== undefined) a *= o.alpha; rot = o.rotation || 0; ax = o.ax || 0; ay = o.ay || 0; }
    this._quad(this.white, 0.5, 0.5, 0.5, 0.5, x, y, w, h, c[0] * a, c[1] * a, c[2] * a, a, rot, ax, ay);
  }
  _textTex(str, font, color, outline, ow) {
    const key = font + '|' + color + '|' + outline + '|' + ow + '|' + str;
    let t = this._text.get(key);
    if (t) return t;
    if (this._text.size > 200) { for (const v of this._text.values()) this.free(v.tex); this._text.clear(); }
    const px = fontPx(font), tw = measureText(str, font), th = px * 1.3;
    const pad = Math.ceil((outline ? ow : 0) + px * 0.2) + 2;
    const cw = Math.ceil(tw) + pad * 2, ch = Math.ceil(th) + pad * 2, k = this.game.dpr;
    const c = document.createElement('canvas');
    c.width = Math.ceil(cw * k); c.height = Math.ceil(ch * k);
    const x = c.getContext('2d');
    x.scale(k, k); x.font = font; x.textBaseline = 'top'; x.lineJoin = 'round';
    if (outline) { x.lineWidth = ow * 2; x.strokeStyle = cssColor(outline); x.strokeText(str, pad, pad); }
    x.fillStyle = cssColor(color); x.fillText(str, pad, pad);
    t = { tex: new Texture(c, { pixelArt: false }), w: cw, h: ch, pad: pad, tw: tw, th: th };
    this._text.set(key, t);
    return t;
  }
  drawText(str, x, y, o) {
    o = o || {};
    const t = this._textTex(str, o.font || this.font, o.color || '#fff', o.outline || '', o.outlineWidth || 3);
    const s = o.scale || 1, al = o.align || 'left', bl = o.baseline || 'top';
    const ox = al === 'center' ? -t.tw / 2 : al === 'right' ? -t.tw : 0;
    const oy = bl === 'middle' ? -t.th / 2 : bl === 'bottom' ? -t.th : 0;
    this.drawImage(t.tex, 0, 0, t.tex.width, t.tex.height, x + (ox - t.pad) * s, y + (oy - t.pad) * s, t.w * s, t.h * s,
      { alpha: o.alpha });
  }
}
Object.assign(RendererGL.prototype, rendererCommon);

/* ------------------------------------------------------------------ input */
class Input extends Emitter {
  constructor(game) {
    super();
    this.game = game;
    this.pointers = new Map(); // id -> { id,x,y,sx,sy,down,fresh,up,owner,... }
    this.taps = []; this.swipes = [];
    this._keys = new Set(); this._pressed = new Set();
    this._binds = { interact: ['KeyE', 'Enter'], action: ['Space', 'KeyJ'], cancel: ['Escape', 'KeyX'] };
    const el = game.container;
    el.addEventListener('pointerdown', (e) => this._down(e));
    el.addEventListener('pointermove', (e) => this._move(e));
    el.addEventListener('pointerup', (e) => this._up(e, false));
    el.addEventListener('pointercancel', (e) => this._up(e, true));
    window.addEventListener('keydown', (e) => {
      if (!this._keys.has(e.code)) this._pressed.add(e.code);
      this._keys.add(e.code);
      if (e.code.indexOf('Arrow') === 0 || e.code === 'Space') e.preventDefault();
    });
    window.addEventListener('keyup', (e) => this._keys.delete(e.code));
    window.addEventListener('blur', () => this._keys.clear());
  }
  _pos(e) {
    const r = this.game.canvas.getBoundingClientRect();
    return [((e.clientX - r.left) / r.width) * this.game.width, ((e.clientY - r.top) / r.height) * this.game.height];
  }
  _down(e) {
    try { this.game.container.setPointerCapture(e.pointerId); } catch (err) {}
    const p = this._pos(e);
    this.pointers.set(e.pointerId, {
      id: e.pointerId, x: p[0], y: p[1], sx: p[0], sy: p[1], cx: e.clientX, cy: e.clientY,
      t0: performance.now(), down: true, fresh: true, up: false, cancelled: false, owner: null, type: e.pointerType,
    });
  }
  _move(e) {
    const q = this.pointers.get(e.pointerId);
    if (!q || !q.down) return;
    const p = this._pos(e);
    q.x = p[0]; q.y = p[1]; q.mx = e.clientX; q.my = e.clientY;
  }
  _up(e, cancelled) {
    const q = this.pointers.get(e.pointerId);
    if (!q) return;
    const p = this._pos(e);
    q.x = p[0]; q.y = p[1]; q.mx = e.clientX; q.my = e.clientY;
    q.down = false; q.up = true; q.cancelled = cancelled;
  }
  // Called once per update step, after UI widgets have claimed their pointers.
  _gestures() {
    for (const q of this.pointers.values()) {
      if (!q.up || q.owner || q.cancelled) continue;
      const dx = (q.mx === undefined ? q.cx : q.mx) - q.cx, dy = (q.my === undefined ? q.cy : q.my) - q.cy;
      const dist = Math.sqrt(dx * dx + dy * dy), dur = performance.now() - q.t0;
      if (dist < 12 && dur < 500) {
        const t = { x: q.x, y: q.y }; this.taps.push(t); this.emit('tap', t);
      } else if (dist > 40 && dur < 700) {
        const s = { x: q.sx, y: q.sy, dx: dx, dy: dy, dir: Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up') };
        this.swipes.push(s); this.emit('swipe', s);
      }
    }
  }
  _endStep() {
    for (const [id, q] of this.pointers) { if (q.up) this.pointers.delete(id); else q.fresh = false; }
    this.taps.length = 0; this.swipes.length = 0; this._pressed.clear();
  }
  get isDown() { for (const q of this.pointers.values()) if (q.down) return true; return false; }
  key(code) { return this._keys.has(code); }
  keyPressed(code) { return this._pressed.has(code); }
  // Named actions: input.bind('interact', ['KeyF']); input.actionPressed('interact')
  bind(name, codes) { this._binds[name] = Array.isArray(codes) ? codes : [codes]; return this; }
  action(name) { const b = this._binds[name]; if (b) for (const c of b) if (this._keys.has(c)) return true; return false; }
  actionPressed(name) { const b = this._binds[name]; if (b) for (const c of b) if (this._pressed.has(c)) return true; return false; }
  axis() {
    const k = this._keys;
    const x = (k.has('ArrowRight') || k.has('KeyD') ? 1 : 0) - (k.has('ArrowLeft') || k.has('KeyA') ? 1 : 0);
    const y = (k.has('ArrowDown') || k.has('KeyS') ? 1 : 0) - (k.has('ArrowUp') || k.has('KeyW') ? 1 : 0);
    return { x: x, y: y };
  }
}

/* ------------------------------------------------------------------ audio */
class AudioBus {
  constructor() {
    this.ctx = null; this.buffers = new Map(); this._music = null; this._muted = false;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AC();
      this.master = this.ctx.createGain();
      this.master.connect(this.ctx.destination);
      const unlock = () => { if (this.ctx.state !== 'running') this.ctx.resume(); };
      ['pointerdown', 'touchend', 'keydown'].forEach((ev) => window.addEventListener(ev, unlock, { passive: true }));
    } catch (e) { this.ctx = null; }
  }
  async load(name, url) {
    if (!this.ctx) return;
    const buf = await (await fetch(url)).arrayBuffer();
    this.buffers.set(name, await this.ctx.decodeAudioData(buf));
  }
  play(name, o) {
    o = o || {};
    const b = this.buffers.get(name);
    if (!this.ctx || !b) return { stop() {} };
    const src = this.ctx.createBufferSource(), g = this.ctx.createGain();
    src.buffer = b; src.loop = !!o.loop; src.playbackRate.value = o.rate || 1;
    g.gain.value = o.volume === undefined ? 1 : o.volume;
    src.connect(g); g.connect(this.master); src.start();
    return { stop() { try { src.stop(); } catch (e) {} } };
  }
  music(name, o) {
    if (this._music) this._music.stop();
    this._music = this.play(name, Object.assign({ loop: true, volume: 0.6 }, o));
    return this._music;
  }
  // Procedural placeholder sound effects, no asset files needed.
  beep(o) {
    if (!this.ctx) return;
    o = o || {};
    const t = this.ctx.currentTime, dur = o.dur || 0.1, f = o.freq || 440;
    const osc = this.ctx.createOscillator(), g = this.ctx.createGain();
    osc.type = o.type || 'square';
    osc.frequency.setValueAtTime(f, t);
    if (o.slide) osc.frequency.exponentialRampToValueAtTime(Math.max(20, f + o.slide), t + dur);
    g.gain.setValueAtTime(o.volume === undefined ? 0.15 : o.volume, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(g); g.connect(this.master);
    osc.start(t); osc.stop(t + dur + 0.02);
  }
  get muted() { return this._muted; }
  set muted(v) { this._muted = !!v; if (this.master) this.master.gain.value = v ? 0 : 1; }
  suspend() { if (this.ctx && this.ctx.state === 'running') this.ctx.suspend(); }
  resume() { if (this.ctx && this.ctx.state === 'suspended') this.ctx.resume(); }
}

/* ----------------------------------------------------------------- assets */
class Assets {
  constructor(game) { this.game = game; this.items = {}; }
  get(name) {
    if (!(name in this.items)) throw new Error('Asset not loaded: ' + name);
    return this.items[name];
  }
  // manifest: { images: {name: url}, sounds: {name: url}, json: {name: url} }
  async load(manifest, onProgress) {
    const jobs = [];
    const add = (kind, map) => Object.keys(map || {}).forEach((n) => jobs.push({ kind: kind, name: n, url: map[n] }));
    add('image', manifest.images); add('sound', manifest.sounds); add('json', manifest.json);
    let done = 0;
    await Promise.all(jobs.map(async (j) => {
      if (j.kind === 'image') {
        const img = new Image();
        await new Promise((res, rej) => { img.onload = res; img.onerror = () => rej(new Error('Failed: ' + j.url)); img.src = j.url; });
        this.items[j.name] = new Texture(img, { pixelArt: this.game.pixelArt });
      } else if (j.kind === 'sound') {
        await this.game.audio.load(j.name, j.url);
      } else {
        this.items[j.name] = await (await fetch(j.url)).json();
      }
      done++;
      if (onProgress) onProgress(done / jobs.length);
    }));
    return this;
  }
}

/* ------------------------------------------------------------ save / tweens */
class Save {
  constructor(ns) { this.ns = ns; this.mem = {}; }
  get(k, d) {
    try { const v = localStorage.getItem(this.ns + k); return v === null ? (k in this.mem ? this.mem[k] : d) : JSON.parse(v); }
    catch (e) { return k in this.mem ? this.mem[k] : d; }
  }
  set(k, v) { this.mem[k] = v; try { localStorage.setItem(this.ns + k, JSON.stringify(v)); } catch (e) {} }
  remove(k) { delete this.mem[k]; try { localStorage.removeItem(this.ns + k); } catch (e) {} }
}

class Tweens {
  constructor() { this.list = []; }
  to(target, props, dur, o) {
    o = o || {};
    const tw = {
      target: target, to: props, from: {}, dur: dur, t: -(o.delay || 0), started: false, dead: false,
      ease: typeof o.ease === 'function' ? o.ease : (ease[o.ease] || ease.quadOut),
      onUpdate: o.onUpdate, onDone: o.onDone,
      cancel() { this.dead = true; },
    };
    tw.done = new Promise((res) => { tw._res = res; });
    this.list.push(tw);
    return tw;
  }
  after(sec, fn) { return this.to({}, {}, 0, { delay: sec, onDone: fn }); }
  update(dt) {
    const L = this.list;
    for (let i = 0; i < L.length; i++) {
      const tw = L[i];
      if (tw.dead) continue;
      tw.t += dt;
      if (tw.t < 0) continue;
      if (!tw.started) { tw.started = true; for (const k in tw.to) tw.from[k] = tw.target[k]; }
      const k = tw.dur > 0 ? Math.min(1, tw.t / tw.dur) : 1, e = tw.ease(k);
      for (const p in tw.to) tw.target[p] = lerp(tw.from[p], tw.to[p], e);
      if (tw.onUpdate) tw.onUpdate(k);
      if (k >= 1) { tw.dead = true; if (tw.onDone) tw.onDone(); tw._res(); }
    }
    this.list = L.filter((t) => !t.dead);
  }
  clear() { this.list.length = 0; }
}

/* ----------------------------------------------------------- scene system */
class Camera {
  constructor() {
    this.x = null; this.y = null; this.zoom = 1; this.target = null; this.lerp = 0.15;
    this.offset = { x: 0, y: 0 }; this.bounds = null; this.snap = true;
    this._sp = 0; this._st = 0; this._sd = 0;
  }
  follow(target, lerpAmt) { this.target = target; if (lerpAmt !== undefined) this.lerp = lerpAmt; return this; }
  centerOn(x, y) { this.x = x; this.y = y; }
  // Convert a screen/virtual point (e.g. a tap) into world coordinates.
  toWorld(sx, sy, g) {
    return { x: (this.x === null ? g.width / 2 : this.x) + (sx - g.width / 2) / this.zoom,
             y: (this.y === null ? g.height / 2 : this.y) + (sy - g.height / 2) / this.zoom };
  }
  shake(power, dur) { this._sp = power === undefined ? 4 : power; this._sd = this._st = dur || 0.3; }
  update(dt, g) {
    if (this.x === null) { this.x = g.width / 2; this.y = g.height / 2; }
    if (this.target) {
      const k = 1 - Math.pow(1 - this.lerp, dt * 60);
      this.x += (this.target.x + this.offset.x - this.x) * k;
      this.y += (this.target.y + this.offset.y - this.y) * k;
    }
    if (this._st > 0) this._st -= dt;
    this._clamp(g);
  }
  _clamp(g) {
    const b = this.bounds;
    if (!b) return;
    const hw = g.width / this.zoom / 2, hh = g.height / this.zoom / 2;
    this.x = b.w <= hw * 2 ? b.x + b.w / 2 : clamp(this.x, b.x + hw, b.x + b.w - hw);
    this.y = b.h <= hh * 2 ? b.y + b.h / 2 : clamp(this.y, b.y + hh, b.y + b.h - hh);
  }
  apply(r, g) {
    if (this.x === null) { this.x = g.width / 2; this.y = g.height / 2; }
    let x = this.x, y = this.y;
    if (this._st > 0) {
      const p = this._sp * (this._st / this._sd);
      x += rand(-p, p); y += rand(-p, p);
    }
    if (this.snap && g.pixelArt) { x = Math.round(x * this.zoom) / this.zoom; y = Math.round(y * this.zoom) / this.zoom; }
    r.setCamera(x, y, this.zoom);
  }
}

class Entity {
  constructor(x, y) { this.x = x || 0; this.y = y || 0; this.z = 0; this.dead = false; this.scene = null; this.game = null; }
  start() {} update(dt) {} render(r) {}
  kill() { this.dead = true; }
  setCollider(o) { this.collider = new Collider(o); this.collider.owner = this; return this.collider; }
}

class Scene {
  constructor() {
    this.game = null; this.objects = []; this.ui = [];
    this.camera = new Camera(); this.transparent = false;
    this.world = new CollisionWorld(this);
  }
  enter() {} exit() {}
  update(dt) {}
  drawBack(r) {} // world space, behind entities
  draw(r) {}     // world space, in front of entities
  drawUI(r) {}   // screen space, in front of everything
  add(o) { o.scene = this; o.game = this.game; this.objects.push(o); if (o.start) o.start(); return o; }
  addUI(w) { this.ui.push(w); return w; }
  _updateUI(dt) { for (const w of this.ui) if (w.update) w.update(dt); }
  _update(dt) {
    this.update(dt);
    const os = this.objects;
    let dead = false;
    for (let i = 0; i < os.length; i++) { const o = os[i]; if (!o.dead) { if (o.update) o.update(dt); } if (o.dead) dead = true; }
    if (dead) this.objects = os.filter((o) => !o.dead);
    this.world._update(dt);
    this.camera.update(dt, this.game);
  }
  _render(r) {
    this.camera.apply(r, this.game);
    this.drawBack(r);
    this.objects.sort((a, b) => a.z - b.z);
    for (const o of this.objects) if (o.render) o.render(r);
    this.draw(r);
    if (this.world.debug) this.world.drawDebug(r);
    r.resetCamera();
    this.drawUI(r);
    for (const w of this.ui) if (w.draw) w.draw(r);
  }
}

class SceneStack {
  constructor(game) { this.game = game; this.stack = []; }
  get top() { return this.stack[this.stack.length - 1]; }
  push(s) { s.game = this.game; this.stack.push(s); s.enter(); return s; }
  pop() { const s = this.stack.pop(); if (s) s.exit(); return s; }
  replace(s) { while (this.stack.length) this.pop(); return this.push(s); }
}

/* -------------------------------------------------------------- collision */
// Layers are bit flags. A collider's `layer` is what it IS, its `mask` is what it reacts to.
const LAYER = { PLAYER: 1, NPC: 2, ENEMY: 4, ITEM: 8, WALL: 16, PROP: 32, ALL: 0xffff };

// A box attached to an entity. (ox, oy) is the box's top-left relative to entity.x/y.
//   solid: blocks movement of bodies whose mask includes this layer
//   onOverlap(otherEntity, otherCollider, self): called every step while overlapping a masked collider
class Collider {
  constructor(o) {
    o = o || {};
    this.w = o.w || 16; this.h = o.h || 16; this.ox = o.ox || 0; this.oy = o.oy || 0;
    this.layer = o.layer === undefined ? LAYER.PROP : o.layer;
    this.mask = o.mask === undefined ? LAYER.ALL : o.mask;
    this.solid = o.solid !== false; this.enabled = true; this.tag = o.tag || '';
    this.onOverlap = o.onOverlap || null; this.owner = null;
  }
  rect(out) {
    out = out || { x: 0, y: 0, w: 0, h: 0 };
    out.x = this.owner.x + this.ox; out.y = this.owner.y + this.oy; out.w = this.w; out.h = this.h;
    return out;
  }
}

// An event area. Two sizes: the exact area (enter / stay / exit) and a wider
// interaction range (area + pad) used for interact presses and tap targets.
//   rect:   { x, y, w, h }   (x,y = top-left)       circle: { x, y, r }  (x,y = center)
//   follow: an entity to stay attached to (use ox/oy for an offset)
class Zone extends Entity {
  constructor(o) {
    super(o.x || 0, o.y || 0);
    this.id = o.id || ''; this.label = o.label || ''; this.data = o.data;
    this.w = o.w || 0; this.h = o.h || 0; this.r = o.r || 0;
    this.mask = o.mask === undefined ? LAYER.PLAYER : o.mask;
    this.interact = !!o.interact;
    this.pad = o.pad === undefined ? (this.interact ? 20 : 0) : o.pad;
    this.once = !!o.once; this.enabled = true; this.fired = false;
    this.follow = o.follow || null; this.fox = o.ox || 0; this.foy = o.oy || 0;
    this.onEnter = o.onEnter; this.onStay = o.onStay; this.onExit = o.onExit; this.onInteract = o.onInteract;
    this.onRangeEnter = o.onRangeEnter; this.onRangeLeave = o.onRangeLeave;
    this._in = new Set(); this._tIn = new Set(); this._near = new Set(); this._tNear = new Set();
  }
  update() { if (this.follow) { this.x = this.follow.x + this.fox; this.y = this.follow.y + this.foy; } }
  get cx() { return this.r ? this.x : this.x + this.w / 2; }
  get cy() { return this.r ? this.y : this.y + this.h / 2; }
  hitRect(b, pad) {
    if (this.r) {
      const dx = clamp(this.x, b.x, b.x + b.w) - this.x, dy = clamp(this.y, b.y, b.y + b.h) - this.y, rr = this.r + pad;
      return dx * dx + dy * dy <= rr * rr;
    }
    return b.x < this.x + this.w + pad && b.x + b.w > this.x - pad && b.y < this.y + this.h + pad && b.y + b.h > this.y - pad;
  }
  hitPoint(px, py, pad) {
    if (this.r) { const dx = px - this.x, dy = py - this.y, rr = this.r + pad; return dx * dx + dy * dy <= rr * rr; }
    return px >= this.x - pad && px <= this.x + this.w + pad && py >= this.y - pad && py <= this.y + this.h + pad;
  }
}

// Every Scene owns one as scene.world. It finds colliders and zones among scene.objects.
//   world.map = tilemap                    tiles marked solid block movement too
//   world.move(entity, dx, dy)             slide against tiles + solid colliders
//   world.overlapping(rect, mask)          query
//   world.on('enter' | 'exit' | 'interact', (zone, entity) => ...)
//   world.interactButton = button          shown only while something is in range
class CollisionWorld extends Emitter {
  constructor(scene) {
    super();
    this.scene = scene; this.map = null; this.debug = false;
    this.interactButton = null; this.tapInteract = true;
    this.focus = null; this.focusBody = null; // zone currently in interact range (nearest)
    this._a = { x: 0, y: 0, w: 0, h: 0 }; this._b = { x: 0, y: 0, w: 0, h: 0 };
  }
  colliders() {
    const out = [];
    for (const o of this.scene.objects) { const c = o.collider; if (c && c.enabled && !o.dead) out.push(c); }
    return out;
  }
  zones() {
    const out = [];
    for (const o of this.scene.objects) if (o instanceof Zone && o.enabled && !o.dead) out.push(o);
    return out;
  }
  overlapping(rect, mask, ignore) {
    const out = [];
    for (const c of this.colliders()) {
      if (c === ignore || (mask !== undefined && !(mask & c.layer))) continue;
      if (hit.rects(rect, c.rect(this._b))) out.push(c);
    }
    return out;
  }
  // Moves entity.collider by (dx, dy). Axis-separated, sub-stepped so fast movers can't tunnel.
  // Returns { x, y, hits } where x / y say whether that axis was blocked.
  move(e, dx, dy) {
    const c = e.collider, res = { x: false, y: false, hits: [] };
    if (!c || !c.enabled) { e.x += dx; e.y += dy; return res; }
    const maxStep = this.map ? Math.min(6, this.map.ts * 0.4) : 6;
    const n = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / maxStep));
    const sx = dx / n, sy = dy / n, box = c.rect(), map = this.map;
    const solids = this.colliders().filter((o) => o !== c && o.solid && (c.mask & o.layer));
    const r = this._b;
    for (let i = 0; i < n; i++) {
      if (sx) {
        const want = box.x + sx;
        if (map) map.move(box, sx, 0); else box.x = want;
        if (Math.abs(box.x - want) > 1e-6) res.x = true;
        for (const o of solids) {
          if (!hit.rects(box, o.rect(r))) continue;
          box.x = sx > 0 ? r.x - box.w : r.x + r.w; res.x = true;
          if (res.hits.indexOf(o) < 0) res.hits.push(o);
        }
      }
      if (sy) {
        const want = box.y + sy;
        if (map) map.move(box, 0, sy); else box.y = want;
        if (Math.abs(box.y - want) > 1e-6) res.y = true;
        for (const o of solids) {
          if (!hit.rects(box, o.rect(r))) continue;
          box.y = sy > 0 ? r.y - box.h : r.y + r.h; res.y = true;
          if (res.hits.indexOf(o) < 0) res.hits.push(o);
        }
      }
    }
    e.x = box.x - c.ox; e.y = box.y - c.oy;
    return res;
  }
  _fire(z, cb, evt, c) {
    const once = z.once && (evt === 'enter' || evt === 'interact');
    if (once && z.fired) return;
    if (once) z.fired = true;
    if (z[cb]) z[cb](c.owner, z);
    this.emit(evt, z, c.owner);
    if (once) z.enabled = false;
  }
  _update() {
    const g = this.scene.game, input = g.input, cols = this.colliders(), a = this._a;
    // 1) per-collider overlap callbacks (pickups, hurtboxes...)
    for (const c of cols) {
      if (!c.onOverlap) continue;
      c.rect(a);
      for (const o of cols) {
        if (o === c || !(c.mask & o.layer) || !hit.rects(a, o.rect(this._b))) continue;
        c.onOverlap(o.owner, o, c);
        if (c.owner.dead) break;
      }
    }
    // 2) zones: enter / stay / exit for the exact area, range enter / leave for the wide one
    const zs = this.zones();
    for (const z of zs) {
      const inn = z._tIn, near = z._tNear;
      inn.clear(); near.clear();
      for (const c of cols) {
        if (!(z.mask & c.layer)) continue;
        c.rect(a);
        if (z.hitRect(a, 0)) inn.add(c);
        if (z.interact && z.hitRect(a, z.pad)) near.add(c);
      }
      for (const c of inn) { if (!z._in.has(c)) this._fire(z, 'onEnter', 'enter', c); else if (z.onStay) z.onStay(c.owner, z); }
      for (const c of z._in) if (!inn.has(c)) { if (z.onExit) z.onExit(c.owner, z); this.emit('exit', z, c.owner); }
      for (const c of near) if (!z._near.has(c) && z.onRangeEnter) z.onRangeEnter(c.owner, z);
      for (const c of z._near) if (!near.has(c) && z.onRangeLeave) z.onRangeLeave(c.owner, z);
      z._tIn = z._in; z._in = inn; z._tNear = z._near; z._near = near;
    }
    // 3) interaction: nearest zone in range gets the key press, button press or a tap on its wide area
    let best = null, bestC = null, bd = Infinity;
    for (const z of zs) {
      if (!z.interact || !z.enabled) continue;
      for (const c of z._near) {
        const dx = c.owner.x - z.cx, dy = c.owner.y - z.cy, d = dx * dx + dy * dy;
        if (d < bd) { bd = d; best = z; bestC = c; }
      }
    }
    this.focus = best; this.focusBody = bestC ? bestC.owner : null;
    const b = this.interactButton;
    if (b) { b.visible = !!best; if (best && best.label) b.label = best.label; }
    if (best && (input.actionPressed('interact') || (b && b.pressed))) {
      this._fire(best, 'onInteract', 'interact', bestC);
    } else if (this.tapInteract && input.taps.length) {
      for (const t of input.taps) {
        const p = this.scene.camera.toWorld(t.x, t.y, g);
        for (const z of zs) {
          if (!z.interact || !z.enabled || !z._near.size || !z.hitPoint(p.x, p.y, z.pad)) continue;
          this._fire(z, 'onInteract', 'interact', z._near.values().next().value);
          break;
        }
      }
    }
  }
  drawDebug(r) {
    const g = this.scene.game, b = this._a;
    for (const c of this.colliders()) { c.rect(b); r.strokeRect(b.x, b.y, b.w, b.h, c.solid ? '#ff4a4a' : '#ffb020', 1); }
    for (const z of this.zones()) {
      if (z.r) {
        r.drawTexture(g.circle(z.r, null, 'rgba(80,255,120,0.9)'), z.x, z.y, { ax: 0.5, ay: 0.5 });
        if (z.pad) r.drawTexture(g.circle(z.r + z.pad, null, 'rgba(255,230,80,0.7)'), z.x, z.y, { ax: 0.5, ay: 0.5 });
      } else {
        r.strokeRect(z.x, z.y, z.w, z.h, '#50ff78', 1);
        if (z.pad) r.strokeRect(z.x - z.pad, z.y - z.pad, z.w + z.pad * 2, z.h + z.pad * 2, '#ffe650', 1, { alpha: 0.7 });
      }
    }
  }
}

/* ----------------------------------------------------------------- sprite */
class Sprite extends Entity {
  // o: { fw, fh, ax, ay, anims: { name: { frames:[..], fps, loop } } }
  constructor(tex, o) {
    super(0, 0);
    o = o || {};
    this.tex = tex; this.fw = o.fw || tex.width; this.fh = o.fh || tex.height;
    this.cols = Math.max(1, Math.floor(tex.width / this.fw));
    this.ax = o.ax !== undefined ? o.ax : 0.5; this.ay = o.ay !== undefined ? o.ay : 1;
    this.anims = o.anims || {}; this.cur = null; this.frame = 0; this.time = 0; this.playing = false;
    this.scale = 1; this.rotation = 0; this.flipX = false; this.flipY = false; this.alpha = 1; this.tint = undefined;
    this.onEnd = null;
  }
  play(name, restart) {
    if (this.cur === name && !restart) return this;
    const a = this.anims[name];
    if (!a) return this;
    this.cur = name; this.time = 0; this.frame = a.frames[0]; this.playing = true;
    return this;
  }
  update(dt) {
    const a = this.anims[this.cur];
    if (!a || !this.playing) return;
    this.time += dt;
    const n = a.frames.length, i = Math.floor(this.time * (a.fps || 8));
    if (a.loop === false && i >= n) { this.frame = a.frames[n - 1]; this.playing = false; if (this.onEnd) this.onEnd(this.cur); }
    else this.frame = a.frames[i % n];
  }
  draw(r, x, y) {
    const f = this.frame, s = this.scale;
    r.drawImage(this.tex, (f % this.cols) * this.fw, Math.floor(f / this.cols) * this.fh, this.fw, this.fh,
      x === undefined ? this.x : x, y === undefined ? this.y : y, this.fw * s, this.fh * s,
      { ax: this.ax, ay: this.ay, rotation: this.rotation, flipX: this.flipX, flipY: this.flipY, alpha: this.alpha, tint: this.tint });
  }
  render(r) { this.draw(r); }
}

/* ---------------------------------------------------------------- tilemap */
class Tilemap {
  // o: { tex, tileSize, cols, data (flat array, 0 = empty, ids start at 1), solid: [ids], x, y }
  constructor(o) {
    this.tex = o.tex; this.ts = o.tileSize || 16; this.cols = o.cols; this.data = o.data;
    this.rows = Math.ceil(o.data.length / o.cols); this.tcols = Math.max(1, Math.floor(o.tex.width / this.ts));
    this.solid = new Set(o.solid || []); this.x = o.x || 0; this.y = o.y || 0;
  }
  get width() { return this.cols * this.ts; }
  get height() { return this.rows * this.ts; }
  get(tx, ty) { return tx < 0 || ty < 0 || tx >= this.cols || ty >= this.rows ? 0 : this.data[ty * this.cols + tx]; }
  set(tx, ty, id) { if (tx >= 0 && ty >= 0 && tx < this.cols && ty < this.rows) this.data[ty * this.cols + tx] = id; }
  tileAt(wx, wy) { return this.get(Math.floor((wx - this.x) / this.ts), Math.floor((wy - this.y) / this.ts)); }
  isSolidAt(wx, wy) {
    const tx = Math.floor((wx - this.x) / this.ts), ty = Math.floor((wy - this.y) / this.ts);
    if (tx < 0 || ty < 0 || tx >= this.cols || ty >= this.rows) return true; // outside the map is solid
    return this.solid.has(this.data[ty * this.cols + tx]);
  }
  hits(b) {
    const e = 0.001;
    return this.isSolidAt(b.x, b.y) || this.isSolidAt(b.x + b.w - e, b.y) ||
      this.isSolidAt(b.x, b.y + b.h - e) || this.isSolidAt(b.x + b.w - e, b.y + b.h - e);
  }
  // Moves box {x,y,w,h} by dx,dy, sliding along solid tiles. Keep |dx|,|dy| below tile size.
  move(b, dx, dy) {
    const ts = this.ts;
    b.x += dx;
    if (dx && this.hits(b)) b.x = dx > 0 ? Math.floor((b.x + b.w - this.x) / ts) * ts + this.x - b.w - 0.001 : (Math.floor((b.x - this.x) / ts) + 1) * ts + this.x;
    b.y += dy;
    if (dy && this.hits(b)) b.y = dy > 0 ? Math.floor((b.y + b.h - this.y) / ts) * ts + this.y - b.h - 0.001 : (Math.floor((b.y - this.y) / ts) + 1) * ts + this.y;
    return b;
  }
  draw(r) {
    const ts = this.ts, v = r.view;
    const x0 = Math.max(0, Math.floor((v.x - this.x) / ts)), y0 = Math.max(0, Math.floor((v.y - this.y) / ts));
    const x1 = Math.min(this.cols - 1, Math.floor((v.x + v.w - this.x) / ts)), y1 = Math.min(this.rows - 1, Math.floor((v.y + v.h - this.y) / ts));
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) {
        const id = this.data[y * this.cols + x];
        if (!id) continue;
        const i = id - 1;
        r.drawImage(this.tex, (i % this.tcols) * ts, Math.floor(i / this.tcols) * ts, ts, ts, this.x + x * ts, this.y + y * ts, ts, ts);
      }
    }
  }
}

/* -------------------------------------------------------------- particles */
class Particles extends Entity {
  constructor() { super(0, 0); this.z = 1e6; this.list = []; }
  // o: { x, y, n, speed:[a,b], angle:[a,b], life:[a,b], size:[a,b], color:'#fff' | [colors], gravity, fade }
  emit(o) {
    const n = o.n === undefined ? 10 : o.n;
    for (let i = 0; i < n; i++) {
      const a = rng(o.angle || [0, TAU]), s = rng(o.speed || [30, 90]), life = rng(o.life || [0.3, 0.7]);
      this.list.push({
        x: o.x, y: o.y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: life, max: life,
        size: rng(o.size || [2, 4]), gravity: o.gravity || 0, fade: o.fade !== false,
        color: Array.isArray(o.color) ? pick(o.color) : (o.color || '#fff'),
      });
    }
  }
  update(dt) {
    const L = this.list;
    for (let i = L.length - 1; i >= 0; i--) {
      const p = L[i];
      p.life -= dt;
      if (p.life <= 0) { L.splice(i, 1); continue; }
      p.vy += p.gravity * dt; p.x += p.vx * dt; p.y += p.vy * dt;
    }
  }
  render(r) {
    for (const p of this.list) r.fillRect(p.x, p.y, p.size, p.size, p.color, { alpha: p.fade ? p.life / p.max : 1, ax: 0.5, ay: 0.5 });
  }
}

/* ------------------------------------------------------------- UI widgets */
class Joystick {
  // o: { radius, floating, deadzone, area: (game)=>({x,y,w,h}), x, y (fixed-mode center; numbers or functions) }
  constructor(game, o) {
    o = o || {};
    this.game = game; this.radius = o.radius || 48; this.floating = o.floating !== false; this.deadzone = o.deadzone === undefined ? 0.12 : o.deadzone;
    this.area = o.area || ((g) => ({ x: 0, y: g.height * 0.35, w: g.width * 0.5, h: g.height * 0.65 }));
    this.x = o.x || ((g) => g.safe.left + this.radius + 28);
    this.y = o.y || ((g) => g.height - g.safe.bottom - this.radius - 28);
    this.value = { x: 0, y: 0 }; this.active = false; this._p = null; this._cx = 0; this._cy = 0; this.visible = true;
  }
  get magnitude() { return Math.sqrt(this.value.x * this.value.x + this.value.y * this.value.y); }
  update() {
    const g = this.game;
    if (!this._p) {
      const a = val(this.area, g);
      for (const p of g.input.pointers.values()) {
        if (p.owner || !p.fresh || !p.down) continue;
        if (!hit.point(p.x, p.y, a)) continue;
        p.owner = this; this._p = p; this.active = true;
        this._cx = this.floating ? p.x : val(this.x, g); this._cy = this.floating ? p.y : val(this.y, g);
        break;
      }
    }
    if (this._p) {
      const p = this._p;
      if (!p.down) { this._p = null; this.active = false; this.value.x = 0; this.value.y = 0; return; }
      let dx = p.x - this._cx, dy = p.y - this._cy;
      const d = Math.sqrt(dx * dx + dy * dy), k = Math.min(1, d / this.radius);
      if (d > 0) { dx /= d; dy /= d; }
      const m = k < this.deadzone ? 0 : (k - this.deadzone) / (1 - this.deadzone);
      this.value.x = dx * m; this.value.y = dy * m;
    }
  }
  draw(r) {
    if (!this.visible) return;
    const g = this.game, base = g.circle(this.radius, 'rgba(255,255,255,0.12)', 'rgba(255,255,255,0.5)'), knob = g.circle(this.radius * 0.45, 'rgba(255,255,255,0.45)');
    if (!this.active && this.floating) return;
    const cx = this.active ? this._cx : val(this.x, g), cy = this.active ? this._cy : val(this.y, g);
    r.drawTexture(base, cx, cy, { ax: 0.5, ay: 0.5 });
    r.drawTexture(knob, cx + this.value.x * this.radius, cy + this.value.y * this.radius, { ax: 0.5, ay: 0.5 });
  }
}

class Button {
  // o: { x, y (numbers or functions), r (circle) or w,h (rect), label, font, onPress }
  constructor(game, o) {
    o = o || {};
    this.game = game; this.x = o.x; this.y = o.y; this.r = o.r || 32; this.w = o.w; this.h = o.h;
    this.label = o.label || ''; this.font = o.font || 'bold 14px system-ui, sans-serif'; this.onPress = o.onPress;
    this.held = false; this.pressed = false; this.visible = true; this._p = null;
  }
  _hit(px, py) {
    const g = this.game, x = val(this.x, g), y = val(this.y, g);
    if (this.w) return Math.abs(px - x) <= this.w / 2 + 6 && Math.abs(py - y) <= this.h / 2 + 6;
    const dx = px - x, dy = py - y;
    return dx * dx + dy * dy <= this.r * this.r * 1.5;
  }
  update() {
    this.pressed = false;
    if (this._p && !this._p.down) { this._p = null; this.held = false; }
    if (this._p || !this.visible) return;
    for (const p of this.game.input.pointers.values()) {
      if (p.owner || !p.fresh || p.cancelled) continue;
      if (!this._hit(p.x, p.y)) continue;
      p.owner = this; this._p = p.down ? p : null; this.held = p.down; this.pressed = true;
      if (this.onPress) this.onPress();
      break;
    }
  }
  draw(r) {
    if (!this.visible) return;
    const g = this.game, x = val(this.x, g), y = val(this.y, g), a = this.held ? 1 : 0.75;
    if (this.w) {
      r.fillRect(x, y, this.w, this.h, 'rgba(255,255,255,0.18)', { ax: 0.5, ay: 0.5, alpha: a });
      r.strokeRect(x - this.w / 2, y - this.h / 2, this.w, this.h, 'rgba(255,255,255,0.7)', 2, { alpha: a });
    } else {
      r.drawTexture(g.circle(this.r, 'rgba(255,255,255,0.18)', 'rgba(255,255,255,0.7)'), x, y, { ax: 0.5, ay: 0.5, alpha: a });
    }
    if (this.label) r.drawText(this.label, x, y, { font: this.font, align: 'center', baseline: 'middle', outline: 'rgba(0,0,0,0.5)', outlineWidth: 2 });
  }
}

/* ------------------------------------------------------------------- game */
class Game extends Emitter {
  /*
   * options:
   *   width, height   virtual resolution (default 360x640)
   *   mode            'fit' (letterbox) | 'expand' (keep height, width follows screen aspect)
   *   minAspect/maxAspect  limits for 'expand' (width/height)
   *   renderer        'auto' | 'webgl' | 'canvas'
   *   pixelArt        crisp nearest-neighbour scaling (default true)
   *   integerScale    snap scale to whole numbers when >= 1
   *   maxDpr          cap on devicePixelRatio (default 2, saves battery)
   *   orientation     'any' | 'portrait' | 'landscape' (shows a rotate prompt)
   *   background      clear color
   *   hz              fixed update rate (default 60)
   *   parent          element to mount into (default: full-screen overlay)
   *   debug           show FPS overlay
   *   id              save-key namespace
   */
  constructor(o) {
    super();
    o = o || {};
    this.baseW = o.width || 360; this.baseH = o.height || 640;
    this.width = this.baseW; this.height = this.baseH;
    this.mode = o.mode || 'fit'; this.minAspect = o.minAspect || 0.5; this.maxAspect = o.maxAspect || 2.2;
    this.integerScale = !!o.integerScale; this.maxDpr = o.maxDpr || 2; this.pixelArt = o.pixelArt !== false;
    this.background = o.background || '#000'; this.hz = o.hz || 60; this.orientation = o.orientation || 'any';
    this.debug = !!o.debug; this.dpr = 1; this.scale = 1; this.fps = 60; this.time = 0;
    this.safe = { top: 0, right: 0, bottom: 0, left: 0 };
    this.blocked = false; this.running = false; this._paused = false; this._acc = 0; this._circles = new Map();
    this._buildDom(o);
    this._makeRenderer(o.renderer || 'auto');
    this.input = new Input(this);
    this.audio = new AudioBus();
    this.assets = new Assets(this);
    this.save = new Save(o.id || 'pocket:');
    this.tweens = new Tweens();
    this.scenes = new SceneStack(this);
    this._frame = this._frame.bind(this);
    const rs = () => this._resize();
    window.addEventListener('resize', rs);
    window.addEventListener('orientationchange', () => setTimeout(rs, 150));
    if (window.visualViewport) window.visualViewport.addEventListener('resize', rs);
    if (window.ResizeObserver) new ResizeObserver(rs).observe(this.container);
    document.addEventListener('visibilitychange', () => (document.hidden ? this.pause() : this.resume()));
    this._resize();
  }
  _buildDom(o) {
    const c = this.container = document.createElement('div');
    c.style.cssText = 'position:' + (o.parent ? 'absolute' : 'fixed') + ';left:0;top:0;right:0;bottom:0;overflow:hidden;background:' +
      cssColor('#000') + ';touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;overscroll-behavior:none';
    (o.parent || document.body).appendChild(c);
    const cv = this.canvas = document.createElement('canvas');
    cv.style.cssText = 'position:absolute;display:block;touch-action:none;outline:none';
    c.appendChild(cv);
    this._probe = document.createElement('div');
    this._probe.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;visibility:hidden;pointer-events:none;' +
      'padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';
    c.appendChild(this._probe);
    this._rot = document.createElement('div');
    this._rot.textContent = 'Rotate your device';
    this._rot.style.cssText = 'position:absolute;inset:0;display:none;align-items:center;justify-content:center;background:#000;color:#fff;font:600 18px system-ui,sans-serif;z-index:5';
    c.appendChild(this._rot);
    const stop = (e) => e.preventDefault();
    c.addEventListener('touchmove', stop, { passive: false });
    c.addEventListener('contextmenu', stop);
    document.addEventListener('gesturestart', stop);
  }
  _makeRenderer(kind) {
    const cv = this.canvas;
    if (kind !== 'canvas') {
      try {
        const gl = cv.getContext('webgl', { alpha: false, antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
        if (gl) { this.renderer = new RendererGL(this, cv, gl); return; }
      } catch (e) { console.warn('[Pocket] WebGL failed, using Canvas2D:', e.message); }
      if (kind === 'webgl') console.warn('[Pocket] WebGL requested but unavailable.');
    }
    this.renderer = new Renderer2D(this, cv, cv.getContext('2d', { alpha: false }));
  }
  _resize() {
    const c = this.container, cw = c.clientWidth, ch = c.clientHeight;
    if (!cw || !ch) return;
    let vw = this.baseW; const vh = this.baseH;
    if (this.mode === 'expand') vw = Math.round(vh * clamp(cw / ch, this.minAspect, this.maxAspect));
    let s = Math.min(cw / vw, ch / vh);
    if (this.integerScale && s >= 1) s = Math.floor(s);
    const cssW = Math.round(vw * s), cssH = Math.round(vh * s), cv = this.canvas;
    this.dpr = Math.min(window.devicePixelRatio || 1, this.maxDpr);
    const left = Math.round((cw - cssW) / 2), top = Math.round((ch - cssH) / 2);
    cv.style.width = cssW + 'px'; cv.style.height = cssH + 'px'; cv.style.left = left + 'px'; cv.style.top = top + 'px';
    cv.width = Math.round(cssW * this.dpr); cv.height = Math.round(cssH * this.dpr);
    const changed = vw !== this.width || vh !== this.height;
    this.width = vw; this.height = vh; this.scale = cssW / vw;
    this.renderer.resize();
    const cs = getComputedStyle(this._probe), inset = (v, gap) => Math.max(0, (parseFloat(v) || 0) - gap) / this.scale;
    this.safe = {
      top: inset(cs.paddingTop, top), right: inset(cs.paddingRight, left), bottom: inset(cs.paddingBottom, top), left: inset(cs.paddingLeft, left),
    };
    const portrait = ch >= cw;
    this.blocked = (this.orientation === 'portrait' && !portrait) || (this.orientation === 'landscape' && portrait);
    this._rot.style.display = this.blocked ? 'flex' : 'none';
    if (changed) this.emit('resize', vw, vh);
  }
  start(scene) {
    if (scene) this.scenes.replace(scene);
    if (!this.running) { this.running = true; this._paused = false; this._last = performance.now(); this._raf = requestAnimationFrame(this._frame); }
    return this;
  }
  stop() { this.running = false; cancelAnimationFrame(this._raf); }
  pause() {
    if (!this.running) return;
    this.running = false; this._paused = true; cancelAnimationFrame(this._raf); this.audio.suspend(); this.emit('pause');
  }
  resume() {
    if (this.running || !this._paused) return;
    this._paused = false; this.running = true; this._last = performance.now(); this._raf = requestAnimationFrame(this._frame);
    this.audio.resume(); this.emit('resume');
  }
  _frame(now) {
    if (!this.running) return;
    this._raf = requestAnimationFrame(this._frame);
    let dt = (now - this._last) / 1000;
    this._last = now;
    if (dt > 0.1) dt = 0.1;
    if (dt > 0) this.fps = lerp(this.fps, 1 / dt, 0.05);
    if (this.blocked) return;
    this._acc += dt;
    const step = 1 / this.hz;
    let n = 0;
    while (this._acc >= step && n < 4) { this._step(step); this._acc -= step; n++; }
    if (n === 4) this._acc = 0;
    this._render();
  }
  _step(dt) {
    this.time += dt;
    this.tweens.update(dt);
    const top = this.scenes.top;
    if (top) top._updateUI(dt);
    this.input._gestures();
    if (top) top._update(dt);
    this.input._endStep();
    this.emit('update', dt);
  }
  _render() {
    const r = this.renderer, st = this.scenes.stack;
    r.begin(this.background);
    let i = st.length - 1;
    while (i > 0 && st[i].transparent) i--;
    for (; i >= 0 && i < st.length; i++) st[i]._render(r);
    if (this.debug) {
      r.fillRect(4, 4, 150, 20, '#000', { alpha: 0.55 });
      r.drawText(Math.round(this.fps) + ' fps | ' + r.type + ' | ' + r.calls + ' calls', 8, 7, { font: '12px monospace', color: '#8f8' });
    }
    r.end();
  }
  // Cached, dpr-sharp circle texture (handy for UI and particles).
  circle(radius, fill, stroke) {
    const key = radius + '|' + fill + '|' + stroke;
    let t = this._circles.get(key);
    if (t) return t;
    const k = this.dpr, size = Math.ceil((radius * 2 + 4) * k);
    t = Texture.fromCanvas(size, size, (c) => {
      c.scale(k, k); c.beginPath(); c.arc(radius + 2, radius + 2, radius - 1, 0, TAU);
      if (fill) { c.fillStyle = fill; c.fill(); }
      if (stroke) { c.lineWidth = 2; c.strokeStyle = stroke; c.stroke(); }
    }, { pixelArt: false, scale: k });
    this._circles.set(key, t);
    return t;
  }
  tween(target, props, dur, o) { return this.tweens.to(target, props, dur, o); }
  after(sec, fn) { return this.tweens.after(sec, fn); }
  vibrate(ms) { if (navigator.vibrate) navigator.vibrate(ms || 15); }
  fullscreen() {
    const el = document.documentElement, f = el.requestFullscreen || el.webkitRequestFullscreen;
    if (f) { try { f.call(el); } catch (e) {} }
  }
  lockOrientation(type) {
    try { if (screen.orientation && screen.orientation.lock) screen.orientation.lock(type).catch(() => {}); } catch (e) {}
  }
  async keepAwake() {
    try { if (navigator.wakeLock) this._wake = await navigator.wakeLock.request('screen'); } catch (e) {}
  }
}

return {
  version: '1.0.0',
  Game, Scene, Entity, Sprite, Texture, Camera, Tilemap, Particles, Joystick, Button, Emitter,
  Collider, Zone, CollisionWorld, LAYER,
  ease, hit, util: { clamp, lerp, rand, pick, parseColor },
};
});
