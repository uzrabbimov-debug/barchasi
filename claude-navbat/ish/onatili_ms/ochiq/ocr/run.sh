cd /opt/claude-navbat/ish/onatili_ms/ochiq/ocr
for n in 3 7 9; do f=$(ls /opt/kunlik/onatili/tg/*.pdf | sed -n "${n}p"); pdftoppm -r 200 -png "$f" p$n; for p in p$n-*.png; do tesseract $p ${p%.png} -l uzb+uzb_cyrl --psm 4 2>/dev/null; done; cat p$n-*.txt > o$n.txt; done; echo done > OK
