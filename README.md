# ModuleViewer

One 3D viewer for all the Eurorack modules. A module repo holds only its own model, `hardware/3d.json`; the page that
shows it is here.

## Look at a module

- **Any repo, also a private one:** download `hardware/3d.json` from the module's repo, open `index.html` from this repo
  and pick that file (or drop it on the page).
- **Public module, with GitHub Pages on for this repo:** `https://not-a-robot-lab.github.io/ModuleViewer/?module=Sch`
  opens the model straight from the module's repo. `?model=https://...` opens any other link.

Drag to turn, tap a part to see its number and value, hide the panel or the nuts, and play the assembly.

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
   from the top left corner of the panel's back. 10 mm is the height of a Thonkiconn.
2. Make the model. This needs KiCad 7 (with its Python and `kicad-cli`), numpy, Pillow and `rsvg-convert`:

   ```
   python3 tools/make_model.py ../Sch/tools/3d/module.json ../Sch/hardware/3d.json /path/to/kicad/3dmodels
   ```

The outline, holes, tracks and part places come from the board file; the holes and letters from the laser file. Run it
again after a change to either one.

`tools/make_page.py 3d.json page.html` puts the viewer and one model in a single web page, to send to somebody.

## Shared parts

`parts/` has the Thonkiconn and the RK09K and RK097N pots, which KiCad's library doesn't. `make_model.py` uses the Thonkiconn
and the RK09K for every board that has those footprints. The RK097N fits the RK09K footprint; a module with that pot says so
in its `module.json`: `"use": { "RK09K": "rk097n" }`. Add another one with `tools/step_to_part.py` and a line in `SHARED` in `make_model.py`.

## Limits

- Boards that lie behind the panel work. An upright board, like the one of 4040, needs `"turn"` in `place` and hasn't been tried.
- LEDs are always red, 3 mm, and drawn as if they sit in the panel.

## License

MIT, see [LICENSE](LICENSE), except the models in `parts/` (see [parts/README.md](parts/README.md)). Other parts in a
module's model come from the [KiCad libraries](https://www.kicad.org/libraries/license/), CC-BY-SA 4.0.
