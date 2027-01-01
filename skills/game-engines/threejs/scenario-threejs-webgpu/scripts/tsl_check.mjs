#!/usr/bin/env node
// tsl_check.mjs: TSL mistakes that run without an error, found in the source. No dependency, no browser. Written for three r188.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const RULES = {
  'node-compare': ['error', 'a JavaScript comparison of a node is always false', 'use .lessThan() .greaterThan() .equal() with If() or select()'],
  'node-branch': ['error', 'a node is always true in a JavaScript if, ternary, && or ||', 'use If() inside a Fn, or select( condition, a, b ), .and() .or() .not()'],
  'node-arithmetic': ['error', 'JavaScript arithmetic on a node gives NaN or a string', 'use .add() .sub() .mul() .div() .negate()'],
  'node-math': ['error', 'Math.* on a node gives NaN', 'use the TSL function or the chained method'],
  'random-in-fn': ['warning', 'Math.random() inside a Fn runs once, when the shader is built: every vertex, pixel or particle gets the same number', 'use hash( instanceIndex ), or fill a buffer in JavaScript'],
  'outside-fn': ['error', 'If, Loop, Switch, Discard and .assign() only work while a Fn is being built', 'move the code into Fn( () => { ... } )'],
  'assign-input': ['error', 'a uniform, an attribute or uv() cannot be assigned', 'copy it first: const p = uv().toVar()'],
  'stale-formula': ['warning', 'this const is a formula, not a stored value: it is read after the variable it depends on was changed', 'add .toVar() where the value must be kept, before the change'],
  'fn-not-called': ['error', 'the slot receives the function, not its result', 'call it: Fn( () => { ... } )()'],
  'return-in-if': ['error', 'return inside If() or Loop() does not leave a Fn that has no layout', 'write to a toVar() variable and return it at the end, or give the Fn a layout with setLayout()'],
  'index-fraction': ['error', 'instanceIndex is an unsigned integer: a fraction is cut to a whole number', 'convert first: float( instanceIndex ).mul( .5 )'],
  'index-wrap': ['error', 'an unsigned integer wraps to 4,294,967,295 below zero, so max( 0 ) never helps', 'int( instanceIndex ).sub( 1 ).max( 0 ), or select() on the first element'],
  'texture-transform': ['warning', 'texture( map, uv() ) ignores map.repeat, map.offset and map.rotation', 'leave the second argument out, or multiply uv() in the node'],
  'fallback-missing': ['fallback', 'not available on the WebGL 2 fallback', 'test renderer.backend.isWebGPUBackend after init() and give the fallback its own version'],
  'fallback-index-zero': ['fallback', 'on the WebGL 2 fallback a kernel over attributeArray() runs with instanceIndex 0 for every element', 'use instancedArray(), also for data that a mesh reads per vertex with .element( vertexIndex )'],
  'fallback-write-other': ['fallback', 'on the WebGL 2 fallback a kernel can only write the element at instanceIndex', 'turn the scatter into a gather: each element computes its own value'],
  'fallback-read-other': ['fallback', 'on the WebGL 2 fallback, reading another element of a buffer needs setPBO( true )', 'const b = instancedArray( data, type ).setPBO( true ), and write to a second buffer'],
  'fallback-outputs': ['fallback', 'the WebGL 2 fallback takes at most 4 buffers in one kernel, read or written: with more, all stay at zero', 'setPBO( true ) on the buffers it only reads, pack values into vec4, or split the kernel'],
};
const CONTROL = new Set(['If', 'Loop', 'Switch', 'Break', 'Continue', 'Discard', 'Return']);
const NOT_NODE = new Set(['Fn', 'wgslFn', 'glslFn', 'wgsl', 'glsl', 'code', 'js', 'struct', 'nodeProxy', 'nodeProxyIntent', 'nodeObject', 'nodeObjects', 'nodeArray', 'addMethodChaining', 'getCurrentStack', 'setCurrentStack', 'getConstNodeType', 'overloadingFn', 'defined', 'hashObject']);
const VALUES = new Set(('PI PI2 TWO_PI HALF_PI EPSILON INFINITY TBNViewMatrix alphaT ambientOcclusion bitangentGeometry bitangentLocal bitangentView bitangentWorld cameraFar cameraIndex cameraNear cameraNormalMatrix cameraPosition cameraProjectionMatrix cameraProjectionMatrixInverse cameraViewMatrix cameraWorldMatrix deltaTime depth diffuseColor emissive faceDirection frameId frontFacing globalId instanceColor instanceIndex invocationLocalIndex localId materialAO materialColor materialEmissive materialMetalness materialNormal materialOpacity materialRoughness metalness modelDirection modelNormalMatrix modelPosition modelScale modelViewMatrix modelViewPosition modelWorldMatrix modelWorldMatrixInverse normalFlat normalGeometry normalLocal normalView normalViewGeometry normalWorld normalWorldGeometry output pointUV positionGeometry positionLocal positionPrevious positionView positionViewDirection positionWorld positionWorldDirection reflectVector reflectView roughness screenCoordinate screenSize screenUV shadowPositionWorld tangentGeometry tangentLocal tangentView tangentWorld time velocity vertexIndex viewportCoordinate viewportLinearDepth viewportSize viewportUV workgroupId').split(' '));
const INPUT_VALUES = new Set(['instanceIndex', 'vertexIndex', 'positionGeometry', 'normalGeometry', 'time', 'deltaTime', 'screenUV', 'cameraPosition', 'frontFacing']);
const METHODS = new Set(('abs acos add all and any asin atan bitAnd bitNot bitOr bitXor cbrt ceil clamp context convert cos cross dFdx dFdy debug degrees determinant difference distance div dot element equal exp exp2 floor fract fwidth greaterThan greaterThanEqual inverse inverseSqrt length lengthSq lessThan lessThanEqual level blur bias grad sample load offset log log2 max min mix mod mul negate normalize not notEqual oneMinus or pow pow2 pow3 pow4 radians reciprocal reflect refract remap remapClamp round saturate select setName label shiftLeft shiftRight sign sin smoothstep sqrt step sub tan toAttribute toBool toColor toConst toFloat toInt toIVec2 toIVec3 toMat3 toMat4 toUint toUVec2 toVar toVarying toVertexStage toVec2 toVec3 toVec4 transformDirection transpose trunc xor get').split(' '));
const SWIZZLE = /^([xyzw]{1,4}|[rgba]{1,4}|[stpq]{1,4})$/, ASSIGN = /^(add|sub|mul|div|mod|bitAnd|bitOr|bitXor|shiftLeft|shiftRight)?assign$/i, ATOMIC = /^atomic[A-Z]/;
const GPU_ONLY = /^(atomic(Load|Store|Add|Sub|Max|Min|And|Or|Xor|Exchange|Func)?|storageTexture|storageTexture3D|textureStore|workgroupArray|subgroup[A-Z]\w*|globalId|localId|workgroupId|numWorkgroups)$/;
const GATE = /isWebGPUBackend|isWebGLBackend|WebGPU\.isAvailable|navigator\.gpu|requestAdapter/;

