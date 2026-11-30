"""Write build/drawings.tex: one A4 portrait sheet per printed part, from the numbers in parts.py.

The lesson inputs the file, and .latexmkrc runs this script before every build, so the
drawings always show the same geometry as the print files from model.py.
"""
from pathlib import Path

import parts as p

OUT = Path(__file__).parent / "build" / "drawings.tex"
W, H = 192, 278                    # drawing area inside 8 mm margins, mm
TB_W, TB_H = 112, 30               # title block


def threaded(profile, threads):
    """The profile with each thread drawn as teeth at its nominal size."""
    out = []
    n = len(profile)
    for i in range(n):
        a, b = profile[i], profile[(i + 1) % n]
        out.append(a)
        for r, z0, z1, spec, outside in threads:
            if abs(a[0] - r) < 1e-6 and abs(b[0] - r) < 1e-6:
                lo, hi = min(a[1], b[1]), max(a[1], b[1])
                if lo - 1e-6 <= z0 and z1 <= hi + 1e-6:
                    depth = (0.61343 if outside else 0.54127) * spec["pitch"]
                    tip = r + depth if outside else r - depth
                    zs, z, k = [], z0, 0
                    while z <= z1 + 1e-6:
                        zs.append((r if k % 2 == 0 else tip, z))
                        z += spec["pitch"] / 2
                        k += 1
                    if b[1] < a[1]:
                        zs.reverse()
                    out.extend(zs)
    return out


def path(pts, mirror=False):
    s = -1 if mirror else 1
    return "--".join(f"({s * r:.3f},{z:.3f})" for r, z in pts) + "--cycle"


def frame(title, number, sheet, scale, material):
    """Border and title block, in mm on the sheet."""
    x0 = W - TB_W
    rows = [(0, 10), (10, 20), (20, TB_H)]
    t = [r"\draw[line width=0.6pt] (0,0) rectangle (%d,%d);" % (W, H),
         r"\draw (%g,0) rectangle (%g,%g);" % (x0, W, TB_H)]
    for y0, y1 in rows[:-1]:
        t.append(r"\draw (%g,%g)--(%g,%g);" % (x0, y1, W, y1))
    for x in (x0 + 37, x0 + 74):
        t.append(r"\draw (%g,0)--(%g,20);" % (x, x))
    def cell(x, y, label, value, w=37):
        return (r"\node[anchor=north west, font=\tiny, text=black!55, inner sep=1.2pt] at (%g,%g) {%s};" % (x, y, label) +
                r"\node[anchor=south west, font=\footnotesize, inner sep=1.5pt] at (%g,%g) {%s};" % (x, y - 10, value))
    t.append(r"\node[anchor=north west, font=\tiny, text=black!55, inner sep=1.2pt] at (%g,%d) {Part};" % (x0, TB_H))
    t.append(r"\node[anchor=west, font=\large\bfseries] at (%g,%g) {%s};" % (x0 + 2, 24, title))
    t.append(r"\node[anchor=east, font=\footnotesize] at (%g,%g) {Sealed pour adapter};" % (W - 2, 24))
    t += [cell(x0, 20, "Part no.", number), cell(x0 + 37, 20, "Material", material), cell(x0 + 74, 20, "Scale", scale),
          cell(x0, 10, "Units", "mm"), cell(x0 + 37, 10, "Date", "2026-11-29"), cell(x0 + 74, 10, "Sheet", sheet)]
    return "\n".join(t)


def dims_macros():
    return r"""
\tikzset{dimline/.style={<->, line width=0.3pt}, extl/.style={line width=0.25pt}, lead/.style={line width=0.3pt},
  note/.style={anchor=west, font=\footnotesize, align=left, inner sep=1pt}, dimtext/.style={font=\footnotesize, fill=white, inner sep=1pt}}
% \dimV{x}{z1}{z2}{feature x}{text}: vertical dimension at x, extension lines from the feature
\newcommand{\dimV}[5]{\draw[extl] (#4,#2)--(#1,#2); \draw[extl] (#4,#3)--(#1,#3);
  \draw[dimline] (#1,#2)--(#1,#3) node[midway, dimtext, rotate=90] {#5};}
% \dimH{y}{x1}{x2}{feature y}{text}
\newcommand{\dimH}[6][0.5]{\draw[extl] (#3,#5)--(#3,#2); \draw[extl] (#4,#5)--(#4,#2);
  \draw[dimline] (#3,#2)--(#4,#2) node[pos=#1, dimtext] {#6};}
"""


