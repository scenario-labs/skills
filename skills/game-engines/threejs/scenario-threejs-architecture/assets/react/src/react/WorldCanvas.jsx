// The same systems under React Three Fiber: it owns the canvas, the loop, the size and the events.
import { createContext, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei/core/OrbitControls';
import { NeutralToneMapping, PCFShadowMap } from 'three';
import { createRenderer } from '#renderer';
import { SYSTEMS, advance, createShared, createState, files, seek } from '../world.js';
import { loadAssets } from '../core/assets.js';
import { createSystem } from '../core/system.js';
import { createUI } from '../ui.js';

const Shared = createContext(null);

// One plain system as a component. Made in an effect, so StrictMode makes it twice and every mount tests its dispose.
function System({ make }) {
  const { shared, running } = useContext(Shared), { invalidate } = useThree(), holder = useRef(null);
  const [picks, setPicks] = useState(null);
  useLayoutEffect(() => {
    const made = createSystem(make, shared);
    holder.current.add(made.root);
    running.add(made);
    setPicks(made.picks ?? null);
    return () => { running.delete(made); made.dispose(); };
  }, [make, shared, running]);
  // events only on a system that asks for them: every handler makes the ray test the whole branch
  const find = (event) => Object.values(picks).find((pick) => pick.objects.includes(event.object));
  const events = picks && {
    onClick: (event) => { if (event.delta > 5) return; const pick = find(event); if (pick) { event.stopPropagation(); pick.press(); invalidate(); } },
    onPointerMove: (event) => shared.hint(find(event)?.hint),
    onPointerOut: () => shared.hint(null),
  };
  return <group ref={holder} {...events} />;
}

// One subscription for everything that moves. The systems change objects, never React state.
function Conductor({ state, params, running, onReady }) {
  const { gl, invalidate } = useThree();
  const pose = (dt) => { for (const system of running) system.update?.(state, dt); };
  useFrame((_, delta) => {
    gl.toneMappingExposure = params.exposure;
    const dt = Math.min(delta, 0.1), moving = advance(state, params, dt);
    pose(dt);
    if (moving && params.loop === 'demand') invalidate(); // ask for the next frame only while something moves
  });
  useEffect(() => { invalidate(); onReady({ seek(t) { seek(state, params, t); pose(0); invalidate(); }, changed: invalidate, params, state }); }, []);
  return null;
}

// <Canvas> goes on drawing when it is out of view.
function useSeen(box) {
  const [seen, setSeen] = useState(true);
  useEffect(() => {
    const watch = new IntersectionObserver(([entry]) => setSeen(entry.isIntersecting));
    watch.observe(box.current);
    return () => watch.disconnect();
  }, []);
  return seen;
}

function World({ params, quality, state, hint, onReady }) {
  const { gl, scene } = useThree();
  const [assets, setAssets] = useState(null), [failed, setFailed] = useState(null);
  const running = useMemo(() => new Set(), []);
  useEffect(() => {
    let gone = false, mine;
    loadAssets(files, gl).then((loaded) => { mine = loaded; if (gone) mine.dispose(); else setAssets(loaded); }, setFailed);
    return () => { gone = true; mine?.dispose(); setAssets(null); };
  }, [gl]);
  const value = useMemo(() => assets && { running, shared: { ...createShared({ scene, assets, params, state, quality }), hint } }, [assets]);
  if (failed) throw failed; // to the nearest error boundary of the site
  if (!value) return null;
  return (
    <Shared.Provider value={value}>
      {SYSTEMS.map((make, i) => <System key={i} make={make} />)}
      <Conductor state={state} params={params} running={running} onReady={onReady} />
    </Shared.Provider>
  );
}

export function WorldCanvas({ params, quality, onReady }) {
  const { view } = params, box = useRef(null), ui = useRef(null);
  const [state] = useState(() => createState(params));
  const [life, setLife] = useState(0); // one more for each lost WebGPU device
  const eye = useRef({ position: view.position, target: view.target }), seen = useSeen(box);
  const make = async (props) => {
    const renderer = await createRenderer({ ...props, antialias: true }), report = renderer.onDeviceLost;
    if (report) renderer.onDeviceLost = (info) => { report.call(renderer, info); setLife((n) => n + 1); };
    return renderer;
  };
  const hint = (text) => { box.current.style.cursor = text ? 'pointer' : ''; ui.current?.hint(text); };
  const ready = (app) => { ui.current?.dispose(); ui.current = createUI(box.current, app); onReady?.(app); };
  useEffect(() => () => ui.current?.dispose(), []);
  return (
    <div ref={box} style={{ position: 'absolute', inset: 0 }}>
      <Canvas
        key={life}
        gl={make}
        dpr={[1, quality.maxPixelRatio]} // a range follows the display, a fixed number never does
        frameloop={seen ? params.loop : 'never'}
        shadows={{ type: PCFShadowMap }}
        camera={{ fov: view.fov, near: view.near, far: view.far, position: eye.current.position }}
        onCreated={({ gl }) => { gl.toneMapping = NeutralToneMapping; }} // R3F starts with ACES
      >
        <OrbitControls makeDefault enableDamping target={eye.current.target} onChange={({ target: c }) => { eye.current = { position: c.object.position.toArray(), target: c.target.toArray() }; }} minDistance={view.minDistance} maxDistance={view.maxDistance} maxPolarAngle={view.maxPolarAngle} />
        <World params={params} quality={quality} state={state} hint={hint} onReady={ready} />
      </Canvas>
    </div>
  );
}
