import { DirectionalLight, PointLight, SpotLight } from 'three';

// The surroundings, one warm lamp with shadows, a window glow on the right side, one small light inside the box.
export function createLights({ root, scene, assets, params, quality }) {
  scene.environment = scene.background = assets.environments.workshop;
  const key = new SpotLight('#ffd7a3', 1, 0, 0.42, 0.7, 2), side = new DirectionalLight('#ffb27a', 1), inner = new PointLight('#cfe2ff', 1, 0.9, 1.6);
  key.position.set(-0.75, 1.25, 1.35);
  key.target.position.set(0.02, 0.15, 0);
  key.castShadow = true;
  key.shadow.mapSize.setScalar(quality.shadowMap);
  key.shadow.camera.near = 0.8;
  key.shadow.camera.far = 3.2;
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.002;
  key.shadow.radius = 2; // above 2 the samples show as dots
  side.position.set(3, 1, 0.6); // it shines at the middle of the scene, from there
  inner.position.set(0.02, 0.36, 0.06);
  root.add(key, key.target, side, inner);
  return {
    update() { // read from params at each frame: the panel moves them without any wiring
      const { environment, light } = params;
      scene.environmentIntensity = environment.intensity;
      scene.backgroundIntensity = environment.background;
      scene.backgroundBlurriness = environment.blur;
      scene.environmentRotation.y = environment.turn;
      scene.backgroundRotation.y = environment.backgroundTurn;
      key.intensity = light.key;
      side.intensity = light.side;
      inner.intensity = light.inner;
    },
  };
}
