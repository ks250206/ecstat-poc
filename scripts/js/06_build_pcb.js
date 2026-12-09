// 06_build_pcb.js - apply the PCB plan from gen_pcb.py (prefixed as `const PLAN = {...}` in build/06_build_pcb.gen.js).
//
//  1. remove everything a previous run created (tracks, vias, pours, regions, outline, free pads/texts)
//  2. move every component to its planned position / rotation on TOP and check the pads landed
//     where gen_pcb.py computed them (catches rotation-convention mistakes)
//  2b. optional hand-routed copper (PLAN.preroutes; set engineConfig.keepExisting to keep it)
//  3. board outline, isolation band (no tracks / fills / pours on any layer), Inner1 ground planes
//     (GND_USB in the USB corner, GND on the isolated side), mounting holes, test pads, silkscreen
//  4. save
// Units: mil, Y up; polygon sources use the same Y sign as component coordinates (see gen_pcb.svg_poly).
// No ordering API is used.
const L = { TOP: 1, BOTTOM: 2, TOP_SILK: 3, OUTLINE: 11, MULTI: 12, INNER1: 15, INNER2: 16 };
const out = { log: [] };

const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 60000);
await eda.dmt_EditorControl.activateDocument(tab);

// ---------------------------------------------------------------- 1. clean slate
let stage = 'start';
// Repeat until nothing is left: right after importChanges() the editor can still be swapping
// primitives, and one pass once left ~100 old tracks behind.  Those tracks then gave their
// nets to unconnected pads they touched once the parts were moved (U16.5 -> DB_N).
async function wipe(cls, keep) {
  stage = 'wipe ' + cls;
  let total = 0;
  for (let pass = 0; pass < 5; pass++) {
    const all = (await eda[cls].getAll()) || [];
    const ids = all.filter((p) => !keep || !keep(p)).map((p) => p.getState_PrimitiveId());
    if (!ids.length) return total;
    for (const id of ids) await eda[cls].delete(id);
    total += ids.length;
  }
  throw new Error(cls + ': primitives still there after 5 passes');
}
try {
out.removed = {
  lines: await wipe('pcb_PrimitiveLine'),
  arcs: await wipe('pcb_PrimitiveArc'),
  vias: await wipe('pcb_PrimitiveVia'),
  pours: await wipe('pcb_PrimitivePour'),
  regions: await wipe('pcb_PrimitiveRegion'),
  fills: await wipe('pcb_PrimitiveFill'),
  polylines: await wipe('pcb_PrimitivePolyline'),
  strings: await wipe('pcb_PrimitiveString'),
  pads: await wipe('pcb_PrimitivePad', (p) => !/^(TP|MH)\d+$/.test(p.getState_PadNumber() || '')),
};

// ---------------------------------------------------------------- 2. placement
const comps = await eda.pcb_PrimitiveComponent.getAll();
const byDes = {};
for (const c of comps) byDes[c.getState_Designator()] = c.getState_PrimitiveId();
const missing = PLAN.placements.filter((p) => !byDes[p.ref]).map((p) => p.ref);
if (missing.length) throw new Error('components not on the PCB: ' + missing.join(','));
stage = 'place';
for (const p of PLAN.placements) {
  stage = 'place ' + p.ref;
  await eda.pcb_PrimitiveComponent.modify(byDes[p.ref], { layer: L.TOP, x: p.x, y: p.y, rotation: p.rot });
}
stage = 'verify pads';
let maxErr = 0;
const bad = [];
for (const p of PLAN.placements) {
  const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(byDes[p.ref])) || [];
  const got = {};
  for (const q of pins) got[q.getState_PadNumber()] = [q.getState_X(), q.getState_Y()];
  for (const q of p.pads) {
    const g = got[q.n];
    if (!g) continue;
    const e = Math.hypot(g[0] - q.x, g[1] - q.y);
    maxErr = Math.max(maxErr, e);
    if (e > 2 && bad.length < 12) bad.push({ ref: p.ref, pad: q.n, plan: [q.x, q.y], got: g });
  }
}
out.placement = { moved: PLAN.placements.length, maxPadError: Math.round(maxErr * 100) / 100, bad };
if (bad.length) throw new Error('pad positions differ from the plan: ' + JSON.stringify(bad.slice(0, 4)));

