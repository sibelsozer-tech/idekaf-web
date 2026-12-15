# idekaf.com.tr

İdekaf'ın web sitesi. Düz HTML, CSS ve biraz JavaScript; GitHub Pages `docs/` klasöründen yayınlanır.

## Yapı
| Klasör | İçerik |
|---|---|
| `icerik/` | Sitenin metni ve verisi: `site.json`, `isler.json`, `yazilar/*.md` |
| `tasarim/` | Üretici (`uret.py`), blog taşıma (`blog_tasi.py`), link kontrolü, tasarım kararları (`DESIGN.md`) |
| `docs/` | Yayınlanan site. `.html` dosyaları üretilir; `assets/` elle düzenlenir |

## Güncelleme
1. `icerik/` içinde değişikliği yap.
2. `py tasarim\uret.py` (Mac: `python3 tasarim/uret.py`)
3. `py tasarim\kirik_link_kontrol.py`
4. Yerelde bak: `docs` içinde `py -m http.server 8000` → `http://localhost:8000/`
5. Commit ve Push.

Python 3.9 ya da üstü yeterlidir; ek paket gerekmez.
