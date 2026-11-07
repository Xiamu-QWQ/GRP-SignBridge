import { renderStudio, mountStudio } from '/js/studio.js';

const root = document.querySelector('#fixture');
root.innerHTML = renderStudio();
let timer;
const destroy = mountStudio(root, { captureDependencies: {
  getMedia: async () => {
    const canvas = document.createElement('canvas'); canvas.width = 640; canvas.height = 480;
    const context = canvas.getContext('2d');
    let frames = 0;
    const draw = () => {
      context.fillStyle = '#244c76'; context.fillRect(0, 0, 640, 480);
      context.fillStyle = '#c5e4ff'; context.font = '28px sans-serif';
      context.fillText('SYNTHETIC RECORDING TEST', 85, 210);
      context.fillText(`Frame ${frames++}`, 240, 270);
    };
    draw(); timer = setInterval(draw, 33);
    const stream = canvas.captureStream(30);
    const track = stream.getVideoTracks()[0];
    const stop = track.stop.bind(track);
    track.stop = () => { stop(); clearInterval(timer); document.querySelector('[data-fixture-tracks]').textContent = 'Camera track stopped.'; };
    return stream;
  },
} });
window.addEventListener('pagehide', () => { destroy(); clearInterval(timer); }, { once: true });
