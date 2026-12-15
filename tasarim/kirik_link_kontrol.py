#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docs/ içindeki sayfalarda kırık iç bağlantı, eksik görsel, eksik başlık/açıklama arar.

  Windows:  py tasarim\\kirik_link_kontrol.py
  Mac:      python3 tasarim/kirik_link_kontrol.py
Sunucu gerekmez; dosyaları doğrudan okur. Hiçbir dosyayı değiştirmez.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOCS = Path(__file__).resolve().parent.parent / "docs"
sorun, uyari = [], []

for sayfa in sorted(DOCS.rglob("*.html")):
    metin = sayfa.read_text(encoding="utf-8")
    if 'http-equiv="refresh"' in metin:
        continue  # eski adres yönlendirmesi
    ad = sayfa.relative_to(DOCS).as_posix()
    if not re.search(r"<title>[^<]{3,}</title>", metin):
        sorun.append(f"{ad}: <title> yok ya da boş")
    if not re.search(r'<meta name="description" content="[^"]{20,}"', metin):
        uyari.append(f"{ad}: meta açıklama yok ya da çok kısa")
    if len(re.findall(r"<h1[ >]", metin)) != 1:
        sorun.append(f"{ad}: sayfada tam bir tane h1 olmalı")
    for kalinti in ("lorem", "TODO"):
        if kalinti.lower() in metin.lower():
            uyari.append(f"{ad}: '{kalinti}' kalıntısı")
    if "[" in re.sub(r"<script.*?</script>", "", metin, flags=re.S) and re.search(r">[^<]*\[[^\]<]{3,}\][^<]*<", metin):
        uyari.append(f"{ad}: köşeli parantezli (doldurulacak) metin var")
    for m in re.finditer(r'(?:href|src)="([^"]+)"', metin):
        hedef = m.group(1)
        if hedef.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:", "//")):
            continue
        yol = unquote(urlsplit(hedef).path)
        if not yol:
            continue
        if yol.startswith("/"):
            if ad != "404.html":
                sorun.append(f"{ad}: kökten başlayan yol ({hedef}); test adresinde kırılır")
            continue
        dosya = (sayfa.parent / yol).resolve()
        if dosya.is_dir():
            dosya = dosya / "index.html"
        if not dosya.exists():
            sorun.append(f"{ad}: bulunamadı → {hedef}")

for g in sorted((DOCS / "assets" / "img").rglob("*")):
    if g.is_file() and g.stat().st_size > 600_000:
        uyari.append(f"{g.relative_to(DOCS).as_posix()}: {g.stat().st_size // 1024} KB (600 KB üstü, küçültülmeli)")

print(f"{len(list(DOCS.rglob('*.html')))} sayfa tarandı.")
for s in sorun:
    print("SORUN  " + s)
for u in uyari:
    print("UYARI  " + u)
print("TEMİZ" if not sorun else f"{len(sorun)} sorun var.")
sys.exit(1 if sorun else 0)
