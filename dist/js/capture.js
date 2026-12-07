/** Camera recording with an actual three-second lead-in and explicit resource ownership. */
export function recordingMime(Recorder) {
  return ['video/webm;codecs=vp8', 'video/mp4', 'video/webm'].find(type => Recorder.isTypeSupported(type)) || '';
}

export function validateTrim(start, end, duration) {
  if (![start, end, duration].every(Number.isFinite) || duration <= 0) return 'Video duration is unavailable.';
  if (start < 0 || end <= start || end > duration + 0.001) return 'Choose an end after the start, within this video.';
  if (end - start > 30.00001) return 'Select a complete sentence of 30 seconds or less.';
  return '';
}

export class CaptureSession {
  constructor({ getMedia, Recorder, preview, changed, saved, failed,
    clock = { now: () => performance.now(), every: (fn, ms) => setInterval(fn, ms), clear: id => clearInterval(id) } }) {
    Object.assign(this, { getMedia, Recorder, preview, changed, saved, failed, clock });
    this.version = 0;
    this.state = 'idle';
  }
  emit(state, detail = {}) { this.state = state; this.changed(state, detail); }
  async open() {
    if (this.state !== 'idle') return;
    const version = ++this.version;
    this.emit('requesting');
    try {
      const stream = await this.getMedia({ audio: false, video: { facingMode: 'user',
        width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30, max: 30 } } });
      if (version !== this.version) { stream.getTracks().forEach(track => track.stop()); return; }
      this.stream = stream;
      for (const track of stream.getTracks()) track.addEventListener?.('ended', () => {
        if (version === this.version && this.state !== 'idle') {
          this.cancel(); this.failed(new Error('Camera access ended. Start a new recording or import a video.'));
        }
      }, { once: true });
      await this.preview(stream);
      if (version !== this.version) return;
      this.emit('preview');
    } catch (error) {
      if (version !== this.version) return;
      this.cancel(); this.failed(error);
    }
  }
  start() {
    if (this.state !== 'preview' || !this.stream) return;
    const version = this.version;
    let remaining = 3;
    this.emit('countdown', { remaining });
    this.timer = this.clock.every(() => {
      if (--remaining > 0) this.emit('countdown', { remaining });
      else { this.clock.clear(this.timer); this.timer = null; this.record(version); }
    }, 1000);
  }
  record(version) {
    try {
      const mimeType = recordingMime(this.Recorder);
      const recorder = this.recorder = new this.Recorder(this.stream,
        { ...(mimeType ? { mimeType } : {}), videoBitsPerSecond: 4_000_000 });
      const chunks = [];
      let bytes = 0;
      recorder.addEventListener('dataavailable', event => {
        if (event.data.size) { chunks.push(event.data); bytes += event.data.size; }
        if (bytes > 128 * 1024 * 1024 && version === this.version) {
          this.cancel(); this.failed(new Error('Recording reached the 128 MiB limit. Try a shorter recording.'));
        }
      });
      recorder.addEventListener('error', () => {
        if (version === this.version) { this.cancel(); this.failed(new Error('The browser could not record video. Try importing a file.')); }
      });
      recorder.addEventListener('stop', () => {
        if (version !== this.version) return;
        const duration = this.duration;
        const blob = new Blob(chunks, { type: recorder.mimeType || chunks[0]?.type || 'video/webm' });
        this.release(); this.recorder = null;
        this.emit('idle');
        if (blob.size) this.saved(blob, duration);
        else this.failed(new Error('No video frames were recorded. Please record again.'));
      }, { once: true });
      this.started = this.clock.now();
      recorder.start(250);
      this.emit('recording', { elapsed: 0 });
      this.timer = this.clock.every(() => {
        const elapsed = (this.clock.now() - this.started) / 1000;
        if (elapsed >= 60) this.save();
        else this.emit('recording', { elapsed });
      }, 200);
    } catch (error) { this.cancel(); this.failed(error); }
  }
  save() {
    if (this.state !== 'recording') return;
    this.duration = (this.clock.now() - this.started) / 1000;
    this.clock.clear(this.timer); this.timer = null;
    this.emit('saving');
    this.recorder.stop();
    this.release();
  }
  release() {
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = null;
  }
  cancel() {
    ++this.version;
    this.clock.clear(this.timer); this.timer = null;
    if (this.recorder && this.recorder.state !== 'inactive') this.recorder.stop();
    this.recorder = null;
    this.release();
    this.emit('idle');
  }
}
