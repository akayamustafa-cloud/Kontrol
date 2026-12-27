#!/usr/bin/env python3
"""VeznePro v2.9 HTML dosyasına v3.0 "Cam & Ada" görünümünü ve v3.1 KPI & Risk Karnesi'ni uygular.

Kullanım:  python vezne_paneli/derle.py Vezne_Yonetim_Paneli_v2.9.html [cikti.html]

Her yama kaynakta tam bir kez eşleşmelidir; eşleşmezse derleme durur, dosya yazılmaz.
Panel HTML'i gerçek personel ve tahsilat verisi taşır: depoya eklemeyin (.gitignore).
"""
import re
import sys
from pathlib import Path

KLASOR = Path(__file__).resolve().parent


class YamaHatasi(SystemExit):
    pass


def oku(ad):
    return (KLASOR / ad).read_text(encoding="utf-8")


def tek(metin, eski, yeni, ad):
    n = metin.count(eski)
    if n != 1:
        raise YamaHatasi(f"[{ad}] kaynakta {n} kez bulundu, 1 bekleniyordu. Kaynak v2.9 mu?")
    return metin.replace(eski, yeni)


def arasi(metin, bas, son, yeni, ad):
    """bas (dahil) ile son (hariç) arasını yeni ile değiştirir."""
    if metin.count(bas) != 1:
        raise YamaHatasi(f"[{ad}] başlangıç {metin.count(bas)} kez bulundu.")
    i = metin.index(bas)
    j = metin.find(son, i + len(bas))
    if j < 0:
        raise YamaHatasi(f"[{ad}] bitiş bulunamadı.")
    return metin[:i] + yeni + metin[j:]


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

SURUM_NOTU = """<div>• <strong>v3.1</strong> — KPI &amp; Risk Karnesi: turnover, nakit ve kredi kartı, iptal talepleri, kasa noksan/fazla tutanakları ve suistimal göstergeleri tek sayfada; dikkat edilecek 10 personel, kalanlar göster/gizle; dört sayfalı birleşik Excel; veznedar kartına İşe Giriş ve Ayrılış tarihi</div>
                <div>• <strong>v3.0</strong> — Cam &amp; Ada tasarımı: 10 duvar kâğıdı, 6 vurgu rengi, cam seviyesi ve otomatik tema (Görünüm kartı); ikon rayına daralan yüzen menü; bildirimler ve oturum kapanış sayacı için dinamik ada; Genel Bakış'ta mutabakat halkaları ve 24 günlük nakit çubukları; panoda yaylı sürükleme, Esc ile iptal ve "→" ile ilerletme</div>
                """


def yama(h):
    # --- Stil: sabit mavi tonları vurgu değişkenine bağla, katmanı sona ekle ---
    i, j = h.index("<style>"), h.index("</style>")
    stil = h[i:j]
    stil = re.sub(r"rgba\((?:59, 130, 246|37, 99, 235),", "rgba(var(--vurgu-rgb),", stil)
    stil = stil.replace("#60a5fa", "var(--vurgu-yazi)")
    h = h[:i] + stil + oku("tasarim.css") + oku("kpi.css") + h[j:]

    # --- Sürüm ---
    h = tek(h, "<title>VeznePro v2.9", "<title>VeznePro v3.1", "title")
    h = tek(h, "const APP_VERSION = 'v2.9';", "const APP_VERSION = 'v3.1';", "APP_VERSION")
    for kimlik in ("authVersionTag", "appVersionTag"):
        h = re.sub(rf'(id="{kimlik}"[^>]*>)v2\.9<', r"\1v3.1<", h, count=1)
    h = tek(h, "Sürüm Geçmişi (Aktif: v2.9)", "Sürüm Geçmişi (Aktif: v3.1)", "sürüm başlığı")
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
    for ad in ("showToast", "applyTheme", "bindKanbanPointerDnD"):
        h = fonksiyon_sil(h, ad)
    h = tek(h, "  // ======================== BOOT ========================",
            oku("tasarim.js") + oku("kpi.js") + "  // ======================== BOOT ========================", "katman")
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


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    kaynak = Path(sys.argv[1])
    cikti = Path(sys.argv[2]) if len(sys.argv) > 2 else kaynak.with_name("Vezne_Yonetim_Paneli_v3.1.html")
    if cikti.resolve() == kaynak.resolve():
        raise SystemExit("Çıktı, kaynağın üzerine yazılamaz.")
    sonuc = yama(kaynak.read_text(encoding="utf-8"))
    cikti.write_text(sonuc, encoding="utf-8")
    print(f"{cikti}  ({len(sonuc.encode('utf-8')) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
