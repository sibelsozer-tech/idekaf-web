#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""idekaf sitesi üreticisi.

icerik/ klasörünü okur, docs/ içindeki sayfaları yazar.
  Windows:  py tasarim\\uret.py
  Mac:      python3 tasarim/uret.py
Ek paket gerekmez (yalnız Python 3.9+).

docs/ içindeki .html dosyaları, sitemap.xml ve robots.txt ELLE DÜZENLENMEZ; bu betik ezer.
Elle düzenlenenler: icerik/ (metin ve veri), docs/assets/ (stil, betik, görsel), bu dosya (sayfa şablonları).
"""
import html
import json
import math
import re
import shutil
import sys
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
ICERIK = KOK / "icerik"
DOCS = KOK / "docs"

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
RAFLAR = {"iletisim": "İletişim ve medya", "kalem": "Kalem"}
URETILEN_KLASORLER = ["isler", "yazilar", "kurucu", "iletisim"]  # + site.json > eskiAdresler anahtarları

e = html.escape


def hata(mesaj):
    print("HATA: " + mesaj)
    sys.exit(1)


def json_oku(ad):
    yol = ICERIK / ad
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except json.JSONDecodeError as h:
        hata(f"{ad} okunamadı (satır {h.lineno}, sütun {h.colno}): {h.msg}. "
             "Genelde eksik virgül, fazladan virgül ya da kapanmamış tırnak.")


def slug(s):
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")
    return re.sub(r"[^a-z0-9]+", "-", s.translate(tablo).lower()).strip("-")


def tarih_yaz(t):
    try:
        y, a, g = (int(x) for x in t.split("-"))
        return f"{g} {AYLAR[a - 1]} {y}"
    except Exception:
        return t


# ---------- mini markdown ----------

def satir_ici(s):
    s = e(s, quote=False)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)",
               lambda m: f'<img src="{e(m.group(2))}" alt="{e(m.group(1))}" loading="lazy">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: f'<a href="{e(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", s)
    return s


def markdown(metin):
    cikti = []
    for blok in re.split(r"\n\s*\n", metin.strip()):
        satirlar = [x.rstrip() for x in blok.strip().split("\n") if x.strip()]
        if not satirlar:
            continue
        ilk = satirlar[0]
        if ilk.startswith("### "):
            cikti.append(f"<h3>{satir_ici(ilk[4:])}</h3>")
        elif ilk.startswith("## "):
            cikti.append(f"<h2>{satir_ici(ilk[3:])}</h2>")
        elif all(x.startswith("> ") or x == ">" for x in satirlar):
            cikti.append("<blockquote><p>" + "<br>".join(satir_ici(x[2:]) for x in satirlar) + "</p></blockquote>")
        elif all(re.match(r"[-*] ", x) for x in satirlar):
            cikti.append("<ul>" + "".join(f"<li>{satir_ici(x[2:])}</li>" for x in satirlar) + "</ul>")
        elif len(satirlar) == 1 and re.fullmatch(r"!\[[^\]]*\]\([^)]+\)", ilk):
            cikti.append(f"<figure>{satir_ici(ilk)}</figure>")
        else:
            cikti.append("<p>" + "<br>".join(satir_ici(x) for x in satirlar) + "</p>")
    return "\n".join(cikti)


# ---------- içerik okuma ----------

def yazilari_oku():
    yazilar = []
    for yol in sorted((ICERIK / "yazilar").glob("*.md")):
        ham = yol.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n?(.*)", ham, re.S)
        if not m:
            print(f"UYARI: {yol.name} künyesiz (--- ile başlamıyor), atlandı.")
            continue
        kunye = {}
        for satir in m.group(1).split("\n"):
            if ":" in satir:
                k, v = satir.split(":", 1)
                kunye[k.strip()] = v.strip()
        govde = m.group(2).strip()
        durum = kunye.get("durum", "taslak")
        if durum not in ("baglanti", "taslak", "yayinda"):
            print(f"UYARI: {yol.name} durum '{durum}' tanınmıyor; taslak sayıldı.")
            durum = "taslak"
        if durum == "yayinda" and not govde:
            print(f"UYARI: {yol.name} 'yayinda' ama metni boş; atlandı.")
            continue
        raf = kunye.get("raf", "kalem")
        if raf not in RAFLAR:
            print(f"UYARI: {yol.name} raf '{raf}' tanınmıyor; kalem sayıldı.")
            raf = "kalem"
        ozet = kunye.get("ozet", "")
        if not ozet and govde:
            duz = re.sub(r"[#>*\[\]!]|\(http[^)]*\)", "", govde).replace("\n", " ").strip()
            ozet = duz[:170].rsplit(" ", 1)[0] + "…" if len(duz) > 170 else duz
        yazilar.append({
            "dosya": yol.name,
            "slug": slug(yol.stem[11:]) or slug(yol.stem),
            "baslik": kunye.get("baslik", yol.stem),
            "tarih": kunye.get("tarih", yol.stem[:10]),
            "raf": raf,
            "etiketler": [x.strip() for x in kunye.get("etiketler", "").split(",") if x.strip()],
            "kaynak": kunye.get("kaynak", ""),
            "durum": durum,
            "ozet": ozet,
            "govde": govde,
        })
    yazilar.sort(key=lambda y: y["tarih"], reverse=True)
    gorunen = []
    for y in yazilar:
        if y["durum"] == "taslak":
            if not y["kaynak"]:
                continue          # yeni yazı taslağı: sitede görünmez
            y["durum"] = "baglanti"  # taşınmış ama onaylanmamış: eski bloga bağlı kalır
        gorunen.append(y)
    return gorunen


# ---------- sayfa kabuğu ----------

def kabuk(S, yol, baslik, aciklama, govde, aktif="", sinif="", onek=None):
    derinlik = yol.count("/")
    k = "../" * derinlik if onek is None else onek
    il = S["iletisim"]
    tam_baslik = f"{baslik} | {S['ad']}" if baslik else f"{S['ad']} | {S['slogan']}"
    menu = [("isler/", "İşler", "isler"), ("#uzmanliklar", "Uzmanlıklar", "uzm"),
            ("yazilar/", "Yazılar", "yazilar"), ("iletisim/", "İletişim", "iletisim")]
    baglar = []
    for adres, ad, anahtar in menu:
        simdi = ' aria-current="page"' if aktif == anahtar else ""
        baglar.append(f'<a href="{k}{adres}"{simdi}>{ad}</a>')
    kurucu_simdi = ' aria-current="page"' if aktif == "kurucu" else ""
    marka = (f'<img src="{k}assets/img/{e(S["logo"])}" alt="{e(S["unvan"])}" class="marka-logo">'
             if S.get("logo") else f'<span class="marka-yazi">{e(S["ad"])}</span>')
    kanonik = ""
    if S.get("adres"):
        kanonik = f'<link rel="canonical" href="{e(S["adres"].rstrip("/"))}/{yol}">'
    robots = '<meta name="robots" content="noindex">' if S.get("mod") != "canli" else ""
    serit = ('<p class="test-seridi">Test sürümü. Metinler taslaktır, köşeli parantezli yerler doldurulacak.</p>'
             if S.get("mod") != "canli" else "")
    sosyal = "".join(f'<li><a href="{e(s["adres"])}" rel="noopener">{e(s["ad"])}</a></li>' for s in il.get("sosyal", []))
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(tam_baslik)}</title>
<meta name="description" content="{e(aciklama)}">
{robots}
{kanonik}
<meta property="og:title" content="{e(tam_baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,300..900;1,62..125,300..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{k}assets/css/site.css">
</head>
<body class="{sinif}">
<a class="atla" href="#icerik">İçeriğe geç</a>
{serit}
<header class="ust">
  <a class="marka" href="{k or './'}" aria-label="{e(S['unvan'])} ana sayfa">{marka}<span class="marka-slogan">{e(S['slogan'])}</span></a>
  <button class="menu-dugme" aria-expanded="false" aria-controls="menu">Menü</button>
  <nav id="menu" class="menu" aria-label="Ana menü">
    {' '.join(baglar)}
    <a class="kurucu-dugme" href="{k}kurucu/"{kurucu_simdi}>Kurucu</a>
  </nav>
</header>
<main id="icerik">
{govde}
</main>
<footer class="alt">
  <div class="alt-ic">
    <p class="alt-marka">{e(S['ad'])}<span>{e(S['slogan'])}</span></p>
    <ul class="alt-liste">
      <li><a href="mailto:{e(il['eposta'])}">{e(il['eposta'])}</a></li>
      <li><a href="tel:{e(il['telefonUluslararasi'])}">{e(il['telefon'])}</a></li>
      <li>{e(il['sehir'])}</li>
    </ul>
    <ul class="alt-liste">{sosyal}</ul>
    <ul class="alt-liste">
      <li><a href="{k}isler/">İşler</a></li>
      <li><a href="{k}yazilar/">Yazılar</a></li>
      <li><a href="{k}kurucu/">Kurucu</a></li>
      <li><a href="{k}iletisim/">İletişim</a></li>
    </ul>
  </div>
  <p class="alt-telif">© {date.today().year} {e(S['unvan'])}</p>
</footer>
<a class="wa" href="https://wa.me/{e(il['whatsapp'])}" rel="noopener" aria-label="WhatsApp'tan yazın">
  <svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" d="M16 3.5a12.5 12.5 0 0 0-10.7 19L3.6 28.4l6.1-1.6A12.5 12.5 0 1 0 16 3.5Z"/><path fill="currentColor" d="M12.1 9.6c-.4-.9-.8-.9-1.2-.9h-1c-.4 0-.9.1-1.4.7-.5.5-1.800 1.8-1.800 4.300s1.900 5 2.100 5.300c.3.400 3.600 5.700 8.900 7.800 4.400 1.700 5.300 1.400 6.200 1.300 1-.1 3.100-1.300 3.500-2.500.400-1.200.400-2.300.300-2.500-.1-.2-.5-.4-1-.6l-3.600-1.700c-.5-.2-.8-.3-1.200.300-.300.500-1.300 1.600-1.600 2-.3.300-.600.400-1.100.100-.5-.2-2.200-.8-4.100-2.500-1.500-1.400-2.600-3.100-2.900-3.600-.300-.5 0-.8.200-1.100l.800-.900c.2-.3.300-.5.5-.9.200-.300.100-.6 0-.9l-1.600-3.900Z" transform="translate(4.2 4.4) scale(.62)"/></svg>
  <span>WhatsApp</span>
</a>
<script src="{k}assets/js/site.js" defer></script>
</body>
</html>
"""


