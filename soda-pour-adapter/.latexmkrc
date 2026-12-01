system('python3 drawings.py') == 0 or die 'drawings.py failed';   # the part drawings, from parts.py
$pdf_mode = 4;                                   # lualatex
$out_dir = 'build';
@default_files = ('lesson.tex');
$jobname = 'soda-pour-adapter';                       # PDF named after the lesson
@alfdoc_sources = ('lesson.tex', 'drawings.py', 'parts.py');   # the files the PDF is built from
$alfdoc_base = 'e8cb5fb';                        # revision 1, the first review copy
do '../alfdoc.pl';                               # the shared style and the revision line
