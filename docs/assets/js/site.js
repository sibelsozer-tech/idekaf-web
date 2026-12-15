/* idekaf sitesi: menü, süzgeç, "değişik kafa", iletişim formu. Kütüphane yok. */
(function () {
  "use strict";

  // Menü (dar ekran)
  var dugme = document.querySelector(".menu-dugme");
  var menu = document.getElementById("menu");
  if (dugme && menu) {
    dugme.addEventListener("click", function () {
      var acik = menu.classList.toggle("acik");
      dugme.setAttribute("aria-expanded", acik ? "true" : "false");
    });
  }

  // Süzgeç (İşler: tür, Yazılar: raf). Yazılarda boş kalan yıl da gizlenir.
  document.querySelectorAll(".suzgec").forEach(function (grup) {
    var kapsam = grup.classList.contains("raflar") ? document : grup.parentElement;
    var listeler = kapsam.querySelectorAll("[data-liste]");
    if (!listeler.length) return;
    grup.addEventListener("click", function (olay) {
      var d = olay.target.closest("button[data-suz]");
      if (!d) return;
      var secim = d.getAttribute("data-suz");
      grup.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", b === d ? "true" : "false");
      });
      listeler.forEach(function (liste) {
        var gorunen = 0;
        Array.prototype.forEach.call(liste.children, function (li) {
          var deger = li.getAttribute("data-tur") || li.getAttribute("data-raf");
          li.hidden = !(secim === "hepsi" || deger === secim);
          if (!li.hidden) gorunen++;
        });
        var yil = liste.closest(".yil");
        if (yil) yil.hidden = gorunen === 0;
      });
    });
  });

  // Değişik kafa: üzerine gelinen (ya da dokunulan) kafa "değişik" olur.
  var bicimler = ["b1", "b2", "b3", "b4"];
  document.querySelectorAll(".kafalar").forEach(function (alan) {
    var sira = 0;
    function sec(kafa) {
      if (!kafa || kafa.classList.contains("degisik")) return;
      var eski = alan.querySelector(".degisik");
      if (eski) eski.className = "kafa";
      sira = (sira + 1) % bicimler.length;
      kafa.className = "kafa degisik " + bicimler[sira];
    }
    alan.addEventListener("pointerover", function (o) { sec(o.target.closest(".kafa")); });
    alan.addEventListener("pointerdown", function (o) { sec(o.target.closest(".kafa")); });
  });

  // Dosyadan (çift tıklayarak) açıldığında klasör bağlantıları çalışsın.
  if (location.protocol === "file:") {
    document.querySelectorAll("a[href]").forEach(function (a) {
      var h = a.getAttribute("href");
      if (/^(https?:|mailto:|tel:|#)/.test(h)) return;
      var p = h.split("#");
      if (p[0] === "" ) return;
      if (/\/$/.test(p[0])) { p[0] += "index.html"; a.setAttribute("href", p.join("#")); }
    });
  }

  // Üst çubuk: ana sayfada girişten çıkınca beyaz cama döner.
  var giris = document.querySelector(".giris");
  if (giris && "IntersectionObserver" in window) {
    new IntersectionObserver(function (k) {
      document.body.classList.toggle("kaydi", !k[0].isIntersecting);
    }, { rootMargin: "-80px 0px 0px 0px" }).observe(giris);
  }

  // Saat (Ankara)
  var saat = document.querySelector("[data-saat]");
  if (saat) {
    var yaz = function () {
      try { saat.textContent = new Date().toLocaleTimeString("tr-TR", { timeZone: "Europe/Istanbul" }) + " TSİ"; } catch (h) { saat.textContent = ""; }
    };
    yaz(); setInterval(yaz, 1000);
  }

  // Nişan çizgileri
  if (giris) {
    giris.addEventListener("pointermove", function (o) {
      var k = giris.getBoundingClientRect();
      giris.style.setProperty("--fx", (o.clientX - k.left) + "px");
      giris.style.setProperty("--fy", (o.clientY - k.top) + "px");
      giris.classList.add("izleniyor");
    });
    giris.addEventListener("pointerleave", function () { giris.classList.remove("izleniyor"); });
  }

  // İletişim ağı: süzülen düğümler ("kafalar"), yakın olanlar birbirine ve fareye bağlanır.
  var azHareketAg = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("canvas.ag").forEach(function (tuval) {
    var c = tuval.getContext("2d");
    var renk = (getComputedStyle(tuval).getPropertyValue("--ag-renk") || "").trim() || "255,255,255";
    var ust = tuval.parentElement;
    var g = 0, y = 0, dugumler = [], fare = null, gorunur = true, oran = Math.min(window.devicePixelRatio || 1, 2);
    function kur() {
      g = ust.clientWidth; y = ust.clientHeight;
      tuval.width = g * oran; tuval.height = y * oran;
      c.setTransform(oran, 0, 0, oran, 0, 0);
      var adet = Math.round(Math.min(70, Math.max(18, g * y / 21000)));
      dugumler = [];
      for (var i = 0; i < adet; i++) {
        dugumler.push({ x: Math.random() * g, y: Math.random() * y, vx: (Math.random() - 0.5) * 0.28, vy: (Math.random() - 0.5) * 0.28, r: 1.4 + Math.random() * 2.2, balon: i % 9 === 0 });
      }
    }
    function ciz() {
      c.clearRect(0, 0, g, y);
      var esik = Math.max(120, g * 0.13);
      for (var i = 0; i < dugumler.length; i++) {
        var a = dugumler[i];
        a.x += a.vx; a.y += a.vy;
        if (a.x < 0 || a.x > g) a.vx *= -1;
        if (a.y < 0 || a.y > y) a.vy *= -1;
        for (var k = i + 1; k < dugumler.length; k++) {
          var b = dugumler[k], u = Math.hypot(a.x - b.x, a.y - b.y);
          if (u < esik) {
            c.strokeStyle = "rgba(" + renk + "," + (0.34 * (1 - u / esik)).toFixed(3) + ")";
            c.lineWidth = 1; c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.stroke();
          }
        }
        if (fare) {
          var uf = Math.hypot(a.x - fare.x, a.y - fare.y);
          if (uf < esik * 1.5) {
            c.strokeStyle = "rgba(" + renk + "," + (0.7 * (1 - uf / (esik * 1.5))).toFixed(3) + ")";
            c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(fare.x, fare.y); c.stroke();
          }
        }
        c.fillStyle = "rgba(" + renk + ",0.9)";
        c.beginPath();
        if (a.balon) { var r = a.r * 2.6; c.moveTo(a.x - r, a.y + r); c.lineTo(a.x - r, a.y); c.arc(a.x, a.y, r, Math.PI, Math.PI * 0.5); c.closePath(); }
        else c.arc(a.x, a.y, a.r, 0, Math.PI * 2);
        c.fill();
      }
    }
    function dongu() { if (gorunur) ciz(); requestAnimationFrame(dongu); }
    kur(); ciz();
    window.addEventListener("resize", function () { kur(); ciz(); });
    ust.addEventListener("pointermove", function (o) { var k = tuval.getBoundingClientRect(); fare = { x: o.clientX - k.left, y: o.clientY - k.top }; });
    ust.addEventListener("pointerleave", function () { fare = null; });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (k) { gorunur = k[0].isIntersecting; }).observe(tuval);
    if (!azHareketAg) requestAnimationFrame(dongu);
  });

  // Afiş başlıkları: harfler fareye yaklaştıkça genişler ve kalınlaşır ("değişik kafalar").
  var azHareket = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fareVar = window.matchMedia("(hover: hover)").matches;
  document.querySelectorAll(".afis").forEach(function (afis) {
    var harfler = afis.querySelectorAll(".harf");
    harfler.forEach(function (h, i) { h.style.setProperty("--i", i); });
    if (azHareket || !fareVar) return;
    var bekleyen = null;
    function ciz() {
      var o = bekleyen; bekleyen = null;
      var etki = Math.max(140, window.innerWidth * 0.2);
      harfler.forEach(function (h) {
        var k = h.getBoundingClientRect();
        var uzak = Math.hypot(o.clientX - (k.left + k.width / 2), o.clientY - (k.top + k.height / 2));
        var g = Math.max(0, 1 - uzak / etki);
        g = g * g * (3 - 2 * g);
        h.style.fontVariationSettings = '"wdth" ' + (62 + 63 * g).toFixed(1) + ', "wght" ' + (760 + 140 * g).toFixed(0);
      });
    }
    var alan = afis.closest("section") || afis;
    alan.addEventListener("pointermove", function (o) {
      afis.classList.add("canli");
      if (!bekleyen) requestAnimationFrame(ciz);
      bekleyen = o;
    });
    alan.addEventListener("pointerleave", function () {
      harfler.forEach(function (h) { h.style.fontVariationSettings = ""; });
      afis.classList.remove("canli");
    });
  });

  // Alan ağı: alan düğümleri süzülür, fareye çekilir; en yakın alan kırmızı yanar.
  document.querySelectorAll("canvas.alan-ag").forEach(function (tuval) {
    var c = tuval.getContext("2d");
    var alanlar = [];
    try { alanlar = JSON.parse(tuval.getAttribute("data-alanlar")); } catch (h) { alanlar = []; }
    if (!alanlar.length) return;
    var merkezAd = tuval.getAttribute("data-merkez") || "";
    var etiket = tuval.parentElement.querySelector("[data-alan-etkin]");
    var durgun = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var oran = Math.min(window.devicePixelRatio || 1, 2);
    var g = 0, y = 0, dugum = [], toz = [], fare = null, etkin = -1, gorunur = true, t0 = performance.now();
    var mrk = { x: 0, y: 0 };
    var KIRMIZI = "203,16,35";

    function kur() {
      g = tuval.clientWidth; y = tuval.clientHeight;
      tuval.width = g * oran; tuval.height = y * oran;
      c.setTransform(oran, 0, 0, oran, 0, 0);
      var dar = g < 700;
      var rx = g * (dar ? 0.3 : 0.36), ry = y * (dar ? 0.36 : 0.33);
      mrk.x = g / 2; mrk.y = y / 2;
      dugum = alanlar.map(function (a, i) {
        var aci = -Math.PI / 2 + Math.PI * 2 * i / alanlar.length;
        var ax = g / 2 + rx * Math.cos(aci), ay = y / 2 + ry * Math.sin(aci);
        return { ad: a.ad, sayi: a.sayi, aci: aci, ax: ax, ay: ay, x: ax, y: ay, vx: 0, vy: 0, faz: Math.random() * 6.28, sicak: 0 };
      });
      toz = [];
      var adet = Math.round(Math.min(46, Math.max(14, g * y / 26000)));
      for (var i = 0; i < adet; i++) toz.push({ x: Math.random() * g, y: Math.random() * y, vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.3, r: 1 + Math.random() * 1.6 });
    }

    function adim(zaman) {
      var s = (zaman - t0) / 1000;
      var enYakin = -1, enUzak = 1e9;
      dugum.forEach(function (d, i) {
        // çapa çevresinde yavaş salınım
        var hx = d.ax + Math.cos(s * 0.5 + d.faz) * 16, hy = d.ay + Math.sin(s * 0.42 + d.faz * 1.3) * 13;
        var kx = (hx - d.x) * 0.02, ky = (hy - d.y) * 0.02;
        if (fare) {
          var dx = fare.x - d.x, dy = fare.y - d.y, u = Math.hypot(dx, dy);
          if (u < enUzak) { enUzak = u; enYakin = i; }
          var cek = Math.max(0, 1 - u / (g * 0.3));
          kx += dx * 0.0035 * cek * cek * 4; ky += dy * 0.0035 * cek * cek * 4;   // mıknatıs
        }
        d.vx = (d.vx + kx) * 0.9; d.vy = (d.vy + ky) * 0.9;
        d.x += d.vx; d.y += d.vy;
      });
      etkin = (fare && enUzak < Math.max(150, g * 0.17)) ? enYakin : -1;
      dugum.forEach(function (d, i) { d.sicak += ((i === etkin ? 1 : 0) - d.sicak) * 0.14; });
      var hmx = g / 2 + (fare ? (fare.x - g / 2) * 0.05 : 0), hmy = y / 2 + (fare ? (fare.y - y / 2) * 0.05 : 0);
      mrk.x += (hmx - mrk.x) * 0.08; mrk.y += (hmy - mrk.y) * 0.08;
      toz.forEach(function (p) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > g) p.vx *= -1;
        if (p.y < 0 || p.y > y) p.vy *= -1;
      });
      if (etiket) etiket.textContent = etkin >= 0 ? dugum[etkin].ad.toLocaleLowerCase("tr") + (dugum[etkin].sayi ? " · " + dugum[etkin].sayi + " iş" : "") : "fareyi gezdirin";
    }

    function cizgi(x1, y1, x2, y2, renk, kalin) { c.strokeStyle = renk; c.lineWidth = kalin; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); }

    function ciz(zaman) {
      var s = (zaman - t0) / 1000;
      c.clearRect(0, 0, g, y);
      var esik = Math.max(110, g * 0.12);
      // toz ağı
      for (var i = 0; i < toz.length; i++) {
        var a = toz[i];
        for (var k = i + 1; k < toz.length; k++) {
          var b = toz[k], u = Math.hypot(a.x - b.x, a.y - b.y);
          if (u < esik) cizgi(a.x, a.y, b.x, b.y, "rgba(255,255,255," + (0.13 * (1 - u / esik)).toFixed(3) + ")", 1);
        }
        dugum.forEach(function (d) {
          var u2 = Math.hypot(a.x - d.x, a.y - d.y);
          if (u2 < esik * 1.2) cizgi(a.x, a.y, d.x, d.y, "rgba(" + (d.sicak > 0.3 ? KIRMIZI : "255,255,255") + "," + ((0.16 + 0.4 * d.sicak) * (1 - u2 / (esik * 1.2))).toFixed(3) + ")", 1);
        });
        if (fare) {
          var uf = Math.hypot(a.x - fare.x, a.y - fare.y);
          if (uf < esik * 1.4) cizgi(a.x, a.y, fare.x, fare.y, "rgba(255,255,255," + (0.5 * (1 - uf / (esik * 1.4))).toFixed(3) + ")", 1);
        }
        c.fillStyle = "rgba(255,255,255,0.55)"; c.beginPath(); c.arc(a.x, a.y, a.r, 0, 6.283); c.fill();
      }
      // alanlar arası halka ve merkeze bağlar
      dugum.forEach(function (d, i) {
        var n = dugum[(i + 1) % dugum.length];
        cizgi(d.x, d.y, n.x, n.y, "rgba(255,255,255," + (0.12 + 0.3 * Math.max(d.sicak, n.sicak)).toFixed(3) + ")", 1);
        var sicak = d.sicak;
        c.setLineDash(sicak > 0.05 ? [] : [3, 7]);
        cizgi(mrk.x, mrk.y, d.x, d.y, sicak > 0.05 ? "rgba(" + KIRMIZI + "," + (0.35 + 0.65 * sicak).toFixed(3) + ")" : "rgba(255,255,255,0.22)", 1 + 2.5 * sicak);
        c.setLineDash([]);
        // merkezden düğüme akan sinyal noktası
        var ak = ((s * 0.35 + i / dugum.length) % 1);
        var sx = mrk.x + (d.x - mrk.x) * ak, sy = mrk.y + (d.y - mrk.y) * ak;
        c.fillStyle = sicak > 0.05 ? "rgba(255,255,255,0.95)" : "rgba(255,90,110,0.85)";
        c.beginPath(); c.arc(sx, sy, 2 + 2 * sicak, 0, 6.283); c.fill();
      });
      if (fare) dugum.forEach(function (d) {
        var u = Math.hypot(d.x - fare.x, d.y - fare.y), sinir = g * 0.3;
        if (u < sinir) cizgi(d.x, d.y, fare.x, fare.y, "rgba(255,255,255," + (0.55 * (1 - u / sinir)).toFixed(3) + ")", 1);
      });
      // merkez
      var nabiz = 1 + Math.sin(s * 2) * 0.04, mr = Math.max(38, Math.min(66, g * 0.055)) * nabiz;
      c.shadowColor = "rgba(" + KIRMIZI + ",0.9)"; c.shadowBlur = 40;
      c.fillStyle = "rgb(" + KIRMIZI + ")"; c.beginPath(); c.arc(mrk.x, mrk.y, mr, 0, 6.283); c.fill();
      c.shadowBlur = 0;
      c.strokeStyle = "rgba(" + KIRMIZI + "," + (0.5 * (1 - (s * 0.5) % 1)).toFixed(3) + ")"; c.lineWidth = 2;
      c.beginPath(); c.arc(mrk.x, mrk.y, mr + ((s * 0.5) % 1) * mr * 1.3, 0, 6.283); c.stroke();
      c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle";
      c.font = "900 " + Math.round(mr * 0.46) + "px Archivo, Arial, sans-serif"; c.fillText(merkezAd, mrk.x, mrk.y + 1);
      // alan düğümleri ve adları
      var punto = Math.max(17, Math.min(34, g * 0.027));
      dugum.forEach(function (d) {
        var r = 9 + 9 * d.sicak;
        if (d.sicak > 0.05) {
          var hal = (s * 0.9) % 1;
          c.strokeStyle = "rgba(" + KIRMIZI + "," + ((1 - hal) * d.sicak).toFixed(3) + ")"; c.lineWidth = 2;
          c.beginPath(); c.arc(d.x, d.y, r + hal * 46, 0, 6.283); c.stroke();
          c.shadowColor = "rgba(" + KIRMIZI + ",0.95)"; c.shadowBlur = 26 * d.sicak;
        }
        c.fillStyle = d.sicak > 0.05 ? "rgb(" + KIRMIZI + ")" : "#15171b";
        c.strokeStyle = d.sicak > 0.05 ? "rgb(" + KIRMIZI + ")" : "#fff"; c.lineWidth = 2;
        // konuşma balonu biçimi
        c.beginPath(); c.moveTo(d.x - r, d.y + r); c.lineTo(d.x - r, d.y); c.arc(d.x, d.y, r, Math.PI, Math.PI * 0.5); c.closePath(); c.fill(); c.stroke();
        c.shadowBlur = 0;
        var kos = Math.cos(d.aci), sin = Math.sin(d.aci);
        var orta = Math.abs(kos) < 0.25;
        c.textAlign = orta ? "center" : (kos > 0 ? "left" : "right");
        c.textBaseline = "middle";
        var boy = punto * (1 + 0.28 * d.sicak);
        c.font = (d.sicak > 0.4 ? "900 " : "800 ") + boy.toFixed(0) + "px Archivo, Arial, sans-serif";
        c.fillStyle = "rgba(255,255,255," + (0.72 + 0.28 * d.sicak).toFixed(2) + ")";
        var bx = d.x + (orta ? 0 : (kos > 0 ? 1 : -1) * (r + 14)), by = d.y + (orta ? (sin < 0 ? -1 : 1) * (r + boy * 0.75) : 0);
        var yazi = d.ad + (d.sicak > 0.5 && d.sayi ? "  " + d.sayi + " iş" : "");
        // kenardan taşmasın
        var en = c.measureText(yazi).width;
        if (c.textAlign === "left" && bx + en > g - 6) bx = g - 6 - en;
        if (c.textAlign === "right" && bx - en < 6) bx = 6 + en;
        c.fillText(yazi, bx, by);
      });
      // fare nişanı
      if (fare) {
        c.strokeStyle = "rgba(255,255,255,0.7)"; c.lineWidth = 1;
        c.beginPath(); c.arc(fare.x, fare.y, 14, 0, 6.283); c.stroke();
        cizgi(fare.x - 22, fare.y, fare.x - 8, fare.y, "rgba(255,255,255,0.7)", 1); cizgi(fare.x + 8, fare.y, fare.x + 22, fare.y, "rgba(255,255,255,0.7)", 1);
        cizgi(fare.x, fare.y - 22, fare.x, fare.y - 8, "rgba(255,255,255,0.7)", 1); cizgi(fare.x, fare.y + 8, fare.x, fare.y + 22, "rgba(255,255,255,0.7)", 1);
      }
    }

    function dongu(zaman) { if (gorunur) { adim(zaman); ciz(zaman); } requestAnimationFrame(dongu); }
    function konum(o) { var k = tuval.getBoundingClientRect(); fare = { x: o.clientX - k.left, y: o.clientY - k.top }; if (durgun) { for (var i = 0; i < 30; i++) adim(performance.now()); ciz(performance.now()); } }
    kur(); adim(t0); ciz(t0);
    window.addEventListener("resize", function () { kur(); ciz(performance.now()); });
    tuval.addEventListener("pointermove", konum);
    tuval.addEventListener("pointerdown", konum);
    tuval.addEventListener("pointerleave", function () { fare = null; if (durgun) { adim(performance.now()); ciz(performance.now()); } });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (k) { gorunur = k[0].isIntersecting; }).observe(tuval);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ciz(performance.now()); });
    if (!durgun) requestAnimationFrame(dongu);
  });

  // Süreç: kaydırdıkça hat dolar, geçilen adım yanar.
  var adimlar = document.querySelector(".adimlar");
  if (adimlar) {
    var adimListe = adimlar.querySelectorAll(".adim");
    var surecOlc = function () {
      var k = adimlar.getBoundingClientRect();
      var esik = window.innerHeight * 0.62;
      var dol = Math.max(0, Math.min(1, (esik - k.top) / k.height));
      adimlar.style.setProperty("--dol", dol.toFixed(4));
      adimListe.forEach(function (a) {
        var r = a.getBoundingClientRect();
        a.classList.toggle("gecti", r.top + r.height / 2 < esik);
      });
    };
    window.addEventListener("scroll", surecOlc, { passive: true });
    window.addEventListener("resize", surecOlc);
    surecOlc();
  }

  // Alıntı: her açılışta başka bir cümle; düğmeyle sıradaki.
  var alinti = document.querySelector(".alinti[data-alintilar]");
  if (alinti) {
    var liste = [];
    try { liste = JSON.parse(alinti.getAttribute("data-alintilar")); } catch (h) { liste = []; }
    var soz = alinti.querySelector("[data-soz]"), yazi = alinti.querySelector("[data-yazi]");
    var no = liste.length ? Math.floor(Math.random() * liste.length) : 0;
    var goster = function () { if (!liste.length) return; soz.textContent = liste[no].soz; yazi.textContent = liste[no].yazi; };
    goster();
    var sonraki = alinti.querySelector("[data-sonraki]");
    if (sonraki) {
      if (liste.length < 2) sonraki.hidden = true;
      sonraki.addEventListener("click", function () { no = (no + 1) % liste.length; goster(); });
    }
  }

  // Zaman çizgisi: fare tekeri yana kaydırır (içerik taşıyorsa).
  var duraklar = document.querySelector(".duraklar");
  if (duraklar) {
    duraklar.addEventListener("wheel", function (o) {
      if (Math.abs(o.deltaY) <= Math.abs(o.deltaX)) return;
      var son = duraklar.scrollWidth - duraklar.clientWidth;
      if (son <= 0) return;
      if ((o.deltaY > 0 && duraklar.scrollLeft < son - 1) || (o.deltaY < 0 && duraklar.scrollLeft > 0)) {
        duraklar.scrollLeft += o.deltaY; o.preventDefault();
      }
    }, { passive: false });
  }

  // Yazı sayfası: okuma ilerleme çizgisi
  var ilerleme = document.querySelector(".ilerleme");
  if (ilerleme) {
    var olc = function () {
      var boy = document.documentElement.scrollHeight - window.innerHeight;
      ilerleme.style.setProperty("--oku", boy > 0 ? Math.min(1, window.scrollY / boy).toFixed(4) : 0);
    };
    window.addEventListener("scroll", olc, { passive: true }); olc();
  }

  // İletişim formu: e-posta programını açar, hiçbir yere veri göndermez.
  var form = document.querySelector("form[data-eposta]");
  if (form) {
    form.addEventListener("submit", function (olay) {
      olay.preventDefault();
      var v = new FormData(form);
      var konu = v.get("konu") || "Web sitesinden mesaj";
      var govde = v.get("mesaj") + "\n\n" + v.get("ad");
      window.location.href = "mailto:" + form.getAttribute("data-eposta") +
        "?subject=" + encodeURIComponent(konu) + "&body=" + encodeURIComponent(govde);
    });
  }
})();