def yaz(yol, icerik):
    hedef = DOCS / yol
    if yol.endswith("/") or yol == "":
        hedef = hedef / "index.html"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with open(hedef, "w", encoding="utf-8", newline="\n") as d:
        d.write(icerik)


# ---------- parçalar ----------

def is_satiri(i, k):
    kurum = f'<span class="is-kurum">{e(i["kurum"])}</span>' if i.get("kurum") else '<span class="is-kurum"></span>'
    yil = f'<span class="is-yil">{e(i["yil"])}</span>' if i.get("yil") else ""
    ne = f'<p class="is-ne">{e(i["ne"])}</p>' if i.get("ne") else ""
    gorsel = (f'<img class="is-gorsel" src="{k}assets/img/isler/{e(i["gorsel"])}" alt="" loading="lazy">'
              if i.get("gorsel") else "")
    ad = e(i["ad"])
    if i.get("baglanti"):
        ad = f'<a href="{e(i["baglanti"])}" rel="noopener">{ad}</a>'
    tur_ad = "Kurumsal" if i["tur"] == "kurumsal" else "Proje"
    return (f'<li class="is" data-tur="{e(i["tur"])}"><div class="is-bas"><h3 class="is-ad">{ad}</h3>{kurum}'
            f'<span class="is-tur">{tur_ad}</span>{yil}</div>{ne}{gorsel}</li>')


