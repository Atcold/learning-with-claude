# Sealed pour adapter

An adapter that seals under the support ring of a PCO 1881 bottle, pierces the factory cap with a threaded hollow needle, and pours sparkling water from the upside-down bottle using the bottle's own gas. The lesson shows the section drawing, the three parts to print, and the parts to buy.

- `lesson.tex`: the lesson, with the section drawing in TikZ.
- `lesson-it.tex`: the lesson in Italian, with `sheets-it.lua` translating the part drawings. Build it with `latexmk -jobname=soda-pour-adapter-it lesson-it.tex`.
- `measure.tex`: a one-page sheet for measuring the bottle neck and the printed collar, the sizes the collar has to fit. Build it with `latexmk -jobname=soda-pour-adapter-measure measure.tex`.
- `assembly.html`: the assembly as a 3D animation, step by step; open it in a browser.
- `parts.py`: the three printed parts as numbers, shared by the next two scripts.
- `model.py`: builds the parts with real threads and writes STEP and STL files to `build/`, and `soda-pour-adapter.3mf` with all four parts upright on one plate for Bambu Studio. Run it with `uv run --with build123d --with bd_warehouse python model.py`.
- `drawings.py`: writes the part drawings the lesson ends with and the part outlines in its first figure; the lesson's build runs it.
