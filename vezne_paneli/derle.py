#!/usr/bin/env python3
"""VeznePro v2.9 HTML dosyasından v3.3'ü üretir: v3.0 "Cam & Ada" görünümü, v3.1 KPI & Risk
Karnesi, v3.2 şifreli kasa, v3.3 kurgu/güvenlik/kullanım revizyonu. Çıktı tek dosyadır,
hiçbir internet adresine bağlanmaz.

Kullanım:  python vezne_paneli/derle.py Vezne_Yonetim_Paneli_v2.9.html [cikti.html]

Gömülü veri dosya parolasıyla şifrelenir. Parola VEZNE_DOSYA_PAROLASI ortam değişkeninden
okunur; yoksa güçlü bir parola üretilip bir kez ekrana yazılır. Gerekli paketler: cryptography json5

Her yama kaynakta tam bir kez eşleşmelidir; eşleşmezse derleme durur, dosya yazılmaz.
Panel HTML'i gerçek personel ve tahsilat verisi taşır: depoya eklemeyin (.gitignore).
"""
import base64
import gzip
import hashlib
import json
import os
import re
import secrets
import sys
import unicodedata
from pathlib import Path

import json5

from revizyon import revizyon_yama
from yama import YamaHatasi, arasi, tek

KLASOR = Path(__file__).resolve().parent


def oku(ad):
    return (KLASOR / ad).read_text(encoding="utf-8")


def fonksiyon_sil(metin, ad):
    return arasi(metin, f"\n  function {ad}(", "\n  }\n", "\n  /* v3.0: tasarim.js */", f"function {ad}").replace(
        "\n  /* v3.0: tasarim.js */\n  }\n", "\n", 1)


HALKA_KARTI = """<div>
                  <div class="card-header" style="margin-bottom:12px;">
                    <div>
                      <h3 class="card-title">Mutabakat Durumu</h3>
                      <p class="card-subtitle">Günlük kasa &amp; sayım uyum oranı</p>
                    </div>
                  </div>
                  <div class="halka-govde">
                    <svg class="halka-svg" viewBox="0 0 140 140" aria-hidden="true">
                      <circle class="halka-iz" cx="70" cy="70" r="60" stroke="#0ca678"/><circle class="halka-dolgu" id="halkaMutabik" cx="70" cy="70" r="60" stroke="#0ca678"/>
                      <circle class="halka-iz" cx="70" cy="70" r="45" stroke="#3b82f6"/><circle class="halka-dolgu" id="halkaSayim" cx="70" cy="70" r="45" stroke="#3b82f6"/>
                      <circle class="halka-iz" cx="70" cy="70" r="30" stroke="#d9820a"/><circle class="halka-dolgu" id="halkaKgk" cx="70" cy="70" r="30" stroke="#d9820a"/>
                    </svg>
                    <div class="halka-aciklama">
                      <div class="halka-satir" id="halkaSatirMutabik" title="Devir, sayım ve kapanışı doğru veznedarlar"><i style="background:#0ca678"></i><span>Mutabık</span><strong class="num"><b>0</b><small></small></strong><em class="num"></em></div>
                      <div class="halka-satir" id="halkaSatirSayim" title="CC&amp;B onayı ile banka sayımı eşleşen veznedarlar"><i style="background:#3b82f6"></i><span>Sayım Doğru</span><strong class="num"><b>0</b><small></small></strong><em class="num"></em></div>
                      <div class="halka-satir" id="halkaSatirKgk" title="'Kasa Gönderilmedi' uyarısı olmayan veznedarlar"><i style="background:#d9820a"></i><span>KGK Yok</span><strong class="num"><b>0</b><small></small></strong><em class="num"></em></div>
                    </div>
                  </div>
                  <div class="halka-ozet">
                    <div><span>Kapanış Kasa</span><strong class="num" id="goalStatKasa">₺0</strong></div>
                    <div><span>Devir Farkı</span><strong class="num" id="goalStatFark">₺0</strong></div>
                    <div><span>2026 Nakit</span><strong class="num" id="goalStatPeriod">₺0</strong></div>
                  </div>
                </div>
                """

AKIS_KARTI = """
              <div class="card akis-kart ilk" id="akisKart">
                <div class="card-header" style="margin-bottom:8px;">
                  <div>
                    <h3 class="card-title">Günlük Nakit Tahsilat</h3>
                    <p class="card-subtitle">Son 24 iş günü · güne gitmek için çubuğa tıklayın</p>
                  </div>
                </div>
                <div class="akis-ust"><strong class="num" id="akisDeger">₺0</strong><span class="delta-pill info num" id="akisFark"></span><span>önceki iş gününe göre</span></div>
                <div class="akis-cubuklar" id="akisCubuklar" role="group" aria-label="Son 24 iş günü nakit tahsilat"></div>
                <div class="akis-eksen num"><span id="akisIlk"></span><span id="akisSon"></span></div>
              </div>"""


def simge(renk, yol):
    return (f'<div class="gor-simge" style="background:{renk}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{yol}</svg></div>')