def yazi_satiri(y, k):
    if y["durum"] == "baglanti":
        href, ek = e(y["kaynak"]), ' rel="noopener"'
        not_ = '<span class="yazi-not">eski blogda açılır</span>'
    else:
        href, ek, not_ = f'{k}yazilar/{y["slug"]}/', "", ""
    ozet = f'<p class="yazi-ozet">{e(y["ozet"])}</p>' if y["ozet"] else ""
    return (f'<li class="yazi" data-raf="{y["raf"]}"><time datetime="{e(y["tarih"])}">{tarih_yaz(y["tarih"])}</time>'
            f'<div><h3><a href="{href}"{ek}>{e(y["baslik"])}</a></h3>{ozet}{not_}</div></li>')


def kafalar(n=12):
    return ('<div class="kafalar" aria-hidden="true">'
            + "".join(f'<span class="kafa{" degisik" if i == min(8, n - 2) else ""}"></span>' for i in range(n)) + "</div>")


# ---------- sayfalar ----------

def harfler(cumle, sinif="afis"):
    """Başlığı harf harf böler: her harf fareye ayrı tepki verir (site.js). Ekran okuyucu tek cümle okur."""
    satirlar = []
    for sozcuk in cumle.split(" "):
        satirlar.append('<span class="satir">' + "".join(f'<span class="harf">{e(h)}</span>' for h in sozcuk) + "</span>")
    return f'<h1 class="{sinif}" aria-label="{e(cumle)}"><span aria-hidden="true">' + " ".join(satirlar) + "</span></h1>"


def serit(isler):
    adlar = "".join(f"<span>{e(i['ad'])}</span>" for i in isler)
    return f'<div class="serit" aria-hidden="true"><div class="serit-ic">{adlar}{adlar}</div></div>'


def surec(S):
    d = S["anasayfa"].get("surec")
    if not d:
        return ""
    adim = "".join(f'<li class="adim"><span class="adim-nokta" aria-hidden="true"></span><h3>{e(x["ad"])}</h3><p>{e(x["metin"])}</p></li>'
                   for x in d["adimlar"])
    return f"""<section class="surec" aria-labelledby="surec-b">
  <h2 id="surec-b" class="kose">{e(d['baslik'])}</h2>
  <ol class="adimlar"><span class="hat" aria-hidden="true"></span>{adim}</ol>
</section>"""


def one_cikan(S, isler):
    kimlik = S["anasayfa"].get("oneCikan") or (isler[0]["id"] if isler else "")
    i = next((x for x in isler if x["id"] == kimlik), None)
    if not i:
        return ""
    gorsel = (f'<img src="assets/img/isler/{e(i["gorsel"])}" alt="{e(i["ad"])}">' if i.get("gorsel")
              else '<div class="oc-bos" role="img" aria-label="İş görseli eklenecek"><span>görsel bekleniyor</span></div>')
    ne = f'<p class="oc-ne">{e(i["ne"])}</p>' if i.get("ne") else ""
    return f"""<section class="one-cikan" aria-labelledby="oc-b">
  <div class="oc-yazi">
    <p class="kose">Öne çıkan iş</p>
    <h2 id="oc-b">{e(i['ad'])}</h2>
    <p class="oc-kurum">{e(i.get('kurum', ''))}</p>
    {ne}
    <p><a class="dugme" href="isler/">Bütün işler</a></p>
  </div>
  <div class="oc-gorsel"><i></i><i></i><i></i><i></i>{gorsel}</div>
</section>"""


