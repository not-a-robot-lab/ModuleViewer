# Shared parts

| File | Part | Made by | License |
|---|---|---|---|
| `pj398sm.json` | Thonkiconn jack, WQP-PJ398SM | [Elektrofon](https://github.com/elektrofon/eda-3d-models), Copyright (c) 2021 | MIT, `pj398sm.LICENSE.txt` |
| `rk09k.json` | Alps RK09K pot | [dhaillant](https://github.com/dhaillant/kicad-3dmodels) | GPL-3.0, `rk09k.LICENSE.txt` |
| `rk097n.json` | RK097N pot, 15 mm shaft, 5 mm thread, standing on its feet | drawn here with the Alps datasheet sizes and the look of the common turquoise one (`rk097n.py`) | MIT, like this repo |
| `rk097dual.json` | RK097 double pot, lying, 15 mm shaft, 5 mm thread | drawn here with the sizes of KiCad's footprint and the Alps datasheet (`rk097dual.py`) | MIT, like this repo |
| `edge2x03.json`, `edge2x05.json` | Straight pin headers with the edge of a 1.6 mm board in between the rows | drawn here (`edge_header.py`) | MIT, like this repo |
| `pj316m.json` | PJ-316M jack with thread, 12.7 x 7 x 8.2 mm | drawn here from its main sizes (`pj316m.py`) | MIT, like this repo |

Changed: the jack and the RK09K were turned into meshes with `tools/step_to_part.py`, with pin 1 of the KiCad footprint at the origin. The
jack got a dark lining in its bore (`darken_bore.py`).

Keep this file and the licenses with the parts when you share them. The MIT license of this repo does not cover the first two.
