// One set of materials for all systems. A material made inside a system belongs to that system alone.
import { Color, DoubleSide, MeshPhysicalMaterial, MeshStandardMaterial, Vector2 } from 'three';

export function createMaterials({ assets, quality }) {
  const { walnut_color, planks_color, planks_normal, paper_normal } = assets.textures;
  for (const texture of [walnut_color, planks_color, planks_normal, paper_normal]) texture.anisotropy = quality.anisotropy;
  const painted = {}; // one material for each color, however many times it is asked for
  return {
    walnut: new MeshPhysicalMaterial({ map: walnut_color, color: '#b98a62', roughness: 0.55, clearcoat: 0.25, clearcoatRoughness: 0.4 }),
    planks: new MeshStandardMaterial({ map: planks_color, normalMap: planks_normal, color: '#b9a48c', roughness: 0.85 }),
    brass: new MeshStandardMaterial({ color: '#d2a24c', metalness: 1, roughness: 0.26 }),
    thread: new MeshStandardMaterial({ color: '#8c7a5c', roughness: 0.8 }),
    paper: (color) => (painted[color] ??= new MeshStandardMaterial({ color: new Color(color), roughness: 0.72, normalMap: paper_normal, normalScale: new Vector2(0.6, 0.6), side: DoubleSide })),
  };
}
