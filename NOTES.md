# Paperland: planned work not done yet

When asked "is there anything we didn't do yet that I planned on?", check this list first.

- **Animal model textures need work** (deer, wolf, bear). Not started.
- **Open world 4–5× bigger.** Only after the look and mood are settled in the Visual Lab maps. Plan the whole update before pushing it.
- **Part B ideas from handoff 12:** fuller climb rig (finger grips, toe edging, backpack sway); mood passes (fog banks, light rain, night sky, water shine); more Watcher behaviour; model fidelity (needs the original model sources from the owner).
- **Web deploy:** GitHub Pages is not enabled on the repo (Settings → Pages → Source: GitHub Actions), so the Pages workflow fails on every push.
- **tools/online-test/two_hikers.py:** "B walked" fails headless on every branch, main included; the test's walk timing needs fixing.

## Save points
- `save/look-alpine-v1` (branch, commit 364fe30; Look Lab version 1796789538-fd98): All Mountain Terrain before the faceted-mountain/fluffy-tree pass. Roll back with `git checkout save/look-alpine-v1 -- index.html`.

## Test maps
- `#alpine`: Visual Lab · All Mountain Terrain (DEV). Oregon Wilds' build with no coast and none of Ember Hollow (no hollow river, lake, bridge, cliffs, trails or cone mountains): a seeded layout (`plw-alp-seed`, panel "🎲 New map"), level spawn clearing with a seeded camp, ranges anywhere past it, wall of peaks at the edge, snow, scree, treeline. Gorges, ring road and bridges, rivers, animals, Watchers, grass kept. No hunger/cold/tiredness/fainting there. Mountains are built from ~3.8 m flat facets (`mtn0` → `mtn`), with terraced benches; snow on up-facing facets, slate (`P.truck`) faces; plants by height; 4 trails from camp to high benches; fluffy puff-cluster crowns (decidGeo, ALP only). Code: `ALP`, `ALPSEED`, `mtn0()`, `mtn()`, `snowY()`.
  In the Look Lab, use the panel's Map row (stored as `plw-lab-map`); in tests, `LABMAP=alpine tools/look-lab/shot.py '#lab' …`.
