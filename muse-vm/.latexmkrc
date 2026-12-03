$pdf_mode = 4;                                   # lualatex
$out_dir = 'build';
@default_files = ('lesson.tex');
$jobname = 'muse-vm';                            # PDF named after the lesson
do '../alfdoc.pl';                               # the shared style and the revision line
