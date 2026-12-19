#!/bin/bash
# Skaner kitobni OCR qiladi: ocr.sh <pdf> <chiqish.txt>  (sahifalar \f bilan, PDF bet tartibida)
set -u
PDF="$1"; OUT="$2"; W=$(mktemp -d /tmp/ocr_XXXX)
N=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
seq 1 "$N" | xargs -P 3 -I{} sh -c 'nice -n 19 pdftoppm -r 300 -gray -f {} -l {} -png "'"$PDF"'" "'"$W"'/p{}" && nice -n 19 tesseract "'"$W"'"/p{}*.png "'"$W"'/t{}" -l uzb --psm 3 >/dev/null 2>&1; rm -f "'"$W"'"/p{}*.png'
python3 - "$W" "$N" "$OUT" <<'PY'
import sys, pathlib
w, n, out = pathlib.Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
bet = [(w / f"t{i}.txt").read_text(errors="replace") if (w / f"t{i}.txt").exists() else "" for i in range(1, n + 1)]
open(out, "w").write("\f".join(bet)); print(out, n, "bet,", sum(map(len, bet)), "belgi")
PY
rm -rf "$W"
