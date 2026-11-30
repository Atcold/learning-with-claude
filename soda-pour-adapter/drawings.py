"""Write build/drawings.tex, one A4 portrait sheet per printed part, and build/figure.tex, the
part outlines for the lesson's Figure 1, from the numbers in parts.py.

The lesson inputs the file, and .latexmkrc runs this script before every build, so the
drawings always show the same geometry as the print files from model.py.
"""
from pathlib import Path

import parts as p

OUT = Path(__file__).parent / "build" / "drawings.tex"
FIGURE = OUT.with_name("figure.tex")    # the part outlines for Figure 1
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
    L = lambda a, b: f(b - a)            # a length between two heights
    dome_dims = rf"""
  \dimH{{-19}}{{-{p.R_OUT}}}{{{p.R_OUT}}}{{{p.DOME_LOW}}}{{Ø{f(2 * p.R_OUT)}}}
  \dimH[0.2]{{29}}{{-{p.R_WALL}}}{{{p.R_WALL}}}{{{p.WALL_TOP - 2}}}{{Ø{f(2 * p.R_WALL)}}}
  \dimH{{45}}{{-{p.R_BOSS}}}{{{p.R_BOSS}}}{{{p.BOSS_TOP - 1}}}{{Ø{f(2 * p.R_BOSS)}}}
  \dimV{{-31}}{{{p.DOME_LOW}}}{{{p.DOME_STEP}}}{{-{p.R_OUT}}}{{{L(p.DOME_LOW, p.DOME_STEP)}}}
  \dimV{{-31}}{{{p.DOME_STEP}}}{{{p.RING_TOP}}}{{-{p.R_RING_BORE}}}{{{L(p.DOME_STEP, p.RING_TOP)}}}
  \dimV{{-31}}{{{p.RING_TOP}}}{{{p.CAVITY_TOP}}}{{-{p.R_CAVITY}}}{{{L(p.RING_TOP, p.CAVITY_TOP)}}}
  \dimV{{-31}}{{{p.CAVITY_TOP}}}{{{p.WALL_TOP}}}{{-{p.R_WALL}}}{{{L(p.CAVITY_TOP, p.WALL_TOP)}}}
  \dimV{{-31}}{{{p.WALL_TOP}}}{{{p.BOSS_TOP}}}{{-{p.R_BOSS}}}{{{L(p.WALL_TOP, p.BOSS_TOP)}}}
  \dimV{{-38}}{{{p.DOME_LOW}}}{{{p.BOSS_TOP}}}{{-{p.R_OUT}}}{{{L(p.DOME_LOW, p.BOSS_TOP)}}}
  \draw[lead] (5.2,{p.CAVITY_TOP + 5})--(30,38) node[note] {{M10×1 inside thread, {L(p.CAVITY_TOP, p.BORE_TOP)} long\\printed at Ø{f(p.M10['d'] + p.CLEAR)}}};
  \draw[lead] ({p.R_SEAL_BORE},{p.BORE_TOP + 4})--(30,45) node[note] {{Ø{f(D)} smooth hole\\for the stem O-ring}};
  \draw[lead] ({p.R_CAVITY},12)--(30,22) node[note] {{Ø{f(2 * p.R_CAVITY)} inside,\\clears the cap}};
  \draw[lead] ({p.R_RING_BORE},-1)--(30,8) node[note] {{Ø{f(2 * p.R_RING_BORE)}, slides over\\the support ring}};
  \draw[lead] ({p.R_RING_BORE},{p.RING_TOP})--(30,15) node[note] {{step rests on\\the support ring}};
  \draw[lead] (22,-8)--(30,-3) node[note] {{M44×2 inside thread\\printed at Ø{f(p.M44['d'] + p.CLEAR)}}};
"""
    crest = (p.M44["d"] - p.CLEAR) / 2
    collar_dims = rf"""
  \dimH{{-17}}{{-{crest}}}{{{crest}}}{{{p.THREAD_LOW}}}{{M44×2}}
  \dimH{{4}}{{-{p.R_COLLAR_IN}}}{{{p.R_COLLAR_IN}}}{{{p.COLLAR_TOP}}}{{Ø{f(2 * p.R_COLLAR_IN)}}}
  \dimV{{-25}}{{{p.THREAD_LOW}}}{{{p.COLLAR_TOP}}}{{-{crest}}}{{{L(p.THREAD_LOW, p.COLLAR_TOP)}}}
  \dimV{{27}}{{{p.THREAD_LOW}}}{{{p.THREAD_TOP}}}{{{crest}}}{{{L(p.THREAD_LOW, p.THREAD_TOP)}}}
  \dimV{{27}}{{{p.THREAD_TOP}}}{{{p.COLLAR_TOP}}}{{{p.R_COLLAR_UP}}}{{{L(p.THREAD_TOP, p.COLLAR_TOP)}}}
  \draw[lead] ({p.R_COLLAR_UP - 1},{p.COLLAR_TOP - 1})--(32,6) node[note] {{45° face pushes\\the main O-ring}};
  \draw[lead] ({crest},-8)--(32,-8) node[note] {{M44×2 outside thread\\printed at Ø{f(p.M44['d'] - p.CLEAR)}}};
  \draw[lead] (14.5,-9.2)--(32,-18) node[note] {{inside follows\\the bottle's shoulder}};
"""
    g = p.BORE_TOP + 2.5
    stem_dims = rf"""
  \dimH{{57}}{{-{p.R_BOSS}}}{{{p.R_BOSS}}}{{{p.KNOB_TOP}}}{{Ø{f(2 * p.R_BOSS)}}}
  \dimV{{-13}}{{{p.CAVITY_TOP}}}{{{p.BORE_TOP}}}{{-5}}{{{L(p.CAVITY_TOP, p.BORE_TOP)}}}
  \dimV{{-13}}{{{p.BORE_TOP}}}{{{p.BOSS_TOP}}}{{-{p.R_SEAL}}}{{{L(p.BORE_TOP, p.BOSS_TOP)}}}
  \dimV{{-13}}{{{p.BOSS_TOP}}}{{{p.KNOB_TOP}}}{{-{p.R_BOSS}}}{{{L(p.BOSS_TOP, p.KNOB_TOP)}}}
  \dimV{{-13}}{{{p.KNOB_TOP}}}{{{p.STUB_TOP}}}{{-5.1}}{{{L(p.KNOB_TOP, p.STUB_TOP)}}}
  \dimV{{-17}}{{{p.CAVITY_TOP}}}{{{p.STUB_TOP}}}{{-{p.R_BOSS}}}{{{L(p.CAVITY_TOP, p.STUB_TOP)}}}
  \draw[lead] (5.6,{p.KNOB_TOP + 4})--(13,{p.STUB_TOP + 1}) node[note] {{1/8-inch NPT for the valve\\(modelled straight)}};
  \draw[lead] ({p.R_BORE},{p.KNOB_TOP - 2.5})--(13,{p.KNOB_TOP - 0.5}) node[note] {{Ø{f(2 * p.R_BORE)} water path}};
  \draw[lead] ({p.R_SEAL},{p.BOSS_TOP - 3.5})--(13,{p.BOSS_TOP - 1.5}) node[note] {{Ø{f(2 * p.R_SEAL)} seals in the\\Ø{f(D)} hole of the dome}};
  \draw[lead] ({p.R_GROOVE + 0.3},{g})--(13,{g}) node[note] {{groove Ø{f(2 * p.R_GROOVE)}, 2 wide,\\for the 8×1.5 O-ring}};
  \draw[lead] (5.1,{p.CAVITY_TOP + 6})--(13,{p.CAVITY_TOP + 6.5}) node[note] {{M10×1 outside thread\\printed at Ø{f(p.M10['d'] - p.CLEAR)}}};
  \draw[lead] ({p.R_NEEDLE},{p.CAVITY_TOP + 2})--(13,{p.CAVITY_TOP + 0.5}) node[note] {{Ø{2 * p.R_NEEDLE:g} hole, {p.NEEDLE_IN} deep,\\for the needle}};
"""
    # The collar comes in two halves: a view from above shows the cut between them.
    plan = r"""\begin{scope}[shift={(110,205)}, x=2mm, y=2mm]
  \draw[fill=red] (0,0) circle (21.8); \draw[fill=white] (0,0) circle (13);
  \draw[line width=0.8pt] (-21.8,0)--(-13,0) (13,0)--(21.8,0);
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
    # Figure 1 in the lesson: the same parts at their nominal sizes.
    n = p.NOMINAL
    macros = [r"\newcommand{\%s}{%s}" % (name, path(threaded(n[name], n["threads"].get(name, []))))
              for name in ("dome", "collar", "stem", "needle")]
    FIGURE.write_text("\n".join(macros) + "\n")


if __name__ == "__main__":
    main()