GORUNUM_KARTI = f"""<div class="card" id="gorunumKart">
              <div class="card-header">
                <div>
                  <h3 class="card-title">Görünüm</h3>
                  <p class="card-subtitle">Yalnızca bu tarayıcıda saklanır, verileri ve diğer kullanıcıları etkilemez</p>
                </div>
              </div>
              <div class="gor-satir">
                {simge('#6d4ae0', '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>')}
                <div class="gor-ad"><strong>Tema</strong><span>Otomatik, sistem ayarını izler</span></div>
                <div class="seg-pills gor-segment" id="gorTema" role="radiogroup" aria-label="Tema"></div>
              </div>
              <div class="gor-satir">
                {simge('#d31f66', '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 16l5-5 4 4 3-3 6 6"/><circle cx="15.5" cy="8.5" r="1.3"/>')}
                <div class="gor-ad"><strong>Duvar Kâğıdı</strong><span id="gorDuvarAd"></span></div>
                <div class="duvarlar gor-tam" id="gorDuvarlar" role="radiogroup" aria-label="Duvar kâğıdı"></div>
              </div>
              <div class="gor-satir">
                {simge('#c2560c', '<path d="M12 3a9 9 0 0 0 0 18c1.5 0 2-1 2-2 0-1.700 1-2.500 2.500-2.500H18a3 3 0 0 0 3-3C21 7 17 3 12 3z"/><circle cx="8" cy="11" r=".8"/><circle cx="12" cy="7.500" r=".8"/><circle cx="16" cy="10" r=".8"/>')}
                <div class="gor-ad"><strong>Vurgu Rengi</strong><span id="gorVurguAd"></span></div>
                <div class="vurgular" id="gorVurgular" role="radiogroup" aria-label="Vurgu rengi"></div>
              </div>
              <div class="gor-satir">
                {simge('#2563eb', '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>')}
                <div class="gor-ad"><strong>Cam</strong><span>Şeffaf, duvar kâğıdını daha çok gösterir</span></div>
                <div class="seg-pills gor-segment" id="gorCam" role="radiogroup" aria-label="Cam"></div>
              </div>
              <div class="gor-satir">
                {simge('#15803d', '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>')}
                <div class="gor-ad"><strong>Saydamlığı Azalt</strong><span>Düz yüzey, bulanıklık yok; yavaş bilgisayarlarda önerilir</span></div>
                <button class="switch" id="gorOpak" type="button" role="switch" aria-label="Saydamlığı azalt"></button>
              </div>
            </div>
            """

ADA = """<div class="toast-bar" id="toastBar" role="status" aria-live="polite">
    <span class="ada-simge" id="adaSimge" aria-hidden="true"></span>
    <span id="toastText">İşlem tamamlandı</span>
    <button class="toast-undo" id="toastUndoBtn" type="button" style="display:none;">Geri Al</button>
  </div>

  <div class="oturum-ada" id="oturumAda" role="alert">
    <svg viewBox="0 0 38 38" aria-hidden="true"><circle cx="19" cy="19" r="16"/><circle id="oturumHalka" cx="19" cy="19" r="16" stroke-linecap="round"/></svg>
    <div><strong>Oturum kapanmak üzere</strong>Devam etmek için fareyi oynatın veya bir tuşa basın</div>
    <b id="oturumSayac" aria-hidden="true"></b>
  </div>
  <div class="ipucu" id="ipucu" role="tooltip"></div>

  """

SURUM_NOTU = """<div>• <strong>v3.3</strong> — Kurgu, güvenlik ve kullanım revizyonu: "30.000" artık otuz bin okunur; tekrar aktarılan satırlar ayıklanır, aktarım geri alınabilir; raporlar yıla ayrılır; pano aşaması güne bağlıdır ve bütün kartlara ulaşılır; elle girişte açılış seçilen günden hesaplanır; roller şifreli kasada; her kayıt değişikliği işlem günlüğünde; tüm silmeler geri alınabilir; tablolarda işlem düğmeleri hep görünür; klavye ve ekran okuyucu desteği</div>
                <div>• <strong>v3.2</strong> — Şifreli kasa: gömülü veri ve tarayıcı kaydı AES-256 ile şifreli; içe aktarılan satırların tamamı kalıcı saklanıyor (önceki sürümlerde yenileyince siliniyordu); kaydedilemeyen değişiklik ve ikinci sekme uyarısı; şifreli yedek; dosya parolası değiştirme; Excel kütüphanesi ve yazı tipi dosyanın içinde, internet gerekmez</div>
                <div>• <strong>v3.1</strong> — KPI &amp; Risk Karnesi: turnover, nakit ve kredi kartı, iptal talepleri, kasa noksan/fazla tutanakları ve suistimal göstergeleri tek sayfada; dikkat edilecek 10 personel, kalanlar göster/gizle; dört sayfalı birleşik Excel; veznedar kartına İşe Giriş ve Ayrılış tarihi</div>
                <div>• <strong>v3.0</strong> — Cam &amp; Ada tasarımı: 10 duvar kâğıdı, 6 vurgu rengi, cam seviyesi ve otomatik tema (Görünüm kartı); ikon rayına daralan yüzen menü; bildirimler ve oturum kapanış sayacı için dinamik ada; Genel Bakış'ta mutabakat halkaları ve 24 günlük nakit çubukları; panoda yaylı sürükleme, Esc ile iptal ve "→" ile ilerletme</div>
                """