function tokenize(src) {
  const T = []; let i = 0, line = 1; const n = src.length, push = (t, v, l = line) => T.push({ t, v, l });
  const regexOk = () => { const p = T[T.length - 1]; return !p || (p.t === 'p' && !/^[)\]}]$/.test(p.v)) || (p.t === 'id' && /^(return|typeof|case|in|of|delete|void|throw|new)$/.test(p.v)); };
  const template = () => { let depth = 0; i++; while (i < n) { const c = src[i]; if (c === '\\') { i += 2; continue; } if (c === '\n') line++; if (!depth && c === '`') { i++; return; } if (c === '$' && src[i + 1] === '{') { depth++; i += 2; continue; } if (depth && c === '{') depth++; if (depth && c === '}') depth--; if (depth && c === '`') { template(); continue; } i++; } };
  while (i < n) {
    const c = src[i];
    if (c === '\n') { line++; i++; continue; } if (/\s/.test(c)) { i++; continue; }
    if (c === '/' && src[i + 1] === '/') { while (i < n && src[i] !== '\n') i++; continue; }
    if (c === '/' && src[i + 1] === '*') { const e = src.indexOf('*/', i + 2), k = e < 0 ? n : e + 2; line += (src.slice(i, k).match(/\n/g) || []).length; i = k; continue; }
    if (c === '"' || c === "'") { const l = line, s = i++; while (i < n && src[i] !== c) { if (src[i] === '\\') i++; i++; } i++; push('str', src.slice(s + 1, i - 1), l); continue; }
    if (c === '`') { const l = line; template(); push('str', '`', l); continue; }
    if (c === '/' && regexOk()) { i++; let cls = false; while (i < n && (src[i] !== '/' || cls)) { if (src[i] === '\\') i++; else if (src[i] === '[') cls = true; else if (src[i] === ']') cls = false; i++; } i++; while (/[a-z]/i.test(src[i] || '')) i++; push('str', '/re/'); continue; }
    if (/[0-9]/.test(c) || (c === '.' && /[0-9]/.test(src[i + 1] || ''))) { const m = /^(0x[\da-f_]+|[\d_]*\.?[\d_]*(e[+-]?\d+)?)n?/i.exec(src.slice(i, i + 60))[0]; i += m.length; push('num', m); continue; }
    if (/[\w$#]/.test(c)) { const m = /^[\w$#]+/.exec(src.slice(i, i + 200))[0]; i += m.length; push('id', m); continue; }
    const m = /^(>>>=|\.\.\.|===|!==|\*\*=|<<=|>>=|>>>|&&=|\|\|=|\?\?=|=>|==|!=|<=|>=|&&|\|\||\?\?|\?\.|\+\+|--|\+=|-=|\*=|\/=|%=|&=|\|=|\^=|<<|>>|\*\*|.)/s.exec(src.slice(i, i + 4))[0]; i += m.length; push('p', m);
  }
  return T;
}

export function check(source, file = 'source.js') {
  const out = [], found = new Set(); let T = [];
  if (/\.html?$/i.test(file)) { for (const m of source.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) { if (/type\s*=\s*["']?(importmap|x-shader|application\/json)/i.test(m[1])) continue; const l0 = source.slice(0, m.index + m[0].indexOf('>') + 1).split('\n').length - 1; for (const k of tokenize(m[2])) T.push({ ...k, l: k.l + l0 }); } } else T = tokenize(source);
  const v = (i) => (T[i] ? T[i].v : ''), isP = (i, x) => T[i] && T[i].t === 'p' && T[i].v === x, isId = (i) => T[i] && T[i].t === 'id';

  // names that come from three/tsl
  const tsl = new Map(), spaces = new Set(), addons = new Set();
  for (let i = 0; i < T.length; i++) {
    if (v(i) === 'import' && isId(i) && !isP(i + 1, '(')) { let j = i + 1; while (j < T.length && !(T[j].t === 'str')) j++; const from = v(j); const isTsl = /(^|\/)(three\.)?tsl(\.min)?(\.js)?$/.test(from) || /nodes\/TSL\.js$/.test(from); const isWebgpu = /three\/webgpu|three\.webgpu/.test(from);
      if (isTsl) { for (let k = i + 1; k < j; k++) { if (isP(k, '*') && v(k + 1) === 'as') spaces.add(v(k + 2)); else if (isId(k) && (isP(k - 1, '{') || isP(k - 1, ',')) && v(k) !== 'from') tsl.set(v(k + 1) === 'as' ? v(k + 2) : v(k), v(k)); } }
      if (isWebgpu) for (let k = i + 1; k < j; k++) { if (v(k) === 'TSL' && isP(k - 1, '{') | isP(k - 1, ',')) spaces.add(v(k + 1) === 'as' ? v(k + 2) : 'TSL'); if (isP(k, '*') && v(k + 1) === 'as') addons.add(v(k + 2)); } i = j; }
  }
  // NS.name and THREE.TSL.name become one token
  T = T.reduce((o, k) => { const n = o.length, a = o[n - 2], b = o[n - 1]; if (k.t === 'id' && b && b.t === 'p' && b.v === '.' && a && a.t === 'id' && !(o[n - 3] && /^\.|\?\.$/.test(o[n - 3].v))) { if (k.v === 'TSL' && addons.has(a.v)) { o.length = n - 2; o.push({ ...a, v: '__TSL' }); return o; } if (spaces.has(a.v) || a.v === '__TSL') { o.length = n - 2; tsl.set('§' + k.v, k.v); o.push({ ...a, v: '§' + k.v }); return o; } } o.push(k); return o; }, []);
  spaces.add('__TSL');
  for (let i = 0; i < T.length; i++) if (isP(i, '}') && isP(i + 1, '=') && spaces.has(v(i + 2))) { let k = i - 1; while (k > 0 && !isP(k, '{')) { if (isId(k) && (isP(k - 1, '{') || isP(k - 1, ','))) tsl.set(isP(k + 1, ':') ? v(k + 2) : v(k), v(k)); k--; } }
  if (!tsl.size) return out;
  const shadow = []; const isShadow = (i) => shadow.some((d) => d.name === v(i) && d.from <= i && i <= d.to);   // a local variable or parameter with the name of a TSL export
  const orig = (i) => (isId(i) && !isP(i - 1, '.') && !isP(i - 1, '?.') && !isShadow(i) ? tsl.get(v(i)) : undefined);

  const mate = new Int32Array(T.length).fill(-1), up = new Int32Array(T.length).fill(-1), st = [];
  for (let i = 0; i < T.length; i++) { if (T[i].t !== 'p') { up[i] = st.length ? st[st.length - 1] : -1; continue; } const c = T[i].v; if (c === ')' || c === ']' || c === '}') { const o = st.pop(); if (o !== undefined) { mate[o] = i; mate[i] = o; } up[i] = st.length ? st[st.length - 1] : -1; } else { up[i] = st.length ? st[st.length - 1] : -1; if (c === '(' || c === '[' || c === '{') st.push(i); } }
  for (let i = 0; i < T.length; i++) if (/^[([{]$/.test(T[i].v) && T[i].t === 'p' && mate[i] < 0) mate[i] = T.length - 1;
  const line = (i) => (T[i] ? T[i].l : 0), report = (rule, i, detail = '') => { const k = `${rule}:${line(i)}`; if (found.has(k)) return; found.add(k); out.push({ file, line: line(i), rule, level: RULES[rule][0], message: RULES[rule][1], fix: RULES[rule][2], detail }); };
  // end of the expression that starts at i: the first , ; or closing bracket on the same level
  const exprEnd = (i) => { let j = i; while (j < T.length) { if (T[j].t === 'p') { if (/^[([{]$/.test(T[j].v)) { j = mate[j] + 1; continue; } if (/^[)\]},;]$/.test(T[j].v)) return j; } if (j > i && T[j].l > T[j - 1].l && T[j].t !== 'p' && !(T[j - 1].t === 'p' && !/^[)\]}]$/.test(T[j - 1].v))) return j; j++; } return j; };

  // functions: arrow and classic, with their body range, name and the call they are an argument of
  const funcs = [];
  for (let i = 0; i < T.length; i++) {
    let body = -1, head = -1, name = '';
    if (isP(i, '=>')) { body = i + 1; head = isP(i - 1, ')') ? mate[i - 1] : i - 1; if (v(head - 1) === 'async') head--; if (isP(head - 1, '=') && isId(head - 2)) name = v(head - 2); } else if (v(i) === 'function' && isId(i)) { let k = i + 1; if (isP(k, '*')) k++; if (isId(k)) { name = v(k); k++; } if (!isP(k, '(')) continue; body = mate[k] + 1; head = i; if (!name && isP(i - 1, '=') && isId(i - 2)) name = v(i - 2); } else if (isId(i) && isP(i + 1, '(') && isP(mate[i + 1] + 1, '{') && !/^(if|for|while|switch|catch|function|with)$/.test(v(i)) && !isP(i - 1, '.') && v(i - 1) !== 'function' && v(i - 1) !== 'new') { name = v(i); body = mate[i + 1] + 1; head = i; } else continue;
    const block = isP(body, '{'), end = block ? mate[body] : exprEnd(body) - 1; let call = -1; const o = up[head]; if (o >= 0 && isP(o, '(') && isId(o - 1)) call = o - 1; const params = isP(i, '=>') ? [head + (v(head) === 'async' ? 1 : 0), i] : [isP(i + 1, '(') ? i + 1 : i + 2, body];
    funcs.push({ start: body, end, head, name, call, block, params, method: !isP(i, '=>') && v(i) !== 'function' });
  }
  for (let i = 0; i < T.length; i++) if (isId(i) && tsl.has(v(i)) && /^(const|let|var|,)$/.test(v(i - 1)) && isP(i + 1, '=')) { let k = i - 1; while (k > 0 && !/^(const|let|var|;)$/.test(v(k)) && !isP(k, '{') && !isP(k, '(')) k = /^[)\]}]$/.test(v(k)) && T[k].t === 'p' ? mate[k] - 1 : k - 1; if (!/^(const|let|var)$/.test(v(k))) continue; let o = up[i]; while (o >= 0 && !isP(o, '{')) o = up[o]; shadow.push({ name: v(i), from: o < 0 ? 0 : o, to: o < 0 ? T.length : mate[o] }); }
  for (const f of funcs) { const p = f.params[0]; if (isP(p, '(')) { for (let k = p + 1; k < mate[p]; k++) if (isId(k) && tsl.has(v(k)) && (isP(k - 1, '(') || isP(k - 1, ',') || isP(k - 1, '{') || isP(k - 1, '[')) && !isP(k + 1, '(') && !isP(k + 1, '.')) shadow.push({ name: v(k), from: p, to: f.end }); } else if (isId(p) && tsl.has(v(p))) shadow.push({ name: v(p), from: p, to: f.end }); }
  const enclosing = (i) => funcs.filter((f) => f.start <= i && i <= f.end).sort((a, b) => b.start - a.start);
  const asValue = (i) => orig(i) === 'Loop' && /^(=|\(|,|return|=>)$/.test(v(i - 1));                                  // material.colorNode = Loop( n, ... ) builds its own stack
  const isFn = (f) => f.call >= 0 && (orig(f.call) === 'Fn' || asValue(f.call));
  // helper functions that a Fn (or a Node's own setup method) calls are inside a Fn too
  const inside = new Set(funcs.filter((f) => isFn(f) || (f.method && /^(setup|generate|construct|analyze)/.test(f.name)) || (f.call >= 0 && /^(call|computeCall)$/.test(v(f.call))))); let grown = true;
  while (grown) { grown = false; for (const f of funcs) { if (inside.has(f)) continue; const parent = enclosing(f.head).find((g) => g !== f), viaCallback = f.call >= 0 && parent && inside.has(parent); let hit = viaCallback; if (!hit && f.name) for (let i = 0; i < T.length && !hit; i++) if (v(i) === f.name && isId(i) && isP(i + 1, '(') && i !== f.head && v(i - 1) !== 'function' && enclosing(i).some((g) => g !== f && inside.has(g))) hit = true; if (hit) { inside.add(f); grown = true; } } }
  const inFn = (i) => enclosing(i).some((f) => inside.has(f));
  const maybeFn = (i) => { const e = enclosing(i); return e.some((f) => f.method || (f.call >= 0 && !/^(then|addEventListener|setAnimationLoop|forEach|map|requestAnimationFrame|setTimeout|load)$/.test(v(f.call)) && !CONTROL.has(orig(f.call)))) || e.some((f) => f.name && (v(f.head - 1) === 'export' || v(f.head - 4) === 'export' || v(f.head - 1) === 'default' || !T.some((k, j) => k.v === f.name && isP(j + 1, '(') && j !== f.head && v(j - 1) !== 'function'))); };

  // postfix chain that starts at token s: { end, links: [{name, call}], node }
  const vars = [];
  const lookup = (name, i) => { let best = null; for (const d of vars) if (d.name === name && d.from <= i && i <= d.to && (!best || d.from > best.from || (d.from === best.from && d.at > best.at && d.at <= i))) best = d; return best; };
  function chain(s) {
    if (!isId(s) || isP(s - 1, '.') || isP(s - 1, '?.') || v(s - 1) === 'new') return null; const o = orig(s), d = o ? null : lookup(v(s), s); let e = s + 1, node = false, prim = o || v(s), kind = '';
    if (o && isP(e, '(')) { if (o === 'Fn') { e = mate[e] + 1; if (!isP(e, '(')) return { s, end: e, links: [], node: false, prim: 'Fn', kind: 'function' }; e = mate[e] + 1; node = true; } else { e = mate[e] + 1; node = /^[a-z]/.test(o) && !NOT_NODE.has(o); kind = 'call'; } } else if (o) { node = VALUES.has(o); kind = 'value'; } else if (d) { if (d.kind === 'function') { if (isP(e, '(')) { e = mate[e] + 1; node = true; } else return { s, end: e, links: [], node: false, prim, kind: 'function', d }; } else { node = d.kind === 'node'; kind = 'var'; } } else return null;
    const links = []; while (isP(e, '.') && isId(e + 1)) { const name = v(e + 1), call = isP(e + 2, '('); if (node && !((SWIZZLE.test(name) && !call) || (call && (METHODS.has(name) || ASSIGN.test(name) || name === 'setPBO' || name === 'toAtomic' || name === 'compute')))) node = false; links.push({ name, call, at: e + 1, open: call ? e + 2 : -1 }); e = call ? mate[e + 2] + 1 : e + 2; }
    return { s, end: e, links, node, prim, kind, d };
  }
  // declarations, in order
  for (let i = 0; i < T.length; i++) {
    if (!isId(i)) continue; const word = v(i);
    if (/^(const|let|var)$/.test(word)) { let k = i + 1; while (k < T.length) { if (!isId(k)) { if (isP(k, '{') || isP(k, '[')) { k = mate[k] + 1; if (isP(k, '=')) k = exprEnd(k + 1); } else break; } else { const nameAt = k, name = v(k); let o = up[i]; while (o >= 0 && !isP(o, '{') && !(isP(o, '(') && v(o - 1) === 'for')) o = up[o]; const from = o < 0 ? 0 : o, to = o < 0 ? T.length : v(o - 1) === 'for' ? mate[isP(mate[o] + 1, '{') ? mate[o] + 1 : o] : mate[o]; k++; if (isP(k, '=')) { const e = exprEnd(k + 1), c = chain(k + 1), full = c && c.end === e, d = { name, at: nameAt, from, to, decl: word, kind: 'other', init: [k + 1, e] }; if (full) { if (c.kind === 'function') { d.kind = 'function'; d.fnAt = k + 1; } else if (c.node) { d.kind = 'node'; d.prim = c.prim; d.links = c.links; d.primVar = c.kind === 'var' ? c.d : null; d.stored = c.links.some((l) => /^(toVar|toConst|toVarying|toVertexStage|toAttribute)$/.test(l.name)) || c.prim === 'property' || c.prim === 'varying'; } } vars.push(d); k = e; } else vars.push({ name, at: nameAt, from, to, decl: word, kind: 'other' }); } if (isP(k, ',')) { k++; continue; } break; } }
    if (orig(i) === 'Fn' && isP(i + 1, '(')) { const f = funcs.find((g) => g.call === i); if (f && isP(f.params[0], '(') && isP(f.params[0] + 1, '[')) { const a = f.params[0] + 1; for (let k = a + 1; k < mate[a]; k++) if (isId(k) && up[k] === a && !isP(k - 1, '=')) vars.push({ name: v(k), at: k, from: f.params[0], to: f.end, decl: 'param', kind: 'node', prim: 'param', links: [], stored: false }); } }
    if (/^(Loop)$/.test(orig(i) || '') && isP(i + 1, '(')) { const f = funcs.find((g) => g.call === i && isP(g.params[0], '(') && isP(g.params[0] + 1, '{')); if (f) { const a = f.params[0] + 1; for (let k = a + 1; k < mate[a]; k++) if (isId(k) && up[k] === a) vars.push({ name: v(k), at: k, from: f.params[0], to: f.end, decl: 'param', kind: 'node', prim: 'param', links: [], stored: false }); } }
  }
  for (const f of funcs) { const p = f.params[0]; if (isP(p, '(')) { for (let k = p + 1; k < mate[p]; k++) if (isId(k) && (up[k] === p || isP(up[k], '{') || isP(up[k], '[')) && !vars.some((d) => d.at === k)) vars.push({ name: v(k), at: k, from: p, to: f.end, decl: 'param', kind: 'other' }); } else if (isId(p)) vars.push({ name: v(p), at: p, from: p, to: f.end, decl: 'param', kind: 'other' }); }
  for (const d of vars) if (d.decl !== 'const' && d.decl !== 'param' && d.kind === 'node') for (let i = d.at + 1; i <= d.to && i < T.length; i++) if (v(i) === d.name && isId(i) && isP(i + 1, '=') && !isP(i - 1, '.')) { d.kind = 'other'; break; }

  const compares = new Set(['<', '>', '<=', '>=']), arith = new Set(['+', '-', '*', '/', '%', '**']), written = new Map();
  const bufferOf = (c) => { const d = c && c.d; if (!d || d.kind !== 'node') return null; let r = d; while (r.primVar && !r.links.length) r = r.primVar; return /^(attributeArray|instancedArray|storage)$/.test(r.prim || '') ? r : null; };
  const pbo = (d) => (d.links || []).some((l) => l.name === 'setPBO') || T.some((k, i) => k.v === 'setPBO' && isP(i - 1, '.') && v(i - 2) === d.name) || T.some((k, i) => k.v === 'isPBO' && v(i - 2) === d.name);
  const gated = GATE.test(source);

  for (let i = 0; i < T.length; i++) {
    const o = orig(i);
    if (o && CONTROL.has(o) && isP(i + 1, '(') && !asValue(i) && !inFn(i) && !maybeFn(i)) report('outside-fn', i, o);
    if (o && GPU_ONLY.test(o) && !gated && (isP(i + 1, '(') || VALUES.has(o) || /Id$|Index$/.test(o)) && !found.has('gpu:' + o)) { found.add('gpu:' + o); report('fallback-missing', i, o); }
    if (o === 'texture' && isP(i + 1, '(') && isId(i + 2) && isP(i + 3, ',') && orig(i + 4) === 'uv' && isP(i + 5, '(') && mate[i + 5] === i + 6 && isP(i + 7, ')')) { const m = v(i + 2); if (T.some((k, j) => k.v === m && isP(j + 1, '.') && /^(repeat|offset|rotation)$/.test(v(j + 2)) && (/^(set|copy|x|y)$/.test(v(j + 4)) || isP(j + 3, '=')))) report('texture-transform', i, m); }
    if (v(i) === 'return' && isId(i) && !isP(i + 1, ';') && !isP(i + 1, '}') && T[i + 1] && T[i + 1].l === T[i].l) { const e = enclosing(i), f = e[0], calls = f && f.call >= 0 ? orig(f.call) || (isP(f.call - 1, '.') && /^(ElseIf|Else|Case|Default)$/.test(v(f.call)) ? 'If' : '') : ''; if (/^(If|Loop|Switch)$/.test(calls) && !asValue(f.call)) { const g = e.find(isFn); if (g) { const close = mate[g.call + 1]; if (!(isP(close + 1, '.') && v(close + 2) === 'setLayout') && !isP(close - 1, '}') | !(isP(mate[g.call + 1] - 1, '}') && g.end < mate[g.call + 1] - 1)) report('return-in-if', i); } } }
    if (v(i) === 'Math' && isId(i) && isP(i + 1, '.') && isP(i + 3, '(')) { if (v(i + 2) === 'random') { const e = enclosing(i); let seed = false; for (let q = up[i]; q >= 0; q = up[q]) if (isP(q, '(') && /^(hash|rand|uint|int|randUint|mx_\w+)$/.test(v(q - 1))) seed = true; if (!seed && e.some(isFn) && !T.slice(e.find(isFn).start, i).some((k) => k.t === 'id' && k.v === 'for')) report('random-in-fn', i); } else { const a = chain(i + 4); if (a && a.node && isP(a.end, ')') | isP(a.end, ',')) report('node-math', i, 'Math.' + v(i + 2)); } }
    // slot = Fn( ... ) without the call
    if (isId(i) && /Node$/.test(v(i)) && !/^(scatteringNode|scatteringEmissiveNode|filterNode)$/.test(v(i)) && !/light|projector/i.test(v(i - 2)) && isP(i - 1, '.') && isP(i + 1, '=')) { const c = chain(i + 2); if (c && c.kind === 'function' && c.end === exprEnd(i + 2)) report('fn-not-called', i, v(i)); }
    const c = chain(i); if (!c) continue;
    const prev = T[i - 1], next = T[c.end], pp = prev && prev.t === 'p' ? prev.v : '', np = next && next.t === 'p' ? next.v : '';
    if (c.node) {
      const asCondition = (pp === '(' && np === ')' && v(i - 2) === 'if') || (pp === '!' && isP(i - 2, '(') && v(i - 3) === 'if' && np === ')');
      if (compares.has(np) || compares.has(pp)) report('node-compare', i, v(i).replace('§', ''));
      else if (asCondition || (np === '?' && /^[(=,:]$|^return$|^=>$/.test(prev ? prev.v : '')) || (np === '&&' && pp !== '===') || (np === '||' && !/^=$/.test(pp) && pp !== '===')) report('node-branch', i, v(i).replace('§', ''));
      else if ((arith.has(np) && !(np === '+' && T[c.end + 1] && T[c.end + 1].t === 'str')) || (arith.has(pp) && !(pp === '+' && T[i - 2] && T[i - 2].t === 'str')) || (/^[+\-*/%]=$/.test(np) && !c.links.length)) report('node-arithmetic', i, v(i).replace('§', ''));
    }
    const asg = c.links.findIndex((l) => l.call && ASSIGN.test(l.name));
    if (asg >= 0) {
      const at = c.links[asg].at, root = c.kind === 'var' ? c.d : null, before = c.links.slice(0, asg);
      if (c.node && !inFn(at) && !maybeFn(at)) report('outside-fn', at, '.' + v(at) + '()');
      const pure = before.every((l) => SWIZZLE.test(l.name) && !l.call); let prim = c.prim, r = root, plain = pure; while (r && r.kind === 'node' && plain) { plain = r.links.every((l) => SWIZZLE.test(l.name) && !l.call); prim = r.prim; if (!r.primVar) break; r = r.primVar; }
      if (plain && ((/^(uv|attribute|uniform|vertexColor)$/.test(prim) && (c.kind === 'call' || root)) || (INPUT_VALUES.has(prim) && (c.kind === 'value' || root)))) report('assign-input', i, prim);
      const buf = bufferOf(c), el = before.find((l) => l.name === 'element'); if (buf && el && enclosing(i).some(isFn)) { const own = orig(el.open + 1) === 'instanceIndex' && mate[el.open] === el.open + 2, f = enclosing(i).filter(isFn).pop(); if (!own && !gated) report('fallback-write-other', i, v(i)); if (!written.has(f)) written.set(f, new Set()); written.get(f).add(buf.name); }
      const alias = root && root.primVar && bufferOf({ d: root.primVar }) && root.links.length === 1 && root.links[0].name === 'element' ? bufferOf({ d: root.primVar }) : null; if (alias) { const f = enclosing(i).filter(isFn).pop(); if (f) { if (!written.has(f)) written.set(f, new Set()); written.get(f).add(alias.name); } if (!gated && !(orig(root.links[0].open + 1) === 'instanceIndex' && mate[root.links[0].open] === root.links[0].open + 2)) report('fallback-write-other', i, alias.name); }
    } else { const buf = bufferOf(c), el = c.links.find((l) => l.name === 'element'); if (buf && el && !pbo(buf) && !buf.links.some((l) => l.name === 'toAtomic')) { const f = enclosing(i).filter(isFn).pop(); if (f) { if (!written.has(f)) written.set(f, new Set()); written.get(f).add(buf.name); } } if (buf && el && !gated && !buf.links.some((l) => l.name === 'toAtomic') && !ATOMIC.test(orig(up[i] - 1) || '') && !(orig(el.open + 1) === 'instanceIndex' && mate[el.open] === el.open + 2) && orig(el.open + 1) !== 'vertexIndex' && !pbo(buf)) { const d = vars.find((q) => q.init && q.init[0] === i), aliasWrite = d && T.some((k, j) => j > i && j <= d.to && k.v === d.name && (() => { const x = chain(j); return x && x.d === d && x.links.some((l) => ASSIGN.test(l.name)); })()); if (!aliasWrite) report('fallback-read-other', i, v(i)); } }
    // integer index
    const idx = c.prim === 'instanceIndex' || c.prim === 'vertexIndex', l0 = c.links[0];
    if (idx && c.kind === 'value' && l0 && l0.call) { const a = T[l0.open + 1], single = mate[l0.open] === l0.open + 2; if (/^(mul|add|sub|div|mod)$/.test(l0.name) && single && a.t === 'num' && /\./.test(a.v) && Number(a.v) % 1 !== 0) report('index-fraction', i, `.${l0.name}( ${a.v} )`); if (l0.name === 'div' && c.links[1] && c.links[1].name === 'toFloat') report('index-fraction', i, '.div().toFloat()'); if (l0.name === 'sub' && c.links[1] && c.links[1].name === 'max') report('index-wrap', i); }
  }
  for (const [f, s] of written) if (s.size > 4 && !gated && f.call >= 0) report('fallback-outputs', f.call, `${s.size} buffers: ${[...s].join(', ')}`);

  // a kernel over attributeArray
  if (!gated) for (const f of funcs) if (isFn(f) && !asValue(f.call)) { const close = mate[f.call + 1], called = isP(close + 1, '(') ? mate[close + 1] + 1 : close + 1, named = isP(f.call - 1, '=') ? v(f.call - 2) : ''; const kernel = (isP(called, '.') && /^compute(Kernel)?$/.test(v(called + 1))) || (named && T.some((k, i) => k.v === named && isId(i) && isP(i + 1, '(') && isP(mate[i + 1] + 1, '.') && /^compute(Kernel)?$/.test(v(mate[i + 1] + 2)))); if (!kernel) continue; for (let i = f.start; i <= f.end; i++) { const c = chain(i), b = c && bufferOf(c); if (b && b.prim === 'attributeArray' && c.links.some((l) => l.name === 'element')) { report('fallback-index-zero', f.call, b.name); break; } } }

  // a formula read after its source changed
  for (const d of vars) {
    if (d.kind !== 'node' || d.stored || d.decl !== 'const' || !d.init || /^(attributeArray|instancedArray|storage|uniform|texture|attribute|uv|pass|mrt|property|workgroupArray)$/.test(d.prim || '') || d.links.some((l) => l.name === 'element' || l.name === 'compute')) continue; const f = enclosing(d.at).find((g) => inside.has(g)); if (!f) continue;
    const deps = new Map(), part = (c) => { const l = c.links[0]; return l && !l.call && SWIZZLE.test(l.name) ? [...l.name].map((q) => ({ r: 'x', g: 'y', b: 'z', a: 'w', s: 'x', t: 'y', p: 'z', q: 'w' }[q] || q)).join('') : 'xyzw'; }; for (let i = d.init[0]; i < d.init[1]; i++) { const c = chain(i); if (c && c.kind === 'var' && c.d.kind === 'node' && c.d.stored && (c.d.links || []).some((l) => l.name === 'toVar') && c.d.from >= f.start - 1) deps.set(c.d, (deps.get(c.d) || '') + part(c)); } if (!deps.size) continue;
    let changed = -1, by = ''; for (let i = d.init[1]; i <= d.to && i < T.length; i++) { const c = chain(i); if (!c || c.kind !== 'var') continue; if (changed > 0 && c.d === d && i > changed) { report('stale-formula', i, `${d.name} follows ${by}, changed on line ${line(changed)}`); break; } if (deps.has(c.d) && c.links.some((l) => ASSIGN.test(l.name)) && [...part(c)].some((q) => deps.get(c.d).includes(q))) { const a = c.links.find((l) => ASSIGN.test(l.name)), e = mate[a.open]; changed = e; by = c.d.name; i = e; } }
  }
  return out.sort((a, b) => a.line - b.line);
}

const HELP = `node tsl_check.mjs FILE|DIR... [--json] [--ignore rule,rule] [--no-fallback]
Reads .js .mjs .ts .tsx .jsx .html. Levels: error, warning, fallback (works on WebGPU, fails on the WebGL 2 fallback). Exit code 2 = an error was found, or no source file at all.
A line that ends with "tsl-ok" in a comment is skipped.
${Object.entries(RULES).map(([k, r]) => `  ${k.padEnd(21)} ${r[0].padEnd(9)} ${r[1]}`).join('\n')}`;
function filesOf(p) { const s = fs.statSync(p); if (s.isFile()) return [p]; return fs.readdirSync(p, { withFileTypes: true }).flatMap((e) => (/^(node_modules|dist|build|\.git|\.next)$/.test(e.name) ? [] : e.isDirectory() ? filesOf(path.join(p, e.name)) : /\.(m?js|tsx?|jsx|html?)$/.test(e.name) && !/\.min\.js$/.test(e.name) ? [path.join(p, e.name)] : [])); }
if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  const args = process.argv.slice(2), at = args.indexOf('--ignore'), ignore = new Set(at >= 0 ? args.splice(at, 2)[1].split(',') : []), json = args.includes('--json'), noFallback = args.includes('--no-fallback'), roots = args.filter((a) => !a.startsWith('--')); if (!roots.length) { console.error(HELP); process.exit(1); }
  const files = roots.flatMap(filesOf), all = []; let withTsl = 0; for (const f of files) { const s = fs.readFileSync(f, 'utf8'), lines = s.split('\n'); if (/three\/tsl|three\.tsl|TSL/.test(s)) withTsl++; all.push(...check(s, f).filter((r) => !ignore.has(r.rule) && !(noFallback && r.level === 'fallback') && !/tsl-ok/.test(lines[r.line - 1] || ''))); }
  if (json) console.log(JSON.stringify({ files: files.length, withTsl, findings: all }, null, 1)); else { for (const r of all) console.log(`${r.file}:${r.line} ${r.level} ${r.rule}${r.detail ? ` (${r.detail})` : ''}: ${r.message}. ${r.fix}`); console.log(`${files.length} files, ${withTsl} with TSL, ${all.length} findings: ${['error', 'warning', 'fallback'].map((l) => `${all.filter((r) => r.level === l).length} ${l}`).join(', ')}`); }
  if (!files.length) console.error(`no source file in ${roots.join(', ')}: nothing was checked`);
  process.exitCode = !files.length || all.some((r) => r.level === 'error') ? 2 : 0;
}
