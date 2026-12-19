#!/bin/bash
cd /opt/claude-navbat/ish/tarix_mtest_6_9
PY=/opt/claude-navbat/ish/.rlvenv/bin/python
declare -A N=( [oz8]="8-sinf O‘zbekiston tarixi" [oz7]="7-sinf O‘zbekiston tarixi" [qd6]="6-sinf Qadimgi dunyo tarixi" [jt9]="9-sinf Jahon tarixi" [jt8]="8-sinf Jahon tarixi" [jt7]="7-sinf Jahon tarixi" )
declare -A F=( [oz8]="8-sinf_Ozbekiston_tarixi" [oz7]="7-sinf_Ozbekiston_tarixi" [qd6]="6-sinf_Qadimgi_dunyo_tarixi" [jt9]="9-sinf_Jahon_tarixi" [jt8]="8-sinf_Jahon_tarixi" [jt7]="7-sinf_Jahon_tarixi" )
for k in oz8 oz7 qd6 jt9 jt8 jt7; do
  n=$(ls data/$k/*.json 2>/dev/null | wc -l); [ $n -eq 0 ] && continue
  python3 tekshir.py $k > /dev/null 2>&1; 
  $PY chiz_mtest.py data/$k "natija/${F[$k]}_MAVZULASHGAN_TEST.pdf" "${N[$k]}" > natija/chiz_$k.txt 2>&1 && echo "PDF $k: $n mavzu" || echo "PDF $k XATO"
done
