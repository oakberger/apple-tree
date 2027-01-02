# Apple Tree

A modular, 3D printable charging stand for iPhone, AirPods, Apple Watch and iPad. Stack the levels you need, swap or add pieces whenever you like, and run the cables inside the trunk.

<a href="https://oakberger.github.io/apple-tree/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/apple-tree-dark.webp">
    <img src="docs/apple-tree-light.webp" width="960" alt="The Apple Tree clicks together level by level, grows as devices are added on the website, and ends with its print files and picture manual">
  </picture>
</a>

**Design your own: https://oakberger.github.io/apple-tree/**

[Watch the video with sound](https://oakberger.github.io/apple-tree/docs/launch-video.mp4)

Pick a style, your devices, a base and add-ons, then download the print files and a picture manual drawn for exactly the tree you designed.

> The design is new and has not been test printed yet. Print the two click testers first and check that the click works on your printer.

## What is in here

| Path | What it is |
| --- | --- |
| `index.html`, `app.js` | The website: the five steps and the download |
| `manual.js`, `pics/manual/` | The picture manual: line drawings and steps, made for each design |
| `plan.js` | Works out which pieces fit where, and the parts list |
| `stage.js`, `soft.js` | The 3D view, with and without a graphics card |
| `data.json`, `kit-*.json`, `pics/` | Parts data, on-screen models and small pictures |
| `fonts/` | IBM Plex Sans and Mono, under the SIL Open Font License |
| `packs/` | All 369 print files (3MF), in 31 zips |
| `design/project/` | The 3D design: every part, assembly and strength test, as text files |
| `design/generator/` | The scripts that write those part files |
| `tools/` | Scripts that made the print files, clearance tables and pictures, the manual's fixed drawings (`tools/manual/`), and the tests |
| `docs/` | The document that explains the design, a sample manual (PDF) and the launch video |

The website is plain static files. There is nothing to build: serve the folder with any web host. The scripts in `tools/` and `design/generator/` are kept for reference. Their paths point to the machine they were written on, so change those before you run them.

## Printing

PETG, 0.4 mm nozzle, 0.2 mm layers, no supports. The manual lists walls, infill and brim for each piece.

## Note

Sizes, strength and steadiness come from drawings and simulation, not from a printed tree. An independent project, not made by or linked to Apple. Uses three.js, JSZip and IBM Plex. The look was reworked with the unslop method by Damir Sokolovsky (@heydamir).