def yama(h):
    # --- Stil: sabit mavi tonları vurgu değişkenine bağla, katmanı sona ekle ---
    i, j = h.index("<style>"), h.index("</style>")
    stil = h[i:j]
    stil = re.sub(r"rgba\((?:59, 130, 246|37, 99, 235),", "rgba(var(--vurgu-rgb),", stil)
    stil = stil.replace("#60a5fa", "var(--vurgu-yazi)")
    h = h[:i] + stil + oku("tasarim.css") + oku("kpi.css") + oku("kasa.css") + oku("revizyon.css") + h[j:]

    # --- Sürüm ---
    h = tek(h, "<title>VeznePro v2.9", "<title>VeznePro v3.3", "title")
    h = tek(h, "const APP_VERSION = 'v2.9';", "const APP_VERSION = 'v3.3';", "APP_VERSION")
    for kimlik in ("authVersionTag", "appVersionTag"):
        h = re.sub(rf'(id="{kimlik}"[^>]*>)v2\.9<', r"\1v3.3<", h, count=1)
    h = tek(h, "Sürüm Geçmişi (Aktif: v2.9)", "Sürüm Geçmişi (Aktif: v3.3)", "sürüm başlığı")
    h = tek(h, "<div>• <strong>v2.9</strong>", SURUM_NOTU + "<div>• <strong>v2.9</strong>", "sürüm notu")

    # --- Kenar menü ---
    k = h.index("</div>", h.index('id="appVersionTag"')) + len("</div>")
    h = h[:k] + """
        <button class="ray-btn" id="rayBtn" type="button" aria-controls="sidebar"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9.500 4v16"/></svg></button>""" + h[k:]
    h = tek(h, '<nav class="sidebar-nav">', '<nav class="sidebar-nav">\n        <span class="nav-kaydirici" id="navKaydirici" aria-hidden="true"></span>', "kaydırıcı")
    h = tek(h, 'id="themeSwitch" type="button"', 'id="themeSwitch" type="button" role="switch"', "tema anahtarı")

    # --- Genel Bakış ---
    k = h.index('id="dashGoalCard"')
    k2 = h.index("<div>", k)
    k3 = h.index('<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:10px;', k2)
    h = h[:k2] + HALKA_KARTI + h[k3:]
    h = tek(h, 'KGK: <strong class="num" id="liveKgkCount">0</strong></span>\n                </div>\n              </div>',
            'KGK: <strong class="num" id="liveKgkCount">0</strong></span>\n                </div>\n              </div>' + AKIS_KARTI, "akış kartı")

    # --- Ayarlar: sol sütun = Görünüm + kurallar ---
    h = tek(h, """<section class="view-panel" id="view-ayarlar">
          <div class="dash-main-grid">
            <div class="card">""", """<section class="view-panel" id="view-ayarlar">
          <div class="dash-main-grid">
            <div class="dash-left-col">
            """ + GORUNUM_KARTI + """<div class="card">""", "görünüm kartı")
    h = tek(h, """id="saveSettingsBtn" type="button">Ayarları Kaydet</button>
              </div>
            </div>
""", """id="saveSettingsBtn" type="button">Ayarları Kaydet</button>
              </div>
            </div>
            </div>
""", "ayar sütunu")

    # --- Ada ---
    h = arasi(h, '<div class="toast-bar" id="toastBar"', "<script>", ADA, "ada")

    # --- Betik: eski işlevleri çıkar, katmanı BOOT öncesine ekle ---
    for ad in ("showToast", "applyTheme", "bindKanbanPointerDnD", "loadUsersDb", "saveUsersDb", "saveState", "attemptLogin", "parseTrNumber", "normalizeFileUrl", "logAudit"):
        h = fonksiyon_sil(h, ad)
    h = tek(h, "  // ======================== BOOT ========================",
            oku("tasarim.js") + oku("kpi.js") + oku("kasa.js") + oku("revizyon.js") + "  // ======================== BOOT ========================", "katman")
    h = tek(h, "    wireEvents();\n    renderUserCard();", "    wireEvents();\n    kabukKur();\n    kpiKur();\n    renderUserCard();", "startApp")
    h = tek(h, "      else n.removeAttribute('aria-current');\n    });",
            "      else n.removeAttribute('aria-current');\n    });\n    kaydiriciyiGuncelle();\n    ipucuGizle();", "switchView")
    h = tek(h, "state.settings.theme = state.settings.theme === 'light' ? 'dark' : 'light';",
            "state.settings.theme = etkinTema() === 'light' ? 'dark' : 'light';", "tema geçişi")
    h = tek(h, "dashboard: ['İyi günler, Vezne Kontrol',", "dashboard: [selamla(),", "selam")
    h = arasi(h, "    const circ = 2 * Math.PI * 38;", "    const totalKapanis =", "    halkalariCiz(recon, okRows, totalCashiers);\n    akisCiz(recon);\n\n", "halka çizimi")
    h = tek(h, "    const matchPct = (okRows / totalCashiers) * 100;\n", "", "matchPct")
    h = tek(h, "    document.getElementById('goalStatOk').textContent = `${okRows} / ${totalCashiers}`;\n", "", "goalStatOk")

    # --- Pano: "→" ile sonraki aşama ---
    h = tek(h, """<span style="color:var(--text-muted);font-size:11px;">${fmtDateTr(recon.date)}</span>
                  </div>""", """${ileri ? `<button class="k-ileri" type="button" data-k-ileri="${ileri.id}" title="${ileri.title} aşamasına taşı" aria-label="${esc(r.name)}: ${ileri.title} aşamasına taşı"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>` : ''}
                  </div>""", "ileri düğmesi")
    h = tek(h, "      const items = grouped[lane.id];\n",
            "      const items = grouped[lane.id];\n      const ileri = KANBAN_LANES[KANBAN_LANES.indexOf(lane) + 1];\n", "ileri aşama")

    # --- Aylık grafik: gerçek genişlik + soldan sağa açılış ---
    h = tek(h, "const W = 880, H = 260;\n    const pad = { top: 18, right: 20, bottom: 30, left: 64 };",
            "const W = Math.max(480, box.clientWidth || 880), H = box.clientHeight || 280;\n    const pad = { top: 18, right: 20, bottom: 30, left: 64 };", "grafik ölçüsü")
    h = tek(h, """            <stop offset="100%" stop-color="#2563eb" stop-opacity="0"/>
          </linearGradient>
        </defs>
        ${grid}
        ${xLbls}
""", """            <stop offset="100%" stop-color="#2563eb" stop-opacity="0"/>
          </linearGradient>
          <linearGradient id="mcIsikRenk"><stop stop-color="#3b82f6" stop-opacity="0"/><stop offset="0.92" stop-color="#7db0ff" stop-opacity="0.26"/><stop offset="1" stop-color="#7db0ff" stop-opacity="0"/></linearGradient>
        </defs>
        ${grid}
        ${xLbls}
        <g class="mc-acilis">
""", "grafik açılışı")
    h = tek(h, """        ${dots}
        <line id="mChartGuide\"""", """        ${dots}
        </g>
        <rect class="mc-isik" style="--mc-w:${iw}px" x="${pad.left - 150}" y="${pad.top}" width="150" height="${ih}" fill="url(#mcIsikRenk)" pointer-events="none"/>
        <line id="mChartGuide\"""", "grafik ışığı")
    h = tek(h, "const W = 720, H = 132, padL = 52,", "const W = Math.max(320, chartBox.clientWidth || 720), H = 132, padL = 52,", "kişi grafiği ölçüsü")

    # --- Açık temada okunmayan satır içi renkler ---
    h = tek(h, "x.nakit > 0 ? '#60a5fa'", "x.nakit > 0 ? 'var(--nakit-yazi)'", "nakit rengi")
    h = tek(h, "x.kk > 0 ? '#fbbf24'", "x.kk > 0 ? 'var(--kk-yazi)'", "kk rengi")
    h = h.replace("color:#60a5fa;", "color:var(--vurgu-yazi);")
    return kpi_yama(h)


