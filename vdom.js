// Tiny VDom for the Pocket game: h() + index-based diff/patch + a Root that
// re-renders in place. Pocket 1.0.0 has no DOM UI layer at all (canvas
// Joystick/Button only), so the menu and the forge hub both run on this.
// Deliberately small: no keys (children diff by index, lists stay in order),
// no components, no event delegation — handlers attach per element.
// Candidate to upstream into pocket.js once the game has stressed it.
(function () {
  'use strict';

  function h(tag, props) {
    const kids = [];
    for (let i = 2; i < arguments.length; i++) {
      const c = arguments[i];
      if (c === null || c === undefined || c === false) continue;
      if (Array.isArray(c)) {
        for (const k of c) {
          if (k === null || k === undefined || k === false) continue;
          kids.push(typeof k === 'object' ? k : { text: String(k) });
        }
      } else kids.push(typeof c === 'object' ? c : { text: String(c) });
    }
    return { tag: tag, props: props || {}, children: kids };
  }

  function setProp(el, k, v) {
    if (k === 'className') { el.className = v || ''; return; }
    if (k === 'style' && v && typeof v === 'object') {
      for (const s in v) el.style[s] = v[s];
      return;
    }
    if (k === 'disabled' || k === 'checked' || k === 'value') { el[k] = v; return; }
    if (k === 'onClick' || k === 'onPointerDown' || k === 'onPointerUp' || k === 'onInput' || k === 'onChange') {
      const ev = k.slice(2).toLowerCase();
      el._vl = el._vl || {};
      if (el._vl[ev]) el.removeEventListener(ev, el._vl[ev]);
      if (v) { el._vl[ev] = v; el.addEventListener(ev, v); }
      return;
    }
    if (v === null || v === undefined || v === false) el.removeAttribute(k);
    else el.setAttribute(k, v);
  }

  function applyProps(el, oldP, newP) {
    oldP = oldP || {}; newP = newP || {};
    for (const k in oldP) if (!(k in newP)) setProp(el, k, null);
    for (const k in newP) if (oldP[k] !== newP[k]) setProp(el, k, newP[k]);
    // Style keys removed between renders.
    if (oldP.style && newP.style) for (const s in oldP.style) if (!(s in newP.style)) el.style[s] = '';
  }

  function create(v) {
    if (v.text !== undefined) return document.createTextNode(v.text);
    const el = document.createElement(v.tag);
    applyProps(el, {}, v.props);
    for (const c of v.children) el.appendChild(create(c));
    return el;
  }

  // Patch the DOM node for oldV into newV. Returns the resulting node.
  function patch(node, oldV, newV) {
    if (newV === null || newV === undefined) { node.remove(); return null; }
    if (oldV.text !== undefined || newV.text !== undefined) {
      if (oldV.text !== newV.text) {
        // Text <-> element swap: a text node becoming an element (or the
        // reverse) must be replaced by a fresh node of the new kind — not
        // by an empty text node. (This dropped the stage thumbnails at
        // indices 1-2 when the roster's ‹ › arrow buttons patched into
        // stage buttons: their text child became an empty text node
        // instead of the <img>.)
        const n = newV.text === undefined ? create(newV) : document.createTextNode(newV.text);
        node.replaceWith(n);
        return n;
      }
      return node;
    }
    if (oldV.tag !== newV.tag) {
      const n = create(newV);
      node.replaceWith(n);
      return n;
    }
    applyProps(node, oldV.props, newV.props);
    const oc = oldV.children, nc = newV.children;
    // Remove extras from the end first so indices stay valid.
    while (node.childNodes.length > nc.length) node.lastChild.remove();
    for (let i = 0; i < nc.length; i++) {
      if (i >= oc.length) node.appendChild(create(nc[i]));
      else patch(node.childNodes[i], oc[i], nc[i]);
    }
    return node;
  }

  function Root(el) { this.el = el; this.v = null; }
  Root.prototype.render = function (v) {
    if (!this.v) { this.el.appendChild(create(v)); }
    else patch(this.el.firstChild, this.v, v);
    this.v = v;
  };
  Root.prototype.clear = function () { this.el.innerHTML = ''; this.v = null; };

  window.VDom = { h: h, Root: Root };
})();
