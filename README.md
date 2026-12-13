# Power of 3D

An application to the Global Sustainability Space Challenge proposing 3D-printed food for astronauts: meals printed from rehydrated fruit and vegetable powder, nutritionally and structurally personalised for each crew member. The repository holds the application and the geometric estimate of what one printed meal would cost to make.

## What the estimate says

`python -m printer.cli` slices three meal shapes, walks the path a 1.2 mm nozzle would follow, and multiplies by the bead it lays down:

| Shape | Layers | Path | Paste | Powder at 25% solids | Water | Print time |
| --- | --- | --- | --- | --- | --- | --- |
| Flat portion, 100 mm across, 20 mm high | 25 | 163.4 m | 157 mL | 41 g | 124 g | 92 min |
| Dome, 100 mm across, 40 mm high | 50 | 214.3 m | 206 mL | 54 g | 162 g | 121 min |
| Two tier, 100 mm base, 20 mm high | 25 | 133.0 m | 128 mL | 34 g | 101 g | 75 min |

Two things follow from those numbers, and both are uncomfortable for the proposal:

- **One nozzle is slow.** A single portion of the simplest shape takes about an hour and a half. One printer feeding six crew would need **9.2 hours of printing a day**, before anyone has eaten.
- **The paste is mostly water.** At 25% dry solids a flat portion carries 41 g of powder and 124 g of water. The storage saving the application argues for lives in the powder, so the number that matters for launch mass is the 41 g, not the 157 mL.

The path model checks itself against each shape's own volume: the paste it computes is within 0.12% of the volume of the shape being sliced, on all three.

## The figure

![One layer's path, the dome in layers, and what each shape costs](docs/figures/estimate.png)

Left: the spiral one layer's nozzle path would follow, 6.54 m of travel at 10.4 mm up. Middle: the dome as the slicer sees it, 50 layers of 0.8 mm. Right: print time, paste and powder per portion. Drawn by `scripts/make_figure.py` from `data/estimate.json`.

## What is in the repository

| Path | What it is |
| --- | --- |
| `Power of 3D.pdf` | The 3-page application: proposed idea, role of space, feasibility, sustainability, motivations and references |
| `printer/shapes.py` | The three meal shapes, as a radius against height |
| `printer/slicer.py` | Layer slicing, the spiral path, and the paste, powder, water and time estimate, with every assumption named |
| `printer/cli.py` | Prints the estimate and writes `data/estimate.json` |
| `scripts/make_figure.py` | Draws the figure from that JSON |
| `data/estimate.json` | The numbers above, with the assumptions they came from |

## Running it

```bash
python -m printer.cli                 # the table, written to data/estimate.json
python scripts/make_figure.py         # docs/figures/estimate.png
python -m printer.cli --nozzle 1.6 --feed 60   # the same meal with a wider, faster nozzle
```

Standard library only for the estimate; `matplotlib` for the figure.

## What the application argues

- A personalised printed meal keeps a crew fed properly and gives them a creative input in their food, which the application ties to mental wellbeing on long missions.
- Freeze-dried fruit and vegetable powder, rehydrated into a paste and printed, would cut both storage space and spoilage; a personalised menu would reduce food waste and launch mass.
- Feasibility rests on edible-material extrusion, already sold in machines such as the Foodini, with several nozzles so different materials print into one dish; the target is a printer the size of a microwave oven.
- The same texture-controlled food has uses on Earth, for older people and for people with dysphagia.
- Each team member adds a line on what they want from the challenge; Elsayed's is using machine learning to improve projects and working with other nationalities.

The application is a six-person submission. The estimate in this repository is Elsayed's own addition to it.

## Known limits

- **Nothing was printed.** The estimate is geometry and arithmetic from the assumptions in `printer/slicer.py`: bead width, layer height, travel speed, layer-change time, paste density and dry-solids fraction. Change those and the numbers move with them; `--nozzle` and `--feed` are there to try it.
- The shapes are simple solids, not a nutrition plan. The powder and water figures say nothing about whether the result is a balanced meal, which is the application's central claim and is not tested here.
- Print time ignores acceleration, retraction and the pauses a real paste printer needs, so it is a floor, not a schedule.
- Page 1 of the application still carries the template's placeholder line, "Here we can paste research".
- No demo video: the estimate is a calculation, and a recording of it would show a table of numbers rather than a machine doing anything.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
