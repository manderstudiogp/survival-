# Paperland: planned work not done yet

When asked "is there anything we didn't do yet that I planned on?", check this list first.

- **Animal model textures need work** (deer, wolf, bear). Not started.
- **Open world 4–5× bigger.** Only after the look and mood are settled in the Visual Lab maps. Plan the whole update before pushing it.
- **Part B ideas from handoff 12:** fuller climb rig (finger grips, toe edging, backpack sway); mood passes (fog banks, light rain, night sky, water shine); more Watcher behaviour; model fidelity (needs the original model sources from the owner).
- **Web deploy:** GitHub Pages is not enabled on the repo (Settings → Pages → Source: GitHub Actions), so the Pages workflow fails on every push.
- **tools/online-test/two_hikers.py:** "B walked" fails headless on every branch, main included; the test's walk timing needs fixing.

## Boats, lake fishing, kits (Dec 9)
- Canoe (`models/canoe.json`) tied bow-out at the big lake's dock, sways on a rope; "Get in the canoe"; push where to go; get out at the dock (re-ties) or a shore. Code: `CANOES`, `canoeTick`, `canoeDrive`, `canoeExit`, hiker clips `paddle` / `canoecast`, `paddleProp` (paddle rides the chest bone; `models/paddle.json`).
- Lake fish (Largemouth/Smallmouth Bass, Lake Trout) bite only in the middle of a big lake (`lakeMid`); cooked at the fire they set hunger to 100 (`st.bigfish`).
- Plant kit (`models/plantkit.json`, 30 assets) and cliff kit (`models/cliffkit.json`, 27 assets): split from the owner's Hi3D sheets by `tools/hi3d_pack.py` (configs `tools/cfg/plantkit.json`, `cliffkit.json`; names and categories there). Flat vertex colours, 280–790 tris each. Placed on the mountain map by area/height (`packLoad`, `KITS`); rocks, ledges, stairs, platforms climbable.
- Paddle stroke is a first pass from the owner's schematic; hands are posed, not IK-locked to the shaft.
- Source GLBs live in `source/` (git-ignored; re-upload if needed).

## Save points
- `save/look-alpine-v1` (branch, commit 364fe30; Look Lab version 1796789538-fd98): All Mountain Terrain before the faceted-mountain/fluffy-tree pass. Roll back with `git checkout save/look-alpine-v1 -- index.html`.

## Test maps
- `#alpine`: Visual Lab · All Mountain Terrain (DEV). Oregon Wilds' build with no coast and none of Ember Hollow (no hollow river, lake, bridge, cliffs, trails or cone mountains): a seeded layout (`plw-alp-seed`, panel "🎲 New map"), level spawn clearing with a seeded camp, ranges anywhere past it, wall of peaks at the edge, snow, scree, treeline. Gorges, ring road and bridges, rivers, animals, Watchers, grass kept. No hunger/cold/tiredness/fainting there. Mountains are built from ~3.8 m flat facets (`mtn0` → `mtn`), with terraced benches; snow on up-facing facets, slate (`P.truck`) faces; plants by height; 4 trails from camp to high benches; puff-cluster crowns exist in decidGeo but are OFF (owner prefers the original autumn crowns). One big lake (as big as the inner valley allows, ~35 m across on seed 7) and four small ponds (`LAKES`, big ponds on two-point rivers, a bowl carved round each in rawH), the big lake has a dock and rowboat facing camp. View distance 240 m on this map (camera far). Areas by noise: deep forest / meadow flowers / rocky barrens; ~1.4× trees, ~1.7× undergrowth. Code: `ALP`, `ALPSEED`, `mtn0()`, `mtn()`, `snowY()`.
  In the Look Lab, use the panel's Map row (stored as `plw-lab-map`); in tests, `LABMAP=alpine tools/look-lab/shot.py '#lab' …`.

## Trees (Dec 9): Hi3D tree kit swapped in on alpine
User's tree sheets (Hi3D 163347 = 11 pieces, 163403 = 10; not in git, copy to source/trees_a_hi3d.glb, trees_b_hi3d.glb) -> `tools/cfg/treekit.json` -> models/treekit.json, 20 trees:
conifer (spruce_droop, redwood_olive, spruce_twist, spruce_blue, pine_bonsai, fir_dark, fir_slim, pine_lodge, pine_scots), autumn (aspen_gold, larch_tiers, redwood_rust, larch_gold, fir_rust, pine_umbrella),
snowy (spruce_snow, fir_frost, spruce_frost), dead (snag_burnt, snag_grey). 400–700 tris each, quadric simplify (`"simplify":"quadric"`; clustering melted trunks). hi3d_pack now takes `sheets` (several GLBs into one pack), `merge` (join split pieces) and `skip`.
Game: WTREES.swap(vs,pick) rebuilds the instanced meshes with new variants once the kit loads (ALP only); old pines -> conifers, old autumn -> autumn kit trees, ~3.5% dead snags, frosted conifers near the snowline (0.85*smooth(sy-11,sy-5)). Each tree keeps its old place, height (it.H) and collider; own RNG so nothing else moves. `?oldtrees` in the URL keeps the procedural trees (before/after).
Dec 9 later: user wanted the original look (albedo) and less "all triangles". Now baked: `tools/hi3d_bake.py tools/cfg/treekit.json` -> models/treekit.json (POSITION, NORMAL, TEXCOORD_0) + treekit_color.jpg (4K atlas, every triangle its own cell in Morton order, each texel = nearest sample of the full-detail model). 1500 tris per tree, soft normals (vertex normals + radial bulge, cfg "soft"), smooth Phong with the map (LinearEncoding like hqLoad), same dither shader (dither(m)); addTree uses t.mat so felled trees keep the texture. packLoad now also passes materials (cb(A,M)). The flat pack still works (falls back if no uv).
Dec 14: Trees via Blender (user's Mac, Blender 5.3 + MCP add-on, port 9876). Working folder ~/surival-/blender_trees on the Mac:
trees_a/b_hi3d.glb (sheets), treekit.blend (Hi + Lo collections), bakes/<tree>_{albedo,normal,ao}.png (1024), treekit_lo.glb, previews/.
Blender steps per tree: cut from the sheet by box (boxes = hi3d split groups), scale to height in metres, base at origin; Lo = weld 3 mm,
drop loose islands < 80 faces, Decimate collapse to 3000 tris (dead 2000), smooth shading; Smart UV project; Cycles bake selected-to-active
(cage 0.12, ray 0.4, margin 8): DIFFUSE colour, NORMAL (tangent), AO. (Voxel remesh before decimate was tried: blotchy bakes, dropped.)
Then in the repo: `python3 tools/blender_kit_pack.py treekit_lo.glb bakes treekit <names>` -> models/treekit.json + treekit_color.jpg
(4096, albedo x AO 0.6, 5x4 tiles) + treekit_normal.jpg (2048). Game: kit material gets the normal map (normalScale from GLTFLoader x0.9);
WTREES share() now copies the index (Blender meshes are indexed; without it they drew as streaks).
Camp trees (the 70 choppable ones around the fire, incl. the cone pines an older prop pack put there) now get kit trees too, same height.
Distant versions: Blender `<tree>_far` = Decimate of the _lo to 450 tris (dead 350), same UVs, exported in treekit_lo.glb; the pack puts
`<tree>_far` meshes in models/treekit.json. Game: per chunk/variant a second InstancedMesh (WTREES.far), shown instead of the near one
past WTREES.nearR (44 m, touch 34); near stays the one code edits, the cull loop copies matrices when instanceMatrix.version changes.
Seed 7 camp view: 2.5 M tree tris with far versions vs 6.0 M all full.
Dec 14 late: wind sway (TREEW.uTW = dir x/z, strength y, time w; set each frame next to the grass wind from LS.wind/LS.dir/GS.sway;
TREESWAY(sh) bends by local height in world wind direction; kit materials carry userData.sway, dither() and addTree keep it) and leaf cards
(blender_kit_pack makes <tree>_fluff: ~120-150 alpha cards per crown, tinted from the colour atlas, lit with the crown normal; sprite
models/treekit_leaf.png, material 1 alphaTest 0.5; game: WTREES.fluff InstancedMeshes shown near only (0.8*nearR), no shadows; camp trees and
felled trees get a child mesh). Kit code must pick the solid material (no alphaTest) for the trees: picking the first one gave white crowns.
Floating islands removed from tree lo/far in Blender (snag twigs); autumn tiles x1.08; distant trees cast no shadow on touch devices.
Plants + cliffs via Blender (Dec 14): same sheets as plantkit/cliffkit (Hi3D 133225 plant pack, 133212 forest rock pack), cut in Blender
by the hi3d_pack split boxes (+ the 4 cuts), sized like hi3d_pack (size axis, centred x/z, base y=0); vines skipped (not placed). kits.blend,
bakes_plantkit (512) / bakes_cliffkit (1024), plantkit_lo.glb / cliffkit_lo.glb on the Mac. Packed with blender_kit_pack (KIT_SIZE=2048 for
plants; COLS grows with the count). Game: texKit(M) gives a textured merger (mg.T) used by put() for pieces with UVs; build() makes 24 m
cells of it with the kit material (map + bump). Old flat packs still work. Kit tris went 1.2 M -> 2.2 M (seed 7), worth watching on phones.
User missed the game's own faceted autumn trees (decidGeo): now half the autumn spots keep them (forest pick returns null -> old
variant stays; camp: half the non-pine trees skipped). Seed 7: 307 old autumn + 299 kit autumn, conifers/snowy/dead all kit.
Art trees (Dec 14): the game's faceted autumn trees rebuilt in Blender (artkit.blend on the Mac, built by script to DECID's recipe:
same crowns/colours, icospheres subdiv 2 with jitter + small clumps, Skin-modifier trunk with branches into the crowns and a root flare,
flat face colours; art_<i>_far = Decimate 0.3). Export needs export_vertex_color='NAME' (Col) + export_materials='EXPORT'.
`tools/blender_art_pack.py artkit.glb artkit` -> models/artkit.json (linear->sRGB colours, flat). Game: packLoad('artkit') after the
ALP block, on every map: camp `trees` swapped by DECID geometry identity, WTREES via swap (it.v.t === DECID[i] -> art_i); matV clone +
TREESWAY; STYLE.P presets re-tint by nearest default palette colour. Order vs treekit doesn't matter. Seed 7: 307 art + 299 kit autumn.
Zoned forest on All Mountain Terrain (Dec 14, ?oldforest = old scatter): grid 1.45 m (was 1.9), forest mass noise fm2 (scale 48 m):
>-0.08 dense 93%, low-ground autumn groves 70%, edges 22%, meadow 3%. Treeline: dense to tl-2.5 then sparse to tl+1.5 (the old 6 m
thinning band covered 28% of the map and was the main reason for the empty slopes). Type: conifers in the mass and mid slopes, autumn
groves on low ground (dec 82% inside grove noise), autumn accents at edges. Kit pick: snags in small burnt patches, art vs kit autumn
by grove noise, frosted only in sy-8.5..sy-4. Seed 7: 2248 -> 5049 trees (cap 6440 desktop, 3220 touch).
Denser still (Dec 14 late, user: "very dense, keep meadows/fields, small lakes hidden in forest"): grid 1.35, dense if fm2>-0.22 or
within R+16 of a small lake (not the biggest), edges to -0.45, cap 9000 desktop / 3600 touch, nearR 38 / 28. Seed 7: 6832 trees;
per-frame tree tris about the same as before thanks to the shorter near radius (camp 4.8 M incl. far + leaf cards).
Very dense (Dec 14, user: "absolutely full"): grid 1.12, 96% where fm2>-0.5 or near a small lake, small clearings below that; cap 15000
desktop / 4500 touch; nearR 30 / 24. Seed 7: 11099 trees; tree tris per frame ~5-6 M (far versions dominate). If too heavy: cut far range
for trees or far-tree shadows first.
Test copy for other monitors: artifact 4f935310-4e52-494d-bb9e-eda3332b9092 "Paperland Tree Test" (full copy of the 0b75452 build, published with publish_files from the repo; refresh it the same way).
Open: user to judge look; kit forest reads darker/browner than the old bright autumn crowns (could brighten autumn colours); heights unchanged (asked before cutting); perf: ~5–7x tris per tree vs procedural (no LOD yet); trunk/crown not split, so no sway. Other uploads (vehicles 165451, plant/forest packs 133212/133225, single props 133133/133146) are on the back burner.

- Trees: added `xfar` LOD (~60 tris, no shadow) beyond draw range so the whole forest stays visible to the map edge; `WTREES.vis()` sorts near/far/xfar right after build and after each kit swap (no full-detail flash on load).

## Overnight batch (mountain map)
- Sitting: sit on camp logs / any log or low rock with feet on the ground (SOLIDS.base lowers the pose).
- Trees: sink by the drop under their roots (sinkOf, it.sk) and step back from cliff lips before colliders. ?nosink off.
- Reflections: mirror plane = nearest lake's wl (was fixed y=-0.95); forest (far versions) + ground drawn in the mirror.
- Water: smooth normals + models/water_n.png ripple map (two drifting layers, downstream on rivers), fresnel. ?oldwater.
- Streams: spring pool + mossy boulders at each source; stream/pond vertices tucked 6 cm under lakes they overlap (flicker fix); waterfall mist sprites.
- Cliffs: models/ground_rock.jpg (Blender faceted stones) triplanar on steep ground faces.
- Look Lab: Snow on the ground Keep/Erase.

## Mountain map coast (style-lab)
- `#alpine` now has the Oregon Wilds coast all the way round (sea, cliffs, beach, stacks, arches, Hecteta lighthouse + beam) instead of the ring of peaks. `?nocoast` = old ring of peaks.
- Coast wind-bent cypress are swapped for kit conifers on this map; sea material never takes snow.
- Glowing plants (glow-caps and bulb flowers) along the cliff tops, beaches and lake shores: pale by day, blue/green at night with soft halos. `?noglowplants` = none.

## Western buildings + cars (Dec 15, style-lab, mountain map)
- Owner's Hi3D sheets: vehicles (10 cars/SUVs) and western props (radio tower, cabin, water tower, windmill, lookout, shack, woodshed).
  On the Mac: ~/surival-/blender_trees/props (vehicles_hi3d.glb, western_hi3d.glb, props_bl.py, props.blend). Blender: cut by hi3d split
  boxes, scale (cars 17.5x, buildings 25x), weld, drop islands <40 faces, Decimate (cars 3200 / buildings 1500-9000), Smart UV, bake
  albedo/normal/AO 1024; _far = Decimate. Packed with `KIT_AO=0.4 tools/blender_kit_pack.py` -> models/vehkit.*, models/westkit.*.
- Game (`PROPS` block after the cliff kit; spots in WORLD_.BLD chosen right after WORLD_, ground levelled under each; trees/plants/grass
  keep out via WORLD_.inBld): cabin by a lake (+ woodshed), homestead by the ring road (shack, water tower, windmill), fire lookout on the
  highest ridge, radio tower on another summit. Walls/legs collide (model vertices at knee-head height, door gaps). Cabin, shack and radio
  hut: walk in (floor, steps, roof clipped while inside). Climb: lookout stairs, water tower ladder, radio hut roof (inter + startClimb;
  top areas are PROPH only while the player is up there).
- Cars: 6 parked on the ring road shoulder (touch 4), drivable: taking one parks the current ride (van too) in its place. 4 rusty wrecks
  in the forest (touch 3). `?noprops` = none of this.
- Dec 15 later: shack's real front (porch + door) is its -x side: turned to face the road, walk-in fixed (porch floor, step, door gap).
  Windmill wheel cut out of the model at load and spun about the hub by the wind (`?nospin`). Water: Blender-baked seamless foam
  (models/water_foam.png, 4D Voronoi/noise on a torus, water_fx.blend on the Mac) carried by the current (falls, cascades, edges,
  stream mouths); streams now follow their banks down into lakes/pools as white cascades with mist instead of hanging in the air
  (`?oldstream`); puddles in dips on trails and road shoulders (`?nopuddles`).
- Dec 15 night batch (owner's screenshots + videos): mirror only on water at the mirror's height and darker sky in it (night much
  darker); foam lace toned down; plunge mist 60% dimmer, cubic falloff, coloured like the air; spring pools sit on their rim's low
  point; stream edges drape onto a lower bank; windmill wheel = faces in its plane inside a circle fitted to the blade tips
  (hub y 5.732 z -0.315 r 1.125); kit cars carry the van's head/tail lights at their own nose/tail; parked cars level with the road,
  wrecks only 5-18 m off a road or 3-10 m off a trail on level ground, tilted to it; cliff faces: no square cliff_block/rock_wall,
  half as many ledges, set deeper (`?oldledges`); grass thins toward cliff lips and stops at slope 0.62; earth ramps up to the gorge
  bridge decks (`?oldbridge`); grass and camping allowed on the lighthouse stack top; camp size Cozy/Normal/Roomy (R or button while
  placing, saved; tent offset saved with the camp).
- Falls and plunges (Blender): models/fall_streaks.png (seamless long streaks, 4D noise on a torus, stretched along the fall) and
  models/spray_atlas.png (16 billowing spray puffs, 4D noise per frame), both baked in water_fx.blend on the Mac. Water shader: wherever
  the surface drops steeply (from screen derivatives of world height), streaks race down it. Mist points draw the spray puffs. Every
  mist site gets a churning foam disc (water_foam wrapped round the centre, drifting out). `?oldwater` = none of this.
- Gorge waterfalls (Blender, waterfall.blend on the Mac -> models/fallkit.json): 7 ribbons on projectile arcs (launch 1.3-2.1 m/s,
  H 7 m, drift/curl/widen with noise) + a clinging back sheet + 14 splash crown cards; vertex colour R aeration, G edge, B phase.
  FALLS block before mistTick: sheet shader (glass at the lip -> white, Blender streaks scrolling at falling speed, tearing into
  strands low down), splash cards cycle the spray atlas; scaled to each gorge (y by H/7, outward by sqrt). Old flat strip hidden;
  gorge mist sites moved to the landing point. `?oldfall` = old strip.

## Simulated gorge waterfall (Blender fluid sim)
- `models/fallsim.json` (base64 of the binary in `data`): 48 frames of a Blender Mantaflow liquid sim (fallsim.blend on the Mac, blender_trees/props/fallsim/): 3 inflows over a lip with 2 rocks into a shallow pool; frames 90–137, cropped, ~2600 tris each, plus spray/foam particle samples. Format: 4×uint32 header [hdrLen,vbLen,ibLen,pbLen], JSON {q,frames:[[vOff,vCount,iOff,iCount,pOff,pCount]]}, int16 verts (x,out,up)·q, uint16 local indices, int16 particles.
- Played in the FALLS group as a seamless 40-frame loop at 24 fps (last 8 frames cross-fade into the first 8); ribbon sheets hidden. `?nosim` = ribbon version.
- Sim meshes are kept out of the water mirror (window.__simRH in the REFL_HIDE list).
- No gorge-floor trees within 10 m of the fall head.

## Sim 2 gorge waterfall (Dec 16, style-lab)
- Owner's asks (Dec 15 night): wider sim (one sim, rebaked), river speeds up and curls over the lip, white churning plunge with real
  water-on-water impact, clearer top / foamier bottom / sun glints; same sim later for stream cascades and spring pools (NOT done yet).
- fallsim2.blend (Mac, blender_trees/props/fallsim/): domain 6.4 x 6.55 x 8.9 m, res 128; Cliff = extruded profile with a sloping bed
  (0.3 m drop over 3 m) and rounded, undercut nose; 5 inflows across 5.3 m (1.15-1.75 m/s); 3 lip rocks; 1 m deep plunge pool, outflow
  skims the far end at the surface. Bake script bake2.py runs Blender in the background (~4 s/frame). Spray/foam/bubble particles
  grow without bound (life 25 s): the bake hit 15 GB and filled the Mac's disk at frame 118 and crashed. Only frames 68-115 kept;
  lower sndparticle sampling / life before any rebake, and delete cache2 after exporting.
- export2.py -> fallsim2.bin (frames 68-115, decimated to 4200 tris); cropped in the container (|x|<2.92, nothing under -7.2, out<3.5:
  drops the domain-wall sheets and pool bottom) -> models/fallsim.json (same format, ~2900 tris/frame).
- Game: nose 0.27 m lower than the old lip, x scale 0.76 (4.9 m wide), boil 5 cm over the river; new sim shader (see FALLS: glass at the
  lip -> white by 4.8 m down, foam-textured boil fading at its edges, sun glint + backlit glow from SKY.U.uSun/uDay). Feeding channel
  flares from 2.6 m to 4.9 m over the last ~4.5 m before each lip (rimHW; `?nosim` keeps the old channel).
- Headless: shot.py's page.screenshot times out here; /home/claude/scripts-style workaround = stop rAF, call frame() by hand,
  grab canvas.toDataURL; photo mode (PH.on, PH.yaw/pitch) to aim at the fall.

## Cabin furniture + loot (Dec 16, style-lab, mountain map)
- Owner's Dec 16 sheets cabin_props_hi3d.glb and build_parts_hi3d.glb (Mac: blender_trees/props/sheets_dec16/). Pipeline:
  `tools/hi3d_split.py tools/cfg/sheets_dec16.json <sheet dir> <out>` splits each sheet (hi3d_pack groups; merged rows split again by
  front-view blobs, `sub`), levels pieces (`level`: log / panel = lay flat / fence / box), turns every item but logs to its smallest
  footprint (Hi3D draws props at a three-quarter angle; that also made them look too deep), scales to metres (`size`, one or two axes)
  -> <kit>_split.glb + <kit>_items.json. Blender (props2.blend, `tools/blender_props2_bl.py`, same as props_bl: weld, drop islands
  <40 faces, Decimate to `tris`, Smart UV, bake albedo/normal/AO 1024, `_far`), then `KIT_AO=0.4 tools/blender_kit_pack.py` ->
  models/cabinkit.* (33: furniture, loot, 11 guns) and models/buildkit.* (32: logs, log wall, piles, floor pieces, 5 stairs, landing,
  8 roof panels, 7 fences/gate + post). Blender 5.3's glTF export wants `export_texcoords` (not export_texcoord).
- Game (FURNITURE + LOOT inside the PROPS block, after the westkit load): the walk-in cabin, shack, radio hut and the lookout platform
  are furnished (`LAY`: model, u, v, facing, collider radius; u/v = the building's own frame, +v toward the door). Loot spots per
  building, seeded (ALPSEED): 3-5 items (lookout 1-2), the first may be a gun (75%); each item lies on what's under it (ray down onto
  the furniture). Take it with the usual interact; taken spots are saved (`S_.loot`, PROPS.taken). `?nofurn` = none.
- `LOOT` (global, after PROPS): names, what taking gives (st.cans/medkit/pills/canteen/ammo/fuelTin/binoculars/backpack, guns as
  st.g_<name> + st.guns), Inventory "Supplies" rows with Use buttons (eat a can +35 hunger, med kit +45 energy +10 warmth, pills +15
  energy, fuel tin +2 fire fuel at your campfire). Backpack: carry caps x1.5. Guns/ammo are only kept: there is no shooting yet.
- Build parts (all maps): `kitGet(name,cb)` loads cabinkit/buildkit once (HKITS); `kitVC` turns a kit mesh into flat vertex colours
  sampled from its baked texture. The cabin builder's slots take them through `CABINKIT.setGeo(slot,geo,box)`: logs (log_a/b/c),
  ridge, floor planks (floor_tile, 0.12 thick), roof panels (box 1.2 x 0.14 x 1.5; 8 looks in the Build panel's "Roof look",
  saved as plw-roof-look) and stairs as one whole flight (`stairFlight` slot, stairs_two_rail turned so it climbs +x; without a model
  stairs stay 10 steps). `?oldparts` = old drawn pieces.
- `PLACE` (Build panel "Fences & furniture"): fences (rail, split-rail, picket, board, wire), gate, post, and 13 furniture pieces put
  down in front of you (on your cabin floor via CABINKIT.standY). Fences run across your view, snap end to end within 0.9 m and line
  up if within 25 degrees; colliders every 0.4 m. Gate: walk up to open/close (hinged at its -x end). Bed: sleep/nap (also the
  cabin's own bed). "Take down the nearest" refunds sticks. Saved as S_.pl. Costs in sticks (logs count 5).

## Flint + fiber easier to find (Dec 16)
- Bug: GPOOL's spot() kept the small maps' square limit (LIM, 29 m) on the big maps, so twigs/flint/fiber only ever appeared within
  ~28 m of the map's middle: none on the coast or anywhere far from the start. Now only applies off WORLD.
- More (flint 30, fiber 36 on big maps), nearer (5-30 m), back in 15-30 s, and at least 2 flint + 2 fiber always within 16 m of you.
  Actions -> "Find flint & fiber" (`forageHint`): a light beam over the nearest of each for 10 s (white flint, green fiber) + distance.

## Wildlife + vehicles (Dec 16, owner's play-test)
- Big maps (WORLD) had no wolf pack (DEN is a small-map thing): only the begging visitor, every 90-150 s; and the one route herd
  walked past the start camp. Now `WILD` + `wildWorld()` (called after updatePets): 5 herds + 4 lone deer living around home spots
  25 m+ outside every camp's reach (camps()), grazing/wandering, moving home every 3-5 min, alert at 24 m, bolt at 13 (van 16, wolves
  15, pet 9), hidden and paused past 120 m. Old route herd off on WORLD.
- Wolf pack `PW` (4 wolves, role 'pack', in `wolves` so they get models): ~20 s rolls, 35% (60% night) 40 m+ from camp, 15% near,
  5% at camp, x0.6 with your wolf. Spawn 28-36 m behind you on a clear walk (`wildPath`), circle: at camp outside its reach (never in),
  alone at ~9.5 m; one darts every 7-12 s: steals berries > fish > a can, else nips 9-14 energy (0 = ko('wolf')). Charge one: it
  bolts; 4 charges or 2 thefts or 35-85 s and they leave; vehicle ends it. Stuck wolves (4 s no progress) slip round out of view.
- Visitor wolf on WORLD: only at camp with no pack about, every 4-6 min; takes a fish or a can. Pet: one feeding = full bond, lasts
  a game day (CYCLE/st.speed); brings 2 berries or a fish every 80-140 s away from camp; your hunger drains x0.7 with it.
- Vehicles: `WHEELS` cuts each model's 4 wheels out (triangles in a wheel circle at each lower corner, outer side; van r 0.5) on
  first drive; each wheel follows the ground under it (+-0.26 m), spins with speed, fronts steer. carBlocked: a rise of 0.8 m+ above
  where the wheels are now (was 0.55 above bare ground) stops you; wheel steps kick the body up and cost a little speed. ?nowheels.

## Uploaded asset sheets (Dec 15-16, not in git; on the Mac: ~/surival-/blender_trees/props/sheets_dec16/)
- cabin_props_hi3d.glb: bed, bear rug, workbench, hutch, wood stove, iron range, tables, shelf, wall rack, chest, chair, stool; loot
  (backpack, med kit, binoculars, cans, canteen, ammo, tins); ~11 guns. docks_buildings_hi3d.glb: long dock, pavilion, boathouse,
  lamp posts, rowboat, short dock. build_parts_hi3d.glb: log piles, logs, log wall, crates, floor pieces, 5 stairs, landing, 8 roof
  panels, 8 fences/gates + post. characters_hi3d.glb: 10 hiker avatars (A-pose, unrigged). drones_hi3d.glb: filed for later.
- Owner's plan: wood/log parts replace the cabin building, stairs to reach higher, fences as barriers; furniture in empty cabins and
  buildings with random loot (meds, med kits, backpacks, food, weapons, wood); furniture also placeable in the player's own cabin builds.

## Guns in hand, aiming + shooting, weapons Inventory (Dec 16 b, style-lab, tested on the ocean Look Lab only)
- `window.GUN` (after LOOT): the 11 cabinkit guns. SPEC per gun: calibre (rifle / pistol / shell), magazine, fire interval, reload time,
  aim fov (scoped rifle 9, rifles 24-26, pistols ~30, shotgun 30 with 8 pellets). Saved in st: g_<gun> (owned), gm_<gun> (in the mag),
  am_rifle / am_pistol / am_shell, gs1..gs3 (quick slots, auto-filled), gEq. Old st.ammo converts half rifle / half pistol.
  Ammo loot: ammo_box = 10 rifle + 12 pistol, ammo_tins = 6 shells + 6 pistol. Found guns come loaded.
- Hands: 1-3 draw the slot's gun (again = put away), 0 or H put away (H only while a gun is out; otherwise Help), R reloads while a gun
  is out (otherwise camera turn). The selected gun rides on the back / right hip; draw and holster blend it between holster and hands
  (0.5 s) with 2-bone arm IK on the Hi3D rig (GUN.post, after upd3D). Rifles two-handed (butt in the right shoulder, left hand on the
  fore-end), pistols one-handed. The paper hiker is ~1.4 m (head bone 1.09 m), so guns scale by head height / 1.5 (~0.73).
- Aim: hold right mouse (touch: Aim toggle): GUN.cam blends to an over-the-right-shoulder camera, fov zooms (GUN.fov, in the owl-cam fov
  line), drag turns (camAdj -> GUN.look, slower when zoomed), the hiker faces the aim, walks at 45%, lens focus follows the aim and blur
  drops. Crosshair #gunX; scoped rifle: #gunScope ring. Fire: left click while aiming (touch: Fire; hip fire on touch). Shot = ray march
  from the camera (terrain, water, colliders, WORLDM solids), tracer from the muzzle, puffs (dust / wood / splash), flash sprite,
  synthesized bang through SND (+reverb), recoil kick (gun back, camera pitch up + small yaw). Empty = click + hint.
- Wildlife: GUN.shotT/sx/sz (3 s): small-map herd flees then leaves (HS.shot), small-map wolves flee; WORLD: a threat in wildWorld's list
  (80 m) and the wolf pack leaves. No killing.
- UI: quick-select bar #gunBar (small column lower left since Dec 16 g, away from prompts; touch: left at 38%; thumbnails rendered once from the kit, mag/spare), Inventory "Weapons" section (Equip /
  Put away, slot 1-3 buttons, ammo per calibre). Touch: #gFireBtn #gAimBtn #gRelBtn (body.gunOut).
- Gun table (table_lantern: scoped rifle, hunting rifle, pistol, box of ammo) near the start on the ocean Look Lab and on the main WORLD maps
  (meadow + alpine; on WORLD each item is taken once, ids gt:0-3 in PROPS.taken). Remove the WORLD one before release if guns should only be loot.