def kurum_duvari(S, isler):
    if not S["anasayfa"].get("kurumDuvari"):
        return ""
    kurumlar = {}
    for i in isler:
        k = i.get("kurum", "")
        if k and not k.startswith("["):
            kurumlar.setdefault(k, []).append(i["ad"])
    if not kurumlar:
        return ""
    kutu = "".join(f'<li class="kurum" tabindex="0"><span class="kurum-ad">{e(k)}</span><span class="kurum-is">{e(" · ".join(v))}</span></li>'
                   for k, v in kurumlar.items())
    return f"""<section class="duvar" aria-labelledby="duvar-b">
  <h2 id="duvar-b" class="kose">Birlikte çalıştıklarımız</h2>
  <ul class="kurumlar">{kutu}</ul>
</section>"""


def alan_haritasi(S, isler):
    """Canlı alan ağı: düğümler süzülür, fareye çekilir, en yakın alan yanar (site.js > alan ağı)."""
    alanlar = S["anasayfa"].get("alanlar") or []
    if not alanlar:
        return ""
    veri = [{"ad": ad, "sayi": sum(1 for i in isler if i.get("alan") == ad)} for ad in alanlar]
    liste = "".join(f"<li>{e(v['ad'])}" + (f" ({v['sayi']} iş)" if v["sayi"] else "") + "</li>" for v in veri)
    return f"""<section class="alanlar" aria-labelledby="alan-b">
  <p class="hud" aria-hidden="true"><span>alan ağı</span><span>{len(alanlar)} düğüm</span><span data-alan-etkin>fareyi gezdirin</span></p>
  <h2 id="alan-b" class="kose">Çalıştığımız alanlar</h2>
  <canvas class="alan-ag" data-merkez="{e(S['ad'])}" data-alanlar="{e(json.dumps(veri, ensure_ascii=False))}" aria-hidden="true"></canvas>
  <ul class="alan-liste">{liste}</ul>
</section>"""


def kurucu_seridi(S):
    K = S["kurucu"]
    foto = (f'<img class="ks-foto" src="assets/img/kurucu/{e(K["foto"])}" alt="{e(K["ad"])}">'
            if K.get("foto") else '<div class="ks-foto bos" aria-hidden="true"></div>')
    return f"""<section class="kurucu-serit" aria-labelledby="ks-b">
  <canvas class="ag" aria-hidden="true"></canvas>
  {foto}
  <div class="ks-yazi">
    <p class="hud" aria-hidden="true"><span>kurucu</span><span>{e(K['unvan'])}</span></p>
    <blockquote><p>{e(K['giris'].split('. ')[0].rstrip('.') + '.')}</p></blockquote>
    <h2 id="ks-b">{e(K['ad'])}</h2>
    <p><a class="dugme ters" href="kurucu/">Kurucuyu tanıyın</a></p>
  </div>
</section>"""


def zaman_cizgisi(S):
    z = S["anasayfa"].get("zaman") or []
    if not z:
        return ""
    durak = "".join(f'<li class="durak"><span class="durak-yil">{e(x["yil"])}</span><p>{e(x["olay"])}</p></li>' for x in z)
    return f"""<section class="zaman" aria-labelledby="zaman-b">
  <div class="bolum-bas"><h2 id="zaman-b" class="kose">Zaman çizgisi</h2><span class="zaman-ipucu" aria-hidden="true">yana kaydır →</span></div>
  <ol class="duraklar" tabindex="0">{durak}</ol>
</section>"""


def alinti(S):
    A = S["kurucu"]["kalem"].get("alintilar") or []
    if not A:
        return ""
    veri = e(json.dumps(A, ensure_ascii=False))
    return f"""<section class="alinti" data-alintilar="{veri}" aria-labelledby="alinti-b">
  <h2 id="alinti-b" class="kose">{e(S['kurucu']['kalem']['baslik'])}'nden</h2>
  <blockquote><p data-soz>{e(A[0]['soz'])}</p><footer><cite data-yazi>{e(A[0]['yazi'])}</cite> · {e(S['kurucu']['ad'])}</footer></blockquote>
  <p class="alinti-eylem"><button type="button" class="dugme cizgi" data-sonraki>Başka bir cümle</button> <a class="dugme ters" href="yazilar/">Yazılara git</a></p>
</section>"""


