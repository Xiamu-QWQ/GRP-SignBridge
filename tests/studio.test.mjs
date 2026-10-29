import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

// Import the browser module without requiring a particular package.json type.
const source = await readFile(new URL('../dist/js/studio.js', import.meta.url), 'utf8');
const { escapeHTML, normalizeMessage, formatTranscript, renderStudio } = await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`);

test('user-supplied messages cannot become HTML in the transcript', () => {
  const hostile = `<img src=x onerror="alert('x')"> & hello`;
  const safe = escapeHTML(hostile);
  assert.ok(!safe.includes('<img'));
  assert.ok(!safe.includes('"'));
  assert.ok(safe.includes('&lt;img'));
  assert.ok(safe.includes('&amp;'));
});

test('message input rejects whitespace-only and enforces the 500-character bound', () => {
  assert.equal(normalizeMessage(' \n\t '), '');
  assert.equal(normalizeMessage(' x '.repeat(300)).length, 500);
  assert.equal(normalizeMessage('  Hello\nworld  '), 'Hello\nworld');
});

test('export preserves multiline content and explicitly distinguishes simulated output', () => {
  const result = formatTranscript([
    { time: 0, kind: 'sample', text: 'Hello' },
    { time: 0, kind: 'typed', text: 'One\nTwo' },
  ]);
  assert.match(result, /SCRIPTED SAMPLE\nHello/);
  assert.match(result, /TYPED MESSAGE\nOne\nTwo/);
  assert.match(result, /not recognition results/);
});

test('initial UI does not present unimplemented recognition or media as usable', () => {
  const html = renderStudio();
  assert.match(html, /Sign video not connected/);
  assert.match(html, /SCRIPTED EXAMPLE · NOT A RECOGNITION RESULT/);
  assert.match(html, /Nothing is recorded or uploaded/);
  assert.match(html, /aria-selected="true"/);
  assert.match(html, /data-camera-video[^>]*hidden/);
});
