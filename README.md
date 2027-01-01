# ModuleViewer

One 3D viewer for all the Eurorack modules. A module repo holds only its own model, `hardware/3d.json`; the page that
shows it is here.

## Look at a module

- **Any repo, also a private one:** download `hardware/3d.json` from the module's repo, open `index.html` from this repo
  (with `wood.js` next to it) and pick that file (or drop it on the page).
- **Public module, with GitHub Pages on for this repo:** `https://not-a-robot-lab.github.io/ModuleViewer/?module=Sch`
  opens the model straight from the module's repo. `?model=https://...` opens any other link.

Drag to turn, tap a part to see its number and value, hide the panel, nuts or knobs, and play the assembly.

## Add a module

1. Put a `tools/3d/module.json` in the module's repo:

   ```json
   {
     "name": "Sch",
     "about": "5HP sequential switch",
     "board": "../../hardware/kicad/Sch_pcb.kicad_pcb",
     "panel": "../../hardware/panel/Sch_panel_5HP_lasercut.svg",
     "place": { "shift": [0.25, -14.25, -10] },
     "views": [
       { "name": "Front side", "from": [0.75, 0.3, 1] },
       { "name": "Close-up", "from": [0.7, 0.35, -1], "zoom": 0.36, "at": [15, -55, -12] }
     ]
   }
   ```

   `shift` is where the top left corner of the board's front sits, in mm: to the right, up (so down is minus) and forward
   from the top left corner of the panel's back. 10 mm is the height of a Thonkiconn. For a board that stands upright behind
   the panel, with its front to the right, add `"turn": [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]`.
   A module with several boards has a `boards` list instead of `board` and `place`. The same board can be in it more than
   once. Parts that are on no board, like a ribbon between them, go in `extra`, as files made like the ones in `parts/`.
   StereoMixer uses both:

   ```json
   "boards": [
     { "name": "Channel 1", "board": "channel.kicad_pcb", "place": { "shift": [3.54, -16.5, -0.3] } },
     { "name": "Main", "board": "main.kicad_pcb", "place": { "shift": [75, -16.5, -0.3] } }
   ],
   "extra": [{ "part": "plug.json", "name": "Ribbon plug", "at": [2.74, -80, -9.84] }]
   ```
2. Make the model. This needs KiCad 7 (with its Python and `kicad-cli`), numpy, Pillow and `rsvg-convert`:

   ```
   python3 tools/make_model.py ../Sch/tools/3d/module.json ../Sch/hardware/3d.json /path/to/kicad/3dmodels
   ```

The panels are cut from the sheet of wood in `wood.js`, at real size and each module from another spot. To use another sheet, put its
photo in there. One module can also have its own wood: name one or more photos in its `module.json`,
`"woods": [{ "name": "Birch", "photo": "birch.jpg" }]`. The path is from `module.json`; the photo fills the whole panel without
distortion, so crop it to about the shape of the panel. These photos go into `3d.json`, so keep them small (1400 pixels high is enough).
With more than one, a button in the viewer switches between them.

The outline, holes, tracks and part places come from the board file; the holes and letters from the laser file. Run it
again after a change to either one.

`tools/make_page.py 3d.json page.html` puts the viewer and one model in a single web page, to send to somebody.

## Shared parts

`parts/` has the Thonkiconn, the threaded PJ-316M jack, and the RK09K, RK097N and lying double RK097 pots, and
2x3 and 2x5 pin headers that sit on the edge of a board, which KiCad's library doesn't.
`make_model.py` uses all of these except the RK097N for every board that has those footprints. The RK097N fits the RK09K footprint; a module with that pot says so
in its `module.json`: `"use": { "RK09K": "rk097n" }`. The viewer puts a fluted wooden
knob on every RK097, 16 mm high, with a 6 mm hole for the T18 shaft. It is 12 mm wide; for the 15 mm one, name the pots
in `module.json`: `"knobs": { "RV1": 15 }`. The sizes are in `SIZES` in `index.html`. Add another one with `tools/step_to_part.py` and a line in `SHARED` in `make_model.py`.

## Limits

- LEDs are always red and 3 mm. They sit in the panel, or lie in a notch in the edge of an upright board (footprint
  `LED_3mm_edge`, as in 4040).

## License

MIT, see [LICENSE](LICENSE), except the models in `parts/` (see [parts/README.md](parts/README.md)). Other parts in a
module's model come from the [KiCad libraries](https://www.kicad.org/libraries/license/), CC-BY-SA 4.0.