def ana_sayfa(S, isler, yazilar):
    a = S["anasayfa"]
    uzm = "".join(
        f'<article class="uzm"><h3>{e(u["ad"])}</h3><div class="uzm-ic"><p>{e(u["ozet"])}</p><ul>'
        + "".join(f"<li>{e(b)}</li>" for b in u["basliklar"]) + "</ul></div></article>"
        for u in S["uzmanliklar"])
    one = "".join(is_satiri(i, "") for i in isler[:8])
    medya = [y for y in yazilar if y["raf"] == "iletisim"][:4]
    yaz_html = "".join(yazi_satiri(y, "") for y in medya)
    K = S["kurucu"]
    govde = f"""
<section class="giris">
  <canvas class="ag" aria-hidden="true"></canvas>
  <div class="nisan" aria-hidden="true"></div>
  <p class="hud" aria-hidden="true"><span>idekaf / iletişim ağı</span><span>{e(S['iletisim']['sehir'].split(',')[0])} 39.93°K 32.86°D</span><span data-saat>--:--:--</span><span>kuruluş {e(S['kurulus'])}</span></p>
  {harfler(S['slogan'] + '.')}
  <div class="giris-alt">
    <p class="giris-metin">{e(a['giris'])}</p>
    <p class="giris-eylem"><a class="dugme ters" href="isler/">İşlere bak</a> <a class="dugme cizgi" href="iletisim/">Bize yazın</a></p>
  </div>
  <p class="asagi" aria-hidden="true">kaydır</p>
</section>

<section class="bolum genis" id="uzmanliklar" aria-labelledby="uzm-b">
  <h2 id="uzm-b" class="kose">Uzmanlıklarımız</h2>
  <div class="uzm-liste">{uzm}</div>
</section>

{surec(S)}

{serit(isler)}

{one_cikan(S, isler)}

<section class="bolum genis" aria-labelledby="is-b">
  <div class="bolum-bas"><h2 id="is-b" class="kose">İşler</h2><a class="tumu" href="isler/">{len(isler)} işin tamamı</a></div>
  <ul class="is-liste">{one}</ul>
</section>

{kurum_duvari(S, isler)}

{alan_haritasi(S, isler)}

<section class="beyan" aria-labelledby="biz-b">
  <h2 id="biz-b" class="kose">Biz kimiz</h2>
  <div class="beyan-metin">{''.join(f'<p>{e(p)}</p>' for p in a['bizKimiz'])}
    <p class="kurucu-satir">İdekaf'ı {e(K['ad'])} kurdu. <a href="kurucu/">Kurucuyu tanıyın</a></p>
  </div>
</section>

{kurucu_seridi(S)}

{zaman_cizgisi(S)}

<section class="bolum genis" aria-labelledby="yazi-b">
  <div class="bolum-bas"><h2 id="yazi-b" class="kose">Yazılar</h2><a class="tumu" href="yazilar/">Yazıların tamamı</a></div>
  <ul class="yazi-liste">{yaz_html}</ul>
</section>

{alinti(S)}

<section class="cagri">
  <canvas class="ag" aria-hidden="true"></canvas>
  <h2>Anlatacak bir işiniz mi var?</h2>
  <p><a class="cagri-eposta" href="mailto:{e(S['iletisim']['eposta'])}">{e(S['iletisim']['eposta'])}</a></p>
</section>
"""
    yaz("", kabuk(S, "", "", S["tanim"], govde, sinif="ana"))


def bant(baslik, alt, hud, renk="grafit", iz=""):
    """İç sayfaların üst bandı: ağ zemini, gösterge satırı, fareye tepki veren dev başlık."""
    hud_html = "".join(f"<span>{e(h)}</span>" for h in hud if h)
    iz_html = f'<p class="iz"><a href="../">idekaf</a> / {e(iz)}</p>' if iz else ""
    alt_html = f'<p class="bant-alt">{e(alt)}</p>' if alt else ""
    return f"""<section class="bant {renk}">
  <canvas class="ag" aria-hidden="true"></canvas>
  <p class="hud" aria-hidden="true">{hud_html}</p>
  <div class="bant-ic">
    {iz_html}
    {harfler(baslik, "afis orta")}
    {alt_html}
  </div>
</section>"""


def isler_sayfasi(S, isler):
    satirlar = "".join(is_satiri(i, "../") for i in isler)
    kur = sum(1 for i in isler if i["tur"] == "kurumsal")
    govde = f"""
{bant("İşler.", "Kurumlar için yaptığımız marka ve iletişim işleri ile yer aldığımız projeler.",
      [f"{len(isler)} iş", f"{kur} kurumsal", f"{len(isler) - kur} proje", f"{S['kurulus']}'ten bugüne"], "grafit", "işler")}
<section class="bolum genis katalog">
  <div class="suzgec" role="group" aria-label="İş türü">
    <button data-suz="hepsi" aria-pressed="true">Tümü <b>{len(isler)}</b></button>
    <button data-suz="kurumsal" aria-pressed="false">Kurumsal <b>{kur}</b></button>
    <button data-suz="proje" aria-pressed="false">Proje <b>{len(isler) - kur}</b></button>
  </div>
  <ul class="is-liste sayili" data-liste>{satirlar}</ul>
</section>
<section class="cagri">
  <canvas class="ag" aria-hidden="true"></canvas>
  <h2>Sıradaki iş sizinki olabilir</h2>
  <p><a class="cagri-eposta" href="mailto:{e(S['iletisim']['eposta'])}">{e(S['iletisim']['eposta'])}</a></p>
</section>
"""
    yaz("isler/", kabuk(S, "isler/", "İşler", "İdekaf'ın kurumsal işleri ve projeleri.", govde, "isler", "ic"))


def okuma_suresi(metin):
    return max(1, round(len(metin.split()) / 200))


