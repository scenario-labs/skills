// hair.js: hair made of cards (flat strips with strands painted on them), for WebGPURenderer and its WebGL 2 fallback, inside PeopleStage.
// Atlas: red = coverage of the strand, green = 0 at the root to 1 at the tip, blue = a random number for each strand. Another layout: swap the channels below.
// Two passes: sharp strands for the mass, a blended pass for the fine ends. Method: threejs-hair-shader (creategamecharacters, MIT), written again here.
// Hair made of real strands (thin triangles) needs none of this: keep the material of the file, roughness 0.6, specularIntensity 0.2.
import * as THREE from 'three/webgpu';
import * as T from 'three/tsl';
import { veil } from './skin.js';

const { vec3, vec4, float, uniform, texture, uv, mix, smoothstep, dot, normalize, dFdx, dFdy, positionView, positionViewDirection, normalView } = T;

class HairLighting extends THREE.PhysicalLightingModel {
  constructor(strand) {
    super();
    this.strand = strand;
  }
  direct({ lightDirection, lightColor, reflectedLight }) {
    const { along, seed, tone } = this.strand,
      shift = seed.sub(0.5).mul(0.22), // each strand shines a little higher or lower
      // the shine of a thread: a band across it, not a spot
      band = (lift, tight) => {
        const t = normalize(along.add(normalView.mul(shift.add(lift)))),
          d = dot(t, normalize(lightDirection.add(positionViewDirection)));
        return smoothstep(-1, 0, d).mul(float(1).sub(d.mul(d)).max(0).sqrt().pow(tight));
      },
      across = dot(along, lightDirection),
      soft = float(1).sub(across.mul(across)).max(0).sqrt(),
      wrap = dot(normalView, lightDirection).add(0.35).div(1.35).clamp(),
      behind = dot(positionViewDirection, lightDirection.negate()).max(0).pow(6).mul(0.7);
    reflectedLight.directDiffuse.addAssign(lightColor.mul(tone).mul(soft.mul(wrap).mul(0.26)));
    // off the surface of the strand, white; through it and back, in its color, lower; straight through, from behind
    const surface = vec3(band(-0.08, 90).mul(0.022)),
      through = tone.sqrt().mul(band(0.14, 26).mul(0.065)),
      rim = tone.sqrt().mul(behind.mul(0.12));
    reflectedLight.directSpecular.addAssign(lightColor.mul(wrap.mul(surface.add(through)).add(rim)));
  }
}

class HairMaterial extends THREE.MeshPhysicalNodeMaterial {
  constructor(strand) {
    super();
    this.strand = strand;
  }
  setupLightingModel() {
    return new HairLighting(this.strand);
  }
}

// Returns [mass, ends]: draw the same geometry twice, the ends after. center: middle of the head in the space of the mesh. Brows: { density: 1, ends: 0.9, root: 0.9 }, no center
export function hairMaterials(atlas, { color = 0x24150d, tip = color, density = 2.5, root = 0.35, ends: endsOpacity = 0.55, center = null, round = 0.75 } = {}) {
  atlas.colorSpace = THREE.NoColorSpace;
  atlas.anisotropy = 8;
  atlas.needsUpdate = true;
  const strand = texture(atlas, uv()),
    coverage = strand.r,
    length = strand.g,
    seed = strand.b,
    tone = mix(uniform(new THREE.Color(color)), uniform(new THREE.Color(tip)), smoothstep(0, 0.9, length))
      .mul(mix(float(root), float(1), smoothstep(0, 0.35, length))) // dark at the scalp
      .mul(seed.sub(0.5).mul(0.5).add(1)),
    // direction of the strand on screen, from the UVs: strands run along v
    along = normalize(
      dFdx(positionView)
        .mul(dFdy(uv().x))
        .sub(dFdy(positionView).mul(dFdx(uv().x)))
        .add(1e-9),
    );
  const make = () => {
    const m = new HairMaterial({ along, seed, tone: vec3(tone) });
    m.side = THREE.DoubleSide;
    m.colorNode = vec4(tone, 1);
    m.roughness = 0.55;
    m.specularIntensity = 0.12;
    m.envMapIntensity = 0.45;
    if (center) {
      // cards are flat: the mass of hair is lit as a round volume
      const middle = T.modelViewMatrix.mul(vec4(uniform(center), 1)).xyz;
      m.normalNode = normalize(mix(T.normalViewGeometry, normalize(positionView.sub(middle)), round));
    }
    return m;
  };
  const mass = make(),
    ends = make(),
    thick = coverage.mul(density);
  mass.opacityNode = thick.sub(0.5).div(T.fwidth(thick).max(0.02)).add(0.5).clamp(); // the edge of a strand is one pixel wide at any distance
  mass.alphaToCoverage = true;
  mass.alphaTest = 0.02;
  ends.opacityNode = coverage.mul(endsOpacity);
  ends.transparent = true;
  ends.depthWrite = false;
  return [mass, veil(ends)];
}
