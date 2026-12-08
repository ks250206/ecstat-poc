# Draft routing report

Generated from shared pin map; 2 layers, 0.254 mm Manhattan routing grid, 0.254 mm tracks, 0.65/0.30 mm vias. Grid-based obstacle avoidance is not KiCad DRC.

- Footprints: 24
- Pads: 66
- Nets: 20
- Pair connections generated: 46
- Segments: 436
- Vias: 21
- Failed pair connections: 0


Even zero failed pairs is not a DRC/continuity guarantee. Copper clearances, courtyard overlaps, silk, return paths, parasitics, and footprint correspondence require real KiCad review. No fabrication output.

## Independent static audit

- Parsed S-expression sources (schematic, symbol library, PCB) with a generic parser; not a KiCad parser.
- 66/66 schematic pin-label assignments and 66/66 PCB pad-net assignments match the pin map.
- All 24 footprint paths match their schematic component instance.
- Copper connectivity by same-layer geometry with through-hole/via joins: 20/20 nets form a single connected pad group.
- Conservative bounding-rectangle/capsule clearance screen: minimum 0.201 mm, 0 different-net geometry pairs below 0.20 mm. This is not a KiCad DRC; pad corners are approximated.
- Draft courtyard bounding-box overlaps: 1: R8/R10

Review these results and run the real ERC/DRC in KiCad. The pad-connectivity screen may be optimistic at round pad corners. It does not test manufacturability, loop stability or actual hardware.
