import test from 'node:test';
import assert from 'node:assert/strict';
import { CaptureSession, validateTrim, recordingMime } from '../dist/js/capture.js';

function fixture(overrides = {}) {
  let now = 0, next = 0;
  const timers = new Map();
  const track = { stopped: false, stop() { this.stopped = true; } };
  const stream = { getTracks: () => [track] };
  const events = [];
  class Recorder extends EventTarget {
    static isTypeSupported(type) { return type.startsWith('video/webm'); }
    constructor() { super(); this.state = 'inactive'; this.mimeType = 'video/webm'; }
    start() { this.state = 'recording'; events.push(['start', now]); }
    stop() {
      this.state = 'inactive';
      const event = new Event('dataavailable'); event.data = new Blob(['test recording'], { type: this.mimeType });
      this.dispatchEvent(event); this.dispatchEvent(new Event('stop'));
    }
  }
  const capture = new CaptureSession({ getMedia: async () => stream, Recorder, preview: async () => {},
    changed: (state, detail) => events.push([state, detail]), saved: (blob, duration) => events.push(['saved', blob.size, duration]),
    failed: error => { throw error; }, clock: {
      now: () => now,
      every: (fn, ms) => { const id = ++next; timers.set(id, { fn, ms, at: now + ms }); return id; },
      clear: id => timers.delete(id),
    }, ...overrides });
  function tick(ms) {
    const end = now + ms;
    while (true) {
      const entry = [...timers].filter(([, value]) => value.at <= end).sort((a, b) => a[1].at - b[1].at)[0];
      if (!entry) break;
      const [id, value] = entry; now = value.at; value.at += value.ms;
      if (timers.has(id)) value.fn();
    }
    now = end;
  }
  return { capture, tick, track, stream, events, timers };
}

test('camera preview can remain open without starting a countdown or recording', async () => {
  const f = fixture(); await f.capture.open(); f.tick(120000);
  assert.equal(f.capture.state, 'preview');
  assert.equal(f.timers.size, 0);
  assert.equal(f.events.some(event => ['countdown', 'start', 'saved'].includes(event[0])), false);
  f.capture.cancel();
  assert.equal(f.track.stopped, true);
});

test('only an explicit Start recording action begins a three-second countdown', async () => {
  const f = fixture(); await f.capture.open(); f.capture.start();
  assert.equal(f.capture.state, 'countdown');
  f.tick(2999); assert.equal(f.capture.recorder, undefined);
  f.tick(1); assert.deepEqual(f.events.find(event => event[0] === 'start'), ['start', 3000]);
  f.tick(1250); f.capture.save();
  assert.equal(f.track.stopped, true);
  assert.equal(f.events.find(event => event[0] === 'saved')[2], 1.25);
  assert.equal(f.timers.size, 0);
});

test('repeated Start clicks cannot create a second countdown or bypass camera preview', async () => {
  const f = fixture(); f.capture.start();
  assert.equal(f.capture.state, 'idle');
  await f.capture.open(); f.capture.start(); f.capture.start();
  assert.equal(f.timers.size, 1);
  f.tick(3000);
  assert.equal(f.events.filter(event => event[0] === 'start').length, 1);
  f.capture.cancel();
});

test('cancelling during countdown releases the stream and never produces a recording', async () => {
  const f = fixture(); await f.capture.open(); f.capture.start(); f.tick(1500); f.capture.cancel(); f.tick(4000);
  assert.equal(f.track.stopped, true);
  assert.equal(f.events.some(event => ['start', 'saved'].includes(event[0])), false);
});

test('late camera permission after cancellation cannot leave a live track', async () => {
  let resolve;
  const pending = new Promise(done => { resolve = done; });
  const f = fixture({ getMedia: () => pending });
  const start = f.capture.open(); f.capture.cancel(); resolve(f.stream); await start;
  assert.equal(f.track.stopped, true);
  assert.equal(f.capture.state, 'idle');
});

test('cancelling an active recording discards its bytes and clears timers', async () => {
  const f = fixture(); await f.capture.open(); f.capture.start(); f.tick(4000); f.capture.cancel();
  assert.equal(f.track.stopped, true);
  assert.equal(f.events.some(event => event[0] === 'saved'), false);
  assert.equal(f.timers.size, 0);
});

test('long videos require an explicit valid trim, without silently selecting the first 30s', () => {
  assert.match(validateTrim(0, 60, 60), /30 seconds/);
  assert.equal(validateTrim(12, 32, 60), '');
  assert.match(validateTrim(3, 2, 60), /end after/);
  assert.match(validateTrim(0, 61, 60), /within/);
  assert.match(validateTrim(0, Infinity, Infinity), /unavailable/);
});

test('recording container is selected from the browser supported types', () => {
  assert.equal(recordingMime({ isTypeSupported: type => type === 'video/mp4' }), 'video/mp4');
  assert.equal(recordingMime({ isTypeSupported: () => false }), '');
});
