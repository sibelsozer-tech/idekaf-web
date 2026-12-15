# İdekaf — tasarım dosyası

Site, post ya da sunum yapılmadan önce bu dosya okunur. Buradaki karar, genel tasarım alışkanlıklarından üstündür.
Kaynak: Sibel Hanım'ın isteği ("sade; kırmızı ve beyaz ağırlıklı, yardımcı renk gri") ve eski sitedeki marka kırmızısı.

## Fikir
Slogan "İletişimde değişik kafalar". Site **fütüristik bir afiş** gibi açılır (eğitmen Hilal Hanım'ın yönü, 15.12.2026: "çarpıcı, ilgi çekici, fütüristik"); renkler Sibel Hanım'ın istediği gibi kırmızı, beyaz ve gri kalır.
- **Giriş:** tam ekran kırmızı alan, dev beyaz başlık. Harfler fareye yaklaştıkça genişler ve kalınlaşır (değişken yazı tipi); fare yokken harflerde yavaş bir dalga dolaşır.
- **İletişim ağı:** arkada süzülen beyaz noktalar ("kafalar") birbirine ve fareye çizgiyle bağlanır; bazıları konuşma balonu biçimindedir. Girişte ve sayfa sonundaki e-posta bandında kullanılır.
- **Gösterge dili (HUD):** küçük eş aralıklı yazılar (konum, saat, bölüm adı köşeli parantez içinde), ince nişan çizgileri, kesik köşeli düğmeler, ince ızgara zemin, cam üst çubuk.
- **Koyu bantlar:** iş adlarının kaydığı şerit, e-posta çağrısı ve alt bilgi grafit zeminlidir (gri ailesi).
- Sayfalar arası geçiş yumuşaktır (destekleyen tarayıcılarda).

### Ana sayfanın ek bölümleri
- **Süreç:** solda kaydırdıkça dolan parlak kırmızı hat; geçilen adımın çizgili dev başlığı dolar, son adım kırmızı olur.
- **Öne çıkan iş:** solda dev kırmızı başlık, sağda grafit zeminde köşe işaretli görsel (görsel yokken kesik çizgili balon).
- **Kurum duvarı:** çizgili dev kurum adları; üzerine gelince kutu kırmızıya dolar, o kurumla yapılan işler belirir.
- **Alan ağı:** grafit zeminde canlı ağ (girişteki ağın büyük kardeşi). Ortada nabız gibi atan kırmızı "idekaf" düğümü; alanlar balon biçimli düğümler olarak çevresinde süzülür, merkezden her birine sinyal noktaları akar. Fare yaklaşınca düğümler ona doğru çekilir; en yakın alan kırmızı yanar, adı büyür, merkeze bağı kalın kırmızı çizgiye döner. Telefonda dokununca aynı tepki.
- **Kurucu şeridi:** kırmızı bantta dev tırnaklı tek cümle, fotoğraf (ya da balon), "Kurucuyu tanıyın".
- **Zaman çizgisi:** yana kayan hat, çizgili dev yıllar, her durakta kırmızı balon.
- **Kalemden alıntı:** grafit zeminde dev italik tek cümle; her açılışta başkası, düğmeyle sıradaki.

### İç sayfalar (hepsi aynı dili konuşur)
- Her sayfa bir **bant** ile açılır: ağ zemini, gösterge satırı, fareye tepki veren dev başlık. Kırmızı bant: ana sayfa girişi, Kurucu, "İletişim ve medya" yazıları. Grafit bant (altında parlayan kırmızı çizgi): İşler, İletişim, Kalem yazıları, 404. Açık bant (beyaz-gri zemin, kırmızı dev başlık, koyu ağ): Yazılar. Menü sırasıyla İşler grafit → Yazılar açık → İletişim grafit → Kurucu kırmızı. Kural: menüde art arda gelen iki sayfa kırmızı açılmaz (Hilal 15.12: "üst üste kırmızı yorucu").
- **Yazılar:** üç dev raf düğmesi (Tümü, İletişim ve medya, sibelİNkalemi; seçili olan kırmızı) ve yıllara ayrılmış liste: solda çizgili dev yıl, sağda başlıklar. Kalem yazılarının başlığı italiktir. Satırın üzerine gelince kırmızıya döner.
- **Yazı sayfası:** bantta başlık, üstte kırmızı okuma ilerleme çizgisi, ilk harf büyük ve kırmızı, sonda grafit "önceki / sonraki yazı" şeridi.
- **İşler:** numaralı katalog (01, 02 …), satırın üzerine gelince kırmızı.
- **Kurucu:** kırmızı bant → özgeçmiş (büyük yazı) → sol beyaz "kendi adıma", sağ grafit "ekip olarak" → grafit zeminde dev italik "sibelİNkalemi".
- **İletişim:** her kanal dev bir satır (e-posta, WhatsApp, telefon), altında grafit "mesaj.yaz" penceresi.
- İç sayfalarda üst çubuk grafit camdır; ana sayfada kırmızıdan beyaz cama döner.
- **WhatsApp düğmesi:** her sayfada sağ altta sabit durur (kırmızı, kesik köşeli, yanıp sönen beyaz nokta); telefonda yalnız simge. Numara `icerik/site.json > iletisim.whatsapp`.

## Renk
| Ad | Değer | Nerede |
|---|---|---|
| Kırmızı | `#cb1023` | Büyük başlıklar, düğme, bağlantı, Kurucu sayfası bandı, e-posta çağrısı |
| Koyu kırmızı | `#a30c1b` | Yalnız üzerine gelince |
| Beyaz | `#ffffff` | Zemin |
| Mürekkep | `#24272e` | Gövde yazısı, ince başlıklar |
| Gri | `#6f747c` | İkincil yazı (kurum adı, tarih, açıklama) |
| Orta gri | `#b9bcc1` | Kafa çizgileri, form kenarı |
| Çizgi | `#dedfe2` | Ayırıcı çizgiler |
| Açık gri | `#f3f3f4` | "Biz kimiz" bandı, "İdekaf ile yaptıklarımız" sütunu |
| Grafit | `#15171b` | Kayan şerit, e-posta çağrısı, alt bilgi |

Kırmızı zemin: ana sayfa girişi, Kurucu sayfasının başlığı ve üzerine gelinen satırlar. Değerler `docs/assets/css/site.css` başındaki değişkenlerdedir; renk yalnız oradan değişir.

## Yazı
Ana aile: **Archivo** (değişken genişlik ve kalınlık; giriş başlığındaki hareket bu özellikten gelir). Küçük gösterge yazıları bilgisayarın kendi eş aralıklı yazı tipiyle yazılır (ek dosya yok). Türkçe karakterler tamdır.
- Büyük başlık: kalınlık 900, genişlik 86, harf arası sıkı, satır arası 0,92, cümle düzeninde (tamamı büyük harf değil).
- Bölüm başlığı: 800, genişlik 92.
- Gövde: 400, genişlik 100, 17 px, satır arası 1,6. Yazı sayfasında 18,5 px ve 1,72.
- Marka yazısı "idekaf": 900, genişlik 118, küçük harf. Logo dosyası eklenince (`site.json > logo`) onun yerini alır.

## Düzen
- Sola hizalı. Ortalanmış blok yok. Ana sayfada bölümler kenardan kenara uzanır.
- Liste = yazı dizini: üstte 3 px mürekkep çizgi, satır aralarında ince gri çizgi; ana sayfada satırın üzerine gelince kırmızıya döner.
- Kart ve gölgeli kutu yok. Köşeler keskin (2 px); düğmelerde iki köşe kesik.
- Kurucu sayfası: bireysel (beyaz zemin, kırmızı başlık) ve şirket (açık gri zemin, mürekkep başlık) yan yana; telefonda alt alta.

## Yapılmayacaklar
- Kırmızı, beyaz, gri/grafit dışında renk (mavi, mor, neon yeşil yok). Parıltı yalnız kırmızı ya da beyaz.
- Stok fotoğraf, yapay zekâ ile üretilmiş "ofis/el sıkışma" görselleri, ikon seti, robot/devre kartı görselleri.
- Yeni hareket eklemek: hareket girişteki harfler, ağ zemini, kayan şerit ve satır üzeri efektleriyle sınırlıdır. Her bölüme kaydırınca beliren animasyon eklenmez.
- Ağır kütüphane (three.js, GSAP vb.). Bütün efektler düz CSS ve kısa JavaScript ile yapılır; "hareketi azalt" tercihi açık olan ziyaretçide hepsi durur.
- "Lider", "en iyi", "yenilikçi çözümler" gibi kalıp sözler.
- Okunurluğu bozmak: gövde metni her zaman beyaz ya da açık gri zeminde, mürekkep renginde kalır.

## Görsel
- İş görselleri: işin kendisi (afiş, ekran, ürün), çerçevesiz, 1 px gri kenar. En çok 1600 px genişlik, 600 KB altı.
- Kurucu fotoğrafı: 4:5, sade arka plan. Fotoğraf yokken kesik çizgili balon biçimi görünür.
- Yazı görseli zorunlu değildir; yazı başlığı tek başına yeter.

## Sosyal medya ve sunum için
Aynı kırmızı, beyaz zemin, Archivo. Tek büyük cümle, sola hizalı, köşede bir değişik kafa. Fotoğraf varsa tek ve büyük.
