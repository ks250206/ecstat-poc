// 03_build_schematic.js — (re)build the schematic pages of the open project from PLAN.
// PLAN is prepended by scripts/gen_schematic.py (build/03_build_schematic.gen.js).
// Args (optional): {"pages": ["06_TIA"]} rebuilds only those pages.
// Pages named in PLAN are deleted and recreated; other pages are left alone,
// except the stock "P1" page of a new project, which is removed.
const args = __CLI__.args || {};
const only = args.pages ? new Set(args.pages) : null;
const projectId = (await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const chk = (r, what) => { if (!r || !r.ok) throw new Error(what + ': ' + JSON.stringify(r && r.error)); return r.value; };
const supply = new Set(PLAN.supply);
const ground = new Set(PLAN.ground);
const DIR = { left: [-1, 0], right: [1, 0], top: [0, 1], bottom: [0, -1] };
const log = [];

let sch = (await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const pagesInfo = () => sch.page.map((p) => ({ uuid: p.uuid, name: p.name }));
const refresh = async () => {
  await eda.dmt_Project.waitForReady(projectId, 30000);
  sch = (await eda.dmt_Schematic.getAllSchematicsInfo()).find((s) => s.uuid === sch.uuid);
};

// ---- page reset -----------------------------------------------------------
const wanted = PLAN.pages.filter((p) => !only || only.has(p.name));
const tmpUuid = await eda.dmt_Schematic.createSchematicPage(sch.uuid);
if (!tmpUuid) throw new Error('createSchematicPage(tmp) failed');
await eda.dmt_Schematic.modifySchematicPageName(tmpUuid, 'ZZ_BUILD_TMP');
await refresh();
for (const p of pagesInfo()) {
  if (p.uuid === tmpUuid) continue;
  if (wanted.some((w) => w.name === p.name) || p.name === 'P1' || p.name === 'ZZ_TEST' || p.name === 'ZZ_BUILD_TMP') {
    const ok = await eda.dmt_Schematic.deleteSchematicPage(p.uuid);
    if (!ok) throw new Error('deleteSchematicPage failed: ' + p.name);
  }
}
await refresh();
const pageUuid = {};
for (const pg of wanted) {
  const u = await eda.dmt_Schematic.createSchematicPage(sch.uuid);
  if (!u) throw new Error('createSchematicPage failed: ' + pg.name);
  if (!(await eda.dmt_Schematic.modifySchematicPageName(u, pg.name))) throw new Error('rename failed: ' + pg.name);
  pageUuid[pg.name] = u;
}
await eda.dmt_Schematic.deleteSchematicPage(tmpUuid);
await refresh();
// keep PLAN order (other pages after them)
try {
  const order = PLAN.pages.map((p) => sch.page.find((x) => x.name === p.name)).filter(Boolean).map((p) => p.uuid);
  const rest = sch.page.filter((p) => !order.includes(p.uuid)).map((p) => p.uuid);
  await eda.dmt_Schematic.reorderSchematicPages(sch.uuid, [...order, ...rest]);
} catch (e) { log.push('reorder: ' + e); }

// ---- placement ------------------------------------------------------------
const RESERVED = new Set(['Symbol', 'SymbolName', 'Device', 'DeviceName', 'Devices', 'Footprint', 'FootprintName',
  'Footprints', 'Unique ID', 'Designator']);
// the project-library copy of some system devices carries a stale "Name" attribute
// (the MPN instead of "={Value}"), which the ERC reports as ATTRMATCHCODE; use the
// current system-library value
const libNames = new Map();
const libName = async (code) => {
  if (!libNames.has(code)) {
    const d = await eda.lib_Device.getByLcscIds(code);
    libNames.set(code, d && d.otherProperty ? d.otherProperty.Name : undefined);
  }
  return libNames.get(code);
};
const stats = { components: 0, wires: 0, flags: 0, noConnect: 0, sideMismatch: 0, propertyFixes: 0 };
for (const pg of wanted) {
  const id = { projectId, schematicName: sch.name, pageName: pg.name };
  const byRef = new Map();
  for (const pl of pg.placements) {
    const opt = { ...id, libraryUuid: pl.libraryUuid, name: pl.name, x: pl.x, y: pl.y, rotation: pl.rotation, designator: pl.ref };
    if (pl.subPartName) opt.subPartName = pl.subPartName;
    const added = chk(await eda.sch_SourcePrimitiveComponent.add(opt), 'add ' + pl.ref);
    if (added.designator !== pl.ref) log.push(`${pl.ref}: designator became ${added.designator}`);
    stats.components++;
    if (!byRef.has(pl.ref)) byRef.set(pl.ref, { pl, ids: [] });
    byRef.get(pl.ref).ids.push(added.primitiveId);
    const geo = chk(await eda.sch_SourcePin.getGeometry({ ...id, primitiveId: added.primitiveId }), 'geometry ' + pl.ref);
    const byNum = new Map(geo.map((g) => [String(g.pinNumber), g]));
    for (const p of pl.pins) {
      const g = byNum.get(String(p.n));
      if (!g) throw new Error(`${pl.ref}: pin ${p.n} not on placed symbol`);
      const px = Math.round(g.x * 100) / 100, py = Math.round(g.y * 100) / 100;
      if (g.side !== p.side) { stats.sideMismatch++; log.push(`${pl.ref}.${p.n}: side ${g.side} (plan ${p.side})`); }
      if (!p.net) {
        chk(await eda.sch_SourcePin.setNoConnect({ ...id, primitiveId: added.primitiveId, pinId: g.pinId, noConnect: true }), 'nc ' + pl.ref);
        stats.noConnect++;
        continue;
      }
      const [dx, dy] = DIR[g.side];
      if (ground.has(p.net) && g.side === 'bottom') {
        chk(await eda.sch_SourcePrimitiveWire.add({ ...id, line: [[px, py], [px, py - 10]] }), 'wire ' + pl.ref);
        chk(await eda.sch_SourcePrimitiveComponent.addNetFlag({ ...id, type: 'Ground', net: p.net, x: px, y: py - 10 }), 'gnd ' + pl.ref);
        stats.wires++; stats.flags++;
      } else if (supply.has(p.net) && g.side === 'top') {
        chk(await eda.sch_SourcePrimitiveWire.add({ ...id, line: [[px, py], [px, py + 10]] }), 'wire ' + pl.ref);
        chk(await eda.sch_SourcePrimitiveComponent.addNetFlag({ ...id, type: 'Power', net: p.net, x: px, y: py + 10 }), 'pwr ' + pl.ref);
        stats.wires++; stats.flags++;
      } else {
        const L = p.lead;
        chk(await eda.sch_SourcePrimitiveWire.add({ ...id, line: [[px, py], [px + dx * L, py + dy * L]], net: p.net }), 'lead ' + pl.ref);
        stats.wires++;
      }
    }
  }
  // property fixes (see gen_schematic.py docstring)
  for (const [ref, { pl, ids }] of byRef) {
    const got = chk(await eda.sch_SourcePrimitiveComponent.get({ ...id, primitiveId: ids[0] }), 'get ' + ref);
    const props = {};
    for (const [k, v] of Object.entries(got.properties || {})) if (!RESERVED.has(k) && v !== null && v !== undefined) props[k] = String(v);
    let changed = pl.multiPart;
    const want = await libName(pl.lcsc);
    if (want && props.Name !== want) { props.Name = want; changed = true; }
    if (pl.dnp && props['Add into BOM'] !== 'no') { props['Add into BOM'] = 'no'; changed = true; }
    if (!changed) continue;
    for (const pid of ids) {
      chk(await eda.sch_SourcePrimitiveComponent.update({ ...id, primitiveId: pid, properties: props }), 'update ' + ref);
      stats.propertyFixes++;
    }
  }
}
const persisted = await eda.sch_SourceDocument.waitForPersistReady({ projectId, timeoutMs: 120000 });
if (!persisted.ok) log.push('persist: ' + JSON.stringify(persisted.error));
await refresh();
return { stats, pages: sch.page.map((p) => p.name), pageUuid, log: log.slice(0, 80) };
