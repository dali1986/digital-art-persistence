// Fire drill: simulate a browser that has dropped WebGL 2.
(() => {
  const real = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (kind, ...rest) {
    if (kind === 'webgl2') return null;
    return real.call(this, kind, ...rest);
  };
  if (window.OffscreenCanvas) {
    const realOff = OffscreenCanvas.prototype.getContext;
    OffscreenCanvas.prototype.getContext = function (kind, ...rest) {
      if (kind === 'webgl2') return null;
      return realOff.call(this, kind, ...rest);
    };
  }
})();