// ---------------------------------------------------------------- 2b. optional hand-routed copper
stage = 'preroutes';
out.preroutes = { lines: 0, vias: 0 };
for (const l of (PLAN.preroutes || {}).lines || []) {
  for (let i = 1; i < l.pts.length; i++) {
    const [a, b] = [l.pts[i - 1], l.pts[i]];
    if (await eda.pcb_PrimitiveLine.create(l.net, L.TOP, a[0], a[1], b[0], b[1], l.w, true)) out.preroutes.lines++;
  }
}
for (const v of (PLAN.preroutes || {}).vias || []) {
  if (await eda.pcb_PrimitiveVia.create(v.net, v.x, v.y, v.h, v.d, 0, null, null, true)) out.preroutes.vias++;
}

// ---------------------------------------------------------------- 3. board features
stage = 'board features';
const poly = (src) => {
  const p = eda.pcb_MathPolygon.createPolygon(src);
  if (!p) throw new Error('bad polygon ' + JSON.stringify(src).slice(0, 120));
  return p;
};
out.outline = !!(await eda.pcb_PrimitivePolyline.create('', L.OUTLINE, poly(PLAN.outline), 10, true));
// no tracks (5), fills (6) or pours (7) inside the isolation band, on every copper layer
out.band = !!(await eda.pcb_PrimitiveRegion.create(L.MULTI, poly(PLAN.band.poly), [5, 6, 7], PLAN.band.name, 4, true));
// extra keep-outs (J1 power-pad comb on TOP, NPTH discs on every layer: see gen_pcb.usb_guard)
out.keepouts = 0;
for (const k of PLAN.keepouts || []) {
  if (await eda.pcb_PrimitiveRegion.create(k.layer, poly(k.poly), k.rules, k.name, 4, true)) out.keepouts++;
}
out.pours = [];
for (const [i, p] of PLAN.pours.entries()) {
  const r = await eda.pcb_PrimitivePour.create(p.net, L.INNER1, poly(p.poly), 'solid', false, p.name + '_IN1', i, 10, false);
  out.pours.push(r ? r.getState_Net() + '@' + r.getState_Layer() : 'FAILED ' + p.name);
}
out.holes = 0;
for (const [i, h] of PLAN.holes.entries()) {
  const r = await eda.pcb_PrimitivePad.create(L.MULTI, 'MH' + (i + 1), h.x, h.y, 0, ['ELLIPSE', h.d, h.d], '',
    ['ROUND', h.d], 0, 0, 0, false, 0, undefined, null, null, true);
  if (r) out.holes++;
}
out.testPads = 0;
for (const t of PLAN.testPads) {
  const r = await eda.pcb_PrimitivePad.create(L.TOP, t.name, t.x, t.y, 0, ['ELLIPSE', t.d, t.d], t.net,
    null, 0, 0, 0, false, 1, undefined, null, null, true);
  if (r) out.testPads++;
}
// silkscreen: test-pad net names and board labels
let font = 'default';
try {
  const attrs = (await eda.pcb_PrimitiveAttribute.getAll()) || [];
  if (attrs.length) font = attrs[0].getState_FontFamily() || font;
} catch (e) {
  out.log.push('font probe: ' + e.message);
}
out.font = font;
out.texts = 0;
const label = async (text, x, y, size, align) => {
  try {
    const r = await eda.pcb_PrimitiveString.create(L.TOP_SILK, x, y, text, font, size, Math.max(5, size / 8), align, 0,
      false, 0, false, true);
    if (r) out.texts++;
  } catch (e) {
    out.log.push('text ' + text + ': ' + e.message);
  }
};
for (const t of PLAN.testPads) await label(t.net, t.x, t.y + t.d / 2 + 8, 32, 6);
for (const t of PLAN.texts) await label(t.text, t.x, t.y, t.size, 3);

stage = 'save';
out.saved = await eda.pcb_Document.save();
} catch (e) {
  throw new Error('[' + stage + '] ' + e.message);
}
return out;
