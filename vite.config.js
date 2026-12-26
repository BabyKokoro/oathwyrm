import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';
const { version } = JSON.parse(readFileSync(new URL('./package.json', import.meta.url)));
export default defineConfig({ base: './', define: { __VERSION__: JSON.stringify(version + (process.env.VITE_NO_SW ? ' preview' : '')) }, build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 1500, target: 'es2022' } });
