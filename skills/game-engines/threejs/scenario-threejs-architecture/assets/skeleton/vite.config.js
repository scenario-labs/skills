// One project, several deliveries. The words of --mode add up: webgpu, single, embed, panel.
//   vite                              work, with the panel and hot reload
//   vite build                        a static site in dist/
//   vite build --mode single          one HTML file that opens from the disk without a network, in dist-single/
//   vite build --mode embed           a module for another site, in dist-embed/
//   vite build --mode webgpu-single   the same with WebGPURenderer
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

const here = (path) => fileURLToPath(new URL(path, import.meta.url));

// DRACOLoader names two sets of decoders, and inlining would carry both. core/assets.js asks for the glTF set, so the other addresses can go.
const slimDraco = {
  name: 'slim-draco',
  enforce: 'pre',
  transform(code, id) {
    if (!/loaders\/DRACOLoader\.js/.test(id)) return null;
    return code.replace(/new URL\( '\.\.\/libs\/draco\/draco_[^']+', import\.meta\.url \)\.toString\(\)/g, "''");
  },
};

export default defineConfig(({ command, mode }) => {
  const words = mode.split('-'), has = (word) => words.includes(word);
  const suffix = ['webgpu', 'single', 'embed', 'panel'].filter(has).map((word) => `-${word}`).join('');
  return {
    base: './',
    assetsInclude: ['**/*.glb', '**/*.ktx2', '**/*.hdr'],
    resolve: {
      alias: { '#renderer': here(`./src/core/renderer.${has('webgpu') ? 'webgpu' : 'webgl'}.js`) },
      dedupe: ['three'],
    },
    define: { __PANEL__: JSON.stringify(command === 'serve' || has('panel')) },
    plugins: [slimDraco, has('single') && viteSingleFile()],
    worker: { format: 'iife' }, // a module worker does not start from file://
    build: {
      target: 'es2022',
      outDir: `dist${suffix}`,
      chunkSizeWarningLimit: 2000,
      ...(has('single') ? {} : { assetsInlineLimit: 0 }),
      ...(has('embed') ? { rollupOptions: { input: here('./src/embed.js'), preserveEntrySignatures: 'strict', output: { entryFileNames: 'index.js' } } } : {}),
    },
  };
});
