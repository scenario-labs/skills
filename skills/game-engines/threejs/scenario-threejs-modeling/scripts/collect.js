// Runs in the page. Turns a scene, or a list of parts that the page declares, into plain data for inspect_core.mjs.
// A page that keeps an Assembly in __TJ_APP.assembly gives better answers: joints are known, so parts that jam can be told from parts that are fixed together.
window.__MODEL = {
  roots() { const S = window.__TJ && window.__TJ.S; return S && S.main && S.main.scene ? [S.main.scene] : []; },
  parts({ subject = null, skip = [], scene = false, shut = false } = {}) { // shut: an Assembly is read closed, whatever its opening on screen
    const A = window.__TJ_APP && window.__TJ_APP.assembly, bad = (n) => skip.some((s) => n.startsWith(s)); if (A && A.list && !scene) return A.list(shut ? 0 : undefined).filter((p) => !bad(p.name) && (!subject || p.name.startsWith(subject))).map((p) => ({ ...p, matrix: p.matrix || p.rest, via: 'mesh' }));
    const out = [], count = new Map(), name = (o) => { const n = o.name || (o.parent && o.parent.name ? `${o.parent.name}/${o.type}` : o.type), k = (count.get(n) || 0) + 1; count.set(n, k); return k > 1 ? `${n} ${k}` : n; };
    const side = (m) => { const l = [].concat(m); return l.some((x) => x.side === 2) ? 'double' : l.every((x) => x.side === 1) ? 'back' : 'front'; }, clear = (m) => [].concat(m).some((x) => x.transmission > 0 || (x.transparent && x.opacity < 0.7));
    const visit = (o, on) => {
      on = on && o.visible; if (!on || bad(o.name || '')) return; const M = o.material;
      if (o.isMesh && o.geometry && o.geometry.attributes.position && ![].concat(M).every((m) => m.visible === false || (m.depthWrite === false && m.transparent))) {
        const n = name(o), given = o.userData && o.userData.names, called = (i) => (given && given[i]) || `${n} ${i + 1}`, base = { geometry: o.geometry, side: side(M), clear: clear(M), skinned: !!o.isSkinnedMesh };
        if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { const m = o.matrixWorld.clone(); o.getMatrixAt(i, m); m.premultiply(o.matrixWorld); if (Math.abs(m.determinant()) > 1e-18) out.push({ ...base, name: called(i), matrix: m, via: 'instance' }); }
        else if (o.isBatchedMesh) { for (let i = 0, k = 0; k < o.instanceCount && i < o.maxInstanceCount; i++) { let g; try { g = o.getGeometryIdAt(i); } catch { continue; } k++; if (!o.getVisibleAt(i)) continue; const m = o.matrixWorld.clone(); o.getMatrixAt(i, m); m.premultiply(o.matrixWorld); out.push({ ...base, name: called(i), matrix: m, via: 'batch', range: o.getGeometryRangeAt(g) }); } }
        else out.push({ ...base, name: n, matrix: o.matrixWorld.clone(), via: 'mesh', object: o });
      } for (const c of o.children) visit(c, on);
    };
    for (const r of this.roots()) { r.updateMatrixWorld(true); const s = subject ? r.getObjectByName(subject) : r; if (s) visit(s, true); } return out;
  },
  // Typed arrays leave the page as base64, each geometry once
  pack(o) {
    const L = (this.last = this.parts(o)), geo = new Map(), b64 = (a) => { const b = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode.apply(null, b.subarray(i, i + 32768)); return btoa(s); };
    const flat = (a, lo, hi) => { const f = new Float32Array((hi - lo) * 3); for (let i = lo; i < hi; i++) { f[(i - lo) * 3] = a.getX(i); f[(i - lo) * 3 + 1] = a.getY(i); f[(i - lo) * 3 + 2] = a.getZ(i); } return f; };
    const parts = L.map((p) => { const G = p.geometry, r = p.range || (G.drawRange && Number.isFinite(G.drawRange.count) && !p.object?.isBatchedMesh ? G.drawRange : null), key = `${G.uuid}|${r ? `${r.start}+${r.count}` : ''}`; if (!geo.has(key)) { const X = G.index, n = X ? X.count : G.attributes.position.count, s = r ? r.start : 0, e = r ? Math.min(n, s + r.count) : n, I = new Uint32Array(Math.max(0, e - s)); let lo = Infinity, hi = 0; for (let i = s; i < e; i++) { const v = (I[i - s] = X ? X.getX(i) : i); if (v < lo) lo = v; if (v >= hi) hi = v + 1; } if (lo > hi) lo = hi; for (let i = 0; i < I.length; i++) I[i] -= lo; // only the vertices of this part: a batch holds those of all the others
        geo.set(key, { id: geo.size, position: b64(flat(G.attributes.position, lo, hi)), normal: G.attributes.normal ? b64(flat(G.attributes.normal, lo, hi)) : null, index: b64(I) }); }
      const a = p.axis; return { name: p.name, g: geo.get(key).id, m: p.matrix.elements.slice(), ...(p.joint !== undefined ? { joint: p.joint || null } : {}), axis: a ? { type: a.type, origin: a.origin.toArray(), axis: a.axis.toArray() } : null, soft: !!p.soft, clear: !!p.clear, side: p.side || 'front', via: p.via, skinned: !!p.skinned }; });
    return { parts, geometries: [...geo.values()], declared: !!(window.__TJ_APP && window.__TJ_APP.assembly && !o.scene) };
  },
  // The report pairs the matrices of each step with the geometry of the first one: a page that swaps meshes on the way would be tested in places it never shows
  same(first, list) { const i = list.findIndex((p, k) => !first[k] || p.geometry !== first[k].geometry || p.range?.start !== first[k].range?.start); if (i >= 0) throw new Error(`${list[i].name} is drawn with another geometry than at the start. Keep the same meshes visible, or declare __TJ_APP.assembly and leave out --scene`); return list; },
  // Matrices at each step of the opening. An Assembly is read from its rules, any other page from __TJ_APP.explode( t ), t from 0 to 1
  async opening({ steps = 60, ...o }) {
    const T = window.__TJ_APP || {}, A = o.scene ? null : T.assembly; if (!(A && A.stages) && !T.explode) throw new Error('nothing opens here: declare __TJ_APP.assembly with its explode() rules, or __TJ_APP.explode( t )');
    const go = async (t) => { if (!(A && A.stages)) { await T.explode(t); if (window.__TJ.step) await window.__TJ.step(2); } }, read = (t) => (A && A.stages ? A.list(t).filter((p) => !(o.skip || []).some((s) => p.name.startsWith(s)) && (!o.subject || p.name.startsWith(o.subject))) : this.parts(o)), out = []; await go(0); const first = this.pack({ ...o, shut: true }), start = this.last;
    for (let s = 0; s <= steps; s++) { await go(s / steps); const L = read(s / steps); if (L.length !== first.parts.length) throw new Error(`the number of visible parts changes during the opening (${first.parts.length}, then ${L.length}): keep them visible for this check`); this.same(start, L); out.push({ t: s / steps, m: L.flatMap((p) => p.matrix.elements.slice()) }); } await go(0); return { ...first, poses: out, stages: A && A.stages ? { count: A.stages, overlap: A.overlap } : null };
  },
  // Matrices at each step of the motion. __TJ_APP.motion( t ), t from 0 to 1, or __TJ_APP.seek( seconds )
  async poses({ steps = 60, seconds = 0, ...o }) {
    const T = window.__TJ_APP || {}, A = T.assembly, go = seconds ? (t) => T.seek(t * seconds) : T.motion; if (!go) throw new Error('the page has no __TJ_APP.motion(t). Give --seconds N to use __TJ_APP.seek(seconds)'); const out = [], first = (await go(0), this.pack(o)), start = this.last;
    for (let s = 0; s <= steps; s++) { await go(s / steps); const list = A && A.poses && !o.scene ? A.parts.flatMap((p) => p.at.map((m) => ({ name: p.name, m: (p.joint ? A.joints.get(p.joint).matrix.clone().multiply(m) : m).elements.slice() }))).filter((p) => !(o.skip || []).some((q) => p.name.startsWith(q)) && (!o.subject || p.name.startsWith(o.subject))) : this.parts(o).map((p) => ({ geometry: p.geometry, range: p.range, name: p.name, m: p.matrix.elements.slice() })); if (list.length !== first.parts.length) throw new Error(`the number of visible parts changes during the motion (${first.parts.length}, then ${list.length}): keep them visible for this check`); if (list.length && list[0].geometry) this.same(start, list); out.push({ t: s / steps, m: list.flatMap((p) => p.m) }); } return { ...first, poses: out };
  },
  camera() { const c = window.__TJ.S.main.camera; c.updateMatrixWorld(true); return { matrixWorld: c.matrixWorld.elements.slice(), projectionMatrixInverse: c.projectionMatrixInverse.elements.slice(), aspect: c.aspect || 1, webgpu: c.coordinateSystem === 2001 }; },
};
