import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { gzipSync } from 'node:zlib';

// Count the entry script and every module preload, not just the largest chunk.
const root = process.argv[2] || 'dist';
const html = readFileSync(join(root, 'index.html'), 'utf8');
const files = new Set([...html.matchAll(/(?:src|href)="([^"]+\.js)"/g)].map(m => basename(m[1])));
assert.ok(files.size, 'Expected built entry scripts');
let raw = 0, gzip = 0;
for (const name of files) {
  const bytes = readFileSync(join(root, 'assets', name));
  raw += bytes.length;
  gzip += gzipSync(bytes, { level: 6 }).length;
}
console.log(JSON.stringify({ entryScripts: files.size, raw, gzip }));
assert.ok(raw <= 550000 && gzip <= 185000, 'Initial JavaScript budget exceeded');