def sheet(title, number, sheet_no, scale_txt, s, origin, colour, profile, threads, dims, notes, extra=""):
    """One sheet: the part cut through its axis at scale s, placed with its axis at origin (mm on the sheet)."""
    drawn = threaded(profile, threads)
    ox, oy = origin
    body = [r"\thispagestyle{empty}\noindent",
            r"\begin{tikzpicture}[x=1mm, y=1mm]",
            frame(title, number, sheet_no, scale_txt, "PETG, 100\\,\\% infill"),
            r"\begin{scope}[shift={(%g,%g)}, x=%gmm, y=%gmm]" % (ox, oy, s, s),
            r"\draw[fill=%s, line join=round] %s;" % (colour, path(drawn)),
            r"\draw[fill=%s, line join=round] %s;" % (colour, path(drawn, mirror=True)),
            r"\draw[draw opacity=.35] (0,%g)--(0,%g);" % (min(z for _, z in profile) - 4, max(z for _, z in profile) + 4),
            dims, r"\end{scope}", extra,
            r"\node[anchor=north west, align=left, font=\footnotesize, text width=78mm] at (4,%g) {%s\\[2pt]Section through the axis; threads drawn at their nominal size.};" % (H - 4, notes),
            r"\end{tikzpicture}"]
    return "\n".join(body)


