// The build of the plain project, with React on top: vite build -c vite.react.config.js [--mode webgpu]
import react from '@vitejs/plugin-react';
import { mergeConfig } from 'vite';
import plain from './vite.config.js';

export default (env) => mergeConfig(plain(env), {
  plugins: [react()],
  resolve: { dedupe: ['three', 'react', 'react-dom'] },
  build: { outDir: `dist-react${env.mode.includes('webgpu') ? '-webgpu' : ''}${env.mode.includes('single') ? '-single' : ''}`, rollupOptions: { input: 'react.html' } },
});
