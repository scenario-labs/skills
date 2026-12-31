// ?wind=2&light.key=20 changes the values of the same name, for a shared link or a test.
// An unknown name stops the page while you work. A delivery ignores it with a warning: mail tools and social sites add their own, such as utm_source.
const OWN = ['quality', 'whole'];

export function fromAddress(params, search = location.search, strict = import.meta.env.DEV) {
  for (const [name, text] of new URLSearchParams(search)) {
    if (OWN.includes(name)) continue;
    const path = name.split('.'), last = path.pop();
    const owner = path.reduce((at, key) => (Object.hasOwn(at ?? {}, key) ? at[key] : undefined), params);
    if (!owner || !Object.hasOwn(owner, last)) {
      if (strict) throw new Error(`no value named "${name}"`);
      console.warn(`no value named "${name}": ignored`);
      continue;
    }
    const old = owner[last];
    owner[last] = Array.isArray(old) ? text.split(',').map(Number) : typeof old === 'number' ? Number(text) : text;
  }
  return params;
}
