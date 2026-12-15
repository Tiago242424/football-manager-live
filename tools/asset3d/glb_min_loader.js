// Minimal reader for the GLBs that tools/asset3d writes. No GLTFLoader needed, so it works with any three.js build
// (the viewer's r128 global or the stadium's ES module). It reads only what our writer emits: one mesh, one primitive
// per material slot, POSITION / NORMAL / optional TEXCOORD_0, indexed triangles (mode 4) or lines (mode 1), flat PBR
// factors, optional emissive, optional alpha. The embedded atlas picture (trophies only) is skipped: pass `map` if wanted.
//
//   const group = glbToGroup(T, await (await fetch("art/3d/goal.glb")).arrayBuffer(), { tint: { club_primary: "#c8102e" } });
//   group.rotation.y = Math.PI / 2; group.position.set(-52.5, 0, 0); scene.add(group);
//
// Returns a T.Group; each child is named after its slot (child.name === "club_primary"), so a material can be swapped later.
function glbToGroup(T, buf, opts) {
  opts = opts || {}; const dv = new DataView(buf); if (dv.getUint32(0, true) !== 0x46546c67) throw new Error("not a GLB");
  const jl = dv.getUint32(12, true), js = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), bin = 20 + jl + 8;
  const N = { SCALAR: 1, VEC2: 2, VEC3: 3 }, acc = i => { const a = js.accessors[i], v = js.bufferViews[a.bufferView], off = bin + (v.byteOffset || 0) + (a.byteOffset || 0), n = a.count * N[a.type];
    return a.componentType === 5126 ? new Float32Array(buf.slice(off, off + n * 4)) : a.componentType === 5125 ? new Uint32Array(buf.slice(off, off + n * 4)) : new Uint16Array(buf.slice(off, off + n * 2)); };
  const g = new T.Group(); g.name = (js.nodes && js.nodes[0].name) || "asset"; g.userData = js.asset.extras || {};
  for (const p of js.meshes[0].primitives) { const m = js.materials[p.material], pbr = m.pbrMetallicRoughness || {}, c = pbr.baseColorFactor || [1, 1, 1, 1], geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(acc(p.attributes.POSITION), 3)); geo.setAttribute("normal", new T.BufferAttribute(acc(p.attributes.NORMAL), 3));
    if (p.attributes.TEXCOORD_0 != null) geo.setAttribute("uv", new T.BufferAttribute(acc(p.attributes.TEXCOORD_0), 2)); geo.setIndex(new T.BufferAttribute(acc(p.indices), 1));
    const col = new T.Color().setRGB(c[0], c[1], c[2]); if (opts.tint && opts.tint[m.name]) col.set(opts.tint[m.name]).convertSRGBToLinear();   // glTF factors are linear; hex colours are sRGB
    let obj;
    if (p.mode === 1) obj = new T.LineSegments(geo, new T.LineBasicMaterial({ color: col, transparent: true, opacity: opts.netOpacity == null ? 0.6 : opts.netOpacity }));
    else { const mat = new T.MeshStandardMaterial({ color: col, metalness: pbr.metallicFactor == null ? 1 : pbr.metallicFactor, roughness: pbr.roughnessFactor == null ? 1 : pbr.roughnessFactor, side: m.doubleSided ? T.DoubleSide : T.FrontSide });
      if (m.emissiveFactor) mat.emissive = new T.Color().setRGB(m.emissiveFactor[0], m.emissiveFactor[1], m.emissiveFactor[2]);
      if (m.alphaMode === "BLEND") { mat.transparent = true; mat.opacity = c[3]; mat.depthWrite = false; }
      if (opts.map && opts.map[m.name]) { mat.map = opts.map[m.name]; mat.color.setRGB(1, 1, 1); }
      obj = new T.Mesh(geo, mat); }
    obj.name = m.name; g.add(obj); }
  return g;
}
if (typeof module !== "undefined") module.exports = { glbToGroup };
