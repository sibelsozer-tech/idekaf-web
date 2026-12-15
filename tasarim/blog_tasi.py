#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eski blogdaki (Blogger) yazıları icerik/yazilar/ klasörüne taşır.

  Windows:  py tasarim\\blog_tasi.py --onizle      (hiçbir şey yazmaz, yalnız listeler)
            py tasarim\\blog_tasi.py               (metinleri taşır)
            py tasarim\\blog_tasi.py --gorsel-indir (yazılardaki görselleri de indirir)
  Mac:      python3 tasarim/blog_tasi.py ...

Kurallar:
- Var olan künye (başlık, raf, etiket, özet) korunur; yalnız metin eklenir.
- Metni zaten dolu olan dosyaya dokunulmaz (elle yapılan düzeltme ezilmesin). Yeniden çekmek için --yeniden.
- Taşınan yazı "durum: taslak" olur: sitede hâlâ eski bloga bağlı görünür.
  Sibel Hanım okuyup onaylayınca künyede "durum: yayinda" yapılır ve üretici çalıştırılır.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
YAZILAR = KOK / "icerik" / "yazilar"
GORSEL = KOK / "docs" / "assets" / "img" / "yazilar"
BESLEME = "https://sibelsozer.blogspot.com/feeds/posts/default?alt=json&max-results=200"


def slug(s):
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")
    return re.sub(r"[^a-z0-9]+", "-", s.translate(tablo).lower()).strip("-")


