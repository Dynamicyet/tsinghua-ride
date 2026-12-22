import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
// 所有资源内嵌进一个 HTML；file:// 下不能 fetch，所以不允许产生外部文件
export default defineConfig({ base: './', plugins: [viteSingleFile()], build: { assetsInlineLimit: 1e9, chunkSizeWarningLimit: 1e6 } });