def kpi_yama(h):
    """KPI & Risk Karnesi sayfası ve veznedar kartındaki giriş/ayrılış tarihleri."""
    # --- Sayfa kaydı ---
    h = tek(h, "    'dashboard', 'mutabakat', 'kisi', 'raporlar',", "    'dashboard', 'kpi', 'mutabakat', 'kisi', 'raporlar',", "VALID_VIEWS")
    h = tek(h, "new Set(['dashboard', 'mutabakat',", "new Set(['dashboard', 'kpi', 'mutabakat',", "DATE_VIEWS")
    h = tek(h, "    dashboard: 'Genel Bakış',\n", "    dashboard: 'Genel Bakış',\n    kpi: 'KPI & Risk Karnesi',\n", "kısa ad")
    h = tek(h, "      mutabakat: ['Vezne Mutabakat Ekranı',",
            "      kpi: ['KPI & Risk Karnesi', `${fmtDateLongTr(recon.date)} · Turnover, tahsilat, iptal, noksan/fazla ve suistimal bir arada`],\n      mutabakat: ['Vezne Mutabakat Ekranı',", "başlık")
    h = tek(h, "    else if (ui.view === 'mutabakat') renderMutabakat(recon);",
            "    else if (ui.view === 'kpi') renderKpiView(recon);\n    else if (ui.view === 'mutabakat') renderMutabakat(recon);", "renderAll")
    h = tek(h, "    dashDistMode: 'all',\n", "    dashDistMode: 'all',\n    kpiMuhim: '',\n    kpiTumu: false,\n    kpiAcik: '',\n", "ui durumu")
    h = tek(h, """            Genel Bakış
          </button>
""", """            Genel Bakış
          </button>
          <button class="nav-item" data-view="kpi" type="button">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4.5 18a9 9 0 1 1 15 0"/><path d="M12 14l4-5"/><circle cx="12" cy="14.500" r="1.500"/></svg>
            KPI &amp; Risk Karnesi
          </button>
""", "menü")
    h = tek(h, "        <!-- ==================== VIEW 2: MUTABAKAT EKRANI ==================== -->\n",
            oku("kpi.html") + "        <!-- ==================== VIEW 2: MUTABAKAT EKRANI ==================== -->\n", "sayfa")

    # --- Veznedar kartı: kesin giriş / ayrılış tarihi ---
    h = tek(h, """            <div class="form-group full">
              <label>Açıklama / Not</label>
              <input class="input" id="vmNote\"""", """            <div class="form-group">
              <label for="vmGiris">İşe Giriş Tarihi</label>
              <input class="input" id="vmGiris" type="date" />
            </div>
            <div class="form-group">
              <label for="vmCikis">Ayrılış Tarihi</label>
              <input class="input" id="vmCikis" type="date" />
            </div>
            <div class="form-group full">
              <label>Açıklama / Not</label>
              <input class="input" id="vmNote\"""", "tarih alanları")
    h = tek(h, "      document.getElementById('vmNote').value = c.note || '';\n",
            "      document.getElementById('vmNote').value = c.note || '';\n      document.getElementById('vmGiris').value = c.girisTarihi || '';\n      document.getElementById('vmCikis').value = c.cikisTarihi || '';\n", "kart doldurma")
    h = tek(h, "      document.getElementById('vmNote').value = (pf && pf.hint)",
            "      document.getElementById('vmGiris').value = '';\n      document.getElementById('vmCikis').value = '';\n      document.getElementById('vmNote').value = (pf && pf.hint)", "kart temizleme")
    h = tek(h, """      showToast('Kullanıcı Kodu ve Adı Soyadı alanları zorunludur.');
      return;
    }
""", """      showToast('Kullanıcı Kodu ve Adı Soyadı alanları zorunludur.');
      return;
    }
    const girisTarihi = document.getElementById('vmGiris').value || '';
    const cikisTarihi = document.getElementById('vmCikis').value || '';
    if (girisTarihi && cikisTarihi && cikisTarihi < girisTarihi) {
      showToast('UYARI: Ayrılış tarihi işe giriş tarihinden önce olamaz.');
      return;
    }
""", "kart doğrulama")
    alanlar = "{ code, name, dept, muhim, devir, devirDate, status, attendance, attendanceNote, note }"
    if h.count(alanlar) != 2:
        raise YamaHatasi(f"[kart kaydı] {h.count(alanlar)} kez bulundu, 2 bekleniyordu.")
    return h.replace(alanlar, alanlar.replace("note }", "note, girisTarihi, cikisTarihi }"))


