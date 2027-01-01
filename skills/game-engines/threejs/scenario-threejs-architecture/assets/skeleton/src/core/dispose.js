// Frees everything a branch of the scene holds on the graphics card. Files stay in memory, so it can be built again at once.
// A material or a texture that another branch still uses comes back by itself at the next frame.
export function disposeTree(root) {
  const seen = new Set();
  const free = (texture) => {
    if (!texture?.isTexture || seen.has(texture)) return;
    seen.add(texture);
    texture.dispose();
  };
  root.traverse((object) => {
    object.geometry?.dispose();
    for (const material of [object.material ?? []].flat()) {
      for (const key in material) free(material[key]);
      if (material.uniforms) for (const { value } of Object.values(material.uniforms)) free(value);
      material.dispose();
    }
    object.skeleton?.dispose();
    if (object.isInstancedMesh || object.isBatchedMesh || object.isLight) object.dispose(); // a light owns its shadow map
  });
  if (root.isScene) {
    free(root.background);
    free(root.environment); // with it goes the filtered copy that the renderer made
    root.background = root.environment = root.fog = null;
  }
  root.clear();
}