def yazilar_sayfasi(S, yazilar):
    K = S["kurucu"]["kalem"]
    n_il = sum(1 for y in yazilar if y["raf"] == "iletisim")
    n_ka = len(yazilar) - n_il
    yillar = {}
    for y in yazilar:
        yillar.setdefault(y["tarih"][:4], []).append(y)
    bloklar = []
    for yil, liste in yillar.items():
        satir = []
        for y in liste:
            if y["durum"] == "baglanti":
                href, ek, isaret = e(y["kaynak"]), ' rel="noopener"', '<span class="yk-not">eski blogda ↗</span>'
            else:
                href, ek, isaret = f'{y["slug"]}/', "", f'<span class="yk-not">{okuma_suresi(y["govde"])} dk okuma</span>'
            g, a = int(y["tarih"][8:10]), AYLAR[int(y["tarih"][5:7]) - 1][:3]
            satir.append(
                f'<li class="yk" data-raf="{y["raf"]}"><a href="{href}"{ek}>'
                f'<time datetime="{e(y["tarih"])}">{g} {a}</time>'
                f'<span class="yk-baslik">{e(y["baslik"])}</span>'
                f'<span class="yk-raf r-{y["raf"]}">{RAFLAR[y["raf"]]}</span>{isaret}</a></li>')
        bloklar.append(f'<section class="yil"><h2 class="yil-sayi" aria-label="{yil} yılı">{yil}</h2>'
                       f'<ul class="yk-liste" data-liste>{"".join(satir)}</ul></section>')
    ilk, son = (yazilar[-1]["tarih"][:4], yazilar[0]["tarih"][:4]) if yazilar else ("", "")
    govde = f"""
{bant("Yazılar.", "İki raf: iletişim, medya ve popüler kültür üzerine yazılar; bir de " + S['kurucu']['ad'] + "'in kişisel defteri.",
      [f"{len(yazilar)} yazı", f"{ilk}–{son}", "2 raf", "yazan " + S['kurucu']['ad']], "acik", "yazılar")}
<section class="raflar suzgec" role="group" aria-label="Raf seç">
  <button class="raf-kutu hepsi" data-suz="hepsi" aria-pressed="true"><span class="raf-ad">Tümü</span><span class="raf-say">{len(yazilar)}</span><span class="raf-not">bütün yazılar, yeniden eskiye</span></button>
  <button class="raf-kutu il" data-suz="iletisim" aria-pressed="false"><span class="raf-ad">{RAFLAR['iletisim']}</span><span class="raf-say">{n_il}</span><span class="raf-not">meslek, medya, popüler kültür</span></button>
  <button class="raf-kutu ka" data-suz="kalem" aria-pressed="false"><span class="raf-ad">{e(K['baslik'])}</span><span class="raf-say">{n_ka}</span><span class="raf-not">{e(K['altbaslik'])}</span></button>
</section>
<div class="yillar">
{"".join(bloklar)}
</div>
"""
    yaz("yazilar/", kabuk(S, "yazilar/", "Yazılar", "İletişim, medya ve popüler kültür yazıları ile kişisel yazılar.", govde, "yazilar", "ic"))
    yayinda = [y for y in yazilar if y["durum"] == "yayinda"]
    for i, y in enumerate(yayinda):
        etiket = "".join(f"<li>{e(x)}</li>" for x in y["etiketler"])
        kaynak = (f'<p class="yazi-kaynak">İlk yayın: <a href="{e(y["kaynak"])}" rel="noopener">{e(K["baslik"])}</a></p>'
                  if y["kaynak"] else "")
        yeni_y = yayinda[i - 1] if i > 0 else None
        eski_y = yayinda[i + 1] if i + 1 < len(yayinda) else None
        gezin = '<nav class="yazi-gezin" aria-label="Öteki yazılar">'
        gezin += (f'<a class="eski" href="../{eski_y["slug"]}/"><span>önceki yazı</span>{e(eski_y["baslik"])}</a>' if eski_y else "<span></span>")
        gezin += (f'<a class="yeni" href="../{yeni_y["slug"]}/"><span>sonraki yazı</span>{e(yeni_y["baslik"])}</a>' if yeni_y else "<span></span>")
        gezin += "</nav>"
        g = f"""
<div class="ilerleme" aria-hidden="true"></div>
<article>
  <header class="bant {'kirmizi' if y['raf'] == 'iletisim' else 'grafit'} yazi-bant">
    <canvas class="ag" aria-hidden="true"></canvas>
    <p class="hud" aria-hidden="true"><span>{RAFLAR[y['raf']]}</span><span>{tarih_yaz(y['tarih'])}</span><span>{okuma_suresi(y['govde'])} dk okuma</span></p>
    <div class="bant-ic">
      <p class="iz"><a href="../../">idekaf</a> / <a href="../">yazılar</a> / {RAFLAR[y['raf']].lower()}</p>
      <h1 class="yazi-baslik">{e(y['baslik'])}</h1>
      <p class="bant-alt">{e(S['kurucu']['ad'])} · <time datetime="{e(y['tarih'])}">{tarih_yaz(y['tarih'])}</time></p>
    </div>
  </header>
  <div class="yazi-sayfa">
    <div class="yazi-govde">
{markdown(y['govde'])}
    </div>
    <ul class="etiketler">{etiket}</ul>
    {kaynak}
  </div>
</article>
{gezin}
"""
        g = g.replace('src="gorsel/', 'src="../../assets/img/yazilar/')
        yol = f"yazilar/{y['slug']}/"
        yaz(yol, kabuk(S, yol, y["baslik"], y["ozet"] or y["baslik"], g, "yazilar", "ic"))


