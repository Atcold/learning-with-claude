system('python3 drawings.py') == 0 or die 'drawings.py failed';   # the part drawings, from parts.py
$pdf_mode = 4;                                   # lualatex
$out_dir = 'build';
@default_files = ('lesson.tex');
$jobname = 'soda-pour-adapter';                       # PDF named after the lesson
do '../alfdoc.pl';                               # the shared style and the revision line
