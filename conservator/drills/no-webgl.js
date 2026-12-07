// Fire drill: simulate a browser with no WebGL at all.
(() => {
  const real = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (kind, ...rest) {
    if (/webgl/i.test(kind)) return null;
    return real.call(this, kind, ...rest);
  };
})();