DOSYA_FORMU = """<!-- DOSYA PAROLASI -->
      <form id="dosyaForm" class="auth-form" style="display:none;" autocomplete="off" novalidate>
        <div class="auth-heading">
          <h2>Dosya Parolası</h2>
          <p>Bu dosyadaki veriler şifrelidir. Parola bu bilgisayardaki ilk girişte sorulur, sonra kendi şifreniz yeter.</p>
        </div>
        <div class="form-group">
          <label for="dosyaPass">Dosya Parolası</label>
          <div class="auth-pass-wrap">
            <input class="input" id="dosyaPass" type="password" autocomplete="off" spellcheck="false" required />
            <button class="auth-eye-btn" id="dosyaTogglePass" type="button" title="Parolayı göster/gizle" aria-label="Parolayı göster veya gizle">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
            </button>
          </div>
        </div>
        <div class="auth-error" id="dosyaError" role="alert" style="display:none;"></div>
        <button class="btn btn-primary auth-submit-btn" id="dosyaBtn" type="submit">Kilidi Aç</button>
      </form>

      """

KASA_MODAL = """<div class="modal-backdrop" id="kasaModal">
    <div class="modal" role="dialog" aria-modal="true" aria-labelledby="kasaModalBaslik">
      <div class="modal-head"><h3 id="kasaModalBaslik"></h3><button class="icon-btn" data-close-modal type="button" style="width:30px;height:30px;" aria-label="Kapat">✕</button></div>
      <form id="kasaForm" autocomplete="off" novalidate>
        <div class="modal-body">
          <p id="kasaModalAciklama"></p>
          <div class="form-group"><label for="kasaParola">Dosya Parolası</label><input class="input" id="kasaParola" type="password" autocomplete="off" /></div>
          <div id="kasaYeniAlan">
            <div class="form-group"><label for="kasaYeni1">Yeni Parola <span class="auth-hint">(en az 12 karakter)</span></label><input class="input" id="kasaYeni1" type="password" autocomplete="new-password" /></div>
            <div class="form-group"><label for="kasaYeni2">Yeni Parola Tekrar</label><input class="input" id="kasaYeni2" type="password" autocomplete="new-password" /></div>
          </div>
          <div class="auth-error" id="kasaModalHata" role="alert" style="display:none;"></div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-subtle" data-close-modal type="button">Vazgeç</button>
          <button class="btn btn-primary" id="kasaModalTamam" type="submit"></button>
        </div>
      </form>
    </div>
  </div>

  """