def main():
    OUT.parent.mkdir(exist_ok=True)
    f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    D = 2 * p.R_SEAL_BORE
    dome_dims = rf"""
  \dimH{{-18}}{{-25}}{{25}}{{{p.DOME_LOW}}}{{Ø50}}
  \dimH[0.2]{{29}}{{-18.75}}{{18.75}}{{23.3}}{{Ø37.5}}
  \dimH{{45}}{{-9}}{{9}}{{{p.BOSS_TOP - 1}}}{{Ø18}}
  \dimV{{-31}}{{{p.DOME_LOW}}}{{{p.RING_TOP}}}{{-25}}{{{f(p.RING_TOP - p.DOME_LOW)}}}
  \dimV{{-31}}{{{p.RING_TOP}}}{{{p.CAVITY_TOP}}}{{-18.75}}{{{f(p.CAVITY_TOP - p.RING_TOP)}}}
  \dimV{{-31}}{{{p.CAVITY_TOP}}}{{{p.WALL_TOP}}}{{-18.75}}{{{f(p.WALL_TOP - p.CAVITY_TOP)}}}
  \dimV{{-31}}{{{p.WALL_TOP}}}{{{p.BOSS_TOP}}}{{-9}}{{{f(p.BOSS_TOP - p.WALL_TOP)}}}
  \dimV{{-38}}{{{p.DOME_LOW}}}{{{p.BOSS_TOP}}}{{-25}}{{{f(p.BOSS_TOP - p.DOME_LOW)}}}
  \dimV{{30}}{{{p.DOME_LOW}}}{{{p.THREAD_TOP}}}{{25}}{{{f(p.THREAD_TOP - p.DOME_LOW)}}}
  \draw[lead] (5.2,26)--(30,38) node[note] {{M10×1 inside thread, {f(p.BORE_TOP - p.CAVITY_TOP)} long\\printed at Ø{f(p.M10['d'] + p.CLEAR)}}};
  \draw[lead] (5.5,36)--(30,45) node[note] {{Ø{f(D)} smooth hole\\for the stem O-ring}};
  \draw[lead] (15.75,12)--(30,22) node[note] {{Ø31.5 inside,\\clears the cap}};
  \draw[lead] (16.8,-1)--(30,8) node[note] {{Ø33.6, slides over\\the support ring}};
  \draw[lead] (16.8,{p.RING_TOP})--(30,15) node[note] {{step rests on\\the support ring}};
  \draw[lead] (22,-8)--(30,-3) node[note] {{M44×2 inside thread\\printed at Ø{f(p.M44['d'] + p.CLEAR)}}};
"""
    collar_dims = rf"""
  \dimH{{-16}}{{-21.8}}{{21.8}}{{{p.THREAD_LOW}}}{{Ø{f(p.M44['d'] - p.CLEAR)}}}
  \dimH{{4}}{{-12.9}}{{12.9}}{{-0.5}}{{Ø25.8}}
  \dimV{{-25}}{{{p.THREAD_LOW}}}{{-0.5}}{{-21.8}}{{11.5}}
  \dimV{{27}}{{{p.THREAD_LOW}}}{{{p.THREAD_TOP}}}{{21.8}}{{{f(p.THREAD_TOP - p.THREAD_LOW)}}}
  \dimV{{27}}{{{p.THREAD_TOP}}}{{-0.5}}{{16.6}}{{3}}
  \draw[lead] (15.6,-1.6)--(32,6) node[note] {{45° face pushes\\the main O-ring}};
  \draw[lead] (21.8,-8)--(32,-8) node[note] {{M44×2 outside thread\\printed at Ø{f(p.M44['d'] - p.CLEAR)}}};
  \draw[lead] (14.5,-9.2)--(32,-18) node[note] {{inside follows\\the bottle's shoulder}};
"""
    stem_dims = rf"""
  \dimH{{58}}{{-9}}{{9}}{{{p.KNOB_TOP}}}{{Ø18}}
  \dimV{{-13}}{{{p.CAVITY_TOP}}}{{{p.BORE_TOP}}}{{-5}}{{10}}
  \dimV{{-13}}{{{p.BORE_TOP}}}{{{p.BOSS_TOP}}}{{-5.4}}{{10}}
  \dimV{{-13}}{{{p.BOSS_TOP}}}{{{p.KNOB_TOP}}}{{-9}}{{{f(p.KNOB_TOP - p.BOSS_TOP)}}}
  \dimV{{-13}}{{{p.KNOB_TOP}}}{{{p.STUB_TOP}}}{{-5.1}}{{8}}
  \dimV{{-17}}{{{p.CAVITY_TOP}}}{{{p.STUB_TOP}}}{{-9}}{{{f(p.STUB_TOP - p.CAVITY_TOP)}}}
  \draw[lead] (5.6,51.5)--(13,56) node[note] {{1/8-inch NPT for the valve\\(modelled straight)}};
  \draw[lead] (0.8,45)--(13,47) node[note] {{Ø1.6 water path}};
  \draw[lead] (5.4,38)--(13,40) node[note] {{Ø{f(2 * p.R_SEAL)} seals in the\\Ø{f(D)} hole of the dome}};
  \draw[lead] (4.6,33.8)--(13,34) node[note] {{groove Ø{f(2 * p.R_GROOVE)}, 2 wide,\\for the 8×1.5 O-ring}};
  \draw[lead] (5.1,27)--(13,28) node[note] {{M10×1 outside thread\\printed at Ø{f(p.M10['d'] - p.CLEAR)}}};
  \draw[lead] (1.0,23)--(13,22) node[note] {{Ø2.05 hole, 6 deep,\\for the needle}};
"""
    # The collar comes in two halves: a view from above shows the cut between them.
    plan = r"""\begin{scope}[shift={(110,205)}, x=2mm, y=2mm]
  \draw[fill=red] (0,0) circle (21.8); \draw[fill=white] (0,0) circle (12.9);
  \draw[line width=0.8pt] (-21.8,0)--(-12.9,0) (12.9,0)--(21.8,0);
  \node[font=\footnotesize] at (0,16.5) {half A}; \node[font=\footnotesize] at (0,-16.5) {half B};
  \node[anchor=north, font=\footnotesize] at (0,-23) {Seen from above: the two halves meet along this line.};
\end{scope}"""
    files = "Print files from \\texttt{model.py}: "
    sheets = [
        sheet("Dome", "SPA-1", "1 / 3", "2:1", 2, (85, 120), "aqua", p.DOME, p.THREADS["dome"], dome_dims,
              files + r"\texttt{dome.step}.\\Print it standing on its wide rim; the slicer adds supports under the flat ceiling over the cap."),
        sheet("Split collar", "SPA-2", "2 / 3", "5:2", 2.5, (72, 100), "red", p.COLLAR, p.THREADS["collar"], collar_dims,
              files + r"\texttt{collar-half-a.step} and \texttt{collar-half-b.step}.\\Print each half lying on its cut face.", extra=plan),
        sheet("Needle stem", "SPA-3", "3 / 3", "3:1", 3, (80, 40), "blue", p.STEM, p.THREADS["stem"], stem_dims,
              files + r"\texttt{needle-stem.step}.\\Print it standing upright, M10 end down; the slicer adds a little support under the knob."),
    ]
    OUT.write_text(dims_macros() + "\n\\newpage\n".join(sheets) + "\n")


if __name__ == "__main__":
    main()
