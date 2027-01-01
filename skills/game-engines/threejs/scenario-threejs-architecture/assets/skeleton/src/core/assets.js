// Files by name. The world asks for assets.models.boat and never sees a path.
import { EquirectangularReflectionMapping, LoadingManager, RepeatWrapping } from 'three';
import { DRACOLoader, DRACO_GLTF_CONFIG } from 'three/addons/loaders/DRACOLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';

// A name with no file must stop the page: three.js would only draw a darker picture without its environment.
const named = (kind, list) => new Proxy(list, {
  get(target, name) {
    if (typeof name === 'string' && !(name in target)) throw new Error(`no ${kind} named "${name}" in the manifest`);
    return target[name];
  },
});

function release(thing) {
  if (thing.isTexture) thing.dispose();
  // a picture inside a GLB is an ImageBitmap: only close() gives its memory back
  else thing.traverse(({ material }) => { for (const key in material) material[key]?.isTexture && material[key].source.data?.close?.(); });
}

/** files: { models: { name: url }, textures: { name: url }, environments: { name: url }, fonts: { family: url } } */
export async function loadAssets(files, renderer, onProgress) {
  const manager = new LoadingManager();
  if (onProgress) manager.onProgress = (url, done, total) => onProgress(done / total);
  const draco = new DRACOLoader(manager).setDecoderPath(DRACO_GLTF_CONFIG);
  const ktx2 = new KTX2Loader(manager).detectSupport(renderer);
  const gltf = new GLTFLoader(manager).setDRACOLoader(draco).setKTX2Loader(ktx2);
  const hdr = new HDRLoader(manager);

  const arrived = [], jobs = [];
  let failed = false;
  const keep = (thing) => { if (failed) release(thing); else arrived.push(thing); return thing; };
  const each = async (list = {}, load) => Object.fromEntries(await Promise.all(Object.entries(list).map(async ([name, file]) => {
    const job = load(file, name);
    jobs.push(job);
    return [name, await job];
  })));
  try {
    const [models, textures, environments] = await Promise.all([
      each(files.models, async (url) => keep((await gltf.loadAsync(url)).scene)),
      each(files.textures, async (url, name) => {
        const texture = keep(await ktx2.loadAsync(url)); // the file says itself whether it holds colors or data
        const { width, height } = texture.image;
        if (width % 4 || height % 4) throw new Error(`${name}: ${width} x ${height}. WebGPU refuses compressed pictures whose sides are not multiples of 4`);
        texture.wrapS = texture.wrapT = RepeatWrapping;
        return texture;
      }),
      each(files.environments, async (url) => {
        const texture = keep(await hdr.loadAsync(url));
        texture.mapping = EquirectangularReflectionMapping;
        return texture;
      }),
      each(files.fonts, async (url, family) => document.fonts.add(await new FontFace(family, `url(${url})`).load())), // before any text is drawn on a canvas
    ]);
    return {
      models: named('model', models),
      textures: named('texture', textures),
      environments: named('environment', environments),
      dispose() { arrived.forEach(release); },
    };
  } catch (error) { // one file failed: release the others, those still on their way when they arrive
    failed = true;
    arrived.forEach(release);
    throw error;
  } finally {
    Promise.allSettled(jobs).then(() => { draco.dispose(); ktx2.dispose(); }); // the decoders and their workers have done their work
  }
}
