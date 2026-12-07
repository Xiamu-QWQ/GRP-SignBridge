import test from 'node:test';
import assert from 'node:assert/strict';
import { escapeHTML, normalizeMessage, formatTranscript, renderStudio } from '../dist/js/studio.js';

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

test('export preserves multiline content and distinguishes reviewed ASL from typed text', () => {
  const result = formatTranscript([
    { time: 0, kind: 'translation', text: 'Hello' },
    { time: 0, kind: 'typed', text: 'One\nTwo' },
  ]);
  assert.match(result, /REVIEWED ASL TRANSLATION\nHello/);
  assert.match(result, /TYPED MESSAGE\nOne\nTwo/);
  assert.match(result, /machine-generated and reviewed/);
});

test('initial UI does not present unimplemented recognition or media as usable', () => {
  const html = renderStudio();
  assert.match(html, /data-avatar-generate[^>]*disabled/);
  assert.match(html, /data-avatar-player[^>]*hidden/);
  assert.match(html, /Review the signing before sharing/);
  assert.match(html, /Preview before recording/);
  assert.match(html, /data-video-action="start-record" hidden/);
  assert.match(html, /data-trim-dialog/);
  assert.match(html, /only when you choose Translate/);
  assert.doesNotMatch(html, /signbridge-mode|Recognition mode/);
  assert.equal((html.match(/data-video-action="analyze"/g) || []).length, 1);
  assert.match(html, /aria-selected="true"/);
  assert.match(html, /data-video-preview[^>]*hidden/);
  assert.doesNotMatch(html, /SCRIPTED SAMPLE/);
});
