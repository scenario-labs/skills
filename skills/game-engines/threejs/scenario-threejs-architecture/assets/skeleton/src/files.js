// The manifest: names for the world, addresses for the loader. A file dropped in the folder is in the list; the bundler makes the addresses.
const urls = import.meta.glob('./assets/**/*.{glb,ktx2,hdr}', { eager: true, query: '?url', import: 'default' });

const folder = (name) => Object.fromEntries(Object.entries(urls)
  .filter(([path]) => path.startsWith(`./assets/${name}/`))
  .map(([path, url]) => [path.split('/').pop().replace(/\.\w+$/, ''), url]));

export const files = { models: folder('models'), textures: folder('textures'), environments: folder('env') };
