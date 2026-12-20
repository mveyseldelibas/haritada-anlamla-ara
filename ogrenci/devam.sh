#!/bin/sh
# hepsi.sh ogretmen adimindan sonrasi (hedef.npy hazirsa)
# Öğrenci modelin bütün hattı: derle -> öğretmen (BİLGE) -> eğitim -> tarayıcı dosyaları -> eşikler -> kör ölçüm -> statik paket -> eşitlik girdisi
# Kullanım: sh ogrenci/hepsi.sh [katman=12] [tur=10] [olcum_adi=ogrenci]
set -e
set -o pipefail
cd "$(dirname "$0")"
PY=${PY:-python}   # torch + sentence-transformers kurulu Python
export PYTHONIOENCODING=utf-8 HF_HUB_OFFLINE=1
$PY ogren.py "${1:-12}" "${2:-10}" 2>&1 | grep -v -i -E "warn|Loading weights"
$PY disari.py 2>&1 | grep -v -i warn
cd ../olcum
OGRENCI=1 $PY ayarla.py 2>&1 | grep -v -i warn
OGRENCI=1 $PY bagimsiz_olc.py "${3:-ogrenci}" 2>&1 | grep -v -i warn
cd ../ogrenci
$PY motor_json.py
python statik_hazirla.py
$PY esitlik.py 2>&1 | grep -v -i warn
echo HEPSI_BITTI