def cikar(h, bas, son, yeni, ad):
    """bas ile son arasındaki metni yeni ile değiştirir, çıkarılan metni de döndürür."""
    if h.count(bas) != 1:
        raise YamaHatasi(f"[{ad}] başlangıç {h.count(bas)} kez bulundu.")
    i = h.index(bas) + len(bas)
    j = h.index(son, i)
    return h[:i] + yeni + h[j:], h[i:j]


def gomulu_js(metin):
    """Kitaplığı <script> içine güvenle yerleştirir."""
    return metin.replace("</script", "<\\/script").replace("<!--", "<\\!--")


def parola_uret():
    harf = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    return "-".join("".join(secrets.choice(harf) for _ in range(4)) for _ in range(5))


def sifrele(kod, parola):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    tur = 600_000
    b = lambda x: base64.b64encode(x).decode()
    anahtar, tuz, iv1, iv2 = secrets.token_bytes(32), secrets.token_bytes(16), secrets.token_bytes(12), secrets.token_bytes(12)
    kek = hashlib.pbkdf2_hmac("sha256", unicodedata.normalize("NFKC", parola).encode(), tuz, tur)
    return json.dumps({
        "v": 1,
        "dosya": {"tuz": b(tuz), "tur": tur, "iv": b(iv1), "veri": b(AESGCM(kek).encrypt(iv1, anahtar, None))},
        "iv": b(iv2),
        "veri": b(AESGCM(anahtar).encrypt(iv2, gzip.compress(kod.encode(), 9, mtime=0), None)),
    })