- Aim camera: 2.55 m behind / 0.66 m right of the head (scope: 1.5 m / 0.4 m); aim fov per gun (SPEC.fov). Twitch fix: G.k only eases when
  it differs from its target; IK restores the arm bones the rig didn't reset (G.qs), so it never stacks.

## Indoors + aim from the mouse (Dec 16 c)
- IND (before GUN): indoorTick each frame; IND.in = inside a WORLD building (PROPS.bld b.isIn) or a roofed log cabin (CABINKIT.isSheltered),
  not in the car/canoe. IND.k eases 0..1: fog density -85%, fog start +30 m, weather fog/mist and rain/snow particles fade out. Indoors counts as
  shelter (winter/storm warmth loss off), warmth +2.5/s, energy +0.35/s while still. Hunger/health untouched. Tested: alpine cabin, fog 0.065 -> 0.019.
- Right-click (first press): GUN aimAt turns the shoulder camera and pitch so the aim lands on what the mouse pointed at (ray march from the cursor).

## Wolf hunting (Dec 16 d)
- GUN.hitWolf in fire(): before the terrain hit, each shot (or shotgun pellet) checks visible wolves (not the pet). The ray is walked into the
  wolf; the first part it enters is the zone: head sphere (1 shot kills), body capsule (3 hits; a pellet = 0.35), legs (w.limp: amove speed x0.55).
  Wounded wolves flee 8 s. Blood puff at the hit. Kill: the wolf leaves play (dead, role 'dead', out of WILD.pack) and a copy of its model tips
  onto its side over 0.55 s (scripted fall, not physics). "Skin the wolf": +1 fur, +2 bones, +2 raw meat (new LOOT rows fur/bone/meat, no use yet).
- Next: deer the same way (hide + meat), cooking meat on a fire (cooked = 2 days of energy), then the blue beanie hiker from characters_hi3d.

## Drone (Dec 16 e), after the "Alpenglow" prototype
- window.DRONE (after GUN). Start kit: st.drone/droneRC/dronePad = 1 (given on first frame if missing, old saves too). Inventory "Drone":
  Set down (pad 1.6 m ahead, drone on it), Fly, Pack up. At the pad: "Fly the drone (n%)", "Pack up the drone"; a landed/downed drone
  away from the pad: "Pick up..." (back onto the pad); while it hovers on its own: "Take the controller".
- Flight (prototype physics): stick target velocity (14 m/s, Ctrl = slow 6), Space/Shift +-6 m/s, Q/E or <- -> yaw 1.65 rad/s, velocity eases
  to the target (4.2, braking 6) = GPS hover; tilt follows local velocity; hover bob; wind wander (stronger with W.I). Gimbal camera
  (YXZ, horizon locked, -90..+15, arrows / vertical drag), zoom 1-4x (Z/X, wheel; fov 60/zoom), V chase view, C photo -> PDB album
  (meta.drone alt/zoom/gimbal), H Return to Home (climb to 12 m over the highest ground on the way, fly to the pad, descend, land, hand back),
  Esc/F back to the hiker (it keeps hovering). The hiker stands still holding the controller (GUN.ik on both arms).
- Battery 100%: -0.42%/s in the air (x more at storms/altitude >80 m), auto RTH at 10%, falls at 0 (tumbles, crash), +1.2%/s when landed.
  Signal: weak > 250 m, lost > 400 m -> auto RTH. Buzz sound (two detuned saws, pitch with speed). HUD #drHud (alt, dist, speed, battery,
  gimbal, zoom, warnings, key hints), frame lines in camera view. Touch: move stick flies, buttons up/down/Home/Photo/View/Exit, drag yaw/tilt.
- Model built in code (paper look); swap for the baked drones_hi3d drone later (drones.blend is in sheets_dec16). Not done yet from the
  handoff: landmark pinning from photos, battery items / van-solar charging, pick-up-from-table step (kit starts in the Inventory instead).
- Drone far view (dk = DRONE.dk, eased): camera near 0.3 / far 1600 (alpine; 1000 elsewhere) while flying, restored after; WORLD culling
  centred on the drone with radius 340 m (touch 230; alpine), fog density -82%, fog starts 30 m out, mist -60%, tilt-shift off, DOF blur x0.15.
- Dock Inventory was blank: `body:not(.menuOpen) .panel{display:none!important}` beat `#dkBody .panel{display:block}` -> now !important.
  Inventory lists every LOOT row (0 = dimmed, no use button), and Weapons always shows (ammo per calibre, "No guns yet" hint).

## Drone kit baked + set-down animation + icon Inventory (Dec 16 f)
- models/dronekit.* (drone 2600 tris, controller 1400, landing_pad 700; 512 px bakes, KIT_AO=0.4, KIT_SIZE=2048). Pipeline: tools/cfg/drones_dec16.json
  (groups: 0 controller, 1 case, 2 quadcopter, 3 batteries, 4 tool board, 5 charger, 6 gimbal, 7 solar, 8 pad, 9 spare props) ->
  tools/hi3d_split.py -> props2_bl.py in drones.blend (sheets_dec16; run lo/bake/far inside bpy.context.temp_override(window, VIEW_3D area),
  the MCP context has no area) -> blender_kit_pack.py. Drone nose (gimbal end) is 13.9 deg off +z in the bake: mesh turned -0.243.
  Loaded at start (kitGet) and swapped in for the code-built stand-ins; no spinning props (blades are part of the mesh).
- Set down = 2.2 s animation (DRONE.D.anim): bend at the waist (spine/chest/neck), right-arm IK to the ground, pad appears at 40%, the drone
  rides in the right hand and is put on the pad at 72%, stand up. The hiker can't walk during it. Fly holds the controller (both-arm IK).
- Inventory sections are icon tiles (.invGrid/.invT via LOOT.tile): Supplies (tap to use), Weapons (gun thumbnails, mag, tap = equip/put away;
  ammo tiles), Drone (Set down / Fly / Pack up). The carry/van/crate table stays a table (it has the transfer buttons).

## Controllers + rebinding (Dec 16 g)
- PADB (just before `const keys=`, so its capture keydown/keyup listener runs first). Nothing native changed: bindings send the game's
  own key codes as synthetic KeyboardEvents (like the help sheet's buttons), marked in a WeakSet so they pass through.
- Keyboard: B.kb {nativeCode: physicalCode}. Physical -> native is re-sent; a native key whose action moved away is swallowed unless
  another action is bound to it. Mouse aim/fire not rebindable.
- Controller (Gamepad API, first connected pad, standard mapping, radial deadzone 0.18): left stick -> joy (walk/canoe/drone), right
  stick -> camAdj (camera, gun aim, drone yaw/gimbal, 170/95 deg/s). Foot layer defaults: A E (use), B Esc, X R (reload/turn), Y I
  (inventory), LB − (zoom out), RB = (zoom in), smooth while held; D-pad down F (hands/axe <-> pole); Menu opens the dock; B steps back out of menus [Dec 17 h], View G (build), Menu M, R3 X (sit), D-pad up/left/right = gun slots 2/1/3, down = put away,
  L3 sprint latch, LT aim / RT fire while a gun is out (rumble on shots). Drone layer: RT Space up, LT Shift down, A C photo, B Esc,
  X H home, Y V view, LB X zoom out, RB Z zoom in, D-pad up/down gimbal, left/right Q/E turn. Menus open: d-pad / left stick move focus
  between buttons (spatial), A clicks, B Esc, Y I. Saved localStorage 'plw-binds'. UI: side menu -> Controls (DKC.keys), click a cell, press.
- Tested headless with a fake pad: stick walks and turns the camera, Y opens the Inventory; J bound to Use sends E and plain E is swallowed.

## Alpine map x2 (Dec 16 h)
- WXK (next to ALP; ?wk=1 = old size): world half-size WS 100 -> 200, height grid GE 128 -> 256 (GRES 0.5 kept), coast RSQ 94 -> 188
  (wiggles/headlands/dips x2, same shape), edge peak wall smooth(84,98) -> x2, facet grid offset -WS, ground mesh SEG x1.7, coast band ring
  r 104 -> 208, sea culling x2/x1.4, map image E 126 -> 252 (N 300), camera bounds +-256, leaving-wolf bounds x2. Today's map stays in the
  middle (spawn, ring road, gorges, buildings); the ridged noise ranges simply carry on outward. Area scatter x4 (rocks), undergrowth x3.5
  (touch x2.5), coast scatter x2 (perimeter). Trees fill the whole grid as before (x4 count). Careful: `WK` is a local walkable grid.
- Drone fog now starts 30 m + 0.85 x altitude out, so the ground under a high drone stays clear and only the distance hazes.
- Load is heavier (headless ~90 s vs ~35 s before). Not tuned yet: where buildings / loot / wildlife camps sit (still the middle), phone frame rate.
- Outer land filled (middle unchanged): after the middle buildings, 12 more (cabins + outhouses, shacks, lookouts, water/radio tower,
  windmill) one per sector of a ring 100-170 m out (flattest of 160 tries); fit() edge limit 84 -> 84*WXK. The props code furnishes and
  loots every building (23 buildings, 48 loot pickups at seed 7). Deer: 6 more herds/lone deer, first spawn anywhere out to 184 m.
  Wolf pack still finds you wherever you are.
- Ocean on the x2 map (Dec 16 h): sea columns x1.6 round the longer coast, open sea out to 560 m past the shore, the sea's own fog fade
  (uFade 72/116 m) grows with drone altitude, sea culling + near-coast tweaks follow the drone. Trees: the hard cap (15000 desktop / 4500
  touch) was thinning the whole forest on 4x land; now x2.4 / x1.8. Outer land: 1 lake + 5 ponds 105-165 m out (after the middle ones;
  ?nolakes2 skips them). Drone view load: culling radius 190 m (touch 130), undergrowth 70 m, props 150 m, sea parts <= 520 m.
- Headless (SwiftShader) loses the WebGL context in the drone view of the x2 map (not on the old size, not on foot); real GPUs untested.
  Safety net: webglcontextlost -> leave the drone, saveNow(), reload once (sessionStorage guard).

## Fixes + feel (Dec 17)
- Built campfires (placeExtra): campRing is a hidden template, the copy now shows; the copy's flame tongues mirror the spawn fire's
  animated tongues each frame (extraTick), so it is a real campfire, not just coals.
- Chopping by size: hitTree sets tr.mx on the first hit: H > 7.5 m = 7 hits, < 4.5 m = 2 hits, else HITS (4). Yield: big = 15-20 logs (to
  CAP.logs), small = 3-5 sticks, else sticks by size as before; every tree +1-2 fiber (cap 60).
- Wolf death: the wolf itself is the carcass (skinned model: a clone would not follow its bones). w.dead -> poseAnimals and upd3D skip
  it; knock-back slide along the bullet (2.6 m/s, eased, ~0.5 m), roll onto the side away from the shot, limp legs/neck/head/jaw/tail
  (rig bones). Skinning no longer hides it; the carcass lasts 3 min, then a pack wolf is recycled. Coarse hit radius 0.5 -> 0.85 m
  (side head shots were missed).
- Vehicle lights: on whenever the engine runs (st.truckOn); spot 40 m, 0.46 rad, aimed 12 m ahead, intensity max(night, fog/storm 0.55, 0.18)
  x2.6. VLB: two additive back-face cones (13 m, alpha gradient bright at the lamp) at car.lights positions, opacity up to 0.14 with night
  + fog/snow. Tails: base colour -> red 0.45 with lights, full red braking (car.braking from the drive input), white reversing; HQ models
  hide the tail boxes, so they show only while lit. Follows whichever car you drive (kit cars reuse car.lights/tails).
- Furniture (Dec 17): owner's better-quality indoor pack (indoor_hi3d.glb, 13 pieces = cabinkit's furniture names) -> tools/cfg/indoor_dec17.json
  (group 2 = workbench + lantern table touching: new `yr` item option in hi3d_split.py cuts by sheet y at 0.05) -> furniture_dec17.blend
  (sheets_dec16, 1024 bakes) -> models/furnkit.* (KIT_AO 0.4). Buildings use furnkit pieces when loaded (?oldfurn = cabinkit's).
- Cabin layout = owner's floor plan (door wall +v): bed by the door, stove / food hutch / tool wall along -u, shelf + crate (chest) on the
  back wall, lantern table with 3 chairs, bear rug, small table in the back corner. Loot spots typed: food (hutch, table) = canned food,
  canteen, pills, med kit; gear (tool wall, shelf, crate, small table) = ammo, fuel, binoculars, backpack, med kit, 30% a gun; any = old mix.
- Paper trail: up to 30 supplies (touch 18) on the ring road shoulders and lake shores (ids trail:i, saved). Cars: every wreck and parked car
  can be searched once ("Search the [rusted] <car>", 1-2 finds, ids wreck:i / car:i). Outer land: up to 7 more wrecks (touch 4).
- Built fires = full campfires (Dec 17 b): the spawn fire's animation is now a factory mkFire(group) (tongues, coals, sparks, smoke; careful:
  `mkFX` is a different, later particle factory) and every built fire gets its own instance (f.fx.tick in extraTick). activeFire() = the lit
  fire nearest you (spawn or built): the fire PointLight, its fog glow (U.lp[0]) and the snow melt circle (SNOWU.uFire) follow it.

## Dec 17 b — hiker frost follows body warmth
- The hiker no longer takes the world snow cover, which used to whiten him the moment he left the fire's melt circle (the "chameleon" look). His materials get `userData.hikerSnow`, and the shader uses `SNOWU.uChill` for them instead of the melt circle.
- `chillTick`: target = 0 when he is warm (within 3.5 m of a lit fire, indoors, or in the truck); otherwise smoothstep of warmth 55→12. Frost eases in slowly (~0.035/s, about a minute to full) and clears fast (0.7/s).

## Dec 17 c — longer days, drone lights, RTH button
- CYCLE 240 → 480 s: days are twice as long.
- Drone group scaled 1.2. Nav lights: front white and green steady, rear red blinking, top double-flash strobe, each with an additive halo sprite; laid on the baked drone's bounding box. A soft PointLight under the placed drone.
- Controller: a lit screen plane plus a halo, and a PointLight (`faceL`) just above it that lights the hiker's face while he flies. All the lights stay in the scene at intensity 0 when unused, so turning them on causes no shader recompiles.
- `#drRTH`: a Return to Home pill at bottom centre on every device (it replaces the touch Home button). Tap again to cancel. H still works.

## Dec 17 d — built camp pieces pack with camp; drone takeoff
- Pack up camp (P, the dock button, or the main tent) now also packs every built campfire, tent and piece of furniture (including log piles) within 30 m. Fences, gates and posts stay put, and so does anything inside a cabin. P also works next to a built fire or tent when the main camp is already packed.
- Packed pieces sit in `CAMP.extra` (saved as S_.campX) and show as tiles in the inventory under Camp; tapping a tile puts that piece down in front of you. Pitching camp sets them back up around the new fire at their old offsets, nudged onto clear ground.
- `PLACE.place(k,free)` places without spending sticks; `PLACE.putAt` and `PLACE.remove` are exported.
- Drone: no landing pad (the drone sits on the ground; D.pad is still the home point). Scale 1.5. Speed 60% lower (5.6 / 2.4 m/s, climb 2.4, RTH ≤6).
- Takeoff (`D.toff`, 3.2 s): an over-the-shoulder view of the drone climbing slowly to about 2.5 m, then the drone camera and HUD take over.
- Controller face light: 1.8 intensity over 1.1 m. Glow under the drone lowered to 0.45–0.55.

## Dec 17 e — character picker (Look Lab)
- models/char0-9.json: the 10 Hi3D hikers, split from characters_hi3d.glb, centred on the head, scaled to 1.70 m, arms lifted 42 deg to the T-pose, floor props trimmed. One file per character, about 2.5 MB each, loaded only when picked.
- Lab panel "Character": setChar(i) reskins HIKER3D with KIT.reskin (auto weights) and hides the original mesh; the choice is saved in plw-char. Untested in a browser: check that the arms bend and the textures look right.
- Drone ground glow removed; controller face light is night-only and soft.
- Fix: reskin now runs with the rig root detached from player.g. autoSkin reads bone world positions, so at the player's map position every vertex was weighted to the pelvis or one arm. Checked headless: weights spread over all 17 bones, idle pose correct.

## Dec 17 f — the lumberjack is the default player
- models/hiker2.json: the owner's Hi3D lumberjack (T-pose), scaled to 1.70 m, decimated to 26k tris in Blender, texture 2048 JPEG. He loads through setChar(10) (KIT.reskin, textured), which is the default unless plw-char is saved or ?oldhiker is in the URL.
- Why the old hiker looked poor: buildModelChar converts any model to flat paper-craft palette colours per face and drops the texture, so faces lose their eyes and fine detail.
- Gun hold for Hi3D bodies: guns scale 1.6x (pistols) or 1.25x (long guns) when a Hi3D character is worn; the pistol aim reaches 0.99 of arm length (was 0.92) so the arm straightens. Hands have no finger bones, so the grip is an open hand under the gun.