def kurucu_sayfasi(S, isler, yazilar):
    K = S["kurucu"]
    foto = (f'<img class="kurucu-foto" src="../assets/img/kurucu/{e(K["foto"])}" alt="{e(K["ad"])}">'
            if K.get("foto") else '<div class="kurucu-foto bos" role="img" aria-label="Fotoğraf eklenecek"></div>')
    bireysel = "".join(
        f'<li><h3>{e(m["ad"])}</h3>' + (f'<p>{e(m["not"])}</p>' if m.get("not") else "") + "</li>"
        for m in K["bireysel"]["maddeler"])
    sirket = "".join(f'<li><h3>{e(u["ad"])}</h3><p>{e(u["ozet"])}</p></li>' for u in S["uzmanliklar"])
    kalem = [y for y in yazilar if y["raf"] == "kalem"][:6]
    kalem_html = "".join(yazi_satiri(y, "../") for y in kalem)
    sosyal = "".join(f'<a href="{e(s["adres"])}" rel="noopener">{e(s["ad"])}</a>' for s in K.get("sosyal", []))
    n_kalem = sum(1 for y in yazilar if y["raf"] == "kalem")
    govde = f"""
<section class="bant kirmizi kurucu-bas">
  <canvas class="ag" aria-hidden="true"></canvas>
  <p class="hud" aria-hidden="true"><span>kurucu dosyası</span><span>{e(K['unvan'])}</span><span>{e(S['iletisim']['sehir'].split(',')[0])}</span></p>
  <div class="kurucu-izgara">
    <div class="kurucu-yazi">
      {harfler(K['ad'], "afis orta")}
      <p class="kurucu-giris">{e(K['giris'])}</p>
      <p class="kurucu-sosyal">{sosyal}</p>
    </div>
    {foto}
  </div>
</section>

<section class="beyan" aria-labelledby="oz-b">
  <h2 id="oz-b" class="kose">Özgeçmiş</h2>
  <div class="beyan-metin oz">{''.join(f'<p>{e(p)}</p>' for p in K['ozgecmis'])}</div>
</section>

<section class="ayrim" aria-label="Bireysel ve şirket çalışmaları">
  <div class="ayrim-kol">
    <p class="ayrim-etiket">kendi adıma</p>
    <h2>{e(K['bireysel']['baslik'])}</h2>
    <p class="ayrim-aciklama">{e(K['bireysel']['aciklama'])}</p>
    <ul>{bireysel}</ul>
  </div>
  <div class="ayrim-kol sirket">
    <p class="ayrim-etiket">ekip olarak</p>
    <h2>{e(K['sirket']['baslik'])}</h2>
    <p class="ayrim-aciklama">{e(K['sirket']['aciklama'])}</p>
    <ul>{sirket}</ul>
    <p><a class="dugme ters" href="../isler/">{e(K['sirket']['baglantiMetni'])}</a></p>
  </div>
</section>

<section class="kalem" aria-labelledby="kalem-b">
  <canvas class="ag" aria-hidden="true"></canvas>
  <p class="hud" aria-hidden="true"><span>kişisel defter</span><span>{n_kalem} yazı</span></p>
  <h2 id="kalem-b">{e(K['kalem']['baslik'])}</h2>
  <p class="kalem-alt">{e(K['kalem']['altbaslik'])}</p>
  <p class="kalem-aciklama">{e(K['kalem']['aciklama'])}</p>
  <ul class="yazi-liste">{kalem_html}</ul>
  <p><a class="dugme cizgi" href="../yazilar/">Yazıların tamamı</a></p>
</section>
"""
    yaz("kurucu/", kabuk(S, "kurucu/", f"{K['ad']}, kurucu", K["giris"][:155], govde, "kurucu", "ic kurucu-sayfa"))


