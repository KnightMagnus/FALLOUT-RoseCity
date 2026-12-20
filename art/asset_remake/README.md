# Sources of the new models

- `models/`: Blender scripts, one or more per model. Run as `blender -b --python <script> -- <outdir>`.
- `kitbash/`: the Vigilant, Portlandia and Paul Bunyan. These start from parts you extract from your own copy of Fallout 4.
- `export/`: turns the scenes into game meshes, textures, materials, collision and distant versions.
- `placement/`: the steps that put them in the world, and the searches that measured walls and open ground for 0.6.7.
- `HANDOFF.md`, `EXPORT_LOG.md`: sizes, states and decisions per model.

`<project>` stands for the mod's working folder. Extracted game files, the Yellowtail font (Apache License 2.0) and scenes
that hold game parts are not included. The finished meshes and textures are in the release zip.