def kasa_yama(h, parola):
    """Gömülü veriyi şifreler, kaydı şifreli kasaya taşır, dış bağlantıları kaldırır."""
    # --- Kişisel veri taşıyan her şey şifreli bölüme gider ---
    i = h.index("<script>")
    j = h.index("</script>", i)
    if "window.VEZNE_SEED=" not in h[i:j]:
        raise YamaHatasi("[veri] gömülü veri betiği bulunamadı.")
    tohum = h[i + len("<script>"):j]
    ekler = {}
    for ad, fn in (("avans", "createSeedAdvances"), ("desmer", "createSeedDesmer"), ("pos", "createSeedPosTerminals"), ("tutanaklar", "createSeedTutanaklar")):
        h, govde = cikar(h, f"  function {fn}() {{", "\n  }\n", f" return tohumEk('{ad}', []);", fn)
        ekler[ad] = json5.loads(govde[govde.index("return [") + len("return "):govde.rindex("]") + 1])
    h, metin = cikar(h, "\n      adjustments: ", ",\n      advances: createSeedAdvances()", "tohumEk('duzeltme', [])", "düzeltmeler")
    ekler["duzeltme"] = json5.loads(metin)
    h, metin = cikar(h, "      posTerminals: createSeedPosTerminals(),\n      kanbanStage: ", ",\n      importHistory:", "tohumEk('pano', {})", "pano")
    ekler["pano"] = json5.loads(metin)
    veri = {"ekler": ekler}
    for ad in ("D", "S", "ST", "TP", "C", "CCB", "BNK"):
        m = re.search(rf"var {ad}=(\[.*?\]);\s*(?=var |window\.)", tohum, re.S)
        if not m:
            raise YamaHatasi(f"[veri] {ad} dizisi bulunamadı.")
        try:
            veri[ad] = json.loads(m.group(1))
        except ValueError:
            veri[ad] = json5.loads(m.group(1))
    veri["meta"] = json5.loads(re.search(r"VEZNE_SEED=\{meta:(\{.*?\}),cashiers", tohum, re.S).group(1))
    i = h.index("<script>")
    j = h.index("</script>", i)
    h = h[:i] + '<script type="application/json" id="kasaVerisi">' + sifrele(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), parola) + h[j:]
    # Örnek şablon ve yer tutuculardaki gerçek ad ve bilgisayar adı
    kisi = sorted(set(re.findall(r"'(\d{5,6})', '([^']+)', (?='[^']+ (?:Nakit|Kredi Kartı)'|\d)", h[h.index("function downloadSampleTemplate"):h.index("function exportMutabakatExcel")])))
    if not kisi:
        raise YamaHatasi(f"[şablon] örnek kişi bulunamadı.")
    for n, (kod_, ad) in enumerate(kisi, 1):
        h = h.replace(f"'{kod_}', '{ad}'", f"'90000{n}', 'Örnek Veznedar {n}'")
    h = re.sub(r"D:/Users/[^/]+/Desktop/[^/]+/", "D:/Evrak/Vezne/", h)
    h = re.sub(r'(id="avName"[^>]*placeholder=")[^"]*"', r'\1Örn: Ad Soyad"', h)

    # --- İnternet bağlantısı kalmasın: Excel kitaplığı ve yazı tipi dosyanın içinde ---
    kitap = KLASOR / "kutuphane"
    h = tek(h, '<script src="https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js" defer></script>',
            "<script>" + gomulu_js((kitap / "xlsx.full.min.js").read_text(encoding="utf-8")) + "</script>", "Excel kitaplığı")
    h, n = re.subn(r'\s*<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*/>', "", h)
    if n != 3:
        raise YamaHatasi(f"[yazı tipi] 3 bağlantı bekleniyordu, {n} bulundu.")
    yuz = ""
    for dosya, aralik in (("inter-latin-ext.woff2", "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF"),
                          ("inter-latin.woff2", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")):
        veri = base64.b64encode((kitap / dosya).read_bytes()).decode()
        yuz += f"@font-face{{font-family:'Inter';font-style:normal;font-display:swap;font-weight:100 900;src:url(data:font/woff2;base64,{veri}) format('woff2');unicode-range:{aralik};}}\n"
    h = h.replace("<style>", "<style>\n" + yuz, 1)

    # --- Giriş ve kayıt ---
    h = tek(h, "      <!-- LOGIN FORM -->\n", "      " + DOSYA_FORMU + "<!-- LOGIN FORM -->\n", "dosya formu")
    h = tek(h, '<form id="authLoginForm" class="auth-form"', '<form id="authLoginForm" style="display:none;" class="auth-form"', "giriş formu gizli başlar")
    h = tek(h, '<!-- SCROLLABLE VIEWS -->', '<div id="kasaUyari"></div>\n\n      <!-- SCROLLABLE VIEWS -->', "uyarı şeridi")
    h = tek(h, '<div class="toast-bar" id="toastBar"', KASA_MODAL + '<div class="toast-bar" id="toastBar"', "parola penceresi")
    h = tek(h, "  const APP_VERSION = ", "  // Dosya parolası değişince aynı dosya yeni parolayla indirilebilsin diye kaynak saklanır\n  const KAYNAK_HTML = '<!DOCTYPE html>\\n' + document.documentElement.outerHTML;\n\n  const APP_VERSION = ", "kaynak")
    h = tek(h, "    try { sessionStorage.removeItem(SESSION_KEY); } catch (_) {}", "    try { sessionStorage.removeItem(SESSION_KEY); sessionStorage.removeItem(ANAHTAR_KEY); } catch (_) {}", "oturum kapatma")
    h = tek(h, "    location.reload();\n  }\n\n  let inactivityTimer", "    document.body.classList.add('auth-locked');\n    kayitBitsin().then(() => location.reload());\n  }\n\n  let inactivityTimer", "çıkış")
    h = tek(h, """    document.getElementById('authLoginForm').addEventListener('submit', (e) => {
      e.preventDefault();
      attemptLogin(
        document.getElementById('authUser').value,
        document.getElementById('authPass').value
      );
    });

    document.getElementById('authSetupForm').addEventListener('submit', (e) => {
      e.preventDefault();
""", """    document.getElementById('dosyaForm').addEventListener('submit', tekSefer('dosyaBtn', dosyaKilidiniAc));
    document.getElementById('dosyaTogglePass').addEventListener('click', () => {
      const g = document.getElementById('dosyaPass');
      g.type = g.type === 'password' ? 'text' : 'password';
      g.focus();
    });
    document.getElementById('authLoginForm').addEventListener('submit', tekSefer('authLoginBtn', () => attemptLogin(
      document.getElementById('authUser').value,
      document.getElementById('authPass').value
    )));

    document.getElementById('authSetupForm').addEventListener('submit', tekSefer('setupSubmitBtn', async () => {
""", "giriş olayları")
    h = tek(h, """      const salt = newSalt();
      const adminUser = {""", "      const adminUser = {", "kurulum")
    h = tek(h, """        salt,
        hash: hashPassword(pw, salt),
        createdAt: new Date().toISOString(),
        lastLogin: new Date().toISOString(),""", """        createdAt: new Date().toISOString(),
        lastLogin: new Date().toISOString(),""", "kurulum özeti")
    h = tek(h, """      db.users.push(adminUser);
      saveUsersDb(db);
      setSession(adminUser);
      logAudit('İlk kurulum', `Sistem yöneticisi oluşturuldu: ${uname}`);
      errEl.style.display = 'none';
      startApp();
    });
""", """      errEl.style.display = 'none';
      await oturumAc(db, adminUser, pw, 'setupError');
    }));
""", "kurulum sonu")
    h = tek(h, "  function saveUserForm(ev) {", "  async function saveUserForm() {", "kullanıcı kaydı")
    h = tek(h, "    ev.preventDefault();\n    if (!requirePerm('users', 'Kullanıcı Kaydetme')) return;", "    if (!requirePerm('users', 'Kullanıcı Kaydetme')) return;", "kullanıcı kaydı başı")
    h = tek(h, """      const salt = newSalt();
      db.users.push({""", """      const anahtar = await zarfla(kasa.ham, pw);
      db.users.push({""", "kullanıcı ekleme")
    h = tek(h, """        salt,
        hash: hashPassword(pw, salt),
        createdAt: new Date().toISOString(),
        lastLogin: '',""", """        anahtar,
        createdAt: new Date().toISOString(),
        lastLogin: '',""", "kullanıcı zarfı")
    h = tek(h, """      target.salt = newSalt();
      target.hash = hashPassword(pw, target.salt);""", """      target.anahtar = await zarfla(kasa.ham, pw);
      delete target.salt;
      delete target.hash;""", "şifre yenileme")
    m = re.search(r"document\.getElementById\('userForm'\)\.addEventListener\('submit', saveUserForm\);", h)
    if not m:
        raise YamaHatasi("[kullanıcı formu] olay bulunamadı.")
    b = re.search(r'<form id="userForm".*?<button class="btn btn-primary"([^>]*)type="submit"', h, re.S)
    if not b or "id=" in b.group(1):
        raise YamaHatasi("[kullanıcı formu] düğme bulunamadı.")
    h = h[:m.start()] + "document.getElementById('userForm').addEventListener('submit', tekSefer('userSaveBtn', saveUserForm));" + h[m.end():]
    k = b.end() - len('type="submit"')
    h = h[:k] + 'id="userSaveBtn" ' + h[k:]

    # --- Yedek, sıfırlama, ayar kartı ---
    h = arasi(h, "    document.getElementById('backupJsonBtn').addEventListener('click', () => {", "    document.getElementById('restoreJsonInput')", "    kasaOlaylariniBagla();\n\n", "yedek alma")
    h = arasi(h, "      const f = e.target.files[0];\n      if (!f) return;\n      const r = new FileReader();\n      r.onload = (ev) => {\n        try {\n          const parsed = JSON.parse(", "    document.getElementById('resetSeedBtn')",
              "      const f = e.target.files[0];\n      e.target.value = '';\n      if (f) yedekDosyasiSecildi(f);\n    });\n\n", "yedekten dönme")
    h = tek(h, """      state = createInitialState();
      saveState();
      logAudit('Veri sıfırlandı', '2026 tam yıl verisine dönüldü');
      renderAll();
      showToast('2026 tam yıl verisine sıfırlandı.');
""", """      tohumlaDevam('Dosyadaki ilk veriye dönmek için dosya parolasını girin. Bu tarayıcıdaki kayıtların yerine geçer.', () => {
        state = createInitialState();
        state.kurulumTutanak = createSeedTutanaklar();
        saveState();
        logAudit('Veri sıfırlandı', '2026 tam yıl verisine dönüldü');
        renderAll();
        showToast('2026 tam yıl verisine sıfırlandı.');
      });
""", "sıfırlama")
    h = tek(h, "Tüm veriler tarayıcınızda güvenle saklanır (sunucuya gönderilmez)", "Veriler yalnızca bu tarayıcıda durur, hiçbir yere gönderilmez", "yedek alt yazısı")
    h = tek(h, '<button class="btn btn-glass" id="backupJsonBtn" type="button">JSON Yedeği İndir</button>',
            '<div class="kasa-bilgi"><strong>Şifreli kasa (AES-256)</strong><span class="num" id="kasaDurum"></span></div>\n                <button class="btn btn-glass" id="backupJsonBtn" type="button">Şifreli Yedek İndir</button>', "yedek düğmesi")
    h = tek(h, "                  JSON Yedeğinden Geri Yükle\n", "                  Yedekten Geri Yükle\n", "geri yükleme düğmesi")
    h = tek(h, '<button class="btn btn-danger-soft perm-settings-only" id="resetSeedBtn"', '<button class="btn btn-subtle perm-settings-only" id="dosyaParolaBtn" type="button">Dosya Parolasını Değiştir</button>\n                <button class="btn btn-danger-soft perm-settings-only" id="resetSeedBtn"', "parola düğmesi")
    h = tek(h, "'Tolerans eşikleri, dönem tarihleri ve JSON yedekleme'", "'Görünüm, tolerans eşikleri ve şifreli yedek'", "ayar alt başlığı")
    h = tek(h, "  function renderSettingsView() {\n", "  function renderSettingsView() {\n    kasaDurumuYaz();\n", "ayar durumu")

    # --- Açılış ---
    i = h.index("  document.addEventListener('DOMContentLoaded', () => {", h.index("// ======================== BOOT"))
    j = h.index("})();", i)
    return h[:i] + """  document.addEventListener('DOMContentLoaded', () => {
    basla().catch((err) => {
      console.error('VeznePro başlatma hatası:', err);
      alanHatasi('authInfo', 'Panel başlatılamadı: ' + (err && err.message ? err.message : err));
    });
  });
""" + h[j:]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    kaynak = Path(sys.argv[1])
    cikti = Path(sys.argv[2]) if len(sys.argv) > 2 else kaynak.with_name("Vezne_Yonetim_Paneli_v3.3.html")
    if cikti.resolve() == kaynak.resolve():
        raise SystemExit("Çıktı, kaynağın üzerine yazılamaz.")
    parola = os.environ.get("VEZNE_DOSYA_PAROLASI", "").strip()
    uretildi = not parola
    if uretildi:
        parola = parola_uret()
    if len(parola) < 12:
        raise SystemExit("Dosya parolası en az 12 karakter olmalı.")
    sonuc = revizyon_yama(kasa_yama(yama(kaynak.read_text(encoding="utf-8")), parola))
    cikti.write_text(sonuc, encoding="utf-8")
    print(f"{cikti}  ({len(sonuc.encode('utf-8')) / 1024:.0f} KB)")
    if uretildi:
        print(f"Dosya parolası (yalnızca şimdi gösterilir): {parola}")


if __name__ == "__main__":
    main()
