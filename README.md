# Apple Tree

A modular, 3D printable charging stand for iPhone, AirPods, Apple Watch and iPad. Stack the levels you need, swap or add pieces whenever you like, and run the cables inside the trunk.

<a href="https://oakberger.github.io/apple-tree/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/apple-tree-dark.webp">
    <img src="docs/apple-tree-light.webp" width="960" alt="The Apple Tree clicks together level by level, grows as devices are added on the website, and ends with its print files and picture manual">
  </picture>
</a>

**[Design your own](https://oakberger.github.io/apple-tree/)** &nbsp;·&nbsp; [Watch with sound](https://oakberger.github.io/apple-tree/docs/launch-video.mp4)

Pick a style, your devices, a base and add-ons. You get the print files and a picture manual drawn for exactly that tree, like [this sample](docs/Sample%20manual.pdf).

> The design has not been test printed yet. Print the two click testers first and check that the click works on your printer.

## What is in here

| Where | What |
| :-- | :-- |
| `index.html` `app.js` | The website, with its five steps and the download |
| `plan.js` | Which pieces fit where, and the parts list |
| `stage.js` `soft.js` | The 3D view, with and without a graphics card |
| `manual.js` `pics/manual/` | The picture manual, drawn for each tree |
| `data.json` `kit-*.json` | Parts data and on-screen models |
| `pics/` | Small pictures of the styles, bases and add-ons |
| `fonts/` | IBM Plex Sans and Mono, under the SIL Open Font License |
| `packs/` | All 369 print files (3MF), in 31 zips |
| `design/project/` | Every part, assembly and strength test of the 3D design, as text files |
| `design/generator/` | The scripts that write those text files |
| `tools/` | The scripts that made the print files, clearance tables, pictures and the manual's fixed drawings, and the tests |
| `docs/` | The document that explains the design, a sample manual and the launch video |

The website is static files with nothing to build, so any web host can serve the folder. The scripts in `tools/` and `design/generator/` are kept for reference. Their paths point to the machine they were written on, so change those before you run them.

## Printing

| Material | Nozzle | Layers | Supports | Bed |
| :-- | :-- | :-- | :-- | :-- |
| PETG | 0.4 mm | 0.2 mm | None | 180 × 180 mm |

The bed size is for the weighted base, the largest piece. With printed roots instead, 140 × 130 mm is enough. The manual lists the walls, infill and brim for each piece.

## Status and credits

Sizes, strength and steadiness come from drawings and simulation, not from a printed tree.

Built with [three.js](https://threejs.org), [JSZip](https://stuk.github.io/jszip/) and [IBM Plex](https://www.ibm.com/plex/). The look was reworked with the unslop method by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)).

An independent project, not made by or linked to Apple.