class Cevirici(HTMLParser):
    """Blogger HTML'ini sade metne çevirir: paragraf, kalın, italik, bağlantı, görsel, alıntı, liste."""
    BLOK = {"p", "div", "h1", "h2", "h3", "h4", "li", "blockquote", "tr", "table", "ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parca, self.bag, self.atla, self.gorseller = [], [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.atla += 1
        elif tag == "br":
            self.parca.append("\n")
        elif tag in self.BLOK:
            self.parca.append("\n\n")
            if tag in ("h1", "h2", "h3", "h4"):
                self.parca.append("## ")
            elif tag == "li":
                self.parca.append("- ")
            elif tag == "blockquote":
                self.parca.append("> ")
        elif tag in ("b", "strong"):
            self.parca.append("**")
        elif tag in ("i", "em"):
            self.parca.append("*")
        elif tag == "a":
            self.bag.append(a.get("href", ""))
            self.parca.append("[")
        elif tag == "img" and a.get("src"):
            self.gorseller.append(a["src"])
            self.parca.append(f"\n\n![{a.get('alt', '')}]({a['src']})\n\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.atla = max(0, self.atla - 1)
        elif tag in self.BLOK:
            self.parca.append("\n\n")
        elif tag in ("b", "strong"):
            self.parca.append("**")
        elif tag in ("i", "em"):
            self.parca.append("*")
        elif tag == "a" and self.bag:
            self.parca.append(f"]({self.bag.pop()})")

    def handle_data(self, veri):
        if not self.atla:
            self.parca.append(veri.replace("\xa0", " ").replace("\n", " "))

    def sonuc(self):
        m = "".join(self.parca)
        m = re.sub(r"\[\s*(!\[[^\]]*\]\([^)]+\))\s*\]\([^)]*\)", r"\1", m)   # görseli saran bağlantı
        m = re.sub(r"(?<!!)\[\s*\]\([^)]*\)", "", m)                        # boş bağlantı (açıklaması boş görsele dokunma)
        m = re.sub(r"\*\*\s*\*\*|(?<!\*)\*\s*\*(?!\*)", "", m)              # boş kalın/italik
        m = re.sub(r"\*\*(\s+)", r"\1**", m)
        m = re.sub(r"[ \t]+", " ", m)
        m = re.sub(r" ?\n ?", "\n", m)
        m = re.sub(r"\n{3,}", "\n\n", m)
        m = re.sub(r"^(> |- |## )\s*$", "", m, flags=re.M)
        return re.sub(r"\n{3,}", "\n\n", m).strip()


def kunye_oku(yol):
    ham = yol.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", ham, re.S)
    if not m:
        return None, ""
    k = {}
    for satir in m.group(1).split("\n"):
        if ":" in satir:
            a, b = satir.split(":", 1)
            k[a.strip()] = b.strip()
    return k, m.group(2).strip()


def kunye_yaz(yol, k, govde):
    sira = ["baslik", "tarih", "raf", "etiketler", "kaynak", "durum", "ozet"]
    satirlar = [f"{a}: {k.get(a, '')}".rstrip() for a in sira]
    with open(yol, "w", encoding="utf-8", newline="\n") as d:
        d.write("---\n" + "\n".join(satirlar) + "\n---\n\n" + govde.strip() + "\n")


def main():
    ap = argparse.ArgumentParser(description="Eski blog yazılarını icerik/yazilar/ klasörüne taşır.")
    ap.add_argument("--onizle", action="store_true", help="hiçbir şey yazma, yalnız listele")
    ap.add_argument("--yeniden", action="store_true", help="metni dolu olan dosyaları da yeniden çek")
    ap.add_argument("--gorsel-indir", action="store_true", help="yazılardaki görselleri docs/assets/img/yazilar/ içine indir")
    ap.add_argument("--adres", default=BESLEME)
    a = ap.parse_args()

    try:
        with urllib.request.urlopen(urllib.request.Request(a.adres, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
            veri = json.loads(r.read().decode("utf-8"))
    except Exception as h:
        print(f"HATA: blog beslemesi okunamadı ({h}). İnternet bağlantısını ve blog adresini kontrol edin.")
        sys.exit(1)

    mevcut = {}
    for yol in YAZILAR.glob("*.md"):
        k, govde = kunye_oku(yol)
        if k and k.get("kaynak"):
            mevcut[k["kaynak"].replace("http://", "https://")] = (yol, k, govde)

    tasinan = atlanan = yeni = gorsel_say = 0
    for g in veri.get("feed", {}).get("entry", []):
        baslik = g["title"]["$t"].strip()
        tarih = g["published"]["$t"][:10]
        adres = next((l["href"] for l in g["link"] if l.get("rel") == "alternate"), "").replace("http://", "https://")
        etiketler = ", ".join(c["term"] for c in g.get("category", []))
        c = Cevirici()
        c.feed(g.get("content", g.get("summary", {})).get("$t", ""))
        metin = c.sonuc()

        if adres in mevcut:
            yol, k, eski = mevcut[adres]
            if eski and not a.yeniden:
                atlanan += 1
                print(f"  atlandı (metni dolu)   {yol.name}")
                continue
        else:
            yol = YAZILAR / f"{tarih}-{slug(baslik) or 'yazi'}.md"
            k = {"baslik": baslik, "tarih": tarih, "raf": "kalem", "etiketler": etiketler, "kaynak": adres, "ozet": ""}
            yeni += 1

        if a.gorsel_indir and not a.onizle:
            for n, src in enumerate(c.gorseller, 1):
                uzanti = (re.search(r"\.(jpe?g|png|gif|webp)", src, re.I) or [".jpg"])[0].lower()
                ad = f"{yol.stem}-{n}{uzanti}"
                try:
                    GORSEL.mkdir(parents=True, exist_ok=True)
                    tam = urllib.parse.quote(src if src.startswith("http") else "https:" + src, safe=":/?&=%#+,;@~")
                    istek = urllib.request.Request(tam, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(istek, timeout=60) as r:
                        (GORSEL / ad).write_bytes(r.read())
                    metin = metin.replace(f"]({src})", f"](gorsel/{ad})")
                    gorsel_say += 1
                except Exception as h:
                    print(f"  UYARI: görsel indirilemedi ({src[:60]}…): {h}")

        k["durum"] = "taslak"
        tasinan += 1
        print(f"  {'taşınacak' if a.onizle else 'taşındı'}  {tarih}  {len(metin.split()):>5} sözcük  {len(c.gorseller)} görsel  {yol.name}")
        if not a.onizle:
            kunye_yaz(yol, k, metin)

    print(f"\n{'ÖNİZLEME: dosya yazılmadı. ' if a.onizle else ''}{tasinan} yazı {'taşınacak' if a.onizle else 'taşındı'} "
          f"({yeni} yeni dosya), {atlanan} atlandı, {gorsel_say} görsel indirildi.")
    if not a.onizle:
        print("Sırada: yazıları okuyup onaylananların künyesinde 'durum: yayinda' yapmak, sonra üreticiyi çalıştırmak.")


if __name__ == "__main__":
    main()