## Dec 17 g — player lighting, pistol stance, cursor crosshair
- Character skins now use MeshLambertMaterial (the world's lighting model) with a LinearEncoding map. GLTFLoader marks maps sRGB, but the renderer output is linear, so the player rendered dark.
- Picker choice is saved under plw-char2 (the old plw-char held a -1 from tapping "Hiker", which kept the old model).
- Aimed pistol: two-handed stance near the centre line; the left hand IKs to the grip.
- With a mouse, #gunX follows the cursor and shots ray through the cursor (not on scoped rifles, gamepad or touch).

## Dec 17 h — playability pass (alpine)
- Controls card: shown once ~0.9 s after the first Start (localStorage `plw-ctrlhint`); keyboard / touch / controller wording, keys follow rebinds (PADB.B.kb). `CTRLHINT.show()` reopens it.
- Controls are findable: Menu → Settings → "Controls · keyboard & controller" opens the bindings panel (dock `keys`, now the signpost icon, no longer Actions' compass).
- Controller in menus: PADB `ovl()` picks the open overlay (help/intro, dock panel, game menu, then the controls card) and the d-pad / left stick move focus inside it; A presses (or focuses the first button); a gold ring (`body.padNav :focus`) shows the focus until the mouse moves.
- The Look Lab opens on Alpine by default (setting now `plw-lab-map2`; shot.py default LABMAP alpine). Headless lab load ~60 s to playable; ~55 MB of models/textures fetched in parallel.
- Models are binary now: `python3 tools/to_glb.py models/<name>.json` turns a glTF .json (data-URI buffer) into .glb, then add the name to `MGLB` (index.html, by hqLoad) and delete the .json. 76 MB -> 57 MB, same geometry and textures. fallsim.json / treeimp_meta.json are not glTF and stay.
  The claude.ai artifact can't serve .glb, so mLoad falls back to models/<name>.json; the Look Lab artifact keeps the .json copies (re-export with tools/to_glb.py's inverse, or publish the old .json, when a model changes).
- Very far trees (WTREES xfar): one merged InstancedMesh per geometry+material (`xbig`, exported as WTREES.xfar; per-chunk data meshes in WTREES.xchunks, not drawn). vis() writes a chunk's slice (xput) when it enters/leaves the far band. Alpine frame: 10,075 -> 3,117 draw calls (drone-height view 4,524 -> 871), same picture.
- Headlights: truckLight was re-parented to the scene at the map centre, so it never lit the road. Now placed each frame from car.g / car.lights. SpotLight penumbra 1, angle 0.58, 70 m, decay 1.25, aimed 20 m out. VLB haze cones 26 m x 3.6 m with a view-angle fade (ShaderMaterial, uOp) so their edges never look hard.
- WHEELS.cut fits each hub to the tyre's bottom arc (24-slice outer silhouette, least squares); the van's guessed hub was 13 cm high with r 0.50 vs real 0.37, so the cut took part of the wheel arch and spun off-centre. Checked offline on van.glb (fit error ~2 mm); not yet watched in a browser.
- Cars: carStep() in driveTick: the leading wheels compare the ground 0.45 m ahead with the ground under them; a rise over 0.5 m blocks like a wall (bump: shake + small hop, bounce back). Glance-off tries respect it too.
- Indoor light: one warm PointLight (9 m) moves to the lantern/stove of the furnished building you're in or within 12 m of; brighter at night (window.NIGHTK from visuals). Loot glow: one additive Points object over PROPS.loot (centred on each item, within 30 m, taken ones drop out), pulsing. PROPS.glowTick runs from indoorTick.
- Interact prompt: 16.5 px (15.5 on phones, wraps), bigger key cap; stickiness (visuals._pb) keeps the current target unless another is 0.45 m closer, so two things in range don't flicker.
- Pad in menus: right stick (and left stick past halfway) scrolls the open panel / menu body.
- Pad in menus: any pointer-cursor element in the open menu (e.g. Build pieces) gets tabindex -1 so the d-pad reaches it and A clicks it.
- Pad: the Build menu (#bm) counts as a menu (d-pad/stick move, A builds, B closes); first focus skips close (×) buttons.
- iPad/iPhone sound: audio only unlocks on a touch/click, never a gamepad press. First pad press with SND.ctx missing or not running shows 'Tap the screen once to turn the sound on.' (once).
- Mini status (MINI, #miniSt): always-on see-through Food / Warmth / Energy bars at left 64 px, top 14 px (beside the menu button); red when under 25; hidden in menus and before play. Updated from hud().
- Pack camp: the dock Actions 'Pack camp' tile packs when the tent or fire is within 12 m (it used to fake a P press, which needed 3.5 m from the tent and failed silently); otherwise a toast says how far camp is or that it's already packed. P key: 6 m from tent or fire; touch Actions 'Pack up camp': 12 m.
- Pad fixes (Dec 17 late): the side icon row (#dock) counts as a menu only after the Menu button opens it (S.dockNav). It is always open on big screens, so counting it before blocked the stick everywhere (likely the iPad "controller does nothing"). The controls card no longer blocks the pad; A or B closes it.
- Camp placement: starting it closes the dock, so the stick walks the ghost. LB / RB step the size while placing (Snug / Cozy / Normal / Roomy; Snug = tent 1.7 m from fire, logs 1.1 m). A pitches, B cancels. Camp can go anywhere except with the tent or fire in water (slope and wet ground are fine). Size key now plCampSize2.
- Mini status: no backdrop-filter (iPad Safari crashed loading 13381f7; blur over the WebGL canvas is a suspect for memory).
- Tree drops (Dec 18): every non-big tree 10-25 sticks by height (2 m to 7.5 m), every tree 5-10 fiber; big trees (>7.5 m) still 15-20 logs. Fiber cap 150.
- Pad Start (Menu): toggles the icon menu; pressing it again closes the icon row and any panel opened from it.
- Building on a pad: while CABINKIT is busy, kitMouse = a fixed aim point (NDC 0,-0.1) and a crosshair (#padX, body.padBuild) shows there; look with the right stick to aim pieces, door / window cuts and plank picks; A places.
- Indoors (Dec 18): weather no longer switches off. Rain/snow particles keep falling outside with a 6.5 m dry hole round the player (uHole in the particle shader) while IND.k>0.5; fog/mist only ease a little indoors (density -35 %, start +7 m, mist -45 %) so a storm still shows outside.
- Grass cards (Dec 18): only the two meadow clumps (atlas cells 0/1); the tall seed-head clumps (2/3) read as piles of twigs from the high camera. 45 % denser on full-quality devices (0.55 -> 0.8). Tried a low leaning third card: streaky, reverted. Forest-floor ground tile: moss instead of litter (?twigs = old).
- Pad building: the right stick moves the build cursor (S.aimV, clamped to the screen; #padX follows) instead of turning the camera, so pieces can be placed while standing still. Cursor resets to centre when building ends.
- Indoors: dry bubble 2.6 m (6.5 hid the snow across most of the screen next to a player-built cabin, per the Dec 18 video); indoor fog only -15 %, mist -20 %.
- NEW grass art (Dec 18): models/grass_cards.png re-rendered in Blender 5.3 on the Mac (scene 'GrassGen', not saved): four dense tall meadow clumps, 150-200 tapered curved blades each, emission grey by height, ortho side view, 4 x 512 px. All four cells used. Each tuft = 3 cards 60 deg apart leaning 28 deg outward (alternating), so the high camera sees grass faces. Old atlas is in git history (before 1c92ad7 era).
- Water (Dec 18): foam stretched along the current and softened (mip-biased, wider threshold; was round crisp cells). Depth + soft banks: mid-channel tinted deeper teal, edges (|vC|>0.55) fade to 38 % so the bed shows and the water melts into the shore; waterMat transparent (?hardwater: opaque).
- Cinematic pass (Dec 18): DEF tilt 0.98->0.6, focusRange 0.15, bokeh 1.2, split 0.45, vignette 0.42, saturation 0.9, contrast 1.16 (plw-lens2 migrates saved lens). Autumn Facets posterize 7->14 (7 banded gradients into blocks). Night: moon 0xaac0e6, skyNight 0x5c6d9c, grNight 0x30343f (was lavender/purple), night hemi 0.5.
- Ghost placement (Dec 18): PLACE.place(k) now starts a see-through preview (green ok / red not) at the aim point (mouse or pad crosshair, max 7 m; in front of you otherwise), rotation snapped to 45 deg; fences still snap to free ends. R/X turns 45, E/A/click places, Esc/B cancels. PLACE.placeAt(k,free,{x,z,rot,test}) is the old instant place. Packed pieces from the inventory use the same ghost. Build menu Actions: 'Take down nearest fence / furniture (sticks back)'.
- NEXT (Dec 18, open): the player-built cabin's Auto roof on four Short walls comes out crossed: gable logs stick out sideways and the panels don't close (user screenshot, camp cabin). The roof comes from CABINKIT cabin detection -> c.slots (gable / ridge / panel) used by autoRoof() (~line 4504); suspect ridge/gable orientation chosen from the wrong axis for 2.4 m square cabins. Repro: Quick build 4 x Short wall as a square, then Auto roof. Also wanted: a Blender-made cabin look for map cabins, Blender top-down grass already done; cliff/coast ground cover.
- Grass height (Dec 18): cards 1.3*0.5 tall (were 0.88, waist-deep on the hiker), lean 0.75x; hiker push radius 1.25 m, strength 1.0-1.4 (was 0.75 / 0.75-1.25).
- Pad: hold Y 0.6 s (real clock) = take apart (nearest placed fence/furniture within 2.6 m, else top cabin piece + collect piles; refunds sticks); tap Y = inventory. Hint 'Hold Y to take apart' shows near anything you built. Trees (Dec 18 late): 50-150 sticks by height (avg ~100), big trees 26-33 logs.
- Map (Dec 18): lab Map switcher button off screen (?mapbtn). Game map (compass click) opens only while the drone flies (?fullmap: always, no fog). FOW: 96x96 reveal grid saved per map+seed (plw-fow-<map>-<seed>); walking reveals 9 m, a pin 25 m, a pitched camp 30 m, the flying drone 38 m + altitude. Dead drone: red needle on the compass (#cmpDrone) points to where it fell. DRONE.st exposes the drone state.
- Pad (Dec 18 late): while building/placing/camp-placing, menuOpen() is always false and clears S.dockNav (opening Build via Start left the icon row as the 'menu', freezing the hiker and eating A). The icon row counts as a menu only while focus is inside it.
- Building pad (Dec 18 late): D-pad turns the piece while placing (PLACE ghost +/-45 deg; cabin kit via R). Take apart targets what you face: PLACE.takeNearest(true) = item within 1.8 m of a point 1 m ahead; CABINKIT.takeApart() takes the top free log of the wall nearest 1 m ahead (no wall hopping; a cabin with roof pieces still loses roof first). Holding Y repeats every 0.32 s after the first 0.6 s.
- Cabin snapping (Dec 18): CFG.magnet 0.35 -> 1.6; within 3 m of existing logs the chosen spot is always a joining candidate (course on top or a corner/end of an existing wall), never a stray new wall. Trees were already cleared per log (opts.clear) and per quick-build outline; connected walls share one base height on slopes (BASE).
- Grass skips the inside of closed player cabins (footprint + 0.3 m).
- Pad start (Dec 18): any controller button starts / skips the Riftwood studio intro (own rAF gamepad poll); on the title screen a first A press clicks Start directly.
- Glow nights (Dec 18): the plankton fizz sound is full on the sea, 12-20 % in inland water (stream, pond, lake: water level > sea + 0.5). Inland water gets a faint blue glow where you stir it (WU.uBio ring of 6 points + WU.uBioK = 0.55 x the night's glow), fading in ~1-2 s.
- Cabin corners (Dec 18): wall-log candidates now include corner spots (a perpendicular wall's end becomes this log's line; it starts/ends on that wall's line). Near a wall's end (0.9 m) the wall no longer locks the direction, so the chosen direction (R / D-pad) makes a corner instead of extending. Untested headless (target() is internal).
- Watcher footsteps (Dec 18): wStep() plays a 0.3 s slice of the player's own steps_forest / steps_snow recording (snow when st.snow > 0.45), HRTF-placed at the Watcher, slight pitch variation; replaces the synthetic noise ticks (wRustle) for walking/dashing Watchers and the ship Watcher. Freeze/flee twig snaps still use wRustle.
- Placement previews (Dec 18): cabin, furniture/fence and camp ghosts are bright mint (fits) / red (not), pulsing, fog:false, toneMapped:false, depthTest off and depthWrite on (so the screen fog thins over them). Plus #ghostMark: a glowing ring + arrow drawn in the page over the active ghost (PLACE.ghostPos, CABINKIT.ghostPos, camp fire spot), visible in whiteouts and glare.

## NEXT SESSION: guided cabin builder (user's spec, Dec 18 4:33 am)
Problems seen with a controller: logs snap but not into a cabin; walls stop at 5 courses and won't go higher (needs 8-9 to close); a new side doesn't snap at 90 deg to the previous wall; free placement = chaos.
Plan (replace free-form log placement as the default; keep free mode behind a toggle):
1. Blueprint: picking "Cabin" shows one ghost outline of the whole footprint (sizes: 2.4x2.4, 3.6x2.4, 4.8x3.6; D-pad turns 90 deg, snaps to grid / to an existing cabin's wall to make a second room). A / E / click confirms the footprint. Clears trees inside + 1 m. Levels on slopes: one base height + a log foundation course under the downhill side.
2. Sequenced build: every press of A / E / click adds the NEXT log of the plan: course by course, side 1 -> 2 -> 3 -> 4 at 90 deg corners (interlocked), up to CFG.wallCourses (9). Mashing the button builds the whole cabin in order. Sticks spent per log; stops with a message if out.
3. Then roof: the next presses lay gables, ridge and panels in order (fix autoRoof slot orientation for small squares first: crossed gables bug above).
4. Then openings: Cut door / Cut window aim at a wall section (crosshair), snapping to log courses; Door / Shutter pieces fill them later.
5. More rooms: a new blueprint that shares a wall with an existing cabin (snaps to it). Levels: floor planks on a finished level + Stairs (exists) start the next level's blueprint on top.
6. Take apart (hold Y) removes in reverse plan order.
Repro of current issues: Quick build or free logs on Alpine with a pad; see screenshots Dec 18 4:03 (walls only extend, no corners).
- DONE (Dec 18): guided cabin builder. Quick build Cabin / Wall now sets a blueprint (guideStart) instead of dropping all logs: every E / A near it (within reach + 5 m) lays the next log via guideStep(): course by course, sides in order round the outline (corners interlock), sticks paid per log; then one press = autoRoof. A wall fully covered by an existing cabin wall is shared (new room) and skipped. Pad hint: "Press A: next log · Hold Y: take apart". ?instantcabin = old one-shot. Tested: 2.4 x 2.4 cabin = 36 logs + 12 roof pieces, roof correct (render). Blueprint is not saved across reloads (free placing still works). Upper-level blueprints, sequenced roof pieces and the door step are not done.
- Dec 18 pm: take-apart is a mode (Build menu -> 'Take apart mode'; window.PADB_dism): only then hold Y removes what you face and the hint shows; B or Start ends it. Cutting a doorway auto-hangs a door (12 sticks if you have them); E opens it. Open: user sees gable/ridge logs above the roof on an incline cabin with a wall running past a corner (screenshot 3:59 pm); not reproduced on a clean guided 2.4 cabin on flat ground.
- Guided build fixes (Dec 18 pm, from video): kit interact() lays the next blueprint log first (a click/E used to pick the just-placed log back up). Holding A (pad, after 0.35 s) or E (key repeat) keeps building at ~8 logs/s.

## Dec 18 — one Build menu, real furniture, working stove, bigger quick cabins
- Build menu (G / dock Build / old Build panel button) is now ONE icon menu (#bm): Pieces, Quick build, Furniture (15 incl. bear rug + log seat), Fences & gates (7), Roof look, Actions. toggleBP() opens #bm.
- Placed furniture uses models/furnkit (full textured kit, ?oldfurn = cabinkit); furniture materials are noSnow (snow coat was turning them into white blocks).
- STOVE module (before PLACE): wood stove / iron range take sticks like a campfire (cap FIRE_CAP), burn 3.5x longer, glow + PointLight, count for activeFire() within 6 m (warmth) and netLitOther (wolves). Fuel is not saved yet (starts cold after reload).
- Quick build sizes: Small cabin 4.8×3.6, Cabin 6.0×4.8. Doorway cut 0.9 → 1.15 m wide (player snagging).

## Dec 18 b — player release
- Players (no DEV, no #hash) now start on #alpine (All Mountain Terrain) with the Autumn look; no lab panels; friendlier first toast. New intro video audio/intro.mp4 (user supplied, 10 s 720p).
- ?play in the URL forces dev mode off (see the friend build on a dev browser).

## Dec 19 — tree swap + lush banks
- Autumn crowns swapped to bare grey-green as you walked: leaf cards (fluff) only drew <0.8*nearR (touch ~16 m). New WTREES.fluffR 60 touch / 90 desktop (?shortfluff = old).
- Grass: banks within ~2.3 m of water (rivers, ponds, gorges) grow full and 1.35x taller, allowed past the cliff-lip rule (?barebanks = old). Algae/moss on rocks not done yet.
- Dec 19 b: seams hidden: full tall grass at river/gorge banks (rivers only via WORLD_.riverAt, ponds untouched), wall feet, cliff lips, around rocks/cabins (skirt). ?barebanks = old.
- Intro: muted autoplay fallback, blank poster (Android WebView grey play icon), skip after 4 s if it cannot play.
- Dec 19 c: intro re-encoded (H.264 Main, faststart, 1.1 MB) for Android WebView (black screen in APK); intro ends if no frames after 3 s. Lush grass slope cap 1.3 -> 0.9 (smears on gorge walls). Terrain moss (groundCol wrap, ?nomoss) added but not visible in test renders yet: gorge walls likely coloured elsewhere.
- Dec 19 d: APK intro black after first launch (sound played): video now loaded as a blob and drawn to a 2D canvas each frame.
- Dec 19 e: new intro video (user, re-encoded Main/faststart), fills the screen centred (cover).
- Dec 19 f: intro moved to its own light page intro.html (plays, then location.replace(index.html?nointro)). APK: www/index.html = intro, www/game.html = game. Friend link = intro.html.
- Dec 19 g: intro ends at 8 s (before fade) on audio/intro_end.jpg; that frame is the title-menu background for players (TITLEBG=!DEV&&!LAB, early <head> style on ?nointro). Game renders ~4 fps behind the title menu; Start fires on pointerdown.
- Dec 19 h: sticks unlimited (MAXS/CAP 1e9). Passing out (ko) keeps 20 sticks, the rest drop as one pile where you fell (dropStick). ko now active for players on the main map (was off on ALP; still off with DEV / Look Lab).
- Dec 19 i: cabin doors/windows: Use toggles the nearest hung door/window (2 m) BEFORE the blueprint step (it said "not enough sticks for the roof"); CABINKIT.door()/doorNear(); prompt "Open/Close the door" (inter) and pad hint.
- Dec 19 j: title menu layout: .introHead (title, dev login) / .introScroll (guide + options, masked fades) / .introFoot (Start), glass over intro frame, z-index above HUD. Start shows "Heading out…" + spinner at touch; game behind title draws every 1.5 s.
- Dec 19 k: stats rebalanced to the 8-min day (?oldstats = old): hunger 0.1/0.2/0.32 per s; warmth loss capped 0.42/s (coldest winter night ~half a day), wading in cold water -1.3/s tracked in st.wetLoss and returned at 0.9/s once out; energy walk 0.2, run 0.4, still +0.2, sit +0.5, lie +1.4 (+0.15 by fire).
- Save slots A/B/C (plw-slot; A = old key), in title menu (top of scroll) and game menu; New game wipes the current slot, fresh Day 1 clear morning (sessionStorage plw-fresh).
- Dec 19 l: building on uneven ground: kit blocked() now only water, cliff drop >1.3 m per 0.6 m, map edge, fire/tent(set)/car under a wall, with a specific message (?oldbuildblock = old). Furniture/fence: slopes OK, only drops >1.1 m. Touch: cabin/wall outline sits in front of the hiker (was the drifting aim point -> "Too far away").
- Dec 19 m: title menu markup is static (introHead/introScroll/introFoot in HTML, CSS in <head>), so the old menu no longer flashes before the new one; panel compact (460 px wide, max 64vh) and low on the screen.
- Dec 19 n: logs unlimited (CAP.logs 1e9); backpack loot no longer lowers caps; inventory "Split 1 log -> 5 sticks" (x10, All); passing out turns logs into sticks before keeping 20.
- Dec 19 o: edge snap in planTarget: an outline within 2.2 m of a built wall (same axis, overlapping span) moves flush onto it and slides so a corner lines up (kept inside the old wall) -> shared wall, "joins your cabin" (?noedgesnap). Note: headless only, after a cabin is finished and the hiker stands inside it, three throws "i.toArray is not a function" every frame (also on 126e054); not seen on devices.
- Dec 19 p: title background is an <img id=introBg> (brightness 1.35) inside #intro instead of a CSS background (Fold APK showed black); menu wider/shorter (780 px, 54vh, header in one row), short-screen rules keep Start visible.
- Dec 19 q: the title menu now lives on intro.html (light page: slots, new game, guide, Start; Dev button opens the old menu). Start -> game ?nointro&autostart: loading label over the intro frame, startBtn clicked on window load. Pad: A/Start starts, stick/D-pad scrolls; Enter starts.
- Dec 19 r: blueprint (BQ) saved with the cabin kit and restored; prompt "Keep building · N logs left" / "Build the roof" near it (bqLeft/bqPos).
- Joined cabins: analyze() splits a connected build whose outer outline is not closed into its smallest fully walled rooms (fillCab/splitRooms), each roofed separately; test: 6.0x4.8 + 3.6x3.6 L keeps its 29 roof pieces and autoRoof adds the new room (48). ?nosplitrooms = old.
- Dec 19 s: drone camera keeps a little depth (tilt 1-0.55*dk, CoC x0.4, focus = height above ground x1.25). Downed drone: map opens (no drone needed), 30 m fog revealed at the crash, pulsing red "Drone" marker; compass needle as before.
- Dec 19 t: joins in every direction: a new side partly along an old wall is allowed (wl.partial) and the blueprint only lays logs in the gaps. CABINKIT.openWall(): Build menu "Open the wall between rooms" cuts an opening of kind "open" over the shared span (top log kept), wood back to pack, roofs stay (openings count as wall). Test: 3.3 m opening, 48 roof pieces kept.
- Dec 19 u: loading screen cycles phrases every 2.4 s (CSS keyframes on #intro::after, works while the game script is busy): Loading the trail, Hunting for supplies, Setting up camp, Waiting on weather, Preparing line on the fishing pole, Getting out of bed, Putting on socks.
- Dec 19 v: new intro video (user), cropped 1120x630+8+45 -> 1280x720 to cut the corner logo; intro_end.jpg re-taken at 8.0 s.
- Dec 19 w: Fold front screen: APK theme gets windowLayoutInDisplayCutoutMode=shortEdges (workflow step), game viewport viewport-fit=cover, so intro/menu/game fill past the selfie-camera cutout.
- Dec 19 x: BUG from 19 l: building used LIM (18 m, the old camp map) as the map edge, so cabins/furniture were refused anywhere >18 m from centre on the mountain map ("runs off the edge"). Now WORLD_.WS-2. Cliff rule only refuses a drop under a wall (rising ground OK). Invalid Place shows the reason as a toast.
- Dec 19 y: cabins: no slope/cliff rule at all (only water, map edge, fire/tent/car); furniture slope test uses bare ground (WORLD_.gridH). Test: 6/6 spots at gorge-wall feet OK.
- LOWFOG module (low patchy ground fog + Low fog test panel in Look Lab/dev): WIP, puffs do not render yet in headless test.
- Dec 19 z: LOWFOG renders (own soft falloff; the spray atlas read empty), opacity raised. Not yet visually tuned: use the Low fog panel (Look Lab / dev).
- Dec 20: NEW KITS from the user's Hi3D sheets: models/bridgekit.glb (12 bridges, ~10-12k tris each, shared 1024 texture, normals) and models/campkit.glb (8 camp pieces, 6k tris each), icons in models/icons/*.png. Split by grid gaps, pymeshlab texture-preserving decimation (qualitythr 1, no boundary lock), bridges PCA-straightened at 26x, camp pieces sized by real height/width. Build menu: Camp (20 sticks) and Bridges (100) sections with picture icons, ghost placement as furniture. Bridges: no colliders, BRDECKS (measured walk height every 0.25 m) feeds a heightAt wrapper with 1 m end ramps; inWater false on a deck. A few world bridges across rivers (worldBridges, not saved, not removable; ?nobridges). GLOWS: string lights/lanterns glow at night, pot fire flickers.
- Dec 20 b: FIX fence placing froze camera/taps: fence snap ends() measured every placed item in buildkit; bridges threw every frame. Now only fence/gate/post.
- nightAmt() defined (SKY.U.uNight); it never existed, so night-only features (string lights, low fog night boost) never switched on.
- BIRDS (models/birdkit.glb: sparrow, robin, blue jay, 1800 tris, wingspan 0.55 m): shader wing flap and fold on landing, daytime flyovers every 20-60 s, each birdhouse draws up to 3 visitors that land on its roof/tray, nearby camp pieces/fences/furniture (80%) or hop on the ground, stay 8-30 s, startle within 2.4 m. ?nobirds.

## Dec 20 c — playtest fixes
- Midday sun −22% (hemi −8%) (?oldnoon). Bridges scaled 0.55 (?bigbridges). String lights glow brighter as it darkens.
- Grass: no bank grass at/below waterline (+0.12 m); grass builder ignores bridge decks (__noDeck) — fixes floating grass sheets.
- Small ponds off the mirror plane: darker body + fake sky sheen/fresnel + ripple glints.
- Birdhouse berry patch: 6 bushes (2 in winter/snow), 25 s regrow (makeBerryBush, BIRDS PATCH). Wild birds (≤4) land near player in daytime on ground or placed pieces; flyovers more often.

## Dec 20 d — cats, step 1 (rig + Look Lab)
- models/catkit.glb (3 MB): cat_tabby, cat_ginger, cat_black (0.36 m tall), kit_tabby, kit_ginger, kit_black (0.22 m), from the user's Hi3D GLBs (2M tris, 8K tex each). `tools/cat_pack.py` (pymeshlab texture-preserving decimation -> 6-14k tris, smooth normals, 3x2 atlas of 1024 tiles embedded) then `tools/cat_joints.py` (joints found on the mesh: legs from the lowest verts, head ring, tail by mesh geodesic from its tip, ears; written to each node's extras.rig). Sources not in git (user uploads 20261220_16xxxx/17xxxx).
- CATS module (after BIRDS; ?nocats): rig per the user's schematic: root/hips, 4 spine, neck, head, 2 ears, 8 tail, 4 legs x 4 (shoulder/hip, elbow/knee, wrist/hock, paw). Weights built in JS on load (nearest 4 bone segments, 1/d^4, side/region rules) ~2-10 s per cat on a slow GPU-less machine. Ground contact = lowest of bone spheres each frame.
- Poses (schematic names): idle stand, stand, alert stand, idle sit, sit, alert sit, perch, loaf, sleep (curled), groom, stretch, reach/play, play swipe, hiss (puffed, arched, ears back), kitten roll; gaits walk, idle walk, alert walk (tail up), log traverse, low stalk, trot, run. Idle life: breathing, tail sway, ear flicks. Emote bubbles: curious ?, scared !, mad #, sleepy z, happy heart, fish ~ (CATS.say).
- Look Lab / Visual Lab "Cats" section: pick any cat or "Line up all", pose list (◀ ▶), Walk around (gaits on a circle), Bones (skeleton), emotes, pose editor (sliders for every joint group on top of the playing pose + gait speed), Copy pose (JSON for me to bake in).
- No behaviour yet (step 2: camp life on #gorge). Nothing spawns for players.
- Sit family is rough (auto weights; body fairly upright). Tune with the pose editor and send Copy pose output.
- shot.py: waits now use page.wait_for_timeout (time.sleep froze Playwright's routing, so models never loaded during a wait); a step can return a data: URL with "save": name.

## Dec 20 e — cats 25% larger, closer zoom
- CATS: SC=1.25 on every cat (group scale; ground contact and emote height account for it). Kittens 0.275 m, adults 0.45 m tall.
- Camera: closest zoom 9 (was 17; CAMLIM.camDist; ?oldzoom = old). All maps, players too. Headless shots at 9 were blurry, but so was the default view in the same slow run, so the depth of field at close zoom is unverified; check on a device.
- Cats are still lab-only (no behaviour). Main-map rollout waits for step 2 (camp life) on #gorge.

## Dec 20 f/g — camp cats live in the game (all maps; ?nocats off)
- Skin weights baked into models/catkit.glb (`tools/cat_skin.py`, JOINTS_0/WEIGHTS_0, same rule as the JS fallback): cats spawn instantly.
- CATS life (in the CATS module): after ~2.5-4 min with you at camp (fire lit + tent, within 30 m of the fire) one cat walks in from the camp edge, lost and hungry. Modes: arrive, wander, sniff (berry bushes: curious emote = food hint), nap by the fire (loaf -> sleep -> stretch), sit/idle sit/groom/loaf, play (bugs: reach/swipe), roll, zoomies (happy + fed), fish (nearest shore within 24 m of the fire: alert sit ears up, stalk, swipe; 55% catch -> fish emote, eats), bird (stalk a perched bird, leap at it; it flies; 20% catch), perch (jumps onto the tent ridge, log seats, beds; loaf/sleep up there), cuddle (tame: lies beside you when you sit/lie by the fire, +warmth), flee (wolves 7 m, bears 11 m, a hiker running past a shy cat), hiss (walking right up to a shy cat, 20 s cooldown).
- Meters: hunger (fed by fishing/birds/your fish), comfort (fire, near fire, night without fire, scares), happiness (from comfort), trust (grows with you nearby and calm; a fish +20). Full trust + happy = tame (toast), never leaves; Use: bring along / stay at camp. A shy cat slips away when camp is cold and dark, returns when the fire is lit. Wolf contact can kill a cat.
- Bonus: CATS.k() = 1 - 0.3 x happy x (0.5+0.5 trust) for the best adult near you (14 m) or following: hunger and energy drain multiplied.
- Family: 7 days after the first cat arrived (and tame, happy > 70) a second adult arrives; a day later, if both > 60 happy, 2-3 kittens near the tent (follow mom, play together, nap with her). If the pair isn't happy after 4 days the second cat moves on.
- Saved with the game (S_.cats); restored via window.__catsSave.
- Cats push the grass flat around them (GR pushers) so they show on Alpine's tall grass.
- Lab: "Camp cats (live)" row: Cat arrives now, Full trust, Skip a week, Kittens now, Meters x10, Clear; live meters readout.
- Tested headless by stepping CATS.tick (game clock is too slow there): every mode reached, tame, follow (~0.9 m), second cat + kittens, save. Not seen on a device yet.
- Not done: swimming, cabin roofs, cats inside cabins except beds, multiplayer sync.

## Dec 20 h — cats show up, curious, livelier
- BUG (user saw no cat in days): arrival only counted time while the starter fire burned (it goes out in minutes unless fed) and ignored built fires/tents. Now a camp = any campfire (starter or EXTRA.fires) with a tent within 14 m (HF/homeTick, nearest to the first cat or you); a cold fire counts at half speed; ~45-75 s at camp (within 25 m). Look Lab runs camp life too (LIFE=true).
- Curious character (user): modes watch (comes to ~2 m, sits/stands watching you, curious bubbles, extra trust) and tag (trails you round camp at ~2.8 m; untamed stays within 35 m of camp). Trust x2 (0.25/s, 12 m); spooks only at a sprint within 1.6 m (trust < 30), hisses only < 10 trust. Tame = follows by default.
- Natural motion (user: robotic): speed eases in/out (c.v, gait phase follows real speed), spine/neck/tail bend into turns (c.turn), head tracks you / birds / random glances (c.lk), happy cats trot with the tail up, every jump crouches first. New 'hop' pounce play (crouch, spring 0.6-1.3 m, swat; repeat). Mix weighted to active play (zoom, hop, play, roll, watch/tag), shorter idles.

## Dec 20 i — playtest fixes (lights, grass, fire ring, doors, cooking)
- String lights / lanterns (GLOWS): bulbs were ~2 m additive sprites at full opacity at night (blown-out bands). Now ~0.35 m bulbs (fire 1.05x), opacity <= 0.85. Artistic water streaks: each light near water (12 m) gets a tall soft shimmering sprite where the camera ray to its mirror image meets the water (GLOWS.STREAKS; hidden in the mirror pass).
- Floating grass streaks over ponds/lakes = the grass seen in the water mirror (cards face the main camera, edge-on to the mirrored one). Grass cells are hidden during the reflection pass.
- Player parts the grass more (radius 1.55, strength 1.5+): was waist-deep in snowy grass.
- Fire ring (Build > Camp): model scaled 0.38 (was 3.4 m wide, 1.3 m benches); collider 0.3. RING module: 20 sticks light it (or top up when under half), burns 2 days (CYCLE*2), flame at the ring centre (mkFire, 0.5x), two bench sit spots facing the fire; counts for warmth/cooking (ringNear/activeFire) and as a camp for cats; fuel saved (S_.ringF).
- Cabin doors: cabinHit ignores walls inside an open (or empty) doorway's gap (CABINKIT.inOpenDoor), and any log whose top is under 0.3 m (the sill left under a cut door) can be stepped over.
- Actions menu: "Cook & eat a fish" (any lit fire / ring / stove within 3.5 m; says why if not).
- Low fog: unchanged (user wants fluffy clouds; waiting for a reference). Joined cabins "fell apart": not reproduced yet, need a screenshot.

## Dec 20 j — ?newgrass (step 1 of the grass/ground overhaul; old grass stays default)
- User: the yellow wheat grass is random/patchy and hangs off edges; wants dense stylized green grass that follows the ground (green areas, lake/river/stream sides), moves with wind + footsteps, none on paths; later road depth with dirt/rock assets; then a Blender green-blade atlas (step 2) and road/path dressing (step 3).
- ?newgrass in the GR cell builder: ground colour (groundCol, the palette the ground texture is chosen from) decides: bare on paths (rust, r-g>0.18), pale gravel/sand clearings (r>0.8,g>0.68) and grey rock (sat<0.07); everything else covered evenly (no noise thinning), x1.6 density (x1.25 touch); water banks (any water within 1.6 m, ground 0.12-1.5 m above it) always grow, a bit taller; nothing on slopes > 0.55 or cliff lips; height 0.12+0.5*len, small variation; colours green (#46592a base, #93a84e tips), little dry yellow.
- Tried first: grass only where the ground is green-dominant -> almost no grass in autumn and the bare ground's vertex-colour triangles showed. Tried softening the ground texture's green/path edge in the ground shader (GD_SOFT): washed the ground out; reverted.
- Not done: the hard straight green/gravel ground-texture edge (triangle grid) — needs a different approach; grass art is still the old 4 clump cards (step 2: new Blender atlas).

## Dec 20 k — reflection streak blowout, placing bar, undo
- Light streaks on water: near the camera they filled the screen and stacked into white blobs (user clip). Now fade out under 2.5 m and grow in over 9.5 m from the camera, ~40% smaller, opacity 0.45 (fire 0.32), warmer, dimmer colour.
- Placing (PLACE ghost): on-screen bar whenever a preview is up (touch + mouse): turn 15 deg left/right (locks the angle so walking to aim doesn't spin it), Place, Cancel. R/E/Esc and the pad still work.
- Undo: PLACE.undo() pops the last piece you placed (HIST) and gives the sticks/logs back. Build panel: "Undo last" next to "Take down the nearest"; Actions menu: "Undo last build", "Take down nearest build".
- User's floating grass shots (night cliff, climbing): the cliff-top grass skirt hanging over a lip, old grass; ?newgrass puts nothing on lips.

## Dec 20 l — low fog as cloud banks (default; ?oldfog = the old soft dots)
- User: the low fog read as a soft bright mist that glows unpleasantly; wants fluffy clouds (approved the plan).
- models/fog_puffs.png (tools/cloud_atlas.py): 4x4 atlas of 3D puffs baked here (merged spheres, flatter base, 3D-noise eroded, lit from above by transmittance, composited front to back). R = lit (top) .. shadow (base), A = coverage.
- LOWFOG shader (PUFFS define): each point draws one atlas puff, base on the ground (+ a little stacking by thickness), normal alpha blending; colours from the scene's fog colour: lit tops = fog colour warmed slightly by the sun x(0.42+0.6 day) (never brighter than the haze, so no glow), undersides darker and cooler x(0.3+0.32 day); near fade 2.5-10 m so it never smears the screen. Same placement (hollows, before gorges) and the same Low fog panel sliders.
- Checked headless (dawn/day/night wide shots): puffs sit between trees, no blowout; night darker. Not seen on a device yet.

## Dec 21 — new grass is the default
- NEWG = !?oldgrass (user: push it). ?newgrass no longer needed; ?oldgrass brings back the wheat grass. Grass art is still the old clump cards (step 2: Blender blades), road dressing (step 3) and the hard green/gravel ground-texture edge still to do.

## Dec 21 b — touch placing, after-place bar, livelier cats on logs
- Placing on touch: a tap/drag on the screen only moves the preview (aimAt -> kitMouse); the Use button (untrusted KeyE) no longer places on touch; only the bar's Place does. Touch hint text. Mouse click / real E still place on desktop.
- After placing: "Placed ✓ · Move it · Remove · Done" bar for 9 s (Move it = refund + preview the same piece again). Menu labels: "↶ Remove last placed", "Pick up nearest item" (Build and Actions).
- Cats: arrive less starving (hunger 50); mix weighted to zoomies (sprint/canter + hops), pounce play, swats, rolls; idle stand/alert stand/stretch/alert sit added so every rigging-sheet pose shows up; tag uses alert walk (tail up). Log seats carry their axis: on a log the cat lines up with it and walks it end to end (log traverse), crouches to stalk, loafs, sits, perches. Sped-up headless run: zoom ~20%, hop/play/roll ~18%, perch on logs with log/stalk poses.

## Dec 21 c
- Placing: the ghost vanished when you turned it while the spot was blocked (the lock angle came from a missing r.rot, NaN). Now it keeps the last shown angle; red when blocked.
- Indoors: the outside fog/mist no longer thins when you step into a cabin (removed the IND.k terms on fogDensity/fogStart/mist). Low-fog puffs fade in closer indoors (uIn) so you see them past the door and windows.
- Fires: flames/coals are unlit colours, so night auto-exposure (up to 2.4x) blew them out. fireBal scales their colour by ~exposure^-0.68 (0.42..1); rain/snow lets them run hotter again. Core additive layer 0.9 -> 0.62. Light range unchanged.
- FLOORS: placeholder plank floor in every closed cabin room (CABINKIT.rooms()), refreshes grass cells. ?nofloor off.
- Animals: wolves/bears/deer step back out of cabin walls (open doorways stay passable).
- Beds: sleeping in a bed lays you on it (lieOnBed: bbox long axis, head at the headboard; player.bed lifts you).
- Packed camp pieces (string lights etc.) are put back with the same nudge as fires/tents: never inside or within 0.6 m of a cabin room, and wait for the kit instead of being dropped. Anything with no room stays under Camp in your pack (toast says so). Cause of the moved/missing lights.
- Cats: CABINKIT.rooms() gives doors and windows. Cats go in through an open door, or up onto an open window sill and down inside (route/pathStep); never through walls. Window sills are perches (often early morning and clear nights); beds inside at night. Leaving a room uses the way out; shut in, they loaf until you open up.
- Cats: 'show' mode. Sit by the fire and a cat (tame or trust>15) comes to entertain: rolls, plays, hops, zooms round you, stretches, grooms, drinks at the water, goes fishing. Tested headless: show + cuddle alternate.

## Dec 21 d - fog light (user approved: "push the light for the fog")
- LOWFOG puffs scatter light: forward scatter toward the sun/moon (thin edges glow most), up to 4 nearest lit fires light the mist amber (falloff ~1/(1+0.11 d^2), stronger looking toward the fire). Capped so it can't blow out.
- Mood: lit puff colour tints gold at dawn, rose-amber at dusk, blue-grey in storms.
- RAYS: 14 soft additive beam quads round the player, slanting from the low sun (or a clear moon at night) through the fog; strongest at dawn/dusk and looking toward the light; trees cut them (depth tested); hidden indoors. One draw call. Plus an amber glow dome sprite per lit fire, scaled by fog.
- ?nofoglight turns all of it off. LOWFOG.FL().on / .k in the console. Alpine only (Gorge has no low fog).
- Headless: dawn toward the sun reads as warm light through the fog bank between trees; night fire glow OK. Beams are subtle in renders; judge on device.

## Dec 21 e - NEXT (Blender build list, user approved; Blender 5.3 open on the Mac, repo folder /Users/newlocal/surival- connected)
Transfer: Blender writes to /Users/newlocal/surival-/blender_out/, stage into the cloud container, pack, commit from the cloud clone.
1. Grass: models/grass_cards.png (2048x512 RGBA, 4 clumps side-on, grey luminance only; colour comes from uBG/uTG in the GR shader; vUv.x picks clump floor(aI.z*3.999)*0.25, only 2 meadow clumps used). Re-render stylized blade clumps in the same layout (grey, alpha), maybe 4 usable meadow clumps.
2. Path dressing: pathkit.glb (pebbles, small rocks, dirt clods, edge tufts) + scatter module along GR "path" pixels (r-g>0.18) and gravel; skip inside cabin rooms.
3. Floors: floorkit.glb (plank tile, rugs) to replace FLOORS placeholder boxes (CABINKIT.rooms()).
4. Fog: re-render models/fog_puffs.png (4x4 atlas of 128 px, R = lit amount, A = coverage) as Blender volume puffs + a wisp row.
5. Farm: farmkit.glb (beehive, berry bush with/without berries, flowers). Buildable in PLACE; berries 1/day, honey every 2 days; flowers scattered in meadows.

## Dec 21 f - lighting (user video: hard light bands on the lake, hard-edged lit area sliding over the ground)
- Cause 1: the RAYS beam cards (Dec 21 d) cut straight hard lines into water/ground. Cards off (mesh.visible=false); fire glow domes kept.
- Cause 2: sun shadows only exist inside the shadow frustum round the player, so its border was a hard lit/shadow edge moving with you and the sun. shadowmap_pars_fragment patched: shadow fades to lit over the last ~35% of the frustum; frustum 14->19 m (touch), 18->24 (desktop).
- New post-pass shafts: the view ray is marched (12 jittered steps) through the sun's shadow map (sunVis(), #include <packing>), so beams fall through canopy gaps from any camera angle, soft-edged. Strength: a touch at clear midday, more at low sun and in haze/low fog. Uniforms shaft/warm/shOn/tShadow/shMat; ?noshafts off.
- Warm sun on the ground: 5-tap shadow lookup at each ground pixel; sunlit ground tinted warm (1.09,1.03,0.93), shade slightly cool; fades past 25-60 m.
- NEXT (Blender chat): waterfall + pool + outflow stream rebuild (user screenshot: blocky falling water, doesn't land in the pool, puddles overlap, stream not attached). Add to the Dec 21 e list.

## Dec 21 g - building the "Dec 21 e" list
- Blender scripts live in tools/blender/ and run anywhere: `pip install bpy` (5.3) then `python3 tools/blender/<x>.py <out>`, or paste into the Mac's Blender. No file transfer from the Mac needed.
- 1 Grass DONE: tools/blender/grass_cards.py -> models/grass_cards.png. Four slim folded-blade clumps (light/dark half per blade), none cut off at the card edge, all 4 are meadow clumps. Same layout and mean grey as before, no game code change.
- 2 Path dressing DONE: pathkit.glb (pebbles, rocks, clods, tufts; tools/blender/pathkit.py, helpers vckit.py: vertex colours with baked AO, own GLB writer). DRESS module (after grassTick): cached 6 m cells, one instanced mesh per piece within 30 m (20 touch); path = r-g>0.1 and r<0.6 (P.earth misses the grass rule 0.18); none in cabins, water, buildings. kitMatOf gives path/floor/farm kits a vertex-colour Phong lit the same from both sides. ?nodress off.
- 3 Floors DONE: floorkit.glb (2 plank tiles, 3 rugs). FLOORS tiles every closed room (boards along the long side); FLOORS.yAt() is the floor height, used for the hiker and PLACE.ground so rugs/furniture sit on the boards. Rugs are Furniture items (8 sticks). PLACE waits for NKIT kits.
- 4 Fog DONE: fog_puffs.png re-rendered from Blender volumes (tools/blender/fog_puffs.py, ~3 min on 2 cores), 1024 px atlas (256 px cells), rows 0-2 banks, row 3 thin wisps. Same channels and shader, compared side by side with the old atlas: same brightness.
- 5 Farm DONE: farmkit.glb. Build > Farm: Beehive (20 sticks, honey every 2 days: +45 food, +25 energy, eaten on the spot; bees circle by day), Berry bush (10 sticks, once a day: +30 food, +1 berry). FARM module; timer it.hv = day+time, 7th field of the PLACE save row, starts when placed. They stay put when camp is packed. Meadow flowers (5 kinds) grow in drifts through DRESS extra(), hidden in snow.
- Testing tip: headless is much faster with the page kept open, renderer.render stubbed out for sim steps, and only shot frames drawn. Do not run Blender and Chrome at once (memory).
- Known: tall wild plants already standing where a cabin goes can still poke through the floor.

## Dec 21 h - gorge water rebuilt (?simfall = the old simulated fall and pieces)
- Causes: sim fall = 3 thin strands squeezed to fit; feeding river strip 1.9 m wide at a 4.9 m lip; boulders ringed the landing; a 2 m hump of ground at u -8..-21 dammed the gorge so the outside stream was cut off; a "spring pool" disc was drawn on top of each outflow; foam disc wider than the pool.
- NEWFALL. Terrain: basin (POOLR 3.5 at poolU) + channel through the mouth (chW/chD) cut into GH right before WK. OLDG/GH0/WK0: trails, buildings, trees, plants and kits are still placed on the ground as it was (WORLD_.old(1/0)), so the seeded world does not move (checked: only trees standing in the new water are gone); WORLD_.cut(x,z,m) drops what stood in the water. Any new edit to GH before the ground mesh must also go to GH0.
- Water: ribbon(): one sheet, 8 strips across, edges found by marching to the real bank then smoothed. Above: spring pool -> channel -> full lip width. Below: basin -> gorge -> ends where the R stream strip starts (u -21).
- Curtain falls (block before the old FALLS one): 3 sheets per gorge built to its own drop, streaks laid out by falling time, two lip rocks (LIPR) part the sheet, churning mound at the landing. Blending leaves the frame's alpha alone (alpha = glow for the post pass).

## Dec 21 i - pause menu
- Bug: Esc / H / help brought #intro back, whose card is display:none after ?autostart -> stuck on "Loading the trail". openHelp() now opens PAUSE's guide page; the title screen never returns once the game runs.
- PAUSE (by the save code): Esc, pad B, or "Save & exit" in the M menu header (phones). Resume, Save game, Settings, How to play, Save and exit. Exit only leaves once the save can be read back from storage, else warns and asks again. Goes to intro.html?menu (index.html in the APK), which skips the video. While open no key reaches the game. No exit in the Look Lab build.

## Dec 21 j - balanced fire and lamp light
- Bug: one fireLight for the whole game sat at activeFire() (nearest fire to the player), so fires swapped brightness as you walked; night exposure (up to 2.4x) then pushed it to ~4.6x a surface's colour (chairs, logs, stones burnt out).
- FIREL (after fireLight): fixed pool (5 lights, 3 touch), one per lit fire (camp, EXTRA, RING; fires within 3 m share one), independent of where the player stands. lvl = FINAL on-screen level (0.55 day .. 1.9 night, x0.66), divided by the exposure; same strength for every fire in an area (gaps < 9 m). With more fires than lights the farthest fade. Tune: lvl, the 0.66, l.distance/decay. Fog-glow slots lp/lc/lr are NLP long (0 and 5.. = fires).
- Same final-level rule for stoves and the building lantern; flames (fireBal), flashlight 1.8->1.2, headlights 2.6->2.0, string-light bulbs, pot-fire glow and fire mist all lowered. activeFire() is only for warmth/snow melt now.

## Dec 21 k - ground light rays, night flares, cabin plots, explored map, drone card
- Rays: the shaft march (postMat, SHN) starts at the lens, plus "leaf-gap" beams: a soft pattern across the sun direction cuts the lit air into 1-3 m beams, so they show at walking height. Fog puffs toward the sun cap at soft gold (used to stack to a white blob). MOTES = gold dust only where the shadow map says sun. Moon shafts are blue and faint. ?noshafts ?nomotes
- Night: aurK = aurora light spilling down between trees; FLARE = 4 stars (moon + nearest fires/stoves/string lights), placed in FLARE.sync() with the camera of the drawn frame. ?noflares. Fire light balance itself unchanged.
- Cabin (FLOORS): ground is discarded inside rooms above the floor only (RMU.uRm + uRy; no hole through cliffs), heightAt = floor inside, trees touching walls felled, baked rocks/plants folded away whole (restored if the cabin goes), sticks/flint/fiber never spawn inside (insideRoom). Gable logs use the cabin's base (were on the ground under them = floating gable).
- Ponds: one whose shore is under water is lowered and its bed recut (before OLDG, so trees don't shuffle).
- Map: opens any time, black until explored (walk 9 m, camp 30 m, drone most), saved per slot incl. on page close; names and trails hidden until seen. New game wipes it.
- Drone: DRONE.html = card at the top of the inventory, picture models/icons/drone_hero.png (tools/blender/drone_hero.py), Fly / Put down / Pack up / Return home.
- Snow: grass tufts hide under snow (probable cause of the black specks; never reproduced).

## Dec 21 l - thin rays, calmer daylight, phone black specks, tap to use, inventory order
- Thin rays (postMat): streaks as a pattern of the angle round the sun, gated by "air part lit, part shaded" so they start at trees; wide leaf-gap beams have the same kind of gate. Star spikes removed from night lights (soft halo stays).
- Daylight: haze 16% darker by day, U.soft shoulder keeps bright parts coloured instead of white (night untouched), shafts halved at high sun.
- Black specks (phones): pow(0,0) = NaN in three's BlinnPhong when shininess is 0. ShaderChunk.bsdfs patched right before the renderer. ?nanpow shows the fault on a desktop. DRESS no longer puts gravel on bridges.
- TAP: tap / click any `inter` thing: used if in reach, else the hiker walks over (12 m, trees 6 m; steering cancels; stops at water and drops). Hover names it (mouse). Prompt pill is clickable. Settings button "Tap things to use them" (plw-tapuse). Hold the scene to reel a fish.
- Inventory: opened crate / van first (Take everything, Put everything in, per item), then carried, bundle/split, supplies, weapons, camp, drone last. Side-by-side crates open the one you picked.

## Dec 21 m - soft beams, real car/building detail, bridges, seating, camp packing
- SOFTP (after postMat): shafts marched at quarter size with ~0.55 m soft shadow lookups, two depth-aware blurs; bloom + aurora at quarter size. No per-pixel random starts any more (that was the grain); film grain x0.3. In postMat the light is mixed in as haze (max(col,light)), shaped by a soft pattern of the angle round the sun that only modulates light really in the air. The thin overlay rays of Dec 21 l are gone.
- vehkit + westkit rebuilt from the owner's Hi3D sheets in the cloud (tools/blender/hi3d_split.py, hi3d_rebake.py, hi3d_repack.py; sheets on the Mac in blender_trees/props): cars 3.2k -> 10k tris, buildings x2, tight UVs, 1024-1365 px tiles, colour baked as emission (the old DIFFUSE bake darkened metal), gaps filled with the nearest colour. Other kits (buildkit, furnkit, cabinkit, plants, cliffs, van) are still the old bakes: same recipe would work.
- LAMPS: each car's own lamp positions; tail lights = soft glow sprites. Boxes only on the paper van.
- WORLD_.sag / settle: scenery placed on the old ground follows the recarved gorges (230-290 pieces per bridge and 73 trees hung in the air). Dropped where the ground fell > 2.2 m.
- Bridges: carLv decides on / under per wheel by height; carRail keeps a vehicle on the deck; car colliders carry y; exitCar sets the right level.
- PLACE.seat: built pieces and tents sit on the visible ground (gridH, not rocks or seats), lean with the slope, lowest corner touches.
- Path pieces (DRESS) tinted by the ground: they were dark grey and read as black specks.
- vanSuspension: undefined vtp/vtr made NaN (black screen) if the van bumped something on its first frame.
- Pack up camp: campDist/packAny, 18 m, also from a vehicle; the button never disappears, it says why.

## Dec 21 n - every kit rebuilt from the full-detail originals
- treekit, plantkit, cliffkit, buildkit, cabinkit, furnkit, dronekit re-baked in the cloud from the owner's .blend files: tools/blender/hi3d_dump.py -> hi3d_jobs.py -> hi3d_rebake2.py (per asset) -> hi3d_stems.py / hi3d_xfar.py / hi3d_lite.py -> hi3d_repack2.py <kit> <cols> <ao> <px>. Trees 3000 -> 4600 tris, plants 600-1200 -> 1200-2000, cliffs ~900 -> 1800, build parts and furniture x2, drone 2600 -> 8000.
- The sheets have unpainted black patches (leaf tips, wood): hi3d_repack2 fills them from the nearest painted colour (plants, cliffs, buildkit, trees, a few tables and stools). Loose bits in the air removed; flower heads get thin stems.
- <name>_lite (trees, plants, cliffs): lighter copy, packLoad swaps it in on touch devices. LOWMEM (touch and <= 4 GB, or ?lowmem): kit pictures over 2048 px are halved.
- bridgekit, campkit, birdkit, van: same shapes, colour picture straight from the sheets in ~/Downloads (hi3d_retex.py): bridges and camp 1024 -> 4096, birds 512 -> 1024 each; van without the old palette tint.
- texKit chunks are indexed with small normals and UVs (42 instead of 96 bytes per triangle); FLOORS.foldI folds indexed chunks out of cabins.
- The brown faceted van is only the stand-in until van.glb arrives.
- Not redone: lighthouse, Watcher, spaceship, canoe (watertight, 16k-150k tris; originals not matched on the Mac).

## Dec 21 o - cats rebuilt, hikers sealed
- The old cats were full of holes (decimated with their UV seams open: 6-13k open edges each). All six rebuilt from the originals in ~/Downloads, watertight: tools/blender/catdump.py (pose match, weld, fast_simplification) -> hi3d_rebake2.py -> catpack.py -> tools/cat_skin.py. Same skeletons and sizes, 10-18k tris, new catkit_color.jpg + catkit_normal.jpg (fine shape). ?flatcats: no fine shape.
- hiker2 and char0-9: hairline seam gaps closed (tools/blender/seal.py; cracks.py counts open edges). Lit per pixel now (Phong, was Lambert). Sharper pictures and fine shape were tried on hiker2: no visible gain, the original is that soft.

## Dec 22 a - clouds on phones, cats that touch things
- Torn clouds (hard straight cuts, phone only): fract(sin(dot))*43758 noise rounds differently on each side of a cell on phone chips. Every smooth noise (sky h2, post/ground h21, oh, snH, gSnH) now uses a whole-number hash. Never use the sin hash in interpolated noise. Reproduced in software GL by folding the constant into the sin.
- DRESS on touch: pebbles, tufts and flowers were black (instanceColor on that phone; seen in screenshots only, not reproduced). Plain vertex-coloured mesh per 6 m cell instead (?dressinst old way, ?dressmesh on a computer).
- CATS: heightAt already includes log seats and props, perches added the seat height again: cats floated. Now c.y is a real height (surf / rayTop on c.on), jumps use real heights, body tilts with the slope, the tail is not a contact point. goTo moves only along the cat's nose, steers round obstacles, hops steps. perches(): any placed thing with a flat top; play walks up to a log/chest/chair and bats it.

## Dec 22 b - sniper scope, less noise
- Scope (rifle_scoped): SVG glass right after #game, under every button; shade toward the corners, never black. 3x-10x (wheel, pinch, - / + bar, = / - keys), bearing, range, rounds. Eye at the glass: hiker and gun hidden (G.hid, restored in GUN.pre). Exit: bar button, Aim, Esc, release right mouse. New "Put away" touch button for every gun. WTREES.zoom {k,x,z}: tree LOD as if k times closer inside the view cone. Fog halved through the glass.
- Sun streaks (rays) marched at quarter size and blurred in SOFTP (tRay) instead of per pixel with a random start: no speckles.
- KEEPA(material): cut-out leaves/grass no longer write their soft edge into rt alpha (the post reads alpha < 1 as "glowing, no fog"): that was the scratchy dark outline on far trees. Use it for any new alphaTest material drawn into rt.

## Dec 22 c: cabins are a refuge, grass is trodden not parted, glow plants stand on the ground
- User: indoors must be cosy and away from the weather. Replaces the Dec 18 decision (weather kept indoors, 2.6 m dry bubble).
- ROOM: `ROOMU` (uHmB box centre + half sizes, uHmR rotation + y range, uHmK inside 0..1 / roofed / snow height) + GLSL `ROOMG` (`roomD(p,margin)` < 0 inside), set in `indoorTick`
  from `CABINKIT.refuge(x,z,r)` or a WORLD building's `b.room`. Names are uHm* because the ground shader already has a `uRm`. ?oldroom: off.
  Post: no fog, mist, shafts, rays, aurora or cloud shade on anything inside the room you are in. Rain, snow, leaves (mkFX, mkStorm): never inside a roofed room, nor in front of it from
  above (`roomBg`). Low fog puffs: not in rooms, nor between camera and room. Snow cover: not on floors / furniture of a roofed room. Rain sound muffled indoors.
- Four closed walls clear the fog; rain and snow stay out once >= 70% of the roof panels are on. `isSheltered` uses the same rule.
- STOVE: wide warm light in front of the fire door, brighter at night; full = 7 days (campfire 2); label shows time left; fuel is now SAVED (`S_.stoveF`; it was lost on every reload).
- GRASS: `TRAIL` = 128x128 texture (0.2 m, wraps round the player): direction + flatness; narrow foot trail, two wheel tracks, faint animal trails, rises in ~90 s. ?notrail: off.
  Clumps near you use a jointed card (`geoN`), so they bend; pushers only brush the tips. No more bald disc.
- GLOW PLANTS skipped `sag()` (planted on the old ground). `GLOWP.seat()` puts them on the final ground, stems go 25 cm into the soil. Other undergrowth checked: already settled.
- Tests: `renderer.render` is a no-op in the harness unless `window.__draw`; `LAB_NOSNOW` must be 0 to see snow; rain is hard to see at 0.62 scale (raise `RAIN.u.uAl`).

## Dec 22 d: no more floating grass sheets from a low camera
- Far clumps are squashed low and stretched wide for the high camera; seen from low that was flat sheets hovering over the ground. `lw` in the grass shader (view elevation) keeps height,
  width and upright blades there. The hiker also presses the grass under his feet while standing. Scan for floaters round the lake: only canopies, van parts and mushroom caps on stems.

## Dec 22 e: vivid autumn trees
- User: started as origami, wants a more vibrant autumn feel from the current models; paper shading not needed, only to look at (`?paper`, off by default).
- `AUTUMN(sh,imp)` recolours the kit trees' leaves in the shader (near, far, leaf cards, pictures alike): one palette colour per tree from its position (`leafC`, ~26% evergreen); texture detail
  and shading stay. Bark / leaf split = `aCr` per geometry (crown height measured from the model; 0 = frosted / dead: untouched). `userData.aut` marks the materials. ?noautumn: old colours.
- The last plain faceted ball trees (half the camp's autumn trees, the "art" groves) are kit trees now. ?balltrees: keep them.
- Agreed tree list still open: softer fuller leaves with light through them, more shapes per kind, matching near / far versions, layered wind.

## Dec 22 f: the paper look is the look; broadleaf trees; autumn on the ground
- User adores the `?paper` build: folds are on for everyone (`?nopaper`: off). Same colours everywhere now.
- LEAFKIT (`tools/blender/leafkit.py`, runs here with the bpy module): maple, oak, birch, birch_twin, young, elder, each + `_far`; `models/leafkit.glb`, 8-view pictures in `models/leafimp.webp`.
  uv.x marks leaf / brown bark / birch bark, turned into `aCr` -1 / 100 / 101 at load. `leafPick` chooses by height; 6 of 7 autumn trees are these. TKIT waits for both packs (12 s, then without).
- AUTUMN shader: leaves glow with the sun behind them (`uLD`,`uLC` from the grass's sun), shaded sides lifted, colours kept under the point where full sun washes them out.
- Every kit tree gets its own width, height and lean (`place`). Wind: trunk + boughs + leaf tips (TREESWAY).
- Soft swap between tree versions: `aFd` per instance, `setV` / `fade` in WTREES (0.5 s dissolve; jumps over 12 m switch at once). ?nofade: off.
- PLANTAUT: bushes and ferns take one autumn colour each (per-plant `aSd`), flowers and wood keep theirs. Grass: drifts of straw and amber (`vAu`).
- Fallen leaves (DRESS `leaves_0..4`): under every autumn tree in its own colour (`leafAt` = the shader's palette in JS), drifts by the trunk, none in snow. ?noleaves: off.
- Load, touch mode: camp 4.6M triangles (was 7.6M), open 3.8M (5.3M), deep forest 5.4M (4.3M).

## Dec 22 g: light and dark in cabins; paper folds on rocks
- INDOOR LIGHT (`DARKR`, `DARKT`, patched into three's `lights_fragment_begin`, so every Phong / Standard material has it): inside a roofed room sun, moon, fires, car lights and lamps only
  arrive through windows and open doors. `dkIn` = inside, `dkThru` = where the ray crosses the wall, looked up in one shared picture of the four walls (`darkRoom` repaints it when something
  changes). Ambient light: 0.5 by day, 0.38 at night, plus what seeps in per opening (`dkSky`). Surfaces are tested a step off along their normal, so outer wall faces stay outside. ?litrooms: off.
- Openings: player cabins from S.openings (`refuge().op`), ready-made buildings from `OPEN_` (by eye from the models). Closed door lets 3% through, closed shutter none.
- The van's beam cone, the glow slots and the warm sun tint also stop at the walls.
- PAPERFOLD(mat,k,tint): groups surface directions into flat planes. On cliffkit (0.85) and campkit (0.6); subtle. Tried on the van, ready-made cabin and wolves: next to no visible
  difference (their look is in the textures; wolves are flat-shaded already), so left alone. Real folds there would need new models.
- A camp tree between you and the camera dissolves (dither) instead of turning into see-through layers.

## Dec 22 h: paper van, smooth trails, fire ring fixes
- PAPERVAN: `models/papervan.glb` (built by `tools/blender/papervan.py`, bpy) replaces the old van: `vanPaper()`; `?oldvan` = old one, also the fallback.
  Lamps are part of the body (4-texel emissive map via uv.x), windows glow at night (`VAN.win`, vertex colours: windscreen fainter), wheels are `WHEELS.sets.van`.
- Tail glow sprites (all cars) only show from behind (fade by view angle), so they no longer hang in the air beside the car.
- INDOOR LIGHT: the dark box now ends at the roof's slope (`D[11]` = slope, sign = ridge axis; top = roofY-0.2). Before, the roof's own top side fell inside the box: black patches.
- RING: the fire ring tilts up to 0.5 rad with the ground, the flame sits in the middle of the tilted ring; Use at a lit ring or stove cooks a fish first when you carry one
  (below 15 % fuel wood comes first).
- TRAILMAP: the world ground is painted without paths (`W_.noTrail`), distances to trails/roads go into one texture (r 0..4 m, g 0..8 m) and the ground shader draws the dirt with
  soft ragged edges. `?blocktrails` = old way.
- Pebbles (kits with plain vertex colours) get at least the sky's share of light (`AMBK`): on the user's phone they went black in shade. Not reproducible on desktop.

## Dec 23 a: owner's stones and lamps packs
- Sources (~/Downloads on the Mac): "Hi3D_Low Poly 3D Stepping Stones Pack_…20261223_172624.glb", "Hi3D_Stylized Vintage Light Asset Set_ 8 Medieval Lamps_…20261223_172614.glb".
  Still to come: the giant stone hand and a second light sheet.
- `models/pathkit.glb`: pebbles_* and rock_* are now made from those stones (tools/blender/sheetsplit, stonesplit, stonepack, pathmerge); clods and tufts unchanged. Stones keep their own colour, only brightness follows the ground.
- `models/stonekit.glb`: the 8 stones at 320 / 70 (`_far`) triangles, vertex colours, 0.6 m wide. Not used yet (stepping stones).
- `models/lampkit.glb` + `_color.jpg`, `_normal.jpg`: lamp_oil, lamp_sconce, lamp_shelf, lamp_candelabra, lamp_post, lamp_torch, lamp_string, lamp_beam (+ `_far`), real size in metres, upright, feet at y=0,
  sconce's back at z=0. Mesh extras.lights = where flames/glass are (rough). NOT loaded by the game yet: no build menu entries, no light. Made by sheetsplit -> lampsplit -> hi3d_rebake2 -> lamppack.

## Dec 23 b: one Make menu, lamps you can place, light key, clutter lit another way
- MAKE menu (`#bm`, G, dock "Make & build", old Craft and Build entries): crafting recipes (group r) and everything buildable in six tabs by need: Survive, Cabin, Light, Furniture, Outdoors, Fix & remove.
  "Next up" bar suggests the next needed thing (nextUp()). `makeMenu('light')` opens a tab. craftHTML is no longer shown.
- LMP (before PLACE): lamps `lamp_*` from lampkit. aim() casts a ray (mouse/finger/crosshair, else ahead of the hiker) at nearby meshes; cabin walls snap to the axis and keep the lamp under the wall top.
  it.hv (saved in slot 6): 0 stands, 1 wall, 2 hangs from a cabin ceiling, 3 your cabin's wall (LMP.check() returns it when the wall goes). Always lit: glow points + 2 shared PointLights
  (one replaces the town houses' own light; LMP.town). FLOORS must not re-seat them.
- HEADL: L key / Actions > Light: flashlight, torch in hand, off. -1 = as before (on by itself at night). Saved as `headl`.
- Path/meadow clutter (pathkit, farmkit) is MeshLambert now (?phongdress = old): on the user's phone the Phong version stayed black in shade and by fires. Not reproduced on desktop.

## Dec 23 c: animals rebuilt from the originals
- `models/animalkit.*`: wolf, bear, stag re-baked from the owner's GLBs (12-14k tris, one shared colour + normal sheet). Tools: tools/blender/animin.py -> catdump -> hi3d_rebake2 -> animpack.py.
- index.html, just before `chillTick`: swaps the skin on every CH3D wolf/bear/deer, same rigs and clips. One geometry per kind; does = stag without antlers (stumps pressed flat). `LIFT` = coat brightness per kind. `?oldanimals` = old ones.
- Off-screen animals are now culled; shadows only within 45 m. Birds not redone yet.

## Dec 23 d: birds, owl, cabin shell, far trees
- birdkit (sparrow, robin, jay; 6k tris) and new owlkit (11k) re-baked from the originals with catdump -> hi3d_rebake2 -> animpack.py `<out> <kit> <tile> <Mesh>...`. Owl swapped in just before `chillTick`; `?oldanimals` = old owl.
- Cabin: `roofDeck` (solid deck under every panel), `roofCap` (folded ridge cap) and `chink` (packing between logs) slots; panels overlap 5%. `?oldroof` = without. Not part of cost or saves.
- Far tree pictures: leaves over the trunk are told from bark by colour in AUTUMN (imp = true or 'leaf'), which removes the tan/blue box.

## Dec 24 a: the stone hand in the big lake, glowing mushrooms, 8 wall lights
- Sources (~/Downloads): "Realistic Ruined Stone Hand", "Stylized Fantasy Mushrooms 3D Set", "Medieval Wall Lantern & Torch" (all 20261224). Tools: sheetsplit -> packsplit3 -> hi3d_rebake2 (hand: handlow.py first) -> kitpack4. willow.py makes willowkit (folded-paper weeping willow, uv.x = sway).
- Lake by camp: R 13.6 -> 17.2 (area x1.6), moved away from camp; can't go wider: camp east, stream valley 6 m lower west, road north. World code after BLD: `HANDI`. LAKES/RIVS entries have getters (old lake while OLDG), so the layout is unchanged; cut() drops what stood in the new water; trails crossing it go round the shore (HANDI.tr, swapped in old()). ?oldlake = before, ?handrot= turns the hand.
- `HAND` (before FLOORS): mesh, feet grid (lowest surface with 1.95 m headroom), mushrooms/plants/willow/stepping stones; night glow U.uG; LMP.glow = two coloured lights shared with the lamps. st.hand = first-visit message.
- walllamp: lamp_wglass, wbarn, wbox, wbracket, wred, wlog, wtorch, wlanterns; wall only, in Make > Light.
- To do: forest floor layer (mosskit is in MGLB, not made yet). Story idea agreed to explore: Watchers guard a sleeping giant, the hand is what shows; mood not chosen yet (scary, sad or friendly).

## Dec 24 b: forest floor
- `models/mosskit.glb` (tools/blender/mosskit.py): leaf, clover, moss, blade, twig, sprig in folded paper, light/dark only; DRESS tints them (LEAFC, MOSS, CLOV, BLAD) and scatters them by noise drifts off trails and roads (NF places per cell), plus pebbles and tiny_* mushrooms (mushkit _far through kitVC). ?nofloorlife = off.
- Fixed: the stone tint rule bleached every fallen leaf (pale scraps on the ground since Dec 23); now only pebbles and rocks.

## Dec 24 c: the hand is a hidden island in the far lake; mushroom patches by colour
- HANDI now uses the FAR lake (outer land, SW; R 13.8 -> 33, about 65 m across, centre -113,-133). Camp's lake has its original shape again. Dock and canoe on the side facing camp; a path of the owner's stones lies 6 cm under the water from the island to the far shore (secret). Hand, willow and a ring of mist fade it into the haze from >18 m (U.uH, hazy()); embers and H.far glow show at night, not in storms.
- MUSH: mushKind(x,z,h) picks [main, edge] by place (autumn trees ember/honey, conifers blue/violet/star, water crystal). Patches where the old glow caps stood plus ~120 in the woods; instanced round the player (60 m, phone 42), sway + bend away (uPush from the grass). mushMat shared with the hand. On the hand: ember patches with blue/pearl edges. ?nomush off.
- Owner may send his own willow models: swap for willowkit.
- Phones: bridgekit, campkit, cliffkit, lighthouse and spaceship pictures are halved (about 270 MB less graphics memory). ?bigtex = full size.

## Dec 24 d: owner's big test list
- **Guns on touch**: Use (reads "Fire" with a gun out and nothing in reach) and Fire raise the gun first, then shoot (`tapFire`, `G.wantF`, `GUN.useFire`).
- **Stuck in the radio hut**: door gap wider, hut turns so its door faces walkable ground (`freeFrom` flood), on a building's floor/porch only real walls block (`PROPS.onBld` in climbBlocked), and `PROPS.unstick`: pushing in a pocket with no way out makes the hiker scramble to open ground.
- **Mushrooms** about half size, dense fields, no squash (stiff lean), extra morel fields at the foot of trees; short grass and little litter inside them (`MUSHAT`).
- **Drone**: grass, forest floor, mushrooms and shadows gather round what it looks at (`window.NEARP`), wider draw distance, far less fog, sea to the horizon, thin horizon haze, softer filter, no see-through dots; rounded cumulus.
- **Waterfalls**: ferns, shrubs and moss on rims, walls and round pools.
- **Plain primitives gone** (?oldug): undergrowth cones/boxes/hexagon logs, cone ferns, grey boulders -> `BOULD` mossy rocks, cliff slabs and platforms (?oldledges), clods, twig and flint pickups remade. Crates, packed camp, log seats and tent use the owner's models (?oldcamp).
- **Edges**: plant/cliff kits seat on the lowest ground under them or are skipped (?oldseat); litter and pickups keep off edges.
- **Ground**: drifts and clearings instead of litter everywhere, bigger moss/sprigs in drifts, smaller leaves.
- **FARMT** (?nofar): distant mountains and islands 620-1100 m out from the owner's paper mountains; lit by sun/moon, hazed, snowed on, hidden by storms.
- **campkit** rebaked from the owner's sheets with real normal maps + camp_tent (campin.py, camp2.py, pc.py, hi3d_rebake2.py, kitpack4.py).
- Tests: set TOUCH=1, or the headless page runs out of memory. A global called FOC already exists (camera focus).

## Dec 25 a: "do them all" (Blender list)
- **Rebaked light, same look**: lighthouse 150k -> 42k triangles, Watcher 150k -> 32k, spaceship 120k -> 36k, canoe 16k -> 9k, bridges 10-12k -> 7k + far versions; all with real normal maps (hqbake.py bakes colour + normal + glow from the old heavy mesh; bridgein.py fits the owner's sheet onto the game pieces). hqLoad passes r.norm/r.ns, hqNorm(mat,r).
- **naturekit** (tools/blender/naturekit.py, vertex colours) + **NATURE** module (?nonature): fallen giant logs, lily pads, driftwood, wreck on the coast (in the sea cave), campfire logs + folded flames (?oldfire), vines + glowing signs on the hand, rune stones, rings, shrines (rest once a day: +25 energy), ruins, 2 sealed caves (neutral lore lines, owner has not chosen the Watchers' mood yet), butterflies, moths at the fire, fireflies, fish, frogs, rabbits. Signs glow at night: colour with b>=.985 and r<.6 is a light in the shader.
- Shader names starting with gl_ are reserved: the mesh silently does not draw.
- **Idle moves**: wolves shake / stretch / sniff, deer lie down, bears sit and look about (upd3D, e.ix/e.iv).
- Wreck cars have rust and dust (a black car was a pure black hole). Moss cushions back to normal size.
- Phones: vehkit, catkit and watcher pictures halved too.

## Dec 25 b
- FARMT: woods on the island slopes, sea stacks and a far lighthouse (bearing 2.1 rad, 640 m) that blinks at night.
- Hiker idles (upd3D): warms his hands at the fire, shivers when warmth < 28, looks round after 9 s; none of it with a gun, drone or while busy.
- BOULD rocks are seated on the ground as it is now (some hung in the air at gorge rims).
- Folded flames keep at least 72% brightness by day (userData.fbm).
- Checked: furniture, plants, cabin parts, buildings and cars already have baked normals (Dec 21); the ten hikers and hiker2 have none (their sheets were made without; not redone). Cliffs left as they are.

## Dec 25 c: the Watchers are friendly (owner's choice)
- Story: a giant sleeps under the island; the Watchers came to look after him, keep his hearth and the lighthouse light so he dreams. 14-day loop = he turns over after winter. Tone gentle, never eerie.
- **STORY** module + storykit (tools/blender/storykit.py, distance fields -> marching cubes): giant_face on the north summit (climbable), giant_knee (arch), giant_foot in the sea, hand = HAND. ?nostory.
- **Insides** (INT.on = cave / lh / ship) stand at x 900+, y -60; heightAt, walkable, waterAt, inWater, camFloorAt are wrapped there; INT.back = where you came in. Cave: both carved doors; two Watchers by the fire (w.cave, STORY.kinTick), a gift once a day. Lighthouse: spiral stair to the lamp, gallery outside. Ship: light picture of the giant. Fixed inside light (STORY.light), no fog (STORY.fog), camera limits in setCamOff, scenery focus stays outside (NEARP).
- Watchers outside: wave when you stand still 5-19 m away, vanish only under 2.6 m; some mornings a gift bundle lies by the tent.

## Dec 25 d-g
- **SEAS**: year one stays autumn to winter; thaw and later years bring blossom (days 1-2), summer (2.5-4.5), autumn. uSp/uSu in AUTU (leafS), uAut fades with them; falls freeze and icicles (ICE) hang when snow is deep. ?season=spring|summer|winter
- **LIFE** + lifekit: 2 foxes, 2 raccoons (night, near camp), 2 eagles, salmon at the nearest fall, orca pod with a calf off the coast; all instanced, legs/wings moved in the vertex shader (aMv). ?nolife
- **YARD** + yardkit: placeable yard_* (watchtower and treehouse to climb, smokehouse, greenhouse, hammock, wind chimes, totem, stone Watcher). In PLACE.DEF, menu Outdoors.
- **WEAR** + wearkit: Actions > Change clothes (st.outfit): pack, winter set (cold x0.55), rain set (wet x0.4).

## Dec 25 h: orange flames by day
- Flames (mkFire, so camp, built fires and the cave) write "glow" into the picture's alpha like the glowing water does (CustomBlending, alpha = 1 - opacity), so haze does not
  pale them, and the daylight shoulder in the post pass skips its fade-to-grey for glowing pixels (`1.-0.92*em`). That fade was what made fire pink by day. Night is unchanged.
- Giant's face stands higher on the summit (mouth and chin clear of the snow).
- Trailer clips are filmed with the game itself (window.CAMX + step); the trailer is not in the repo.

## Dec 25 i: hiker with weight, saves made inside
- Hiker clips (buildHiker): walk and run roll chest against hips, forearms trail, head stays level; chop rises into the wind-up, drops into the blow and recoils (every added
  curve is zero at u=.58, the calibrated strike); cast whips and settles, small rod twitches while waiting, leans back to reel; climb rolls toward the pulling hand.
- saveCollect: inside a cave/lighthouse/ship the saved spot is the one outside its door (INT.back), for the lighthouse stepped clear of the tower.
- Tested headless: treehouse, tower, smokehouse, greenhouse, hammock, stone Watcher, morning bundles, Watchers' wave.

## Dec 25 j: folded-paper menu icons
- tools/blender/papericons.py folds all 26 menu icons (one render), papericons_cut.py writes them into index.html as a second PLW_ICONS block. Old set stays: ?icons=old.
  New icon: add a function in papericons.py, its name to K in papericons_cut.py, run both.

## Dec 25 k: carved coast, sea stacks, summit crags, far ranges, axe and rod
- **Cliffs** (coast band in the world code): rows are spaced evenly along each cliff's profile (the old bunched rows were the tall streaks), then the face is pushed out by `rel(u,y)` into split blocks,
  ledges and buttresses, coloured in tilted layers with grass on whatever faces the sky. No more triangles to speak of. `window.CLFR(x,z,y)` = the same relief for the free climber (OCL.wallAt).
- **cragkit** (tools/blender/cragkit.py) + module CRAG: stack_0..5 (radius 1, height = aspect 2.2..6.3), skerry_*, arch (bent to each arch's line), crag_0..2 mossy / 3..5 snowy, drift_snow_*, axe, rod.
  Merged into 70 m chunks. Old code-built stacks are still made (same random draws, same solid shapes) but not drawn; they come back if the kit fails. The beaches round the stacks (stackAprons) are gone, surf stays.
- **FARMT**: three folded ranges and two islands (same script, ranges.json embedded), a little moon/sky light on them at night.
- Bug found: the fishing rod's mesh in the hiker's hand had been hidden, he cast with empty hands. TOOLP/TOOLG put the new axe and rod in.
- ?oldcliffs = the old coast and no crags.

## Dec 25 l: gorge walls, flames, snow blankets, lake ice, Watcher village
- **Gorges** (CRAG.gorges): a carved skin over the steep parts of all four gorges (same relief as the sea cliffs, C.crelR), rows spaced along the wall; CLFR covers it for the climber. ?oldgorge
- **villagekit** (tools/blender/villagekit.py) + VILL: Watcher village on the flattest woody spot 52-150 m out (VILL.x/z; seed 77125): 5 houses to knock on, berry soup once a day (st.vsoup), a table
  that trades 3 berries for 4 sticks + 2 flint, lamps, lantern strings, rope bridge, signs. Watchers 3 and 4 sit by the pot while you are within 34 m (w.cave.vil; the cave takes them back when you go in). ?novillage
- **Flames**: fire_0..7 shown at 10 frames a second like stop motion (mkFire setFrames). ?oldflames. **Splash**: splash_0..5 the same way at 9 fps under each fall, hidden when the falls freeze.
- **PILES**: thick snow blankets made from any mesh's shape seen from above (highest surface per cell), grown with st.snow: buildings, cars, tents, logs, ruins, village, yard pieces. Ice plates grow from
  the lake shores above st.snow .3. Test with LAB_NOSNOW=0 (the lab's clean mode erases snow every frame). ?nopiles

## Dec 25 m: bird life, flocks, cats and birds play
- **BIRDS** brain: they land mostly where the camera looks, on logs, tents, tables (`topOf` drops rays and creeps to the crest), by trees, in feeding parties; hop, peck, preen, look, sing (small synth voices).
  Startle distance depends on you (still / walking / running) and on the bird (b.bold ~40%: come closer when you sit still). Folded wings are real now (shader fold along the body).
- **BIRDS.scare(x,z,loud)** from the gun code: birds near leave, FLK flocks burst from trees in view (flockkit: the owner's birds slimmed in Blender, instanced, max 22 of each), woods quiet ~40-60 s,
  foxes/raccoons/eagles bolt (LIFE.scare). BIRDS.felled(tree) from chopping. A small flock leaves by itself every 90-210 s.
- **Cat game** (CATS case 'bird'): trot, stalk, pounce; the bird darts away (over the head, behind, up on a log) 3-7 rounds, then flies off. c.oops: ~17% of adult games pick a round where the paw lands
  (many games end before it), kittens 4%. Dead bird: feathers, cat goes quiet, "Bury the little bird". Rest between games 100-240 s (c.bcd). Bold birds start games (CATS.play).
- BUG found: window.BIRDS was never set, so cats never hunted birds and nothing outside could reach them.
- Tested headless: 40 games stepped (about 20 s each), real rifle shot, bury. Not tested: sound by ear, phone, other players' view (birds are local to each player).

## Dec 25 n: Christmas tree (the owner's model)
- `xmaskit` (18k tris, 2048 colour, 1024 normal), `PLACE` piece `xmas_tree`, free, first card in Make > Survive / Furniture and a "Place it" row in Inventory. Goes indoors and out. Saved with the rest.
- **XMAS** module: star glow sprite, 64 string lights (Points, positions sampled on the gold of his garlands by tools: farthest points), and a warm light in the LMP pair (big 2.3) that stands on the player's side.
  Material glow in kitMatOf('xmaskit'): star by height (object y > 1.93), gold parts and a little of the whole tree at night.
- Owner's 24 new Hi3D files: tools/blender/hi_lib.py (short names), hi_take.py (one piece, scaled and turned, for hi3d_rebake2). Caves, forests, locations: WAIT for the owner.
- Headless runs: more than ~60 rendered steps in one go runs the machine out of memory (black pictures): step fewer times with a bigger ms.

## Dec 25 o: the owner's nine animals are in
- `anikit` (fox 6.5k, raccoon 6.5k, rabbit 5k, eagle 6.5k, orca 5.5k, salmon 3.5k, frog 5k, butterfly 1.8k, blue fish 3.5k tris; one 3072 colour + 1536 normal sheet), rebaked from his files: hi_take -> hi3d_rebake2 -> `rigani.py`.
- **ANI** module: posed in the vertex shader. Each corner has `_sk` = (joint, how much, second joint); weights flow over the skin from sure cores (Laplace). Instance `aMv` = phase, strength, nose down, look sideways.
  Kinds quad (trot, gallop above strength 1.05-1.45), rabbit, wing, orca, fish, frog, flap. ANI.pack sends only what is near and in front of the camera.
- LIFE (fox, raccoon, eagle, orca, salmon) and NATURE (rabbit, frog, blue fish, butterflies, moths) use them. `?oldlife` = my old ones. Sounds and behaviour unchanged; foxes and raccoons now look at you and sniff with the head only.
- Eagle is turned from his standing pose into flight in rigani.py (wings out, legs tucked).

## Dec 25 p: the owner's trees in the forest
- `grovekit` (maple, oak, birch, spruce, sapling) replaces my folded-paper leaf trees (`?oldleaf`): full 12k, `_mid` 6k (computers), `_lite` 2.5-3k (phones), `_far` 600, every size baked on its own (fsim2.py slims leaves and wood apart).
  Versions made by the same warp in JS (GV / warpG) and in the far pictures (impshot.py -> groveimp.webp). aCr -2 = own leaf colours, tinted a little per tree, still turning with blossom and summer.

## Dec 25 q: all the owner's other models are in
- **HI** module (before LMP). `HI.T`: 69 pieces anyone can place from Make > "Nature & places", free (cost 0), saved like furniture (`hi_<name>`). Kits come when first needed: giantkit (redwoods, sequoia, willow, white flower tree),
  woodkit, gardenkit, rockkit, ruinkit, crystalkit, fairykit, galleonkit, headkit, footkit, roomkit (open lighthouse, open cave home); grovekit is always there. Flags: t tree, r rock, w water, f floats; [6] = several bump circles.
- Standing in for my code-made ones (`?oldprops` = mine): NATURE spots (HI.REP: arches, walls, shrines, rune stones, cave doors, wreck, lily pads, driftwood, big logs), VILL houses (HI.V), CRAG sea stacks, sea rocks, crags,
  giant's face (outside and in the cave) and foot, yard_* buildings (fantasykit), beehive and berry bush, clothes, axe and rod (gearkit, tools/blender/gearfit.py puts them in the hiker's frame).
- HI.field: many copies in two draw calls (near full, rest light). Phones load all these pictures at half size.
- Pipeline: hi_props.py / hi_trees.py (sizes) -> hi3d_rebake2 -> hipack (yaw per piece, half tiles with @) ; icons are his own pictures.
- NOT used: rope bridge (owner doesn't like it). Mine still: rope bridge in the village, rock arches between stacks, giant's knee, spaceship cabin, inside of lighthouse and cave.
- PINNED, waiting for the owner: redwood forest, other forests and fields, cave system, where the galleon and landmarks go.
- Tests: work/tst.sh copies the repo with small pictures (ROOT_=), otherwise the headless browser runs out of memory.

## Dec 26 a-e: old trees repainted, arches, lights, poses, smaller files
- a) PNT_: treekit (the owner's older trees) shows its own painted light and shade (fk from the picture against its own blur), about half keep their own leaf colour, no flat leaf cards; paper normals .45 (own leaves .25). `?oldpaint`.
- b) CRAG arches: his rockkit arch bent along each walkway (prof = its top line), trees cut off, legs down to the sea bed.
- c) HI.YL / HI.yard / LMP.glows: windows and lanterns of the yard buildings glow after dark, greenhouse has glass panes.
- d) anikit has a second pose (_PS, _PN; aMv.y below 0 blends to it): fox sits, one raccoon sleeps by day (wakes at 2.3 m), eagle 2 perches on dead treetops and stacks (seatE), RB 5-6 are young rabbits that follow RB 0.
- d) HI.CL clusters (rhododendron bank, ferns, wildflowers), HI.own: every planted bush and tree has a size of its own; rhododendrons are two halves back to back (`half_` = his single one).
- e) `packglb.py glb|webp|plain`: 16-bit positions, 8-bit normals, kit pictures as webp; DEQ in mLoad unpacks. ALWAYS run `packglb.py glb` + `webp models` on new kits (hipack writes plain + jpg). `plain` turns one back for the Python tools. char0-9 and hiker2 have their own loader: left alone.
- Models 255 -> 144 MB. Originals before packing were only in the container (/home/claude/orig).
- Owner asked (Dec 25, 22:05) for new roads toward every corner with trailheads, trails to the coast and inviting trails inside the map; then "we'll catch up on that tomorrow". Built: Dec 26 f.

## Dec 26 f: new roads and trails (approved plan)
- 4 roads from the ring road to a trailhead in each corner, 13 named trails and 7 short beach links, 3.6 km. Data and helpers: TRN (before trailDist); everything that stands along them: TRAILFX (before WEAR). Only on seed 7; `?nonet` off. Route tools + net.json: tools/blender/trailplan. Furniture: trailkit.py -> trailkit.glb (packed).
- Seeded world is unchanged: TRN.pre=true makes gridH/slopeAt/walkW read the ground from before the paths (GHp, SGp, WKp) until TRAILFX.go() switches over (after VILL, CRAG, NATURE, STORY). TRN.dy(x,z) = how much the ground moved. Checked: village, giant, ruins, trees, cars on the same spots.
- Ground: WORLD_.grade() (small cuts and fills, two paths that meet share one height, one notch through a bank at -157,15). Trees on a path: it.nt (gone, but still counted). Plants, rocks, twigs: put(), TRB, UGROCK, sweep().
- Paths use the dirt tile now (pmG in the ground shader), also the old trails.
- Placed things from old saves follow the ground (PLACE.make). st.trl = bits of trails walked (toast with name + metres, name on the map). Names are mine; owner may rename (INFO/D rows in TRN).
- Checked headless: every route walkable end to end, no water, van drives all four roads. Steepest path bits about 1:1 near the south shore. Not checked: phone speed, multiplayer.


## Dec 26 g: the Watcherwood (redwood forest in spot A) and three walking loops
- Owner picked spot A (West Woods) for the redwood forest "because of lore". KEEP SPOTS B (Whispering Cave coast, about 148,-62) AND C (south-east road, about 92,88) FREE for his other ideas: only a loop trail each for now. Map: tools/blender/trailplan/groves.py.
- RWD (after TRN): 84 of his redwoods + 187 bushes, ferns, logs, laid out by trailplan/redwoods.py -> redwoods.json. The trees that stood there are it.nt. RWD.k(x,z) = how deep in the forest (0..1). Drive-through tree on the North-west road at (-114.8,-34.9). ?noredwood: off.
- Redwoods are WTREES items with it.rw (kinds r_*, material from giantkit, far pictures models/redimp.webp from impshot.py at 256 px). Not choppable. Seeded placing skips it.rw. A late giantkit triggers a second swap.
- WOODFX: undergrowth (HI.field), the clearing of the oldest tree (stone Watchers, rune stone, glowing mushrooms), mist, soft shade light, first-visit line. Lore lines there are mine: "one tree for every year the giant has slept".
- Loops: Watcherwood Loop, Hidden Lake Loop, Gorge End Loop (appended to TRN, so st.trl bits stay valid).
- FIXED an old bug: far tree pictures were merged by position.uuid, which r128 attributes do not have, so every far tree of a set showed the first tree's picture.
- Checked headless: van through the drive-through tree and up all roads, every route clear, village and giant unmoved, day and night shots. Tree triangles in the forest about 1.1-1.2x an ordinary wood on phones. Not checked: a real phone, multiplayer.

## Dec 26 h: the caves under the giant (all eight rooms, plan Cave_plan approved with "do it all")
- DEEP (after STORY): one inside, INT.on 'deep', at x+1200, z+1000, floor -60 and down. Rooms: mouth, Echo Hall, Crystal Gallery, Underground Lake, Mushroom Garden, the Heart, Watcher Burrow, Root Cathedral. 344 m. ?nocave: off.
- tools/blender/cavegen.py <models> <layout.json>: distance field -> deepkit.glb (deep_0..7 sections with painted light, deep_nav = every half metre you can stand on) and trailplan/deep.json (things, lanterns, light shafts; pasted into DEEP as D: rerun means pasting again). doorkit.py: mouth, root gap, hatch, ladder, heart, veins, daylight.
- Doors: DPD (before trailDist): mouth on the Whispering Cave Trail by Hidden Lake (148.5,-46), roots of the oldest tree (-153.4,-18.9), hatch behind the village (-95,-87). A fourth way: crack between the Crystal Gallery and the Watchers' hall (INT 'cave'), opened from the gallery (st.cvc).
- Correction to what the plan said: the two old cave doors were never sealed, they already lead to the Watchers' hall with the giant's face. So the gallery joins that hall.
- Kit loads when you come within 22 m of a door. Only the room you are in and its neighbours are drawn. st.cvr = rooms seen (bits), st.cvd / st.cvh = soup / Heart once a day.
- The no-weather box (INT.room) can now be moved and deep: P.cx, cz, dy in STORY.enter.
- Checked headless: walked end to end, every room and spot reachable, all doors both ways, canoe, save while inside, village/giant/trees unmoved, day and night shots. Not checked: real phone, multiplayer inside, sound by ear.

## Dec 26 i: play-through fixes, batch 1
- One build menu: the old text panel `#bp` is out of the dock (`dockOpen('bp')` opens `makeMenu()`). First tab is **Camp** (axe, campfire, tent, fire ring, seats, hammock, lights, sheds, pack/set up camp); new **Food** tab; `makeMenu('live')` still works (= camp). Christmas tree moved to the end of Furniture.
- `FOOD` (before `paintInv`): everything edible at the top of the inventory. Berries +12, fish 45 cooked / 12 raw, lake fish 100 / 20, meat 55 / 15, can 35. Cooking = lit fire or stove within 3.5 m. Auto-snack only under 20 food.
- Tent icon: `tools/blender/icon_tent.py`, inlined as `ICO.tent`.
- `fireSeat(o,x,z)`: fire pits lean with the slope; a new campfire looks for the flattest spot in reach.
- `PILES`: each roof blanket knows its building (`userData.b`) and hides while you are inside; icicles near the room are dropped in the vertex shader (ROOMU).
- Aurora: `NG.dev.aurK` 3 -> .62, screen glow factor 1.1 -> .22.
- `ruin_arch` is seated by its whole footprint, not a 1.4 m circle.

## Dec 26 j: storms that matter
- Bug found: particles used the full scene fog, so in the fog of a heavy storm rain, flakes and leaves faded to nothing (and were ~1 px wide on a phone). Fog on particles is capped (.028), sizes grow with the storm, and `wxNear` is a close layer in front of the camera.
- `rainPlan()` is the storm calendar of the 14-day year: big ones (`big:1`) are the rain storm on day 2, the gale on day 5, rain on days 6-7, blizzards on days 9, 10-11 and 12. `bigCurve` = calm, warning wind, fast front, long peak. `W.kind` can be `gale`; `W.big`, `W.k`, `W.v`.
- `window.GALE`: forecast chip (#gale), wind push and drag, soaking (`st.soak`), storm cold (an unsheltered peak empties warmth in ~110 s), fires burn down 4-7x faster unless in a cabin, falling boughs (-18 energy, then +6..8 sticks), leaf balls, lightning and thunder, boughs left behind afterwards. Shelter: tent, van, cabin, any roof. `?nogale`.
- Model: `tools/blender/stormkit.py` -> `models/stormkit.glb`.

## Dec 26 k: animals
- `window.HUNT`: one place for shots on every animal (wolf, deer, bear, fox, raccoon, cat, owl, rabbit, eagle, birds). `hit()` tests head/body/leg, `flinch()` is the jolt of a hit (hop, twist, yelp), `kill()` hands the bones to a small ragdoll (`doll`). Carcasses sink after skinning; animals come back later (`back`). Your wolf and tame cats can't be hit.
- `window.CRIT`: fox and raccoon on real skeletons. `tools/blender/critrig.py` straightens the owner's models, bakes the bone weights and writes `fit` joints -> `models/critkit.glb`; they run the wolf / bear clips in CH3D with the planted-paw leg rig QR. Fox: trot, sniff, listen, mouse pounce, sit, groom. Raccoon: one at a time, every 3-7 min at night, begs, digs, steals berries from crates. `?nocrit` = old ones.
- `window.LURE` + Actions "Set out food for animals": fish or meat on the ground lures a lone wolf. Trust `st.wolfT` (+26..38 a meal, -6 if spooked); at 100 it sits and you hold out your hand. Fox and raccoon may take the food.
- Wolves only disappear out of view (`wildHid`). Cats: new walk and trot (paws planted while they carry weight).
- Weather pause from the end of a year no longer lasts the whole next year. Lily pads: small, many sizes.

## Dec 26 l: trees, rhododendrons, giant log, hammock
- `tools/blender/lodfix.py`: new light versions of oak, maple, birch (`_lite` = what phones show up close, `_far`), rhododendrons, fern, sequoia with flowers, white flower tree. Parts are sorted by colour, leaves are closed into solid lumps (voxel remesh) then thinned; plain decimation had torn them into shards. Rewrites grovekit, woodkit, giantkit.
- DRESS on phones: small ground things now take their colour from a colour-chart texture (`palMat`), because vertex colours kept coming out black on the owner's phone. Watch his next screenshots.
- `LOGT` + `RWD.log`: the one giant fallen redwood with the tunnel, scale 4.2, across the north-west road at (-123,-62). Drive through, counts as a roof, rest inside; the top is clipped while you are in it. The small tunnel logs became plain redwood logs and "Hollow log" left the build menu. The standing drive-through redwood is still at (-115,-35) on the same road.
- `HAM`: lie in the hammock, it swings; use again to nap or sleep.
- Phones show full trees to 23 m (was 18). Hiker's idle arms-out stretch is a small shrug. No more "scramble down the rocks" inside houses.

## Dec 26 m: faster start
- `tools/look-lab/loadprof.py [secs]`: what the first minute costs (JS profile, long pauses, shader count, model order).
- `SEGIX`: exact but ~20x faster "distance to nearest road or trail". World build about 40% shorter; the seeded world is unchanged (cmpnet).
- The mirror no longer uses a clip plane (three.js built every shader twice for it and swapped them each mirror frame): the mirror camera's near plane lies along the water. Shaders 126 -> 69. `?clipmirror` = old way.
- `LOADQ`: models round the camp first (N1), then the rest; built one at a time, with 220 ms between them while playing. `?noqueue` = all at once.
- `?autostart` holds the loading picture (gold bar) until N1 is in place and a few frames were drawn, at most 30 s + 9 s. `?nohold` = off.
- intro.html fetches the camp's models while the video and menu are up (web only). plantkit was loaded twice: now once.

## Dec 26 n: coast, giant's face, arches
- `tools/blender/coastkit.py` -> `models/coastkit.glb` (own class-M shapes, colours turned into a colour chart picture in `VERGE.chart`): turf over edges, hanging leaves, heather, dune grass, wind pines, berry bushes, thrift, tide rocks, kelp, roots, moss, urns, column, cairn, bowl, reserve board, rope posts, bird box, antlers. All plants have `_far`.
- `VERGE` places it (own random row, nothing else moves): five plant communities that change along the coast, cliff lip and walls, beaches and tide line, a planted strip 5 to 35 m inland, tops and sides of the sea stacks, giant's face (hidden when snow > .45), foot of the grey peaks, all three ruined arches with old things and a readable board. `?noverge`: off. Points on real meshes come from `rays()`.
- Cliff-top facets take the meadow's own colour (was one bright green). Open ground blends 86 % smooth, rust patches are amber brown, desktop litter tile no longer switches in 9 m squares. Giant's hill is green in summer. Sea glow softer and less saturated. Sea stacks lean a little.
- Grey peaks (WMT): lowest ring is pulled 1.2 m into the ground all round.

River plan (waiting for the owner's OK, nothing built): `tools/riverplan` (rmap.py draws the map from map.json, rplan.py finds the routes, rgo.py lists the five rivers, rivers.json has points and water levels). Run from that folder.

## Dec 26 o: five rivers
- `RVX` (before `let MTS`): Redwood River (into the pond, `Lake Run` on to the big lake), Long Bend, Ember, Heron Creek, Giant's Run. `?noriver`: off. Routes: `tools/riverplan/rgo2.py` (map.json + obst.json dumped from the game with `?play&noriver`).
- `RVX.carve` runs at the end of `grade()`: water level = lowest of the banks going downhill, cut into pools with rapids (< .42 m) and falls. Coast cells keep the difference in `RVX.DL` (added in `hAt`). Layout code never sees it (TRN.pre / OLDG); what stood in the water goes through `TRN.d`. Redwoods step aside.
- Bridges `RVX.D` (also in `bridgeDeck`, `walkW`), falls `RVX.F` (spray, louder stream sound), stones `RVX.rocks`; `VERGE.rivers()` places coastkit `rv_*` pieces and bank plants.
- `RVX.strip`: fine ground strip per river, coarse ground triangles under it dropped (`hide`). Water = waterMat with aS > 8900 (own look in the shader).
- IMPORTANT: Dec 26 n had shifted the seeded world (one `wr()` less per cliff-top facet: village, ruins and some trees moved). Fixed; the `wr` row continues from fixed numbers after the coast band when rivers are on. Always run `cmpnet` after touching the WORLD block.
- `TRAILFX.sweep` no longer touches the coast ground (`band`): it tore holes in cliffs near beach trails.

## Dec 26 p: one kind of weather at a time, leaves that wax and wane (owner's wish)
- `DRYK()`: leaves (leaf storm and the few drifting ones) are gone before rain or snow gets thick and return after it. Rain and snow never overlap (a change of kind starts from 0). GALE makes leaves only when the storm is a gale.
- `LEAFY()`: leaves left to fall by day of the 14-day year (most on days 4 and 5, none in winter) with a bit of luck per day. `LEAFW()`: waves of 30 s to 2 min with lulls; in a gale they follow the gusts. Gales now show about half as many leaves as before, hardly bigger. The Look Lab's leaf switch ignores the season, not the waves.

## Dec 26 q: signs you can read, glowing stones, lamps at the old houses, a cosy leaf fall
- `SIGN.show({title,sub,text,rows,img,tone})`: the panel for anything readable (trailhead maps, sign posts, the reserve board). Any key / tap / walking 1.2 m away closes it. New readable things should use it, not a toast.
- Arches stand .46 deep (`HI.REP.ruin_arch` and `VERGE.arches` must match) with stones and moss at the feet. `ruin_wall` is left out until the owner has a plan (`?walls` shows them; the random draws are still made so nothing else moves).
- Rune stones: glyph glow by day and night in `kitMatOf('ruinkit')`, halo + real blue light from `VERGE.runes()` through `LMP`.
- Old houses (cabin, shack, radio tower): `lampkit` lamps outside the door and on the inner walls, placed by rays after `packLoad('westkit')`; always lit.
- `gale` is now "Leaf fall": many leaves, light wind, no boughs, no damage, no cold, no dark (`cz` in `stormTick`).
- `LEAFLIT(material)`: thin leaves went black on the phone because the chip reports the wrong side of tiny triangles. Used for palms/dress plants and the coast kit; `kitMatOf` lambert kits got the same.
- Bank grass takes the meadow colour (`RVX.grass`), dune grass has fuller far shapes.

## Dec 26 r: realistic river water
- `tools/blender/riverwater.py` bakes `models/river_w.png` (ripple normals from Blender's ocean modifier + height) and `models/river_f.png` (R torn foam, G bubbles, B falling strands).
- `RVX.strip` (second half) builds the mesh: rows every .25 m, 15 points across, attributes `aFl` = flow x, flow z, depth, foam; `aSt` = steepness, fade, distance along the surface, metres across; `aC` = -1..1 across. Level is smoothed between falls; falls are thrown in ragged tongues; the flow parts round the stones and leaves wakes.
- `RVX.mat(WU)` is the river's own material (no longer `waterMat`): two-phase flow map in world space, depth colour, mirrored sky/woods, foam, strands. Old river branch in `waterMat` (`vS>8900`) is unused by the new rivers.
- The sea: foam no longer fills river mouths and lagoons (milky white water at the beach), and surf uses the torn foam map.

## Dec 26 s: paper maps, island model, calmer menu
- `PMAP` (after VILL): nine paper maps, each one area with a red ring, trail names and directions in words, no "you are here". They hang inside the old houses (rays find a flat piece of wall; `WORLD_.INS` = INSIDE), one on a post at Ember Hollow. Found maps = bits in `st.maps`. `PMAP.open(i)`, `PMAP.island()`, `PMAP.shelf()`. `?nomaps`.
- Next to the first camp: a relief model of the island in a wooden box (from `gridH`), opens a drawing of the whole island without a position. The live map and its fog are untouched: still uncovered by walking and mostly by the drone.
- Menu: warm wood theme in one CSS block ("Dec 26 s" in the first style tag), one row of tabs, no all-caps, nothing of the game shining through. Map page = Paper maps / Drone map.
- To add a map: a line in `DEF` (append at the end, bits are positions) and one in `HANG`.

## Dec 26 t: wolf and cats ride along
- `RIDE` (after PMAP, ticks after `visuals` so it has the last word on `a.g`): your wolf and following cats within 9 m hop in when you sit in a car (car slower than 2.5), hop out with you. `SEATS` per model: wolf window, two cat windows, roof spot; a fifth animal rides unseen inside. The head bone is put at the window, the body stays inside the closed paint model. `a.ride` set = `updatePets` / cats' `think` leave it alone. `?noride`.

## Dec 26 u: baked soft light, breaking waves, splashes, ancient place (owner: "everything but the car insides")
- `tools/blender/aobake.py kit out.png` (Cycles AO, each piece on its own, ground under it) then `aoapply.py kit ao.png .75` multiplies it into `<kit>_color.webp`. ONCE per kit, from the untouched sheet in git (before Dec 26 u). Done: westkit, roomkit, cabinkit, furnkit, buildkit, ruinkit. No cost at run time.
- `SURF`: three ribbons of rollers round the whole coast (`P` = shore line points [x,z,nx,nz,cliff,room]); rise, lean, break and run out in the vertex shader; same clock in JS for splashes at cliffs, stacks and river falls. `tools/blender/splashsim.py` -> `models/splash_film.webp`. `SURF.fire(x,y,z,size,seconds,width,alpha)`. `?nosurf`.
- `oldkit` (`tools/blender/oldkit.py`: blocks laid one by one, chipped copy baked onto the light one) and `OLDP`: gate, round floor, pillars, altar, broken wall in the woods near a trail; three lone remains at `NATURE.old` where the brick walls were. `?noold`.

## Dec 26 v: habits, hands, cloth, gusts, the knee
- Soft light baked into 9 more kits (campkit, fantasykit, bridgekit, rockkit, lighthouse, galleonkit, headkit, handkit, footkit; amount .7).
- Clips: wolf yawn / scratch / curl / dig, deer shake / scratch / nibble, bear shake / yawn / rub (back on a tree, only with a tree within 1.5 m). Chosen in `upd3D` (idle list; a sitting wolf goes yawn, scratch, curl over 46 s).
- Hiker: `ACT.play('pet'|'readmap'|'stretch', seconds, x, z)`; `HOP` = stepping in and out of a car; the map in his hands is a sheet on the chest bone.
- `CLOTH`: films from Blender's cloth simulation (`tools/blender/clothsim.py` -> `models/cloth.json`: flag, pennant, blanket, sail). `mk(type, picture, size)`. Flags on lookouts, trading posts, lighthouse; washing lines at cabins; pennants and tiny washing in the Watcher village; mast, sail, lamp and barrels at the wreck. `?nocloth`.
- `TREESWAY`: gusts (`gw`) travel through the woods along the wind.
- `kneekit` (`tools/blender/kneekit.py`): the giant's knee as cracked, mossy stone, same place and size as before.

## Dec 27 a: a new treehouse, phone buttons, the speck finder
- `housekit` (`tools/blender/housekit.py`, `prev` = pictures only): yard_treehouse, _mid, _far, one 2048 sheet. Tree and cabin are procedural; the leaves are the oak's clumps from grovekit. Same place and footprint as before, deck at 2.9 m. `KIT('yard_treehouse')` = housekit (fantasykit still holds the old one).
- `YARD.TOP.yard_treehouse`: porch and side deck to walk on (`boxes`), circles for cabin, trunk and rope rail at deck height, gap at the ladder (u 1.55).
- `kitMatOf('housekit')`: leaves (strong orange) lifted, light floor, only the pale yellow glass glows at night.
- Phones: the open icon column makes more columns and ends above Act / Use / Run (`--dkw` = its width, moves #dockPane). The hide-controls eye sits left of Actions.
- `SPECK` (DEV > Weather > Find specks): paints small ground things in one flat colour per group with a list, grass hidden. For the black specks, which show only on the owner's phone and were never reproduced.

## Dec 27 b: treehouses that differ, with rooms; everything sways; the black specks
- **Black specks: found.** `labFacets` (every 2 s, new meshes get a shade per facet) wrote `Math.min(1, ...)` into colour arrays. Kits loaded from .glb keep colours as 0..255 bytes, so all of them became 1/255. The lab uses .json copies (floats), which is why it never showed there. Fixed with `mx`. **Test phone things with `HASH_='?lowmem'` (real .glb path), not only `#lab`.**
- `HOUSES`: treehouse = tree (4) x cabin (4) x deck (3) x mirrored (2) = 96, number in `it.hv` (saved as 7th value). `pick()` takes the one least like those standing. Names from tree + cabin. "New look" and "Move it" in the bar after placing.
- Kits: `housekit` (cab_, in_, door_, deck_) and `htreekit` (tree_), both from `tools/blender/housekit.py`; its /tmp/house_meta.json is pasted in as `META` (door, walls, lights, bed, furniture circles). `HI.load('housekit')` brings both.
- Room: joins `PROPS.bld` (room, isIn), own clip plane per house at 1.7 m above the floor, `uCut` paints cut boards as wood. Door swings by itself. Bed: sleep or nap.
- `FLOORS.fell` is used to take away trees that would grow through a treehouse.
- Sway: `HOUSESWAY` (only above 4.9 m), far picture trees (`mkImp`) now sway with the same gusts, `WINDY(material)` for ferns, rhododendrons, flowers, reeds.
- `tools/blender/fillsheet.py`: fills the empty black between UV islands of the kits' pictures (dark edges on small and far pieces). Run it on new kits.

## Dec 27 c: dev spawn
- DEV only, Menu > Map: tap the drone map, card button "Dev: spawn here"; list "Dev: go to a place" (`fill` in the wm block); "Dev: whole map" (`WM.all`, FOW.over / FOW.seen wrapped, the saved fog is untouched). `devSpawn(x,z,name)` finds the nearest dry, open, level ground within 60 m, gets you out of car or canoe, brings the wolf. `?play` links switch DEV off.

## Dec 27 d: cabins on the ground, rope bridges, trail pieces
- `cabkit` (`tools/blender/cabkit.py`, uses the builders of housekit.py; `prev`, `prev icon`): body_/in_/door_ 0-3 (logs, stone and thatch, timber and slate, upturned boat), porch_ 0-2, yard_ 0-2, step_ 0-2, arch_ 0-1, logx, rb_plank/2/side/post. /tmp/cab_meta.json is pasted in as `MC`.
- `HOUSES` now does both kinds: `yard_treehouse` (floor 2.9) and `yard_cabin` (floor .45, 72 looks). `plot()` = how uneven, max 1.05 m; `settle()` seats it by its highest corner; `WORLD_.inBld` also answers for cabins (no grass, plants).
- Rope bridges: `relink()` joins treehouses 2-19 m apart, one per side (front, left, right), `uGap` cuts the rail open. `HOUSES.BR`.
- `TRAILP`: rock steps on steep path, 9 mossy arches, up to 8 logs across water (walkable). ?notrailbits

## Dec 27 e: things that break, big weather, bare winter trees
- `breakkit` (`tools/blender/breakkit.py`): chip_, plank_, ice_, rock_, snow_, half_, halfb, crate, barrel, crack_0-2, hole, split (struck tree), front (storm front, 1/20 size).
- `BREAK`: `burst(x,y,z,{kind:n},{v,up,s,life,dir,flat,ry,w})` = flying pieces with simple physics. 27 crates/barrels by old houses and trailheads, `st.smash[i]=day`, back after 4 days. Felled trees break into halves on landing. Ice: `iceAt`, shore plates carry you when snow > ~.75; strain per 1.15 m cell, cracks, hole, you drag yourself out soaked. ?nobreak
- `BIGW`: `front` (uses rainPlan, comes in during the "storm in x min" time; drawn with a depth just in front of the sky so fog leaves it alone), `target()` lets GALE.bolt hit a tree (38 %, max 4 per session, burns 85 s and warms you), `slide()` avalanches (snow on the ground, player above 5 m, every 2-4 min). ?nobigw. DEV > Weather: a button for each, plus Frozen lakes and Next season.
- Winter: `AUTU.uBa` drops up to 90 % of the leaf facets of leaf trees (evergreens keep theirs), `uSnB` swells the tops of boughs with snow. Treehouse trees follow blossom, summer, winter too.

## Dec 27 f: two old halls, village life
- `HALLS` + hallkit0-2 (tools/blender/hallkit.py; `prev` = pictures, `rest` = only the small things). The Root Crypt (mound at 2.5, 122) and the Drowned Temple (mound at 88, -7), each with a little sign at the nearest trail. Light is baked in Blender from real lamps (point lights, float bake, lifted darks); walls are one-sided. Insides are STORY.P places 'crypt' and 'temple' (INT.on).
- Crypt: lever in the side room on the left opens the gate, stone Watcher, chest (Ember Stone: wLoss x .67), crystal nook gives 3 flint a day. Temple: bells big, small, middle; crystal flares, chest rises (Moon Shard: wading chill x .3). st.hl bits, st.rel bits.
- bake(): the object must stay where its lamps are (`lite is None` moves it aside). `userData.labT=1` keeps the paper steps (labTint) off soft baked light.
- Village life (`VILL.life`): four Watchers (two more are made when you come near): cook (vstir), fisher (vfish) at the nearest water, sweeper by day / lantern round by night, a small one. Fisher and small one sleep on mats at night. Kin in the caves still use WATCHERS 2 and 3.
- Dev map: Go: Village / Root Crypt / Drowned Temple / Caves.
- ?nohalls

## Dec 27 g: new hikers and a wardrobe
- hikerkit (tools/blender/hikerkit.py; `prev` = pictures): head_0-2 (with forearms and hands), body_0-3 + hat_0-3 (flannel, parka, raincoat, explorer), pack_0-2 (day, big, satchel). Same T-pose frame as hiker2, so any mix fits. Lights: baked AO, plaid and knit are shaders in the bake.
- `WEAR` rewritten: joins head + hat + clothes, KIT.reskin, head parts bound to the head bone only; packs hang on the chest bone. st.who (0 = the owner's hiker2, 1-3 new, default 1, also plw-who), st.outfit, st.pack. Actions > Change clothes opens the Wardrobe panel (WEAR.open).
- hikerkit is loaded first instead of hiker2 (1.4 MB instead of 3 MB); hiker2 loads only when picked.

## Dec 27 h: intro centred, living title screen, played music
- tools/intro/prep.py makes everything from the previous audio/intro.mp4 (git blob 416789f2, 1280x720): the video grown to 1446x720 so "Riftwood" (centre x 722.5) is in the middle; intro_end.jpg (no flying leaves); title_fire.webp (54 frames, 9 per row, 24 fps, loops); title_watch.webp (clean background, body, face, roof edge, 4x size).
- audio/title.js (in audio/ because the APK workflow copies that folder): `TITLE.show()` draws the living scene on #stage, `TITLE.music()` plays the generated music (pads, thumb piano, Watcher hum, fire crackle; key from the end of the video), `TITLE.leave()` on Start. Menu starts at 7.2 s of the video, crossfaded, sound too.
- intro.html menu is now a low bar; the guide is behind "How to play"; Sound button uses plw-sound. All title pictures: object-position / background 50% 15%.
- Dec 27 i: title aurora moves: title_sky.webp (left: sky without aurora, right: mask of open sky, both made by prep.py), `aurora(t)` in audio/title.js draws two folding curtains, 280x90, masked. No comb: columns are exactly 2 wide.

## Dec 27 j: loading
- `BOOT` (top of the main script, only with ?autostart): while the loading picture is up every setTimeout goes on a clock of its own that skips waits when no model is being read. Same order, no idle time. Ends when TRAILFX, VILL, VERGE, PMAP, HALLS, CRAG are ready and its clock is past 40 s (about 10 s real), or after 45 s. BOOT.RS = the real setTimeout. New parts with a long start timer need nothing extra. ?noboot.
- `WARMUP.run(cb)`: grass and litter all at once (BOOT.flood) and one drawing in six directions, before the picture lifts and behind the dark curtain of devSpawn.
- PMAP: the wall spots of the paper maps are a table now (WALLS); the rays that found them froze the game for about 23 s after every start. ?maprays searches again (needed if a building moves).
- World script: tree thinning with a counting tree, gau() early out, no coat clean-up for stand-in animals. World unchanged (cmpnet).
- intro.html fetches all kits while the title is up (web only).
- tools: ../work/lp.py = load profiler (not in the repo).

## Dec 27 k: Riftwood Studios, then Paper Trails
- tools/intro/letters.py (Blender, Fraunces font, OFL): 'Paper Trails' with a vine and 'Studios'. tools/intro/title.py: scene without letters (title_plate.jpg), Riftwood cut out (title_logo.webp), open sky (title_sky.webp), the video with "Studios" (1.5 to 2.9 s) and its sound sinking from 5.9 s (10 s long now). Order: prep.py, letters.py, title.py, all with the old intro.mp4 (blob 416789f2).
- title.js `title(t)`: Riftwood Studios fades at 2 s of the living scene, Paper Trails wipes in; ?menu shows Paper Trails at once (`TITLE.named`). Music: fire and night air first, notes 1.7 s later.
- intro_end.jpg (the game's loading picture) carries Paper Trails.

## Dec 27 l: dev = the players' game; gun table
- `intro.html`: the Dev button asks for the password right on the title page (`DV`; same hash as `DEV_HASH`, tools/set_dev_password.py changes both), no loading before or after. Start always opens the game with `&autostart` (BOOT/WARMUP), also for dev. Dev on takes `?play` out of the address for that visit.
- Dev no longer brings back saved sliders: `DEVKEEP` ("Keep my changes" in the Visual Lab panel, off) for light, grass, low fog; `DEVEASY` ("Never hungry or cold", off) for hunger and fainting. Preset and map number live in sessionStorage. Saved grass and low fog also leaked into the owner's normal game before.
- Trees' wind is set before the "grass off" exit in GR.tick (grass off used to stop all trees).
- Gun table: at camp (was: near the saved position), 2.4 m from the island model and map post (`GUN.table`, `PMAP.at`), checked both ways.
- Test: DEV with bad saved settings (grass off, seed 9, exposure .5) = same picture, seed, table as `?play`.

## Dec 27 m: the caves, second build (owner: "too low poly, empty, make it alive like the outside; love the rooms")
- Same rooms, way, things, doors, saves. `tools/blender/cavegen2.py <models> <layout.json>` (+ `cave_stream.py`; 25 s, no Blender needed) makes `deepkit.glb` (200k triangles, .2 m rock with ledges), `deep_air.png` (how much air per metre, x across, y*104+z down) and D (paste: ../work/ed_b24.py). `cavebits.py` (bpy) makes `cavebits.glb`: bit_0-22 = gravel, stones, crystal shards and clusters, mushrooms, moss, ferns, hanging stones, roots, leaves. 19,000 of them, placed and lit by cavegen2 (deep_c).
- deep_N: COLOR = painted light x rock, UV = moss, trail; UV2 = daylight, wet. Daylight is separate, so `uDay` (sky()) follows sun, dusk, night, storm, lightning. DEEP.X = the shared numbers for all cave materials (rockMat, bitMat, watMat, beams, falls, mist).
- 17 cracks to the sky (D.cracks): beams, dust; rain, snow, leaves and splashes fall through them. Stream from a spring in the Echo Hall through the gallery into the lake, a high fall into the lake, 4 pools, brook sound.
- Lake door and roots: no button. walkIn / walkOut (DEEP), dark for a moment, camera stays behind you. The hatch and the crack keep their buttons. A real hole in the ground is not possible: the land is one height per spot, so the cave stands elsewhere.
- Camera: `DEEP.cam` keeps it in the air, camTick swings it behind you while you walk (2.6 s after your own hand), pulls back in high rooms. Pitch and zoom free inside.
- Outdoor rabbits, butterflies and the wolf pack used to follow the player underground (glitchy): off for every INT. 5 calm rabbits of its own (S.rab). Outdoor rain in front of the lens is off inside.
- Checked: every room, dock, ladder and exit reachable; 0.7-1.6M triangles; build 91 ms on the test machine. Not checked: real phone speed, sound by ear.
- NOT redone yet: the Watchers' hall (INT 'cave'), the Heart model, the giant mushrooms. Enemies: the owner brings them.

## Dec 28 a: the wreck, the lighthouse inside, doors, towers, light in the old stones
- WALKG (index.html, data models/walkgrid.json, made by tools/blender/walkgen.py + walkgen_models.json): models with several floors you can walk on. It wraps heightAt/waterAt/inWater/blocked. A rock top more than 1 m above your head is not the floor. ?nowalkg
- PLACES: the owner's galleon replaces the small fishing wreck (hold, deck, ladder, five chests, taken ones kept in PROPS.taken). HULLU cuts the sea and the breakers out of the hull. Lighthouse interior = his roomkit tower_lighthouse in STORY place 'lh', entered at the three doors; hatch ladder to the lamp room. Doors that swing (cabin, shack, radio hut, outhouse, water tower shed, lookout). Radio mast nest and lookout cabin can be climbed to. ?noplaces
- tools/blender/liftdark.py lifted near-black patches of galleonkit and westkit textures (run once).
- Coast things are drawn up to 260-300 m and grow in at the edge of their range instead of popping.
- GLOWADD + tools/blender/glowmask.py -> models/<kit>_glow.webp (ruinkit, oldkit, headkit, handkit, kneekit, footkit): light only in the carved lines. GLOWRUNE draws rows of runes on the walls of the two halls in the shader. ANCIENT: pools of light on the ground, rising specks, halos, light coming out of the cave doors. ?noglow
- FOUND: snowify() named shaders after the text of onBeforeCompile. All kits share that text, so ruins got the plain wood shader as soon as the number of lights changed, and the blue signs went dark. The key now carries the material's own key too. Any new material hook must set customProgramCacheKey.

## Dec 28 b: undergrowth everywhere
- tools/blender/wildkit.py -> models/wildkit.glb (no Blender needed; then packglb.py glb): grasses, ferns, ivy, trunk ivy, hanging vines, brambles, branches, logs, stumps, mushrooms (two kinds that shine), flowers, heather, berries, boulders, bent pines, and ten beds (w_patch_*, 2.4 m, many plants grown together; the far shape is built from the light shapes of the same plants).
- UNDERG (index.html, ?nowild): what grows follows the ground (wood, open, wet, high, snow, rock); kinds stand in drifts; turf is laid on the ground itself (WILD_turf); ivy lies on cliffs; vines hang over edges, cave doors, arches. Own random stream, the rest of the world is unchanged. Makes room for the camp and closed cabins (room()). About 26,000 things on phones, more on computers; drawn to 45-90 m; not in the water mirror.
- Plants ask solid(), not blocked(): blocked() is also true where the ground is only steep.
- Test trap: window.CAMX pictures show no undergrowth near the hiker (the game's own camera decides what is near). Use the real camera (go()).

## Dec 28 c: quality pass on the models
- Audit (share of near-black surface, picture points per metre): cabkit, housekit, htreekit, halls and breakkit were the blurriest (11-30 px/m) and 35-50 % black. tools/blender/relight.py fills near-black patches with the shaded colour of what is round them (cabkit, housekit, htreekit, hallkit0-2, breakkit, rockkit; run once each).
- DETAILADD (DTK = strength per kit; models/paper_detail.webp, `relight.py detail`): paper grain from three sides, fades by 21 m, not on lit windows. Also gives those kits the sky's share as a floor (uAmbK). ?nodetail
- labTint's colour steps rounded red, green and blue separately: purple and green blotches in dark textures. Dark parts now step brightness only; bright parts as before.
- BOOT waits for UNDERG. Start-up on the slow test machine 67.8 -> 72.1 s.

## Dec 28 d: last details
- Windmills can be climbed too (nest() at 2.55 m, wheel turns above it).
- WALKG.free: if every step from where you stand is blocked, you go back to the last spot with room (or p.home). Checked with long random walks on the deck, in the hold, lookout and lighthouse: no falls, never stuck.
- Undergrowth right in front of the camera fades out. Glow and grain pictures are one channel (a quarter of the memory).
- Not checked: speed and heat on a real phone; sound by ear. No doors yet on village and toadstool houses, smokehouse, greenhouse.
- For the owner to choose: camp tree look A/B/C (sheet made Dec 27).

## Dec 28 e: the owner chose tree look A (folded paper)
- Every leafy tree is a LEAFKIT tree again (`ABT`): his oak, maple and birch in their light shapes (lumps, loose leaves) and the layered autumn trees are out. Within 45 m of camp the pines with gappy clumps (redwood_olive, pine_bonsai, pine_scots) are leafy trees too. Evergreens, redwoods and snags elsewhere as before. ?lumptrees: as before. "For now": he may pick again.
- Trees keep their leaves all year; winter only puts snow on them. ?baretrees: the old bare winter.
- Test machine: `swapon /swapfile` again after a long pause, or the browser is killed.

## Dec 28 f: the Adventurer, the owner's own main character
- models/hero.glb from his Hi3D file (2 M triangles, 8192 pictures, one closed surface, A pose, no bones) by tools/blender/hero.py: `low` (thin evenly to 179k, then to 56k with face and hands spared; new picture layout with xatlas, face blown up; colour baked from the original in 4096; round normals from the original), `skin` (weights), `glb` (24 bytes a point, weights inside). Phones halve the picture to 2048.
- NOT squeezed to the old rig: while he is played the bones move to HIS joints (WEAR `bones(C,rig)`: p0/r0, R.ps, tips, leg measuring and chop aim again) and go back for the others (C.rest0). He brings his own bind pose (arms half down), so his own THREE.Skeleton with own inverses.
- Weights: bone heat fails on this surface. Sure parts are marked by hand (measured gap between sleeve and coat), the rest is solved smoothly over the surface (Laplace). Pack stiff on the chest, coat front follows the thighs, what dangles stays with the hips.
- WEAR: st.who 4 'Adventurer' is first in the wardrobe and the default for everyone once (st.whoV 5, localStorage plw-who5). Clothes and packs do not apply to him; cold .65, rain .85. hikerkit is loaded only when another hiker is chosen. CHAR.cur 12.
- Lying down he takes the pack off (pack triangles are last in the index, rig.body = draw range); the bed roll stays as pillow. Long guns hang outside the pack, guns 1x (not 1.25x) on him. Material colour 1.14.
- Camp table: the scoped rifle floated on the lantern's lid; guns now lie on the table top.
- Tests: work/hz1.js (sheet of all clips), hz3 to hz7. Open: his hands are open in the original, so a tool lies in an open hand; no finger bones.

## Dec 28 g: MacBook and tablets in the browser
- Owner: APK runs great, the browser version crawls on his MacBook and breaks on iPad / Samsung tablet. Cause: computers got Retina resolution, 3x trees, 4096 pictures; and every picture was held twice (graphics chip + browser copy, over 1 GB).
- LOWQ (how heavy) is now apart from isTouch (how you steer): computers get the phone's world, resolution capped at 1.25. `?hq` = the old heavy picture. NEW CODE: use LOWQ for amounts and sizes, isTouch only for controls.
- freeTex: 12 s after its last upload a kit picture's browser copy is released (image becomes {width,height,gone:1}; needsUpdate does nothing any more). Not for buildkit, mushkit (kitVC reads pixels). `?keeptex` = off. Code that wants pixels must check `.gone`.
- TAB: iPad, iPhone, tablets in a BROWSER (not the APK): pictures at most 1024 (hiker and single pictures 2048), two model files at a time. `?tab` tries it anywhere, `?bigtex` off.
- Measured (work/mem.js, headless): pictures on the chip / browser copies: before 1539-1619 / 1218-1379 MB, now 1619 / 545 MB, TAB 451 / 171 MB. Shapes 335 MB each side. Not tested on a real Mac or tablet.
- `?fresh` (intro and game): clean test; an empty memory stands in for localStorage, real saves are neither read nor changed.
- Ideas if still heavy: GPU-compressed pictures (KTX2), smaller download (first visit is about 140 MB).

## Dec 28 h: the owner's Tripo guns and ammo, and hands that close
- Source sheets: guns (7) and ammo (1 M triangles each, 2048 pictures), split into single pieces; tools/blender/gunkit.py `low` (thin, xatlas, bake colour 4096 + normal + shine; part of the light in his shaded preview is painted into the colour) and `out` (straighten each gun by its own flat sides, real sizes, far copies) -> models/gunkit.glb + gunkit_color/normal/spec.webp. The gun sheet came twice; meds and canned food did NOT arrive yet (old models still used for those).
- GK (next to kitGet) puts gunkit's pieces into cabinkit's list and removes the 11 old guns. GK.m(geometry, material) picks the shiny material. Guns lie on their side, .50 and machine gun stand on the bipod (SPEC.st).
- GUN.SPEC is new: rifle_scoped, rifle_ak, rifle_carbine, rifle_50, rifle_lmg, pistol_1911, pistol_green; auto (hold the trigger: G.trig), spr, dmg (HUNT), at = where grip, front hand, barrel and butt are on the model. Shotgun and shells are gone; migrate() turns old guns and shells of a save into the new ones.
- LOOT.AMMO: what each ammo piece gives. Camp table = everything to try (ids gt2:<name>).
- hero.glb carries the closed hand (_GRIP, _GRIPN; hero.py `grip`): morph targets left/right, WEAR.hands() closes them for tools, guns, paddle, climbing. In GUN.post the hero's hands are placed by hold(): palm on the grip, thumb up. Axe and rod sit in the fist (WEAR bones()).
- Tests: work/g1 to g5.js, tri/chk.py (renders of kit pieces).

## Dec 28 i: CLEAR, the new picture
- The owner's phone videos: near leaves smeared into blobs (lens blur), haze like mud, speckled ground, reeds crowding camp, soft picture. CLEAR (constant beside DEF, ?oldlook = before): no lens blur or tilt-shift in play (photo mode keeps its lens), fog .065 -> .021 starting later, mist .5 -> .13, weather thickens the air less, calmer grading, exposure 1.13, light sharpening after FXAA (UT.sharp), phones keep at least .85 of css resolution before anything else gives.
- Ground: forest floor colours (earth and moss in broad patches) over the pale tan, tile detail at a third. Low fog banks .26. UNDERG: within 13 m of the fire only low plants, half the reeds everywhere.
- Compare: work/lk.js + lkrun.sh "?a=1[&oldlook]" prefix (six views with the real camera).

## Dec 28 j: the Dweller (owner's great spider)
- Source 720 k tris without bones -> tools/blender/dweller.py (low / rig / glb): models/dweller.glb (near 26 k, far 5.2 k tris, 37 bones: body head abd palpL/R + fem tib met claw for L1..R4; joints in geometry.userData.rig), dweller_color/normal/glow.webp.
- index.html `DWELL` (after UNDERG): 8 homes picked from the map (2 caves, Deep door, one ~50 m from camp, 2 in the redwood grove, thick woods). `survey(t)` cuts the shown tree every 40 cm: real bark radius + lowest branch a thread can hang from (redwoods are hollow: outer wall counts).
- Legs: each claw is planted in the world and steps by itself (tetrapod groups), 2-bone reach in `reach()`. Surfaces: ground / trunk / air (thread, runs through the hind claws).
- States: hide, lower, hang, rise, land, climbdown, climb, rest, creep, watch, threat (rears up under 6.6 m), retreat. It NEVER hurts the player; `d.anger` is counted for later. 34 health (27 AK hits; big rifle 5-6, eyes x1.8); dies on its back, back after ~10 min.
- HUNT.hit is wrapped for shots. Dev: "Go to a Dweller" on the map; tests `DWELL.go('lower'|'down'|'ground', i)`. `?nodwell` off. About .07 ms a frame.

## Dec 28 k: six more Dwellers in dark lairs (14 in all)
- `homes()`: `h.lair` = thickest crown cover off trails and roads (two under 100 m from camp). They hang 30-70 s, lower to the ground, in the gap between crowns (`t.aq` = how crowded the thread spot is, `S.nb` = neighbours). Webs on all five trees. Dev button names the Dweller.
- Homes (x,z): 19,90 cave; 92,-23 cave; 142,-46 Deep door; 45,13; -90,-35 and -98,-67 redwoods; -71,150; 68,-136; lairs -39,-64; 74,55; -15,98; 33,-158; -97,58; -49,-134.

## Dec 29 a: plants no longer swap or cover the picture
- Trees: `WTREES.block()` tests the line lens -> you (widens towards the lens); a blocking tree fades out WHOLE in .32 s (`aHd` per instance, `HD`, `hideTick`), its shadow stays, its trunk ivy goes too. Camp trees use the same test (`tr.hb_`). No more round hole / sieve.
- `FOLI(sh,k)` (1 trees, 2 plants) + `NC` (uniform uNC in every ShaderLib material, code in ShaderChunk.clipping_planes_fragment): nothing leafy right at the lens, and a small opening through bushes in front of you.
- `SWAPM(material,far,big)`: full and light versions of ground plants (WILD `UNDERG.FL`, `HI.field`) change by distance from YOU (tablet 9.5-12.5 m, big ones 19-24), dissolving into each other. The old fixed quota per kind (by list order) caused plants at your feet to swap. Lists upload only what they use (updateRange); plants well behind the lens are skipped on tablets.
- Grass thins blade by blade (aI.w = rank), forest floor fades 15.5-19.5 m, mushrooms grow in at the edge. Camera climbs when ground hides you (`nd_`).
- `?oldcut` = the old see-through. Walk test (work/pf.js): sudden changes within 9 m 216 -> 31, triangles about equal.

## Dec 29 b: rain, night, houses, one look on every device, half the work per frame
- Rain: thin fast streaks (mode 1 has no focus blur), `SPL` splashes round you, thinner fog/mist. Sound: audio/rain.mp3 was 27 dB too quiet (only wind was heard), new audio/rain_heavy.mp3 (tools/rainsnd.py), wind lower in rain. Snow: round small flakes, slower, less fog. crickets.mp3 +12 dB.
- THREE.LOD.update is replaced: distance from YOU (or the lens if nearer), 1.35-1.7x longer. Player houses keep the full model to ~105 m (far copy tears roofs). ?oldlod
- Trees beside the lens use the near model; tree pictures start 12-26 m later when zoomed out.
- `LOWG(geo,parts)` = light copy by merging corners. Plant and cliff blocks: near/far exchange per pixel (`SWAPG`, `SWG` 18-25 m tablet), far copy casts the shadow (KITSH, layer 6, only the shadow pass sees it).
- `ECON`: single heavy models far away swap to a LOWG copy (never inside a LOD), static instanced groups split in 55 m squares, ground in 50 m squares, tiny far things rest (layer 0 off). ?noecon
- labFacets tints a colour list once: now flagged on the attribute (`color.labF`), or geometries sharing it turn into a chessboard.
- Mirror: `mirWater()` skips it without water in view; `mirTag()` layer 5 = what a lake shows, trees in their far model. Mirror on even frames, sun shadows on odd ones. ?oldmirror ?fullsh
- Post: contact shade (`aoK`) and moonlight (`nite`) in postMat. ?noao ?flatnight
- Mac/PC: no multisampling, pixel ratio up to 1.5 capped at 3 MP (?msaa = before).
- Measured per frame (average, tablet mode): about 7.8 M -> 2.7-3.7 M triangles.

## Dec 29 c: soft, steady shadows (night above all)
- `U.shMat.value` IS `sun.shadow.matrix` (was a copy from the frame before: map and matrix did not belong together, everything reading it jittered). Sun shadows are drawn every frame again (`?halfsh`; PERF.sh2 still halves them as a last resort).
- The shadow camera moves in whole texels round a spot close by (`NEARP.sa`), the light turns in 0.13 degree steps (`NEARP.sd`): no crawling edges.
- Moon shadows: `moonS` in SOFTP, half size, 18 taps over 0.5 m of ground, smoothed along surfaces (`tMoon`). Moonlight uses the ground's direction for near-level faces and tiny leaves.

## Dec 29 d: the tilt-shift look is back (owner: "a huge visual aspect"). Do not switch it off again
- Dec 28 i had removed it with the lens blur. Now `UT.ts` / `L.tshift` (Look panel "Tilt-shift while playing", `?notilt`): blur by distance (cocZ, ts branch): crisp round the hiker, distance melts from f*1.1 to f*1.8+10 m, near things a quarter of that, sky a third. 11 px at 1080 (the old lens had 21), 20 samples at half size (bokMat). Sharpening only where the picture is in focus. Less while aiming, half in the drone, none in photo mode (own lens) and owl view (own tilt).
- Camera: the lower corners of the near plane stay above the ground (pale see-through wedge in the owner's video). `window.__nohc=1` = before. Tests: work/ts.js, work/tv.js (low camera, as the owner plays).

## Dec 29 e: fainting in a cave
- `ko()` moved the hiker to camp but left `INT.on` set: cave camera, black dome, no weather, cave sounds at camp. Now `STORY.drop()` (leave any inside without the door) runs first; STORY.tick also drops it whenever the hiker stands on the open map (x<600) with INT.on set. Test: work/ko.js (LAB skips ko, the test strips that line).
- Tilt-shift edges: sharp things no longer bleed into the blur behind them (preMat, bokMat, softMat weigh dots by their own blur in the ts branch; alpha = blur of things IN FRONT only), the border is averaged over 4 depth dots. Photo mode unchanged. Test: work/ed.js.

## Dec 29 f: POP: hunting everything, feathers, blood, "AH!"
- models/popkit.glb (tools/blender/popkit.py): feathers, fluff, blood drops, 4 splats (round and runny: stars read as maple leaves), loot_bird (drumstick on feathers).
- `POP` (before HUNT): bird(kind,x,y,z,dir,size,get) = feathers + cry + loot; blood(), splat(), voice() (buzz through the formants of "ah", VO = pitch per animal), loot() (over water it drifts to you), give(). Feathers are plain meshes with a tinted material (per-instance colour goes black on the owner's phone).
- HUNT.small now also covers: flocks, lighthouse gulls, butterflies, frogs, pond fish, leaping salmon, orcas (belly up, `o.dd`). Birds, eagle and owl pop; the rest ragdolls and bleeds. Wounded animals leave drips for 16 s (`a.bl`), a kill gets a growing pool. Pets (companion wolf, tame cats) still can't be hit.
- st.feather, Inventory "Stuff your coat" (+6 warmth each). Settings > "Blood when hunting" (plw-blood), `?noblood`.
- Tests: work/gg.js, work/hh.js.

## PINNED (owner, Dec 29): mood by place
- "The overall game should be very cozy, but once you wander deep into the woods it should feel a little more dark and dangerous." To do LATER, details to be agreed first.

## Dec 29 g: the banding lines, and the water near camp as a sanctuary
- BANDING (owner's phone only): `uniform sampler2D tDepth` is lowp by default in GLSL ES; phones then return the depth picture at half precision (2^-11), and the contact shade (`aoK`, Dec 29 b) drew a dark line at every rounding step: contour lines of equal distance over water and rock. ALWAYS write `uniform highp sampler2D tDepth`. `DEPTHOK` reads one known depth back at start; if it rounds, aoK stays 0. To reproduce headless: replace texture2D(tDepth,x).x by floor(x*2048.+.5)/2048. in postMat.
- The three rim streams (WORLD_.RIVS 4,5,6) are now RVX rivers with `end:'rim'` (East, West, South Fall): own step rules (gentle run, then falls of ~1.75 m), no random draws, so the older rivers and the seeded world are unchanged (tree hash checked with work/nt.js: 7795 trees, -1875738695). `R.sup` = old strip and old level switched off. ?oldrim = before.
- `RVX.still(W)`: ponds of RIVS 0-6, gorge pools and gorge streams as one grid surface (.42 m) in the river material, shore = where the ground comes through; needs `W_.old(0)` (old() now returns the state before) since it measures the ground. The stream's last metres lie 7 cm under the pond (at the same height they wrote depth and punched a hole).
- `SANC` (after VERGE), models/pondkit.glb (tools/blender/pondkit.py): lotus, pads, irises, cattails, ferns, moss placed from RVX.sg (depth, shore, foam); koi (flat, drawn on the surface; flee when you run, come when you stand still 5 s), dragonflies on warm dry days. All 16 small ponds. ?nosanc
- `CHARTU(A)`: corner colours -> colour chart picture (popkit and pondkit use it; corner colours went black on the owner's phone).
- Tests: work/s2.js (six views), work/dg.js (levels along the landing).

## Dec 29 h: canyon walls as rock, livelier plunge pools, streams ready from the start, nothing in the air
- CRAG.gorges() rebuilt: one skin per gorge (left wall, round the back of the fall, right wall), built bed by bed: wavy beds of uneven thickness, each with joints of its own, hard beds stand out as
  mossy ledges, clefts from rim to floor, crease-angle normals. Picture: `models/gorge_c.webp` (tools/gorgerock.py, painted slate). The skin always stands in front of the ground (.30). `CRAG.GW` (per column:
  height and distance) feeds CLFR (climber's hands), the ledge plants and the side falls; `CRAG.LED` = ledges wide enough for a plant. The sloping banks under the walls stay ground: you walk there.
- Plunge pools of the four gorge falls: `RVX.pools` (0 fallen boulders, 1 slabs like steps, 2 a great stone that splits the water, 3 quiet green grotto) pushes stones before `RVX.still`, so the water foams round them.
  `SANC.gorge()`: ferns and moss on the ledges, 2-3 small side falls per gorge sliding from ledge to ledge (mesh SANC_trickles, river material). VERGE `gorge()`: hanging leaves.
- Late river inlet: river_w/river_f are preloaded and have a small stand-in (a fall was invisible until its picture came); `RVX.early(f)` runs a placement with the ground, trails and roads as they will be, so
  the stream stones (VERGE) and water plants (SANC) stand while the game is still loading instead of ~20 s later; coastkit and pondkit are in the first loading group. HI.all gives up after 15 s: both retry.
- In the air: packLoad `put()` checks the whole footprint (?oldair), VERGE greenery and boulders on faces too steep are left out, no pebble in the lip of a rim fall, bank moss only on gentle ground.
- Greens at the water calmer (groundCol, bankmoss and wfern tint).

## Dec 30 a: camp, glowing places, freezes, the hiker's movement
- Fire pits: `gv` (gridH = the ground you see), `drapeG(o)` bends a pit onto the ground vertex by vertex, `fireSeat` uses it (camp, crafted fires, the Build menu's ring). The starting pit is `campRing` too now, no longer baked into the
  world mesh; it is re-seated during loading. Log seats lean with the ground. `campLayout` looks for the flattest free spot within 1.35 m, `clearArea` also removes instanced boulders (BOULD*).
- Packing takes the pit, all logs round it (`CAMP.xs` = extra ones, set up again next time) and the tent. "Old fire pit" is gone.
- `SOLACE`: standing / resting by anything that glows (ANCIENT.L, DPD, caves, the hand, every inter label about giant/shrine/heart/carvings) gives energy and warmth, sitting most; touching = +22 once per 25 s. Never food.
- FREEZES: the flashlight was a child of the hiker; hiding him (car, scope) changed the number of lights = every material recompiled (58 programs, 5 s headless). It now hangs on `flashFrame` in the scene. fireLight can't be hidden either.
  RULE: never hide or remove a light; set its intensity to 0. `PREUP` sends pictures of guns, cars, animals to the GPU one by one while idle. Test: work/hc.js (counts compiles and uploads per frame).
- Hiker: walk, run and idle clips rewritten (fists, palms in, arms out a little, quiet hips, shoulders turn, shorter steps); arms follow the foot clock (R.phase = S.phase+.75); `reach()` keeps feet in a box under the body, body drops at most .17 leg
  (was .45 = the splits). Climbing: leans with the rock, closer, smaller quicker moves, knees out, toes on the rock. Film strips: work/strip.txt (STG) + hw.js / hcl.js / ha.js.

## Dec 30 b: animals: a real deer, feet that work, hits where you aim, and a proper fall
- **Deer rebuilt** (`tools/blender/deerfix.py IN OUT`, from the plain-float animalkit; then swap .jpg for .webp in the glb, `packglb.py glb`, webp): long slim legs, cloven hooves with dewclaws, longer neck, smaller head, warm brown coat with white throat, belly and rump. New Stag fit in `PLW_MODELS`. Wolf's coat blotches calmed. Does: the antlers fold into the brow (no more holes in the head).
- **Ankles**: `quadFromFit` adds `flF frF hlF hrF` when the fit has `fank ftoe hank htoe` (deer, wolf, bear). In `QR` the leg reaches for the ankle, and the hoof or paw lies flat on the ground, peels off at the heel, folds back in the swing and lands toes up. Fox and raccoon have none and walk as before.
- **Gallop**: `S.air` (deer 1, wolf and fox .55, bear 0): shorter stance, the body flies after the hind push and pitches; a small rise twice a step at the walk; clip and legs share one clock. Grazing deer lower the shoulders and reach the grass.
- **Hits** (`HUNT.probe`): capsules along the real bones in the pose the animal is in (body, neck, head, legs, feet, ears) instead of a fixed upright box. A test that fires at random points of the skin in every pose: 90 to 99 % land (stag 80 to 88 %, the rest goes between the antlers); before, sitting, lying, grazing and rearing animals were often shot through. Wolf and deer 2.5, bear 6 hit points.
- **Falls** (`rag`, `ragStep`, `ragTick`): joints are points with weight held by rods (Verlet, 60 Hz); breastbone keel, so bodies roll onto a side; knees and hocks bend one way; legs do not splay; grip when slow, slide when fast; no point may be thrown upward. Legs give way, the body keeps its speed and takes the push of the shot. Stops counting when still (1.5 to 6 s). Cats and the owl keep the old fall.

## Dec 30 c: bridges that lie on both banks, stairs for cabins on posts
- `BRS` (in PLACE): every bridge (ready-made and placed) leans to meet both banks (`it.th`, up to 15 degrees; `bridgeDeck` follows), sills 20 cm in the earth, coastkit stones fill any gap under an end, a stone at each post and a step in front (`it.st`).
  Checked again every 4 s while the ground may still change. Cause of the floating one: it was placed on the ground from before the streams were cut (`TRN.pre`), on the lip of a fall.
- `worldBridges` waits for the final ground and picks the best crossing of every stream (`BRS.cost`: level dry banks, no fall within 3 m, no trees, 4 m from roads). Now 3: by the pond at -42,14, at 0,52 and at 55,0. The one at -54,3 is gone.
- A bridge you place slides up to 1.5 m along its length to where both ends are level and dry.
- `CSTAIR` (after FLOORS): a cabin on posts gets a landing and plank stairs (cabkit planks, rails, legs) at every door more than .5 m above the ground, straight out or along the wall, ending where you can walk to from the low side (`low`). No door yet: stairs lead to
  the middle of the best wall. Built from the rooms each time, not saved, free. ?nostairs: off. `cutTarget` also finds the wall when you stand right in front of it.
- Tests: work/br.js (bridges), work/cb2.js, cb3.js (cabin by a cliff: walk up, cut a door from the landing, walk in). The sandbox needs `swapon /swapfile`.

## Dec 30 d: balcony and bridge for cabins on posts
- `CSTAIR.plan`: the landing is a balcony along the whole door wall (as far as the ground leaves room). Ways off it (`p.E`): a plank bridge (`br`, up to 9 m, slope up to ~14 degrees) to a bank or cliff edge at about the height of the
  floor, straight out or from an end of the balcony, and stairs down; both when they lead to different ground.

## Dec 30 e: Dwellers as enemies
- **Trail packs** (`DWELL.G`, ~45 places along `TRAILS`, 44 m or more from the first fire, 40 m apart; about two thirds hungry = `host`, the rest only watch): 1-4 small ones (scale 1.2-2.5) from a pool of ten bodies (`DWELL.pool`, `kind 'sm'`), hanging
  1.7-3.1 m over the path, sitting on bark, or creeping below. A pack is set out 58 m away while out of sight, its trees are read one at a time (`wake`), and comes back 7-10 minutes after losses. Within 8-13 m they drop (`drop`), run (4.3 m/s), rear and spring (`strike`), dart back (`dart`).
- **Damage**: small 9-17 energy, great ones 24-32, guards 30-40 (`bite`, red edge `ouch`, faint text `ko('dweller')`). Small 2.5-4 hit points, great 24, guard 34; body shots, head x1.8; without a gun the action button strikes (axe 1.5, else .7).
- **Never attack**: near a fire (8 m), 16 m round camp, in a car or canoe, under a roof, in caves (`bold()`); then they wait at the edge (`stalk`). Fear: torch in hand, shots; 1 = they run.
- **Great ones** (the 14 homes): no longer slip into the crown; they hang under it or cling to the bark (`perch`). They fight only when shot, struck or crowded (`provoke`).
- **Guards** (`kind 'guard'`, scale 4.5-5.1) stand in the three cave mouths with a collider (`d.col`). Torch about 6 s at 5 m, or four shots near by, sends them off for 3-5 minutes; or kill them.
- `walk` started each step from the softly following body, so everything ran at a third of its speed: hunting and fleeing now start from `d.x`.
- Tests: work/dw.js (ambush, bites, kills, guard), dw2.js (speed, pictures), dw3.js (shots scare a guard).

## Dec 30 f – the hiker's walk and run
- Walk: longer calm steps (1.34 cycles/s instead of 1.60), half the up-and-down and half the shoulder twist.
- Run: a real run – knees drive forward, heels kick up behind, light forward lean, elbows bent and working back. 1.76 cycles/s instead of 2.42 tiny steps.
- With rifle or pistol in hand (`GUN.S.k`) pelvis, spine and chest stay quiet (1–2° instead of ~20°); only the legs work.
- Where: hiker clips `walk`/`run`, `HR.gait` (duty, reach, push, foot landing `ld`), weapon layer in `HR.apply`.
- Test: strips and `MEAS` in hx.js; hw.js for slope, turn, stop.

## Dec 30 g – loose arms, calmer walk, the stuck zoom
- Walk: same speed, slower steps (1.21 cycles/s, was 1.34; stride 1.40k). Arms: shoulder leads, elbow follows, hand trails (`e1`, `h1` in the walk clip).
- Stuck zoom, two causes: (1) a finger whose lift never reached the canvas stayed in `ptrs`, so one-finger drags were read as a pinch and real pinches did nothing. Now `drop` follows the screen's own touch count, plus lostpointercapture/blur/primary finger. (2) the lift over a hill (Dec 29 a) pushed the lens up to 1.43x further away (22 of 56 spots near camp); now it swings over at the chosen distance.
- Test: hy.js (walk strip + `CAM` line), hz.js (camera only).

## Dec 31 – aiming, inventory swap, fairer Dwellers, ladders
- **Aim:** one crosshair, always in the middle (it used to sit on the cursor while the same mouse movement turned the view). While aiming the mouse is caught (pointer lock; fallback: hidden cursor, movement turns the view, edges keep turning). Right button: hold, or click once to keep aiming. Click/tap right on a creature with the gun out = raise and shoot there (`shootAt`). Recoil settles (`G.kb`).
- **What you will hit:** `HUNT.near(o,r,max,wide)` (nothing is hurt) → crosshair red = enemy, amber = animal, name + distance + life bar, ring round the head (weak spot), cross on a hit (`mark`, `hitMark`). Very near misses hit (0.7° mouse, 2.3° touch/pad). Touch/pad: Aim turns to the nearest enemy (`snapAim`, `HUNT.foe`) and follows it gently.
- A guard's own collider (`cr:1`) no longer stops bullets.
- **Inventory:** `GUN.equip(n)`: the clicked gun takes the key in use (`GUN.slot`); if it had a key the two swap.
- **Dwellers:** small bite 4.5–7 (was 9–14+), great 11–19 (was 24–40); one attacker at a time (`S.atk`), slower (2.9 / 2.6 m/s, you outrun them), longer wind-up, notice you at 8 m (13), give up at 17 m; small life 1.2+ = 1–2 hits; great 10 / 15 (24 / 34); packs mostly 1–2; when one falls others may flee.
- **LADR** (replaces climbTick and the `climb` clip in the game): flat parts are walked, steep parts climbed hand over hand on the real ladder (IK), turns round at the top to climb down; snow slide = on his back. `player.climb.gap` = distance path to ladder where known, else measured. New ladders (`towerLadder`) on fire lookouts, water towers, radio hut roofs: the model's own ones did not lead up.
- `scr` (hands-and-feet scramble) only over steps above 0.32 m, not on slopes and stairs.
- Tests: gw.js (guns, Dwellers), lx.js (ladder strips), mz.js (ladder pictures, up and down trips, NET).

## Dec 31 b – sharp picture in Mac/PC browsers
- Owner: the browser version looks poor. Cause: at most 3 M dots, and `perfTick` sank to 0.85 per CSS pixel (28 % of a Retina screen's sharpness each way) whenever frames were slow, also when the processor was the brake and fewer dots did not help.
- `DESK` (not touch, not ?hq/?msaa; `?olddesk` = before): up to 6.2 M dots / 2 per CSS pixel, starts at 3.2 M and climbs while fast (`deskPR`, `deskAt`, `deskMin`), sun shadow map 2048. Same world and amounts as the phone.
- `perfDesk`: slow = under 40 fps: shadows every other frame first; then a step down, 3 s later it checks that it helped (7 %), else back up and locked for 2 minutes. Floor 1.2 per CSS pixel on Retina, 1.0 on normal screens (and when under 22 fps).
- A browser drawing without the graphics chip (SwiftShader etc.) gets one message how to turn it on. `GPUN` = chip name.
- ?hq is NOT the way: 34,000 trees instead of 7,800, another world than the phone's.
- Installer for Windows/Mac (Electron, own workflow and release tag, www as in android.yml) is planned but on hold: owner is happy with the browser if it looks right.
- Test: `bash bgq.sh qa.js qa '?x'` (computer, Retina, no touch): pictures old/new and a simulation of perfDesk.

## Dec 31 c – shots that reach, a clear scope, furniture you can use
- Owner's video (Fold, scoped .50 on the watchtower): RANGE stood at 4 m. `GUN.march` stopped at every collider / solidAt up to 6 m above the ground (crates, logs, the tower he stood on). Half of all level shots from camp ended within 9 m.
- New `march`: bare ground (`SOLIDS.base`), water, trunks (WTREES cylinders, thin upward), and the real triangles of everything else (`gather()` list every 4 s with spheres). Leaves, bushes, grass, cloth, animals and see-through things let bullets pass (`leafy(material)` by program key, NOH by name). ~2 ms a shot here. Deer at 160 m: one shot.
- Scope: `camera.near` 3 m and shots start behind it, so the railing in front of you is not in the way (1.5 when an enemy is within 4 m). Scenery and sun shadows gather where you look (`NEARP.sc`, `G.spot`), shadow area smaller (k .42-.8) = finer.
- `FURN` (next to LADR): chairs, stools, swing, benches (sit at the measured seat height, `player.seat.h`), tables (eat, +6), chest / shelf / cupboard / barrel (one shared `Home store`, saved as st.hb_*; old houses: search once every 4 days), workbench (build menu), tool rack (axe, `st.shp` = sharp for 2 days: double bite), log pile / shed (sticks once a day), rugs (lie down), pots (cook), totem / stone Watcher / shrine (strength twice a day), Christmas tree. Stoves in old houses are real (`STOVE.add(..,true)`, no extra lamp). Trail benches: you really sit.
- Tests: rx.js (reach), uz.js (deer at 50/100/160 m), tx.js (tower + scope pictures), ux.js / uy.js (furniture).

## Dec 31 d: glowing old places are safe (HAVEN)
Owner: "make artifacts safe places where enemies keep their stance if they come around".
- `HAVEN` (before ANCIENT) uses SOLACE.L (77 places). While the player is inside one: `HAVEN.wild` wraps updateWild (wolves growl, bears rear at the edge), `HAVEN.dwell` runs after DWELL.tick, Dweller `bold()` is false and `stalk` walks up to the edge, holds the threat stance 14-24 s, then leaves. Edge radius R = at least 2.8 m beyond the player.
- `ward()`: a place with a living, not scared-off guard Dweller within 9 m is NOT safe (6 at the start) until the guard is beaten or scared.
- Edge ring `SOLACE_edge` lights up only while something is held there. First time toast (st.hvT). Shooting out from inside is allowed.
- Test work/hv.js: bear 7.2 m, wolf 6.7 m, three Dwellers 7.3 m, no energy lost; outside the bear attacks at once. NET/TREES hash unchanged, PROG bad 0. Not tested on a real phone. In multiplayer only the local player is checked.

## Dec 31 e: ALPEN, alpenglow at sunrise and sunset
Owner: "a really pretty alpenglow to sunrise and sunset where the last light hits", "tree tips too".
- `ALPEN` (before SKY), driven from skyTick. Final picture pass (postMat): `agS` = height of the earth's shadow line, `agK` strength, `agC` colour gold -> orange -> rose -> violet, `agD` sun direction. Height used = metres above the ground here (tHt, a 192x192 picture of heightAt read in the first seconds) + .62 x hill height, so tree tips keep the light after the ground, then redwood crowns, then peaks. Below the line: cool blue.
- Surface direction from depth with the nearer neighbour on each axis (dFdx gave blocky outlines round trees).
- FARMT far mountains have the same line; the sky has a soft pink band opposite the sun. Fades in storms, off indoors/underground. `?noalpen` turns it off.
- About t .45-.53 and .97-.05 (~35 s each). Six extra texture reads per pixel, only in that window. Test work/ag.js. NET/TREES unchanged, PROG bad 0. Not timed on a real phone.

## Dec 31 f: mouse while aiming (phone app too), scope, fewer Watchers
Owner's videos: Android foldable, APK, real mouse. "Mouse still drifts, crosshair losing track, then it just spins"; "way too many Watchers, much less, further away, rarely close; they only watch until people reach the village and the cave".
- A WebView has no pointer lock: the hidden cursor left the game and a cursor left at the edge kept turning the view. Now `tools/android/MainActivity.java` (copied over Capacitor's in android.yml) catches the mouse with Android pointer capture. JS side: `window.PLWMouse` grab(buttons) / drop() / poll() -> "captured;dx;dy;wheel;d0u0d2u2"; in GUN: `grab`, `native`, `NM`, `turnBy`, `rDown`, `rUp`. Refused or taken away: falls back / lowers the gun.
- Browser: pointer lock (asked again at each click if refused). Not possible: real cursor movement (pointermove, last place forgotten when it leaves), edge turning fades out within 1 s.
- `aimAt`: raising the gun on near ground looks level over the land. `lensNear`: the scope's near cut (3 m) shrinks where the ground is closer (this was the plain beige/green scope picture). DRONE.cam takes the number from GUN.S.near3.
- `WSHY` in watcherTick (world map, not when playing the Watcher): one roaming Watcher, a second at times at night; 21-31 m away, minD 14, visits 12-26 s, 4-8 min apart by day, 2-5 min at night; 1 visit in 14 comes to 12-17 m. When scared it leaves. Village and caves as before.
- Test work/gm.js (gm1, gm2). The Java part is only compiled by GitHub: the real capture is not tested on a device.
- Local APK: /home/claude/apk/old.apk must come from a GitHub build that has the new MainActivity.

## Dec 31 g: story file and asset list (plan only, no game change)
- `LORE.md`: world, Watchers + ship, five marks, bad dreams, places and clues, voice-over for a new game (3 versions), open questions. Bring it up when the owner wants to record the voice-over.
- Asset list PDF + 31 pictures were sent in chat (Blender scripts only in the workspace: /home/claude/con lib.py, cre.py, pl.py, pdf.py). Owner makes the models in Hi3D.
- Owner's new enemy: alien lizard, `Hi3D_Untitled_allparts_20261231_183806.glb` in his Downloads (802k triangles, no bones). Needs the same treatment as tools/blender/dweller.py.
- Owner: loves the face on the mountain; more kinds of nature is better. NOTHING of this is built before he says so; first step would be the Root Crypt.
- Decided: new enemy = **Night Runner**; voice-over = the giant himself, first person, elder (LORE.md chapter 9). The Watchers' secret is still under review.
- Dec 31 evening: owner makes the models himself: my clean pictures -> Gemini (style picture: his Night Runner / face) -> Hi3D or Tripo -> his Downloads, file named like the item. Prompts: `tools/gemini_prompts.txt`. Building (Night Runner too) waits until the models are there, then everything together. I make: spiderlings, root curtain, webs, dream jars, small plants.

## Dec 31 h: prepared on the side (NOT in the game yet)
- **Night Runner**: models/runner.glb (28 k / 5.2 k triangles, 29 bones in the extras `rig`) + runner_color/normal/glow.webp; tools/blender/runner: nr.py low -> rig.py -> glb.py; `body.js` = RBODY(rig,H): make / plant / pose (paws planted on the real ground, prowl, gallop, leap, jaw, look, tail). test.html + t.py = test page. Removed from his model: a loose fifth claw and two loose tentacle pieces (Hi3D leftovers). Still to do: mind (hunts by sound), hits, HAVEN, bold(), sounds, places.
- **Shipwreck**: owner wants no new model. tools/blender/concepts/wreck.py tears his galleon in two at the hole (y=-1.6), adds ribs and splinters; POSE = how the halves lie. Game part still to do: export, and the walkable decks/hold/chests of `ship()` must follow the two tilted halves.
- concepts/: lib, cre, pl (pictures with plants), clean (pictures for Gemini).
- **Crypt parts** (not in the game yet): models/cryptkit.glb + cryptkit_color.webp (see-through: webs, leaves) + cryptkit_glow.webp, models/spiderling_color.webp (pale skin for the Dweller model, scale .6-1); made by tools/blender/crypt/kit.py. Parts: web_corner / web_orb / web_ceiling (1 m), beam, strand_0..4 (top at 0, hang down, bend them by height), jar, jar_glass, dream_tree, dream_storm, dream_summer.
- Owner on the Night Runner movement: "looks surprisingly awesome" -> keep as it is.

## Jan 1 a: Night Runners in the game, the foot stands
- `RUN` (after DWELL in index.html, body = RBODY from tools/blender/runner/body.js): about ten glowing holes (`RUN.H`, up to three within 130 m of camp), 1-2 runners each, at most 3 out at once (2 in LOWQ). Night only, or if you are loud right at a hole by day. No eyes: `listen()` = how loud you are in metres (still 0, walk 7.5, run 25, shot 70, chopping 22, rain takes off up to 45 %). States: hole, rise, listen, prowl, seek, roar, hunt, leap, bite, away, skid, pace (fire, roof, old glow), lost, home, sink. 8-12 energy a hit, 5.5 points of life, head x1.9.
- `RUN.mow` cuts plants out of the shaft every 1.2-2.5 s while you are near (plants near you are laid out as you come). Dev button "Go to a Night Runner". ?norun.
- In RBODY the clock is `d.ck` (d.t belongs to the mind).
- The giant's foot stood on its back (rotateX -90): now on its sole, 1.45 x, toes toward the shore.

## Jan 1 b: the Root Crypt, second build (first adventure)
- Owner's 19 models: thinned/baked by tools/blender/props/prop.py + bake.sh. In the crypt: root_pillar, crypt_arch (his unnamed_0022), crypt_door, tomb, memory_wall, spider_eggs (props/pack.py -> models/cryptprops*), stone_watcher with bones (props/rigx.py + joints.json -> models/stonewatch*). Hall: tools/blender/cryptgen.py -> crypt0 (props are in the bake as shadow casters; crypt/resoft.py = tone step), crypt/stonetile.py -> stonetile.webp (world-space stone detail in the shader).
- `CRY` (inside HALLS, `HALLS.cry`): shared light `crL` for hall, props and creatures (8 fixed lights + your flashlight cone or torch); `crF` = things between camera and you turn into dots. Play order: curtain, eggs (torch burns them), spiderlings (waveA), lever in the side room, door sinks, Stone Watchers wake (flashlight on them = frozen; otherwise they come and put your light out), lamp on the tomb (first of five marks, `st.marks` 1, giant's first line), Brood Mother in the hall (abdomen = double), brood silk (`st.rel` 4: Night Runners hear you .68x).
- st.hl: 64 lamp taken, 128 Brood Mother dead. With the lamp: Dwellers fear the torch 2.2x, Stone Watchers bow.
- Entry waits until all crypt pictures are there (`CRY.pn`). ECON's far cull hid the pillars for a while after entering: crypt things carry `noTag`.
- The tomb's face is darkened in the shader by place (`hq`), two small eyes on top.

## Jan 1 c: the Drowned Temple, second build
- Hall: tools/blender/templegen.py (uses cryptgen.py) -> temple0 (hallkit1 is no longer used); resoft step with /tmp/hallT.npy. Owner's temple_gate, king, bell, bell_arm, anchor, eel in models/templeprops*; swimmer (his "aquatic", paler: props/pale.py), lanternjaw, diver with bones from props/rigx.py.
- `DRO` (inside HALLS after CRY, `HALLS.dro`): uses CRY.pl (your light), CRY.lit, CRY.skin, CRY.hall; the eight light places are swapped on entering (`CRY.U_.cP/cC`).
- Pale Swimmers (3, LOWQ 2): swim - stalk - peek (0.95 s warning) - lunge - land (slow, soft) - back. Lantern Jaw: only its lamp above the water, `SPOT` beside the bridges. Bell Diver: walks through the pool (`gy`), grab 10-13, bullets only make him kneel for 9 s. `D.bell`: any bell drives swimmers away for 10 s; a right note makes him listen, a wrong one brings him; the full tune sends him home.
- st.dv 1 = Diver home, st.rel 8 = lamp glass (flashlight 27 m instead of 17, 1.35x), st.marks 8 = hand (chopping 1.45x), st.drD = day a swimmer was beaten (back after two days).
- Camera in the temple like in the crypt.

## Jan 1 d: the galleon torn in two
- tools/blender/concepts/wreckgame.py (needs wreck.py, lib, cre, pl; kit picture = galleonkit) -> models/wreckkit.glb (wreck, wreck_far, no own picture); walkgen.py `wreck` with two added boxes (plank bridge and the platform in the gap; the planks are drawn in `ship()`); `HALF` / `W3` / `tilt` in `ship()` take every chest, lamp, crate and ladder from the whole ship to where its half lies now. New pose = new /tmp/wreck_pose.json numbers in HALF + new walkgrid.
- Two ladders (S.ship.lad), one per half. Sea cut-out (`uHull`) follows the two halves, open in the gap. On cutting the decks away, what stands on them is hidden too. The galleon piece of galleonkit is no longer drawn.
- WALKG: when wedged, `home` is used only if you are on the model.
- No creatures on the wreck yet (idea: Lantern Jaw in the gap).

## Jan 1 e: a wood on the foot, night moths
- `footGarden` (STORY.land): looks down on the foot with a raycaster, plants spruce / windswept tree / maple, ferns, bushes, flowers (S.fgm, name FOOTWOOD). HI.get('grovekit'|'plantkit', name): the `_lite` pieces are not kept after loading.
- `MOTH` (after RUN): models/mothkit (owner's night_moth, pack.py), wings flap in the vertex shader (uF). Dry nights from day 2: come - drink (fire -0.007 fuel/s, light dims) - flee. They do no damage. Dev button "Call the night moths". ?nomoth.
- Owner's models not used yet: shell_back (peaceful, lakes), engine (belongs to the Watchers' secret, still under his review). Lantern Jaw / Diver could also live at the wreck.

## Jan 1 f: first feedback on the night build
- Dev: "Go to the Root Crypt / Drowned Temple / Shipwreck / Caves / Village" stand directly under the spawn button in the map box; the map box scrolls when it is taller than the screen.
- Night Runners: 3.6 HP (was 5.5), bigger hit spots, 4.9 m/s (6.0), a hit makes them stumble, never more than two out, only one attacks at a time (`circle`, `S.atk`), 6-9 energy.
- Dead runner: real limp body, `RBODY.limp0 / limp` (points with the bone lengths, ground contact). Before, the death roll was added again every frame, so the body spun.
- DEEP: calling the canoe set `ride`, which made every place in the caves solid for 4 s (walk on the lake, then fall in). Only your own ride does that now. `rescue`: outside the walkable cells for .35 s = back to the nearer landing place. The wolf rides in the bow.
- RVX: where a river runs into a lake or pond it lies 4.5 cm above the still water, thins out over 2 m, is not drawn past that (discard) and is painted after the lake (renderOrder 3, pools 2).

## Jan 1 g: the wolf's stick, animals no longer snap
- The pink block (`w.band`, collar of the old box wolf, fixed to the host) is now a stick (`petStick`, stickGeo) hanging on the jaw bone; `band.visible` still marks the pet.
- Animal glitches (QR, steer, wildWorld): joints bend round (`L.bs`, `L.rb`) instead of flipping; a lifted foot never comes up into the hip on a slope (the main cause of whipping legs); feet have a top speed; body never sunk below the ground it stands on (`S.gs`); turning has acceleration (`a.rv`); a leap turns first, then springs (`a.leap.t<0`); clip and gait phase stay together after a leap; fleeing deer keep their own line (no random shake per frame); lost herd followers run after the leader, and are moved only when out of view.
- Measured over 6 herds on slopes: worst joint jump per frame 110 cm -> 40 cm (normal gallop is about 15-25), visible teleports 4 -> 0.

## Jan 1 h: the Wendigo, body and rig (not in the woods yet)
- Owner's model + schematic (Downloads: Hi3D ... Wendigo ... 120712.glb, Unknown-12/13.webp). `models/wendigo.glb` (36 k / 7 k triangles, 44 bones in the extras `rig`) + wendigo_color/normal/glow.webp. Tools: tools/blender/wendigo: low.py low -> rig.py -> glb.py.
- `body.js` = WBODY(rig,H): make / plant / pose. Moods: `upG` 1 two legs .. 0 all fours (the hands come down one after the other), `lowG`, `jawG`, `rearG` (roar with arms up), `look` (to 1.5 rad), `lookP`, `tilt`, `shake`, `v`. Claws: 4 fingers x 2 + thumb per hand, loincloth front and back.
- `WEN` in index.html: loaded only by `WEN.load()` (nobody calls it yet), `WEN.make(size 2.9)`, `WEN.K.pose(d,dt)`, `WEN.fx(d,dt)` (eyes, heart, two rune halos, sparks). Film script idea: work/wfilm.js (SHOTS_).
- Owner's plan for it: a warning, not a hunter. Night, dusk, dawn, fog, snow, rain; rarely by day; seen near camp, in the woods, by the coast wood, and at most trailheads that lead to something important. Noticed often. Does not attack unless provoked: then 50 % you are dead, or it does something creepy and threatening and fades slowly into the forest. Hard to kill without a certain artifact (to come). It reminds you to respect the forest.
- Jan 1 i: roar made smooth (`shS`, `rt`: one slow sweep of neck and chest, arms on a soft spring), sparks fade out. Film 2: w3film.js + w3gf.js (film-only light: moonbeams, fog banks, motes, shadow-casting moon spot, blue night colours K.nightBg / K.moon). IMPORTANT for any film: the wind runs on performance.now(), so a slow render makes trees jump; the film scripts replace performance.now with a film clock (VT_). He asked for it because film 1 looked bland; he has not seen film 2 yet. Ask him before any of this light goes into the real game nights.

## Jan 1 j: sound repaired (owner: rain sounded like the sea, cave water like an idling engine, the van could not be heard, caves need quiet water, echo and their own music)
- Measured with work/au (rec.py records the game's own mix in headless Chrome, cmp.py: dBA, bands, slow swell, "chug"). Old cave: made noise throbbing at 17 Hz, -28 dBA; now about -35 to -46 dBA with the stream recording (`DEEP.water()` -> INS voices br / fa).
- Rain: rain.mp3 and rain_heavy.mp3 both made from our first recording (tools/rainsnd.py), no synthetic hiss, no slow breathing. Wind in a rain storm is a steady low breath (gusts over hiss were surf), thunder is separate blows. Surf 1+0.5*storm (was 1.3) and off inside story places.
- Van: gains were never changed since Dec 9 (0.02 / 0.028), the rest got louder. Now 0.050 / 0.070 + a lift at 620 Hz, muffling 2400 Hz: about +12 dB.
- `INS` (before `hoot`): underground sound. Stone reverb is swapped into SND.rev while inside, feedback echo, steps and drops go round the walls, outdoor birds / crickets / stream / music stop. Music by rule per section `INS.SEC`: deep 8 rooms, crypt gate / nave / side / tomb, temple stair / ring / isle, giant, ship; `INS.dan` 0..1 = enemies near (low layer, faster heartbeat). ?oldcavesound turns INS off.

## Jan 1 k: mouse aim in an Android browser
- Owner's video (Galaxy fold, Chrome tab, raw.githack): while aiming the view spun 384 degrees to the right and into the sky in 1.2 s while the cursor ended up left. Read off the compass frame by frame: 66 degrees in 0.12 s. Cause (inferred, no such device here): under pointer lock Android Chrome sends movementX/Y far too big and in bursts; the clamp of 160 per event let about 430 degrees through. Mac and the APK (native mouse) do not use this path.
- `GUN.S.calm`: fine pixels / devicePixelRatio on Android, speed budget (2.2 px/ms Android, 5 desktop), a lone big jump after a pause is dropped; `G.freeN`: if clientX/Y still change under lock, the cursor's own path is used. Test work/aim2.js (UA_ env = Android).
- Saves: localStorage key `plw-save-v1-alpine` belongs to the site (raw.githack.com), not to the link, so every new commit link opens the same save. Checked by playing 39e4616 and then the new build from another path. Position is not restored by design: you start at your spawn point or camp.

## Jan 1 l: the sea, the horizon, far mountains (owner's video from the wreck: waves like tubes, cheesy flat night, milky horizon)
- **Mirror bug**: near the coast the water mirror stood at the height of the nearest LAKE (7 m above the sea): coloured stripes, red clouds and dark wedges in the sea. `SEACD` = distance to the coast; if the sea is nearer than any lake the mirror lies at `OCM.y`.
- `seaMat`: ripple picture river_w.png at three sizes, mirror by viewing angle, green shallows, broken sun / moon path (`uSunV uSunC uMoonV uMoonK`), fades 130-420 m (was 72-116), drawn out to 400 m. Sea glow at night 46 %.
- `SURF`: waves come in pieces of 15-40 m with thin ends (`pc`), crest not parallel to the shore, feathered lip, torn front, lace behind, foam with its own light and shade, dark at night (`uNi`). The JS clock for splashes uses the same formula: change both. depthWrite off (gave dotted lines at night).
- Horizon: haze over the open sea is darker than the sky's haze (`seaY`, `fgc` in the post pass, same factors in seaMat).
- `FARMT`: models/farland.json from tools/blender/farland.py (height fields worn by water, cut down in Blender): 4 ranges, 3 islands, woods = cards with treeimp.webp, sea stacks with six sides. ?nofar.
- Watchers: visits every 1-2 min at night (half that at camp), 2-4 min by day, 15-25 m away (was 21-31 m, 2-8 min).

## Jan 1 m: four beaches (owner: flat, natural, reachable beaches for lore, camps and sea creatures)
- `BCH` (before `let MTS`): beaches 'wreck', 'long' (= Whale Beach), 'east', 'west', all at river mouths. `at(x,z)` = {b,s along,e metres seaward of the old shore,E reach there,W 0..1,d metres inland of the water line}, `h(x,z)` sand height (-99 none), `camp` = free flat places [x,z,r,name], `zone`. `init(C)` early (numbers only), `apply()` just before the sea is built: heights go into GH/SG/WK and `hAt` (= max(hAt0, sand)). The layout code never sees it: NET / TREES hashes unchanged.
- `BCH.PATHS`: two slopes cut into the ground (gully to the wreck, west beach), called at the end of `grade()`; `swap(-1/+1)` hides them while the woods are laid out. Every beach camp can be reached on foot (work/be6.js = flood test).
- `SAND`: the visible sand (own shader: dry / damp, ripples and pebbles from models/sand.webp (tools/blender/sandtex.py), weed line, swash film on SURF's clock: four copies of that formula now: SURF shader, SURF.tick, SAND shader).
- `BEACH` + models/beachkit (tools/blender/beachkit.py: distance fields -> dense mesh -> Blender decimate -> Cycles bake): logs, root, sticks, rocks with barnacles, pools, stones, stars, shells, kelp, float, barrel, planks, crate, anchor, cannon, whale ribs, skiff. Barrels, crates and boats can be searched once.
- The old code-drawn debris at the cliff foot (plain red / yellow blocks) is not drawn; coastkit stones stand there (`C.TOE`). ?oldtoe.
- Grass, leaf litter (DRESS) and grass cards keep off the sand. Dev: "Go to the ... Beach".
- Aim in Android browsers: no pointer lock at all any more (`grab`), the cursor's own path turns the view, screen edges keep turning. Owner said it was still broken "on the HTML link through Claude" after Jan 1 k.

## Jan 1 n: the wreck up close, the lighthouse rock
- `WOODEN(m,upY)` in PLACES.ship(): planks, butt joints, nails, grain, knots, grey dry wood on top, weed and barnacles near the water, drawn in the hull's shader from her own measures (fades out 16-46 m). Skips sails and weed heaps (green against red). Brighter in the shade (`uAmbK*(1.55+1.25*sky)`).
- BEACH `hull()`: barnacle patches, hanging weed, ropes, broken planks (beachkit barn / weed / ropes / brk) put on her sides by rays. The tide hollow is narrower, a sand bank lies under the bow (it hung over the water).
- `rockSkin(O)`: the lighthouse rock carved with the cliffs' relief (was a barrel with round stones). ?oldrock.

## Jan 1 o: crabs on the beaches, the Wendigo in the woods
- `CRAB` + `CBODY` (tools/blender/crab: crab.py makes models/crab.glb + webps, body.js = all motion in code). Owner's "Shell Back" and "Spiny Crab" are the same model. 5 small ones (eat, scuttle, flee into the sea) + great crab at night or in heavy rain, 9 s after you reach a beach, a second from day 4. Hunts at 1.2 m/s (your walk is 1.3), at most one bite every 3-7 s of 7-12 energy, goes home when you leave the sand. Weak at face and belly, shell lets almost nothing in. 3 crab meat. ?nocrab.
- `WENW` (the world part; `WEN` = the body): owner's rules: it watches and warns. Night, dusk, dawn, fog, rain, snow, hardly by day (`hour()`); near camp, in the woods, mostly at trailheads and ways in (`places()`). Visit every 1-3 min at night, 24-48 s. Comes only where you are not looking (or fades in far off in the dark), with a free line of sight between the trees. 9.5 m = it leans down and opens its jaw; under 4.4 m for 1.5 s, shot or axe hit = provoked: 50 % roar, charge, `ko('wendigo')`, 50 % it vanishes, your light goes out, it stands behind you, roars (-18 energy, -18 warmth) and fades. Walls are safe, a fire is not. Nothing hurts it (artifact to come). `WENW.coin` true/false forces the side. Loads 25 s before the first visit. ?nowend.
- Dev: "Call the Wendigo", "Call the great crab".

## Jan 1 p: the Wendigo's prowl (owner's wish)
- `WENW` state 'prowl': come closer than 9.5 m and half the time it goes down on all fours, creeps up in short moves with pauses (2.9-3.5 m), stares, opens its jaw, breathes, then crawls back into the trees. Also when you stay within 4.8 m while it warns standing. Being near is never a provocation any more: only a shot or the axe is. `WENW.mood` true/false forces prowl / standing warning.
- Face to face (`S.hold`, 17 s, all curves smooth): 0-5.6 it sniffs you from the boots to the face (head swings and tips like a dog's, `S.lo S.po S.sn` on top of the filtered look `S.bl S.bp`, sniff sounds in pairs), 5.6-10.6 walks around you low with its skull turned to you (skipped if trees are in the way), 11.7 rises to full height, opens its jaw and growls down at you, 15-17 lets go and walks back into the trees. Walk away (9 m) and it lets you go. Dev "Call the Wendigo" forces this scene. Tests: work/wq.js.

## Jan 1 q: BEAST, the animals get real bodies, fur and eyes (owner: "do it all")
- `BEAST` (index.html, just before the animalkit swap; source tools/blender/beast/beast.js): puts a new skin on the skeleton an animal already has (`BEAST.take(list, kit, opts)`), so clips, hits and behaviour stay. Three sizes (`<kit>`, `_mid`, `_far`) swapped as geometry of one SkinnedMesh.
- Fur = one instanced SkinnedMesh of the middle size, 20 / 12 / 6 skins (computer), 7 / 4 (phone), strands from a made picture (`hairTex`), combed by attribute `_fur` (direction xyz + length), wind and running bend it (`uBlow`). `_face` = calm face shift xyz + lower jaw share; `uCalm` 1 mouth shut, 0 snarl (growl and attack clips).
- Eyes: eyeballs on the head bone, look at you, wander, blink, close when asleep or dead, shine at night in your flashlight. Test: work/bwh.js (WOV) + `?lowmem&hqfur`. `?oldbeast` = before.
- Wolf: head and paws from the owner's 8K original, body sculpted (wolf_body.py, distance fields), coat painted in wolf.py. New jaw hinge in PLW_MODELS Wolf.fit.
- Deer and bear (Jan 1 r): `mk.py` = the shared workshop (class Beast: orig / made / join / bones / raster / bake / out), `deer.py` (+ doe from the same mesh, antlers folded in; hooves in deer_body.py), `bear.py` (muzzle and paws original, the rest sculpted, fur to 7 cm). Options per kind in `BEAST.take`: lift (brightness), hair (strand size), con (speckle), out (eyes turned out), op (lids wider), lid (colour). The old animalkit is only used with ?oldbeast.
- Small ones: `BEAST.fuzz(skinnedMesh, {len,tail,nose,head,front,hair,con})` grows fur on any skinned animal that already has a good skin (length and direction from its bones): fox, raccoon (CRIT), cats. `BEAST.bun` = fur for the rabbits (instanced, posed in the ANI shader); the rabbit's eyes are now painted in its shader (one was broken in the original). Birds, owl and eagle: not redone yet. `?oldbeast` = before.
- The workspace holds the dense originals (bake/hi/*.npz): a new chat needs them again from ~/Downloads to rebuild an animal; the finished models are in models/.

## Jan 1 s: AIR, the film light (target: the owner's Gemini video of the Wendigo; style A: our shapes, film light, mist, detail)
- `AIR` (index.html before `tiltScene`; source tools/air_src.js): every view ray walks through the mist on the ground (height above the ground from ALPEN's height picture `tHt`, drifting banks), lit by the moon or low sun through its shadow map in slanting bundles, by the flashlight's cone and by fires / lamps. Half size on computers, quarter size on phones, smoothed by depth, laid over in postMat (`airK`). Replaces the flat mist and the old shafts while it is on: night, dawn, dusk. `AIR.P` = haze, mist, moon, amb, flash, grade. `AIR.force` 0..1 for tests. ?nofilm = old nights.
- Night grade `airG` in postMat: stronger moon side and edge, deeper shade, warm colours only keep their warmth where light falls on them, soft film curve. Careful: that curve must not see values above 1 (fire turned green).
- `AIRBUGS`: small glowing lights round you at night.
- Tests: work/start2.sh (VN=moon|camp|dusk|dawn|noon|snowy) opens one place in a page that stays open, sv.sh FILE.js runs blocks in it. One place per start: two places run out of memory here.

## Jan 1 t: real surfaces, the Wendigo in wood and bone, its own light
- RELIEF(sh,o) (tools/relief_src.js, models/relief.webp from tools/blender/relief.py: R rock, G earth, B bark, A fine): triplanar height bump + darker hollows on trunks, rocks (RELK table), steep ground, earth and paths. One-tap version on touch devices. ?norelief.
- Wendigo: wendigo_color.webp remade from metal grey to wood, bone and moss (tools/blender/wendigo/wood.py), bark relief in bind pose (vBP), teal glow. AIR.wen(d,k,dt): eye beams, breath, curls in the mist, light on what stands near, all inside the AIR shader (airE/airEd/airU/airT), no new light in the scene.
- Night foreground lifted: AIR.P.amb 1.9, grade .56. Day: airH = highlights keep colour, +30% brightness.
- Grass no longer lies pale on paths: the soil colour at its root is darkened to match the ground; phone grass (no shadows) is dimmer by day.

## Jan 1 u: real leaves and needles on the near trees, brighter days
- SPRAYS (tools/sprays_src.js, models/leafcards.webp from tools/blender/leafcards.py): cards of folded-paper leaves (maple, oak, birch, elder) and needle boughs grown out of each tree kind's own surface, colour read from the tree's picture at the same spot, same wind and dissolve (aHd copied). Nearest 22 trees within 38 m, phone 7 within 22 m with half the sprays. Shrinks with distance, nothing pops. ?nosprays. Tests: SPRAYS.at=[x,z] when CAMX moves the lens (the tick uses the game's own camera).
- Day grade (airH): +72% light with soft highlights, +20% colour, warm sun against cool shade.

## Jan 1 v: day grade tuned, sprays follow the machine's speed
- Day (airH): +55% light, soft highlight curve from .50, a little contrast, +13% colour. Checked forest, trail, coast.
- SPRAYS: LIM / RM follow PERF.ema: fast computer at full sharpness 40 trees / 54 m, normal 22 / 38 m, slow 10 / 28 m; phone 7 / 22 m, slow 3 / 17 m.
- Open: owl, eagle and small birds still have the old bodies (feather down for the owl was tried, could not be checked in a picture, left out). Not tested on a real phone or Mac.

## Jan 1 w: snow is white again, the owl has feathers
- Snow on the ground was mixed in BEFORE the ground's own colour steps, which multiplied it green/brown. It goes on last now (marker /*SNOWLAST*/ in groundMat, used by the snow step). RELIEF fades under snow (SNK / snK_).
- Day grade: airS (snow amount) keeps sunlit snow white with a breath of warmth, blue in the shade.
- Owl: BEAST.fuzz feathers + amber eyes on the `eyes` bone (blinks). The lens's near plane is ~1.4 m: take animal pictures from 2 m with a small fov (CAMX[6]).
- Small birds and the eagle left as they are: never closer than 5-15 m to the lens.
- Tests with snow: window.LAB_NOSNOW=0; W.scrub=true; W.season=false; set st.snow every step.

## Jan 1 x: film light and real rock in the caves
- AIR also runs in INT cave / crypt / deep / temple (airC = on, floor height): thin dust, low mist over the floor, flashlight cone and fires; no sun, no bugs.
- Watchers' cave (`inM`, light painted into the corners): rock relief on the painted light, deeper contrast. Deep caves (`rockMat`): the surface bends the light of flashlight and lantern (bump from ground_rock.jpg).
- Not looked at in pictures: crypt and temple with the new air.

## Jan 1 y: the film trailhead (test, one place)
- Owner wants the Gemini look; agreed: build ONE trailhead, he compares, then it spreads. Place: the signpost at (-61.2, 36), about 65 m west-southwest of camp. Dev menu: "Go to the film trailhead".
- FILM (tools/film_src.js): conifers within S.R (34 m) of S.at dissolve into trees with real boughs (3 kinds, made in the game from bent cards) when you are near; the forest tree keeps its shadow, collider, far picture (setO writes aHd, it.fk). models/bough.webp + bough_n.webp: tools/blender/filmbough.py + filmpack.py (every needle and leaf modelled, 2 x 2 tiles: pine, pine, maple, birch). ?nofilmtrees off, ?filmtrees everywhere (test only).
- The set: models/filmkit.glb (tools/blender/filmkit.py): boulders with cracks, mossy log, bare branches, leaf piles, stones, snow caps that grow with the snow (uv.x = thickness). uv.x light, uv.y moss / leaf colour.
- SPRAYS use the maple and birch boughs now (leafcards.webp is gone).
- Software frame test: boughs about +16 %, set +4 %. Counts go down when PERF.ema is high.

## Jan 1 z: the new pines are the forest
- Owner: "keep going". FILM now covers every conifer kind (SPEC: reach, start, gap, droop, tint per kind): 22 full + up to 150 light ones within 46 m, phone 6 + 80 within 38 m (no normal picture); fewer when PERF is slow. Colours: the same sums as AUTUMN (psOf / tint), so near and far agree, seasons too.
- Far pictures re-made from these trees: FILM.shot(name,S,px) in the page -> tools/blender/filmimp.py (answers of the test page are cut at 400 000 characters: webp, not png).
- Camp trees and trees being chopped (`trees`): film tree hangs on the mesh (FILM.CT), falls with it; alpha shadow. Tested: convert, chop, fall, gone.
- SPRAYS leave conifers to FILM.
- Tests: FILM.cam=[x,z,dirx,dirz] when CAMX moves the lens. Rough cost in software: phone +35 %, to be checked on the real phone.

## Jan 1 zz: film sets along the trails
- FILM.plan(): 121 places (4 trailheads, all signposts, every 17-30 m of trail): boulders (30 big, 150 smaller), 34 logs, branches, stones, 1550 leaf piles. Same places every time (own random row). Rules in `free`: 1.15 m beside the cleared path, not near roads, bridges, water, houses, doors (`inter`), camp (17 m), colliders, steep ground. Boulders and logs are solid (WORLDM.addC).
- Only what is near is drawn (leaves, branches 34 m, phone 22 m; rocks 95 m), the lists are refilled every 3 m walked.
- Wendigo, second pass: colour baked again from the owner's 5 M triangle original at 4096, normal and glow at 2048 (tools/blender/wendigo/hi4.py, mk4.py, wood.py; islands are filled outwards by the real layout). Only touch devices halve them now.

## Jan 2 a: leaf trees and bushes with real branches
- FILM covers maple, oak, elder, birch, birch_twin, young, aspen_gold too (`leafT`: trunk, limbs, forks, 95-215 leafy boughs over a round crown with lobes, never bare; birch bark with dashes). leafimp.webp and the aspen in treeimp.webp re-made from them (same covered area as before). Redwoods (r_*) and camp trees of other kinds keep SPRAYS.
- 496 bushes (bushG, same boughs) in twos and threes at the film places. Not solid.
- setColorAt on an InstancedMesh with count 0 makes an empty colour list (black): set it before count=0.
- For the bug afternoon (owner, Jan 2): speed on the phone and Mac with the new trees; now and then a black strip by the bridge at the film trailhead in test pictures (river bank?); crypt and temple with cave air not looked at; aiming on the Android browser link.

## Jan 2 b: closer to the film picture
- Redwoods: his trunks stay, the leaf lumps are cut away near you (`aHd` >= 2, `aCr` < -5 in AUTUMN) and FILM grows real hanging boughs (`bigT`, `r_*` in SPEC). Far pictures retaken (models/redimp.webp). Cinnamon bark with moss.
- Leaves: models/bough.webp leaf tiles have 3 x more, smaller leaves; blue channel = one number per leaf (own shade for each leaf). Boughs turn a little to show their leaves (`aSd`). Far pictures retaken.
- Snow is a dusting on trees (`userData.snowMul` in snowify), leaves keep their colour.
- Snow caps (signs, boulders, logs) never showed before: shader error `uv` declared twice. The shader check must look at LINK_STATUS (work/badgl.txt), `diagnostics` stays empty.
- Trail signs: old wood posts and arrows with snow caps. Wendigo 3.35 m (was 2.9).

## Jan 2 c: real stone and a floor of leaves
- `STONEG` (glsl) paints steep ground as layered stone with water streaks and moss; `STONEM(material)` does the same for big rocks of flat facets (the 4 crags, FILM.hill, and land()).
- models/leaffloor.webp (tools/blender/leaffloor.py): seamless fallen leaves, laid by the ground shader by density noise; some stay on top of snow, none on steep faces, sand, spring or summer.
- Autumn colours deeper (rust, burnt orange); the same numbers in leafC, LEAFP and FILM LC.

## Jan 2 d
- Middle distance: tree pictures take over at impR-5 for the kinds FILM grows (no lumpy middle models); FILM CAP 22/270 (phone 6/104).
- Steep stone shows through snow (`snowMul` on the ground and STONEM). Night: more mist, moonlight and fill (AIR.P).

## Jan 2 e
- Light in the mist is capped (`acc/=1+1.9*lum`): the Wendigo's eye beams and the flashlight no longer burn out the picture on snow; less teal veil (airT, airA, AIR.P). Flashlight a third weaker on snow.
- Pale and turquoise facets high up are stone (STONEG). FILM makes its other tree kinds ready in quiet moments (`wm`).

## Jan 2 f
- FILM, SPRAYS and AIR were off wherever `player.level` is 'low' (all lowlands, out of doors): now only `INT.on` switches them off.
- Plant kit bushes: 609 lumpy ones are left out of the merged mesh (`window.BUSHQ`, `geo.userData.fb`) and drawn by FILM as leafy bushes round you.
- Paths: finer grain, more leaves.

## Jan 2 g
- Leafy bushes are closed on top (seen from above they were rings).
- Open for the bug session: sometimes three lumpy bushes of an old kind stand by the shrine near (-3, -30); a far tree picture seen from very close looks like a square (only when the lens is far from you, in tests).
- Film trees now also cover the circle round the hiker (RP), not only round the lens: from the high view the far side had old trees. Cave doors (mouth, hatch, roots) are mossy stone.

## Jan 2 i
- Night: orange leaves keep their colour (wk), clearer shafts (bm), shade under trees never black.
- Snow: drifts and grain in snowify and on the FILM caps. GRAINM: fine relief on all plain coloured facets (matV, mat()).
- STONEG sets gSt_ (also pale high ground); grass and earth pictures reach up slopes; BOUL boulders use STONEM (instancing supported).
- Puddles drape over the ground with soft wet edges. No leaf floor on sand.

## Jan 2 j
- Fallen leaves (DRESS leaves_* and mosskit leaf_*: LFG) have real maple, oak and birch outlines; mosskit blade_* are many thin blades (BLG).
- models/grass_cards.png redone (3 x the blades, half as wide); grass stands taller and is deeper green from above.
- wildkit ivy leaves are five-lobed near you (wildkit.py heart).

## Jan 2 k
- FILM.rocks(): HI_rv_rock/_slab take film boulder shapes and stone, HI_salal/_moss become leafy shrubs (computers; runs now and then because the kit puts them out as you walk).
- Clover (CLG) and plain stones (G.dod) have natural shapes; bushes have their own material (bb) with more snow; tufts vanish earlier under snow.

## Jan 2 l
- SMOOTHL: ground faces that meet at a soft angle share light and colour (?facets: as before). Cliff edges stay sharp.
- Alpenglow keeps the texture of what it lights.

## Jan 2 m
- Gorge walls (S.gmat) use STONEG and RELIEF. Day fog thinner (fogDensity .0165, mist .10).

## Jan 2 n
- GRAINW: merged kit pieces (bridges, stairs, ledges) get wood grain on brown and red, fine stone elsewhere.

## Jan 2 o
- Campfires: wider pool, and the night grade keeps and warms colour round warm lights (wf in the post shader).

## Jan 2 p
- Plant kit ferns drawn by FILM as fronds (fernG, code 7); mosskit moss_* are soft tufts (MSG).

## Jan 2 q
- Wendigo bone is ivory by day; FILM.rocks also on phones; clover, moss and blades hide when st.snow > .34 (SNHIM).

## Jan 2 r
- DRESS leaves out clover, moss, blades, sprigs and small leaves while snowy; G.ico has an uneven shape.
