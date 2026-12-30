# Apple Tree

A modular, 3D printable charging stand for iPhone, AirPods, Apple Watch and iPad. Stack the levels you need, swap or add pieces whenever you like, and run the cables inside the trunk.

**Design your own: https://oakberger.github.io/apple-tree/**

Pick a style, your devices, a base and add-ons, then download the print files and a step-by-step guide.

> The design is new and has not been test printed yet. Print the two click testers first and check that the click works on your printer.

## What is in here

| Path | What it is |
| --- | --- |
| `index.html`, `app.js` | The website: the five steps, the download and the guide |
| `plan.js` | Works out which pieces fit where, the parts list and the steps |
| `stage.js`, `soft.js` | The 3D view, with and without a graphics card |
| `data.json`, `kit-*.json`, `pics/` | Parts data, on-screen models and small pictures |
| `packs/` | All 369 print files (3MF), in 31 zips |
| `design/project/` | The 3D design: every part, assembly and strength test, as text files |
| `design/generator/` | The scripts that write those part files |
| `tools/` | Scripts that made the print files, clearance tables and pictures, and the tests |
| `docs/` | The document that explains the design (PDF) |

The website is plain static files. There is nothing to build: serve the folder with any web host. The scripts in `tools/` and `design/generator/` are kept for reference. Their paths point to the machine they were written on, so change those before you run them.

## Printing

PETG, 0.4 mm nozzle, 0.2 mm layers, no supports. The guide in the download lists walls, infill and brim for each piece.

## Note

Sizes, strength and steadiness come from drawings and simulation, not from a printed tree. An independent project, not made by or linked to Apple. Uses three.js and JSZip.