def iletisim_sayfasi(S):
    il = S["iletisim"]
    sosyal = "".join(f'<a class="kanal kucuk" href="{e(s["adres"])}" rel="noopener"><span class="kanal-ad">{e(s["ad"].lower())}</span><span class="kanal-deger">{e(s["adres"].split("//")[1].rstrip("/"))}</span><span class="kanal-ok" aria-hidden="true">↗</span></a>' for s in il.get("sosyal", []))
    govde = f"""
{bant("Bize yazın.", "Anlatacak bir işiniz varsa en hızlı yol e-posta ya da WhatsApp.",
      [il['sehir'].split(',')[0] + " 39.93°K 32.86°D", "hat açık", "DATA-SAAT"], "grafit", "iletişim")}
<section class="kanallar" aria-label="İletişim kanalları">
  <a class="kanal" href="mailto:{e(il['eposta'])}"><span class="kanal-ad">e-posta</span><span class="kanal-deger">{e(il['eposta'])}</span><span class="kanal-ok" aria-hidden="true">↗</span></a>
  <a class="kanal" href="https://wa.me/{e(il['whatsapp'])}" rel="noopener"><span class="kanal-ad">whatsapp</span><span class="kanal-deger">Hemen yazın</span><span class="kanal-ok" aria-hidden="true">↗</span></a>
  <a class="kanal" href="tel:{e(il['telefonUluslararasi'])}"><span class="kanal-ad">telefon</span><span class="kanal-deger">{e(il['telefon'])}</span><span class="kanal-ok" aria-hidden="true">↗</span></a>
  {sosyal}
</section>
<section class="terminal" aria-labelledby="mesaj-b">
  <div class="terminal-bas"><span></span><span></span><span></span><h2 id="mesaj-b">mesaj.yaz</h2></div>
  <form class="form" data-eposta="{e(il['eposta'])}">
    <label>adınız <input name="ad" required autocomplete="name"></label>
    <label>konu <input name="konu"></label>
    <label class="genis">mesajınız <textarea name="mesaj" rows="5" required></textarea></label>
    <button class="dugme" type="submit">E-posta olarak gönder</button>
    <p class="form-not">Bu form sitede hiçbir bilgi saklamaz. Düğmeye basınca yazdıklarınız kendi e-posta programınızda açılır.</p>
  </form>
</section>
""".replace("<span>DATA-SAAT</span>", "<span data-saat>--:--:--</span>")
    yaz("iletisim/", kabuk(S, "iletisim/", "İletişim", "İdekaf ile iletişim: e-posta, telefon, WhatsApp.", govde, "iletisim", "ic"))


def hata_sayfasi(S):
    t = S.get("taban", "/")
    govde = f"""
<section class="bant grafit dort">
  <canvas class="ag" aria-hidden="true"></canvas>
  <p class="hud" aria-hidden="true"><span>hata 404</span><span>bağlantı koptu</span></p>
  <div class="bant-ic">
    {harfler("Sinyal yok.", "afis orta")}
    <p class="bant-alt">Bu sayfa yerinde yok; adres değişmiş ya da yanlış yazılmış olabilir.</p>
    <p class="giris-eylem"><a class="dugme ters" href="{t}">Ana sayfaya dön</a> <a class="dugme cizgi" href="{t}yazilar/">Yazılara bak</a></p>
  </div>
</section>
"""
    sayfa = kabuk(S, "", "Sayfa bulunamadı", "Aradığınız sayfa bulunamadı.", govde, sinif="ic", onek=t)
    yaz("404.html", sayfa)


def harita_ve_robots(S, yazilar):
    adres = S.get("adres", "").rstrip("/")
    if adres and S.get("mod") == "canli":
        yollar = ["", "isler/", "yazilar/", "kurucu/", "iletisim/"] + \
                 [f"yazilar/{y['slug']}/" for y in yazilar if y["durum"] == "yayinda"]
        govde = "".join(f"<url><loc>{e(adres)}/{y}</loc></url>\n" for y in yollar)
        yaz("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + govde + "</urlset>\n")
        yaz("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {adres}/sitemap.xml\n")
    else:
        (DOCS / "sitemap.xml").unlink(missing_ok=True)
        yaz("robots.txt", "User-agent: *\nDisallow: /\n")


def eski_adresler(S):
    """Eski WordPress adreslerine gelen ziyaretçiyi yeni sayfaya yollar (site.json > eskiAdresler)."""
    for eski, yeni in S.get("eskiAdresler", {}).items():
        eski = eski.strip("/") + "/"
        if (DOCS / eski / "index.html").exists():
            continue
        hedef = "../" * eski.count("/") + yeni
        yaz(eski, f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><title>Sayfa taşındı | {e(S['ad'])}</title>
<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={e(hedef) or './'}">
<link rel="canonical" href="{e(hedef) or './'}"></head>
<body><h1>Sayfa taşındı</h1><p><a href="{e(hedef) or './'}">Yeni adrese gidin</a></p></body></html>
""")


def main():
    S = json_oku("site.json")
    isler = json_oku("isler.json")["isler"]
    for i in isler:
        if i.get("tur") not in ("kurumsal", "proje"):
            hata(f"isler.json: '{i.get('ad')}' kaydında tur 'kurumsal' ya da 'proje' olmalı.")
        if i.get("gorsel") and not (DOCS / "assets/img/isler" / i["gorsel"]).exists():
            print(f"UYARI: iş görseli bulunamadı: docs/assets/img/isler/{i['gorsel']}")
    yazilar = yazilari_oku()
    for ad in URETILEN_KLASORLER + [x.strip('/').split('/')[0] for x in S.get('eskiAdresler', {})]:
        if (DOCS / ad).exists():
            shutil.rmtree(DOCS / ad)
    ana_sayfa(S, isler, yazilar)
    isler_sayfasi(S, isler)
    yazilar_sayfasi(S, yazilar)
    kurucu_sayfasi(S, isler, yazilar)
    iletisim_sayfasi(S)
    hata_sayfasi(S)
    eski_adresler(S)
    harita_ve_robots(S, yazilar)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    yayinda = sum(1 for y in yazilar if y["durum"] == "yayinda")
    print(f"Tamam. {len(isler)} iş, {len(yazilar)} yazı ({yayinda} sitede, {len(yazilar) - yayinda} eski bloga bağlı). "
          f"Mod: {S.get('mod')}.")


if __name__ == "__main__":
    main()
