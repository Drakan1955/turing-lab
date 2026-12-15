# Turing Lab

Turing patterns for Blender: spots, labyrinths and corals that grow on any mesh.

Turing Lab grows reaction-diffusion patterns (the Gray-Scott model) on the surface of a mesh, then turns them into a sculpture: raised from the surface, or cut through it along a clean contour. The idea goes back to Alan Turing, who proposed it in 1952 to explain the shapes of living things.

## Features

- Works on closed and open meshes; the working mesh is remeshed or split to suit the pattern
- Pattern size in scene units, independent of the mesh resolution
- Five presets: Spots, Labyrinth, Coral, Worms, Holes; Feed and Kill can be edited
- Start from random spots, from everywhere or from the selected vertices
- Live growth with Play, Stop (Esc) and Step
- Relief or perforated sculpture, with removal of small islands and optional Solidify
- Interface in English, with Italian translation.

## Requirements

Blender 4.2 LTS or later (also works in Blender 5.x). No external dependencies.

## Installation

- **Blender Extensions:** *Preferences → Get Extensions*, search for *Turing Lab*.
- **From a zip:** download `turing_lab_vX_Y_Z.zip` from the [Releases](../../releases) page, then *Preferences → Add-ons → Install from Disk…* and enable the addon.

Use it from the 3D Viewport sidebar (N), tab **Turing**: select a mesh, then *Prepare mesh*.

## Documentation

User manuals (Italian and English, PDF) are attached to each release; the sources are in [`docs/`](docs/).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

By Drakan.
