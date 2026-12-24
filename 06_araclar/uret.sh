#!/bin/bash
# Tüm üretim hattı: veri işleme -> kütüphane -> şehir. Kullanım: PY=/yol/python ./uret.sh
cd "$(dirname "$0")"; PY=${PY:-python3}; set -e
for s in 1_zemin_bina 2_yol_zemin 3_yerlestir 4_doku; do echo "== $s"; $PY $s.py 2>&1 | grep -v apszKnown; done
for s in 5_kutuphane 6_sehir; do echo "== $s"; blender -b --python-exit-code 1 --python $s.py | grep -E "TIP|nesne|rror" ; done
