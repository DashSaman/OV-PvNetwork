import { memo, useEffect, useRef } from 'react';

// The login form works even when the optional renderer cannot be fetched.
function ShieldScene() {
  const ref = useRef(null);
  useEffect(() => {
    const canvas = ref.current;
    const media = matchMedia('(min-width: 900px) and (hover: hover) and (prefers-reduced-motion: no-preference) and (forced-colors: none)');
    const host = canvas.parentElement;
    if (navigator.connection?.saveData || navigator.deviceMemory < 4 || navigator.hardwareConcurrency < 3) return;
    let visible = false;
    let cancelled = false;
    let generation = 0;
    let cleanup;
    const update = () => {
      const current = ++generation;
      cleanup?.();
      cleanup = undefined;
      canvas.hidden = true;
      if (cancelled || document.hidden || !media.matches || !visible) return;
      import('./shieldRenderer.mjs').then(({ mountShield }) => {
        if (cancelled || generation !== current) return;
        cleanup = mountShield(canvas, host);
      }).catch(() => { canvas.hidden = true; });
    };
    if (!window.IntersectionObserver) return;
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    });
    observer.observe(host);
    media.addEventListener('change', update);
    document.addEventListener('visibilitychange', update);
    return () => {
      cancelled = true;
      observer.disconnect();
      media.removeEventListener('change', update);
      document.removeEventListener('visibilitychange', update);
      update();
    };
  }, []);
  return <canvas ref={ref} width="480" height="480" hidden />;
}

export default memo(ShieldScene);
