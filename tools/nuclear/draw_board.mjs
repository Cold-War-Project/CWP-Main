// Draws tools/nuclear/art/*.svg to gfx/interface/cwp_nw/*.dds (32 bit, uncompressed). Needs Playwright with Chromium.
//   node tools/nuclear/draw_board.mjs
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require('playwright');

const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(here, '..', '..', 'gfx', 'interface', 'cwp_nw');
fs.mkdirSync(out, { recursive: true });

function dds(width, height, rgba) {
	const head = Buffer.alloc(128);
	head.write('DDS ', 0, 'latin1');
	head.writeUInt32LE(124, 4);
	head.writeUInt32LE(0x100f, 8);
	head.writeUInt32LE(height, 12);
	head.writeUInt32LE(width, 16);
	head.writeUInt32LE(width * 4, 20);
	head.writeUInt32LE(1, 28);
	head.writeUInt32LE(32, 76);
	head.writeUInt32LE(0x41, 80);
	head.writeUInt32LE(32, 88);
	head.writeUInt32LE(0x00ff0000, 92);
	head.writeUInt32LE(0x0000ff00, 96);
	head.writeUInt32LE(0x000000ff, 100);
	head.writeUInt32LE(0xff000000, 104);
	head.writeUInt32LE(0x1000, 108);
	const body = Buffer.from(rgba);
	for (let i = 0; i < body.length; i += 4) [body[i], body[i + 2]] = [body[i + 2], body[i]];
	return Buffer.concat([head, body]);
}

const browser = await chromium.launch();
const page = await browser.newPage();
for (const file of fs.readdirSync(path.join(here, 'art')).filter((f) => f.endsWith('.svg'))) {
	const svg = fs.readFileSync(path.join(here, 'art', file), 'utf8');
	const [w, h, data] = await page.evaluate(async (text) => {
		const image = new Image();
		image.src = 'data:image/svg+xml;base64,' + btoa(text);
		await image.decode();
		const canvas = document.createElement('canvas');
		canvas.width = image.width;
		canvas.height = image.height;
		const context = canvas.getContext('2d');
		context.drawImage(image, 0, 0);
		return [image.width, image.height, Array.from(context.getImageData(0, 0, image.width, image.height).data)];
	}, svg);
	fs.writeFileSync(path.join(out, file.replace('.svg', '.dds')), dds(w, h, data));
}
await browser.close();
