-- The part sheets in Italian: reads build/drawings.tex, which drawings.py writes in English,
-- swaps its labels and notes, and hands the result to TeX. lesson-it.tex runs it with \directlua.
local f = assert(io.open("build/drawings.tex", "r"))
local s = f:read("a")
f:close()

-- Patterns first: they carry the numbers drawings.py computes from parts.py.
local patterns = {
  {"(M%d+×%d) inside thread, (%d+) long", "filettatura interna %1, lunga %2"},
  {"(M%d+×%d) inside thread", "filettatura interna %1"},
  {"(M%d+×%d) outside thread", "filettatura esterna %1"},
  {"(Ø[%d.]+) water path", "passaggio dell'acqua %1"},
  {"(Ø[%d.]+) seals in the\\\\(Ø[%d.]+) hole of the dome", "%1 fa tenuta nel\\\\foro %2 della cupola"},
  {"groove (Ø[%d.]+), (%d+) wide,\\\\for the 8×1.5 O%-ring", "gola %1, larga %2,\\\\per l'O-ring 8×1,5"},
  {"(Ø[%d.]+) hole, (%d+) deep,\\\\for the needle", "foro %1, profondo %2,\\\\per l'ago"},
}
local plain = {
  {"Sealed pour adapter", "Adattatore sigillato per versare"},
  {"{Part no.}", "{N. pezzo}"},
  {"{Part}", "{Pezzo}"},
  {"{Material}", "{Materiale}"},
  {"PETG, 100\\,\\% infill", "PETG, riempimento 100\\,\\%"},
  {"{Scale}", "{Scala}"},
  {"{Units}", "{Unità}"},
  {"{Date}", "{Data}"},
  {"{Sheet}", "{Foglio}"},
  {"{Dome}", "{Cupola}"},
  {"{Split collar}", "{Collare diviso}"},
  {"{Needle stem}", "{Stelo porta-ago}"},
  {"printed at ", "stampata a "},
  {"smooth hole\\\\for the stem O-ring", "foro liscio\\\\per l'O-ring dello stelo"},
  {" inside,\\\\clears the cap", " interno,\\\\lascia spazio al tappo"},
  {", slides over\\\\the support ring", ", scorre sopra\\\\l'anello di supporto"},
  {"step rests on\\\\the support ring", "il gradino poggia\\\\sull'anello di supporto"},
  {"45° face pushes\\\\the main O-ring", "la faccia a 45° spinge\\\\l'O-ring principale"},
  {"inside follows\\\\the bottle's shoulder", "l'interno segue\\\\la spalla della bottiglia"},
  {"{half A}", "{metà A}"},
  {"{half B}", "{metà B}"},
  {"Seen from above: the two halves meet along this line.", "Vista dall'alto: le due metà si uniscono lungo questa linea."},
  {"1/8-inch NPT for the valve\\\\(modelled straight)", "NPT da 1/8 di pollice per la valvola\\\\(modellata dritta)"},
  {"Print files from ", "File di stampa da "},
  {"} and \\texttt{", "} e \\texttt{"},
  {"Print it standing on its wide rim; the slicer adds supports under the flat ceiling over the cap.",
   "Stampala in piedi sul bordo largo; lo slicer aggiunge i supporti sotto il soffitto piatto sopra il tappo."},
  {"Print each half lying on its cut face.", "Stampa ogni metà appoggiata sulla faccia del taglio."},
  {"Print it standing upright, M10 end down; the slicer adds a little support under the knob.",
   "Stampalo in piedi, con l'estremità M10 in basso; lo slicer aggiunge un piccolo supporto sotto la manopola."},
  {"Section through the axis; threads drawn at their nominal size.",
   "Sezione lungo l'asse; filettature disegnate alla misura nominale."},
}

for _, r in ipairs(patterns) do s = s:gsub(r[1], r[2]) end
for _, r in ipairs(plain) do
  local a = r[1]:gsub("[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0")
  local b = r[2]:gsub("%%", "%%%%")
  s = s:gsub(a, b)
end

local lines = {}
for line in (s .. "\n"):gmatch("(.-)\n") do lines[#lines + 1] = line end
tex.print(lines)
