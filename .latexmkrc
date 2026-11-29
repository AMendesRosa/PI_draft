# Configuración de latexmk (la usa LaTeX Workshop en VSCode y también la terminal).
$pdf_mode = 1;            # compilar con pdflatex
$bibtex_use = 2;          # correr biber cuando haga falta y limpiar sus archivos
$pdflatex = 'pdflatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
$out_dir = '.';
@default_files = ('main.tex');
