"""Finans organizasyon kurgusunu üretir (kaynak: organizasyon.py).

    python src/organizasyon_uret.py                         # dokümanlar + Excel + fiili SoD analizi
    python src/organizasyon_uret.py --klasor /yol/FINANS_KOK --yil 2026   # klasör iskeletini de kurar

Çıktılar
  organizasyon/01_rol_tanimlari.md
  organizasyon/03_yetki_ve_kontrol/*.md   (yetki matrisi, SoD, RACI, kontrol matrisi, fiili SoD)
  organizasyon/04_egitim/egitim_programi.md
  organizasyon/05_klasor_yapisi.md
  cikti/Finans_Organizasyon_Modeli.xlsx
  cikti/sod_fiili.csv

Tutarlılık kontrolleri (hata varsa betik durur): her model testi en az bir kontrole bağlı, her süreçte
tek "A", rol/limit tanımları veri/kullanicilar.csv ile aynı, kontrol kanıt klasörleri klasör yapısında var,
planlanan rollerde kabul edilmemiş SoD çatışması yok.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import xlsxwriter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import CIKTI, KOK, VERI  # noqa: E402
from organizasyon import (BELGE_TURLERI, EGITIM_MODULLERI, FAALIYET_AD, FAALIYETLER, KLASORLER,  # noqa: E402
                          KONTROLLER, RACI, ROL, ROLLER, SISTEM_ROL, SOD_KURALLARI, SUREC_AD, SURECLER, UST,
                          YETKI_MATRISI)
from testler import TUM_TESTLER  # noqa: E402

DOK = KOK / "organizasyon"
XLSX = CIKTI / "Finans_Organizasyon_Modeli.xlsx"
KABUL_EDILEN_CATISMA = {"R09": "Küçük kasa yapısı; telafi edici kontroller K20, K21, K22"}
UYARI = ("> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. "
         "Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.\n")


# ============================================================================ yardımcılar
def oku(ad):
    with open(VERI / ad, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tl(x):
    if x is None:
        return "—"
    if x >= UST:
        return "sınırsız"
    return f"{x:,.0f}".replace(",", ".")


def md_tablo(basliklar, satirlar):
    out = ["| " + " | ".join(basliklar) + " |", "|" + "---|" * len(basliklar)]
    for s in satirlar:
        out.append("| " + " | ".join(str(h).replace("|", "/") for h in s) + " |")
    return "\n".join(out) + "\n"


def rol_ad(kod):
    return ROL[kod]["ad"]


def rol_bul(sistem_rolu):
    """ERP rol adını katalogdaki role eşler; katalogda yoksa faaliyeti tanımsız bir yer tutucu döner
    (bu kullanıcının yaptığı her faaliyet 'rol dışı' görünür)."""
    return SISTEM_ROL.get(sistem_rolu) or dict(kod="R??", ad=f"{sistem_rolu} (katalogda yok)", faaliyetler=[])


def kodlar(metin):
    return [k.strip() for k in metin.split(",") if k.strip() and k.strip() != "—"]


def catisma_cifti(faaliyetler):
    """Verilen faaliyet kümesinde gerçekleşen SoD kuralları."""
    f = set(faaliyetler)
    return [k for k in SOD_KURALLARI if k[0] in f and k[1] in f]


def yaz(yol: Path, metin: str):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding="utf-8")
    print(f"  yazıldı: {yol.relative_to(KOK)}")


# ============================================================================ tutarlılık
def tutarlilik(kullanicilar):
    hatalar = []
    test_kodlari = {t["kod"] for t in TUM_TESTLER}
    kapsanan = {k for kt in KONTROLLER for k in kodlar(kt[9])}
    for eksik in sorted(test_kodlari - kapsanan):
        hatalar.append(f"{eksik} testi hiçbir kontrole bağlı değil")
    for fazla in sorted(kapsanan - test_kodlari):
        hatalar.append(f"Kontrol matrisinde tanımsız test kodu: {fazla}")
    for kural in SOD_KURALLARI:
        for k in kodlar(kural[4]):
            if k not in test_kodlari:
                hatalar.append(f"SoD kuralında tanımsız test kodu: {k}")
    for s, _ in SURECLER:
        a = [r for r, v in RACI[s].items() if v == "A"]
        if len(a) != 1:
            hatalar.append(f"{s} sürecinde {len(a)} adet 'A' var (tam 1 olmalı)")
    for kt in KONTROLLER:
        if kt[7] not in ROL:
            hatalar.append(f"{kt[0]} sahibi tanımsız rol: {kt[7]}")
        yollar = [re.sub(r"/\{.*$", "", k[0]) for k in KLASORLER]
        if not any(y.endswith(kt[8]) for y in yollar):
            hatalar.append(f"{kt[0]} kanıt klasörü klasör yapısında yok: {kt[8]}")
    for satir in YETKI_MATRISI:
        if satir[3] not in ROL:
            hatalar.append(f"Yetki matrisinde tanımsız rol: {satir[3]}")
    for islem in {s[0] for s in YETKI_MATRISI}:
        bantlar = sorted((s[1], s[2]) for s in YETKI_MATRISI if s[0] == islem)
        if bantlar[0][0] != 0 or bantlar[-1][1] != UST or any(a[1] != b[0] for a, b in zip(bantlar, bantlar[1:])):
            hatalar.append(f"Yetki matrisi '{islem}' bantları boşluksuz 0 → sınırsız olmalı")
    for r in ROLLER:
        for f in r["faaliyetler"]:
            if f not in FAALIYET_AD:
                hatalar.append(f"{r['kod']} tanımsız faaliyet: {f}")
        if catisma_cifti(r["faaliyetler"]) and r["kod"] not in KABUL_EDILEN_CATISMA:
            hatalar.append(f"{r['kod']} {r['ad']} rol tasarımında SoD çatışması var")
        for e in r["egitim"]:
            if e not in {m[0] for m in EGITIM_MODULLERI}:
                hatalar.append(f"{r['kod']} tanımsız eğitim modülü: {e}")
    uyarilar = []  # veri/kullanicilar.csv kaynaklı: gerçek ERP verisinde durdurmaz, raporlanır
    for u in kullanicilar:
        r = SISTEM_ROL.get(u["Rol"])
        if not r:
            uyarilar.append(f"{u['KullaniciID']} rolü '{u['Rol']}' rol kataloğunda yok")
        elif (r["limit"] or 0) != float(u["OnayLimitiTL"]):
            uyarilar.append(f"{u['KullaniciID']} ERP limiti {u['OnayLimitiTL']} ≠ rol limiti {r['limit']}")
    odeme_limitleri = {s[3]: s[2] for s in YETKI_MATRISI if s[0] == "Tedarikçi ödemesi" and s[2] < UST}
    for kod, ust in odeme_limitleri.items():
        if ROL[kod]["limit"] != ust:
            hatalar.append(f"{kod} rol limiti {ROL[kod]['limit']} ≠ yetki matrisi üst sınırı {ust}")
    if hatalar:
        print("TUTARLILIK HATALARI:")
        for h in hatalar:
            print("  -", h)
        sys.exit(1)
    for u in uyarilar:
        print("  UYARI (veri):", u)
    print(f"  tutarlılık: {len(test_kodlari)} testin tamamı {len(KONTROLLER)} kontrole bağlı; "
          f"{len(ROLLER)} rol; {len(kullanicilar)} kullanıcıda {len(uyarilar)} veri uyarısı")


# ============================================================================ fiili SoD
def fiili_sod(kullanicilar, odemeler, tedarikciler, tahsilatlar):
    limit = {u["KullaniciID"]: float(u["OnayLimitiTL"]) for u in kullanicilar}
    acan = {t["TedarikciID"]: t["Olusturan"] for t in tedarikciler}
    say = defaultdict(Counter)
    oz_onay, kendi_ted, limit_asim = Counter(), Counter(), Counter()
    for t in tedarikciler:
        say[t["Olusturan"]]["F01"] += 1
    for o in odemeler:
        say[o["Olusturan"]]["F05"] += 1
        say[o["Onaylayan"]]["F06"] += 1
        if o["Olusturan"] == o["Onaylayan"]:
            oz_onay[o["Onaylayan"]] += 1
        if acan.get(o["TedarikciID"]) == o["Onaylayan"]:
            kendi_ted[o["Onaylayan"]] += 1
        if float(o["TutarTL"]) > limit.get(o["Onaylayan"], 0):
            limit_asim[o["Onaylayan"]] += 1
    for t in tahsilatlar:
        say[t["Kasiyer"]]["F11"] += 1
        say[t["Kasiyer"]]["F12"] += 1

    kisiler = [(u["KullaniciID"], u["AdSoyad"], rol_bul(u["Rol"])) for u in kullanicilar]
    kisiler += [(k, "Kasiyer " + k, ROL["R09"]) for k in sorted({t["Kasiyer"] for t in tahsilatlar})]
    satirlar = []
    for kid, ad, rol in kisiler:
        yapilan = sorted(say[kid])
        rol_disi = [f for f in yapilan if f not in rol["faaliyetler"]]
        cat = catisma_cifti(yapilan)
        kabul = rol["kod"] in KABUL_EDILEN_CATISMA
        seviye = "Kritik" if any(c[2] == "Kritik" for c in cat) else ("Yüksek" if cat else "")
        if kabul and cat and all(c[2] != "Kritik" for c in cat) and not rol_disi:
            seviye = "Kabul (telafi edici)"
        satirlar.append(dict(
            KullaniciID=kid, AdSoyad=ad, Rol=rol["ad"], RolKodu=rol["kod"],
            Faaliyetler=", ".join(f"{f}×{say[kid][f]}" for f in yapilan) or "—",
            RolDisiFaaliyet=", ".join(rol_disi) or "—",
            SoDCatismalari="; ".join(f"{a}+{b} ({s})" for a, b, s, *_ in cat) or "—",
            OzOnay_T09=oz_onay[kid], KendiTedarikcisiniOnay_G09=kendi_ted[kid], LimitAsimi_T10=limit_asim[kid],
            Seviye=seviye or ("İhlal" if oz_onay[kid] or kendi_ted[kid] or limit_asim[kid] else "Uygun")))
    with open(CIKTI / "sod_fiili.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    print(f"  yazıldı: cikti/sod_fiili.csv ({len(satirlar)} kişi)")
    return satirlar


# ============================================================================ Markdown
def md_roller(kullanicilar):
    kisiler = defaultdict(list)
    for u in kullanicilar:
        kisiler[rol_bul(u["Rol"])["kod"]].append(f"{u['KullaniciID']} {u['AdSoyad']}")
    egitim_ad = {m[0]: m[1] for m in EGITIM_MODULLERI}
    m = ["# Rol Tanımları\n", UYARI,
         "Her rol için amaç, sorumluluk, yetki limiti, sistemdeki faaliyetler (SoD analizinin girdisi), "
         "performans göstergeleri, yetkinlikler ve zorunlu eğitimler verilir. Rol kodları (R01–R13) tüm "
         "matrislerde ve iş akışlarında aynıdır.\n",
         "## Organizasyon şeması\n", "```mermaid\nflowchart TD"]
    for r in ROLLER:
        m.append(f'  {r["kod"]}["{r["ad"]}<br/>{r["birim"]}"]')
    for r in ROLLER:
        ust = next((x["kod"] for x in ROLLER if x["ad"] == r["bagli"]), None)
        if ust:
            m.append(f"  {ust} --> {r['kod']}")
    m.append("```\n")
    m.append("Raporlama hattı finans dışında olan roller (Satınalma Müdürü, Bordro Uzmanı, İç Denetçi, "
             "BT Yetki Yöneticisi) şemada bağımsız gösterilir; bu bağımsızlık görevler ayrılığının parçasıdır.\n")
    m.append("## Özet\n")
    m.append(md_tablo(["Kod", "Rol", "Birim", "Bağlı olduğu", "Tek imza limiti (TL)", "Faaliyetler",
                       "Mevcut kullanıcılar"],
                      [[r["kod"], r["ad"], r["birim"], r["bagli"], tl(r["limit"]), ", ".join(r["faaliyetler"]),
                        ", ".join(kisiler[r["kod"]]) or ("K1–K4" if r["kod"] == "R09" else "— (atanmalı)")]
                       for r in ROLLER]))
    for r in ROLLER:
        m.append(f"\n## {r['kod']} · {r['ad']}\n")
        m.append(f"**Birim:** {r['birim']} · **Bağlı olduğu:** {r['bagli']} · **Kademe:** {r['kademe']} · "
                 f"**Tek imza limiti:** {tl(r['limit'])} TL\n")
        m.append(f"**Amaç.** {r['amac']}\n")
        m.append("**Sorumluluklar**\n\n" + "\n".join(f"- {s}" for s in r["sorumluluklar"]) + "\n")
        m.append("**Sistemdeki faaliyetler**\n\n" + "\n".join(f"- {f} {FAALIYET_AD[f]}" for f in r["faaliyetler"])
                 + "\n")
        yasak = sorted({b if a in r["faaliyetler"] else a for a, b, *_ in SOD_KURALLARI
                        if (a in r["faaliyetler"]) ^ (b in r["faaliyetler"])})
        if yasak:
            m.append("**Bu role verilemeyecek faaliyetler (SoD)**: " + ", ".join(f"{f} {FAALIYET_AD[f]}" for f in yasak)
                     + "\n")
        if r.get("not_"):
            m.append(f"> **Not:** {r['not_']}\n")
        sahip = [k for k in KONTROLLER if k[7] == r["kod"]]
        if sahip:
            m.append("**Sahibi olduğu kontroller:** " + ", ".join(f"{k[0]} ({k[3][:60]}…)" if len(k[3]) > 60
                                                                     else f"{k[0]} ({k[3]})" for k in sahip) + "\n")
        sur = [f"{s} {SUREC_AD[s]} (**{v}**)" for s, d in RACI.items() for kod, v in d.items() if kod == r["kod"]]
        if sur:
            m.append("**Süreçlerdeki rolü (RACI):** " + "; ".join(sur) + "\n")
        m.append("**Performans göstergeleri:** " + "; ".join(r["kpi"]) + "\n")
        m.append("**Yetkinlikler:** " + "; ".join(r["yetkinlik"]) + "\n")
        m.append("**Zorunlu eğitimler:** " + "; ".join(f"{e} {egitim_ad[e]}" for e in r["egitim"]) + "\n")
    yaz(DOK / "01_rol_tanimlari.md", "\n".join(m))


def md_yetki():
    m = ["# Onay Yetki Matrisi (DoA)\n", UYARI,
         "Tutar bantlarında alt sınır **hariç**, üst sınır **dahil**dir. Bir üst kademe her zaman alt kademenin "
         "yetkisini de kullanabilir. Tutarlar KDV dahil TL karşılığıdır; dövizli işlemde işlem günü TCMB döviz "
         "alış kuru kullanılır (K14).\n",
         "**Genel kurallar**\n",
         "1. Hazırlayan ile onaylayan aynı kişi olamaz (K11, model testi T09).",
         "2. Bankadan çıkan her ödeme iki farklı kullanıcının imzasını taşır (K13).",
         "3. Aynı tedarikçiye ±5 gün içindeki limit altı ödemeler toplanarak değerlendirilir; bölme yasaktır "
         "(K07, T08).",
         "4. Onaylayan izindeyse yetki **bir üst** kademeye geçer; aynı veya alt kademeye devredilemez.",
         "5. Yönetim kurulu bu matrisi yılda bir onaylar; değişiklikler `FINANS/00_YONETIM/02_Yetki_Matrisi` "
         "klasöründe saklanır.\n"]
    for islem in dict.fromkeys(s[0] for s in YETKI_MATRISI):
        m.append(f"## {islem}\n")
        m.append(md_tablo(["Tutar aralığı (TL)", "Onaylayan", "Ek şart"],
                          [[f"{tl(a)} – {tl(u)}" if u < UST else (f"{tl(a)} üzeri" if a else "Tüm tutarlar"),
                            f"{k} {rol_ad(k)}", s] for i, a, u, k, s in YETKI_MATRISI if i == islem]))
    m.append("\nExcel sürümünde (`cikti/Finans_Organizasyon_Modeli.xlsx` › `Yetki_Matrisi`) işlem türü ve tutar "
             "girildiğinde gereken onaylayan formülle bulunur.\n")
    yaz(DOK / "03_yetki_ve_kontrol" / "onay_yetki_matrisi.md", "\n".join(m))


def md_sod():
    fk = [f for f, _ in FAALIYETLER]
    hucre = {}
    for a, b, s, *_ in SOD_KURALLARI:
        hucre[(a, b)] = hucre[(b, a)] = {"Kritik": "🔴", "Yüksek": "🟠", "Orta": "🟡"}[s]
    m = ["# Görevler Ayrılığı (SoD)\n", UYARI,
         "Görevler ayrılığı, bir işlemin başlatılması, onaylanması, kaydedilmesi ve varlığın muhafazası "
         "adımlarının aynı kişide toplanmamasıdır (COSO 2013 İlke 10). Aşağıdaki kurallar ERP rol tasarımında "
         "uygulanır ve her çeyrek fiili verilerle test edilir (K29).\n",
         "## Faaliyetler\n", md_tablo(["Kod", "Faaliyet"], FAALIYETLER),
         "## Çatışma kuralları\n",
         md_tablo(["Faaliyet A", "Faaliyet B", "Seviye", "Risk", "Modelde izleyen test"],
                  [[f"{a} {FAALIYET_AD[a]}", f"{b} {FAALIYET_AD[b]}", s, r, t] for a, b, s, r, t in SOD_KURALLARI]),
         "## Çatışma matrisi\n", "🔴 Kritik · 🟠 Yüksek · 🟡 Orta\n",
         md_tablo([""] + fk, [[f] + [hucre.get((f, g), "·" if f != g else "■") for g in fk] for f in fk]),
         "## Rol × faaliyet ataması (planlanan)\n",
         md_tablo(["Rol"] + fk, [[f"{r['kod']} {r['ad']}"] + ["X" if f in r["faaliyetler"] else "" for f in fk]
                                 for r in ROLLER]),
         "Planlanan tasarımda tek kabul edilen çatışma **R09 Kasiyer**'dedir (F11 tahsilat kaydı + F12 nakit "
         "muhafazası). Küçük kasa yapısında bu ayrım ekonomik değildir; telafi edici kontroller: makbuz seri "
         "kontrolü (K20), 2 iş günü içinde yatırma (K21) ve kasiyer dışı kişi tarafından sürpriz sayım (K22).\n",
         "## Telafi edici kontrol ilkesi\n",
         "Personel yetersizliği nedeniyle bir çatışma kaçınılmazsa: (1) çatışma yazılı olarak Mali İşler Direktörü "
         "tarafından kabul edilir, (2) ilgili kişinin işlemleri aylık olarak bağımsız biri tarafından gözden "
         "geçirilir, (3) kabul kaydı `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme` klasöründe saklanır.\n"]
    yaz(DOK / "03_yetki_ve_kontrol" / "gorevler_ayriligi.md", "\n".join(m))


def md_sod_fiili(satirlar):
    m = ["# Fiili SoD Analizi (veri/*.csv)\n", UYARI,
         "Planlanan rol tasarımı ile sistemde **gerçekten yapılan** işlemler karşılaştırılır. Kaynak: "
         "`tedarikciler.csv` (Olusturan → F01), `odemeler.csv` (Olusturan → F05, Onaylayan → F06), "
         "`tahsilatlar.csv` (Kasiyer → F11, F12). Kendi ERP dökümünüzle `python src/organizasyon_uret.py` "
         "çalıştırıldığında yenilenir. Çeyreklik K29 gözden geçirmesinin girdisidir.\n",
         md_tablo(["Kullanıcı", "Rol", "Yaptığı faaliyetler (adet)", "Rol dışı", "SoD çatışması", "Öz onay (T09)",
                   "Kendi açtığı tedarikçiyi onay (G09)", "Limit aşımı (T10)", "Sonuç"],
                  [[f"{s['KullaniciID']} {s['AdSoyad']}", s["Rol"], s["Faaliyetler"], s["RolDisiFaaliyet"],
                    s["SoDCatismalari"], s["OzOnay_T09"], s["KendiTedarikcisiniOnay_G09"], s["LimitAsimi_T10"],
                    f"**{s['Seviye']}**"] for s in satirlar])]
    rol_disi = [s for s in satirlar if s["RolDisiFaaliyet"] != "—"]
    m.append("\n## Bulgular ve öneriler\n")
    if rol_disi:
        m.append("- **Rol dışı faaliyet:** " + "; ".join(
            f"{s['KullaniciID']} ({s['Rol']}) → {s['RolDisiFaaliyet']}" for s in rol_disi)
            + ". Özellikle F01 (tedarikçi açma) yetkisi muhasebe/satınalma kullanıcılarından alınıp önerilen "
              "**R10 Ana Veri Sorumlusu** rolüne taşınmalıdır.")
    kisi_f05_f06 = [s["KullaniciID"] for s in satirlar if "F05+F06" in s["SoDCatismalari"]]
    if kisi_f05_f06:
        m.append(f"- **Aynı kişide talimat hazırlama + onay (F05+F06):** {', '.join(kisi_f05_f06)}. Kişi aynı "
                 "işlemi hem hazırlayıp hem onaylamasa bile, iki kişi birbirinin işlemini onaylayarak kontrolü "
                 "dolaşabilir. ERP'de talimat hazırlama yetkisi yalnız R08 Muhasebe Personeli'ne bırakılmalıdır.")
    for alan, ad, kontrol in [("OzOnay_T09", "Öz onay", "K11 (sistem kuralı)"),
                              ("KendiTedarikcisiniOnay_G09", "Kendi açtığı tedarikçinin ödemesini onaylama", "K06"),
                              ("LimitAsimi_T10", "Yetki limitini aşan onay", "K12 (sistem limiti)")]:
        toplam = sum(s[alan] for s in satirlar)
        if toplam:
            kim = ", ".join(f"{s['KullaniciID']}×{s[alan]}" for s in satirlar if s[alan])
            m.append(f"- **{ad}:** {toplam} işlem ({kim}). Önleyici kontrol: {kontrol}. Her işlem "
                     f"`08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme` altında E06 inceleme formuyla kapatılmalıdır.")
    m.append("- **Kasiyerler (K1–K4):** F11+F12 birlikte; rol tasarımında kabul edilmiş çatışma. Telafi edici "
             "kontrollerin (K20–K22) çalıştığı çeyreklik olarak test edilmelidir.\n")
    yaz(DOK / "03_yetki_ve_kontrol" / "sod_fiili_analiz.md", "\n".join(m))


def md_raci():
    kullanilan = [r for r in ROLLER if any(r["kod"] in d for d in RACI.values())]
    m = ["# RACI Matrisi\n", UYARI,
         "**R** Sorumlu (işi yapar) · **A** Hesap veren (onaylar, süreçte tek) · **C** Danışılan · "
         "**I** Bilgilendirilen\n",
         md_tablo(["Süreç"] + [f"{r['kod']} {r['ad']}" for r in kullanilan],
                  [[f"{s} {ad}"] + [RACI[s].get(r["kod"], "") for r in kullanilan] for s, ad in SURECLER]),
         "Ayrıntılı adım bazında sorumlular her iş akışı dokümanında (`02_is_akislari/IA-xx`) verilir.\n"]
    yaz(DOK / "03_yetki_ve_kontrol" / "raci.md", "\n".join(m))


def md_kontrol():
    test_ad = {t["kod"]: t["ad"] for t in TUM_TESTLER}
    m = ["# Kontrol Matrisi (Risk ve Kontrol Matrisi – RCM)\n", UYARI,
         "Her kontrol bir sürece, bir sahibe, bir kanıt klasörüne ve (varsa) Hile_Denetim_Modeli.xlsx içindeki "
         "izleyen testlere bağlıdır. Modelde bayrak üreten her test en az bir kontrole bağlıdır; böylece bir "
         "bayrağın hangi kontrolün başarısızlığına işaret ettiği bellidir.\n"]
    for s, ad in SURECLER:
        m.append(f"## {s} {ad}\n")
        m.append(md_tablo(["Kod", "Risk", "Kontrol", "Tür", "Yöntem", "Sıklık", "Sahibi", "Kanıt", "Model testi"],
                          [[k[0], k[2], k[3], k[4], k[5], k[6], f"{k[7]} {rol_ad(k[7])}", f"`{k[8]}`", k[9]]
                           for k in KONTROLLER if k[1] == s]))
    m.append("## Test → kontrol eşlemesi\n")
    eslesme = defaultdict(list)
    for k in KONTROLLER:
        for t in kodlar(k[9]):
            eslesme[t].append(k[0])
    m.append(md_tablo(["Test", "Ad", "Kontrol(ler)"],
                      [[t["kod"], t["ad"], ", ".join(eslesme[t["kod"]])] for t in TUM_TESTLER]))
    yaz(DOK / "03_yetki_ve_kontrol" / "kontrol_matrisi.md", "\n".join(m))


def md_egitim():
    mk = [e[0] for e in EGITIM_MODULLERI]
    m = ["# Eğitim Programı\n", UYARI,
         "Eğitim modülleri rol bazında zorunludur. Her modül öğrenme hedefleri, içerik, bu depodaki verilerle "
         "uygulama ve cevap anahtarlı değerlendirme içerir. Geçme notu %80'dir; geçemeyen katılımcı 30 gün içinde "
         "tekrar eder. Katılım ve sınav kayıtları `FINANS/09_EGITIM/02_Katilim_ve_Sinav/{YYYY}` altında saklanır.\n",
         "## Modüller\n",
         md_tablo(["Kod", "Modül", "Süre (saat)", "Yöntem", "Tazeleme", "Doküman"],
                  [[k, a, s, y, t, f"[{d}]({d})"] for k, a, s, y, t, d in EGITIM_MODULLERI]),
         "## Rol × modül matrisi\n", "**Z** zorunlu · boş: gerekmez\n",
         md_tablo(["Rol"] + mk + ["Toplam saat"],
                  [[f"{r['kod']} {r['ad']}"] + ["Z" if k in r["egitim"] else "" for k in mk]
                   + [sum(e[2] for e in EGITIM_MODULLERI if e[0] in r["egitim"])] for r in ROLLER]),
         "## İşe başlangıç planı (30-60-90 gün)\n",
         md_tablo(["Dönem", "Hedef", "Faaliyetler", "Çıktı / kanıt"], [
             ["1. hafta", "Erişim ve tanışma",
              "Rol tanımını okuma ve imzalama; ERP yetkisinin rol kataloğuna göre açılması (R13); E01 modülü",
              "İmzalı rol tanımı, E01 sınav sonucu"],
             ["30 gün", "Süreci gözlem altında yürütme",
              "Rolünün iş akışlarını (IA-xx) okuma; rolüne ait zorunlu modüller; her işlemin kıdemli biri "
              "tarafından ikinci kontrolü",
              "Modül sınav sonuçları, gözlem kontrol listesi"],
             ["60 gün", "Bağımsız çalışma",
              "İkinci kontrol örnekleme düşer (%20); sahibi olduğu kontrollerin kanıtını klasör yapısına "
              "göre dosyalama",
              "Kanıt klasörü örneklemi (yöneticinin incelemesi)"],
             ["90 gün", "Yetkinlik onayı",
              "Yöneticiyle KPI değerlendirmesi; onay limiti varsa limitin sistemde aktive edilmesi",
              "İmzalı yetkinlik formu; limit aktivasyon kaydı"],
         ]),
         "## Yıllık takvim\n",
         md_tablo(["Ay", "Faaliyet"], [
             ["Ocak", "Yetki matrisi ve parametre (K30) gözden geçirmesi sonrası E06 tazeleme"],
             ["Mart", "E01 yıllık hile farkındalığı (tüm finans + satınalma)"],
             ["Haziran", "E03 / E04 süreç tazelemeleri"],
             ["Eylül", "E02 ana veri ve E05 kapanış tazelemeleri"],
             ["Kasım", "E07 ileri analitik (2 yılda bir); yıl sonu kapanış hazırlığı"],
         ])]
    yaz(DOK / "04_egitim" / "egitim_programi.md", "\n".join(m))


def md_klasor():
    agac, yazilan = [], set()
    for yol, acik, *_ in KLASORLER:
        parca = yol.split("/")
        for i in range(len(parca)):
            on_ek = "/".join(parca[:i + 1])
            if on_ek in yazilan:
                continue
            yazilan.add(on_ek)
            son = i == len(parca) - 1
            agac.append("    " * i + parca[i] + "/" + (f"   # {acik}" if son and acik else ""))
    m = ["# Klasör Yapısı ve Belge Yönetimi\n", UYARI,
         "Finans departmanının ortak sürücü / SharePoint / DMS yapısıdır. Klasörler süreç (IA-xx) sırasını "
         "izler; her kontrolün kanıtı kontrol matrisinde belirtilen klasörde tutulur. İskeleti otomatik kurmak "
         "için:\n",
         "```bash\npython src/organizasyon_uret.py --klasor /hedef/yol --yil 2026\n```\n",
         "Her yaprak klasöre amacını, saklama süresini ve erişim yetkisini yazan bir `_BENIOKU.txt` konur.\n",
         "## Ağaç\n", "```\n" + "\n".join(agac) + "\n```\n",
         "`{YYYY}` yıl, `{MM}` ay (01–12), `{YYYY}-{MM}` dönem, `Q{Q}` çeyrek (1–4) ile açılır.\n",
         "## Saklama süresi ve erişim\n",
         md_tablo(["Klasör", "Saklama", "Yazma", "Okuma"],
                  [[f"`{y}`", s or "üst klasör", ", ".join(f"{k} {rol_ad(k)}" for k in kodlar(w)) or "üst klasör",
                    o] for y, _, s, w, o in KLASORLER if re.sub(r"/\{.*$", "", y).count("/") <= 2]),
         "Saklama süreleri: VUK md. 253 (5 yıl), TTK md. 82 (10 yıl) ve 5510 sayılı Kanun md. 86 (10 yıl). "
         "Çakışmada **uzun olan** süre uygulanır ve süre belgenin ait olduğu takvim yılını izleyen yıldan başlar. "
         "Vergi incelemesi veya dava süren belgeler süre dolsa da imha edilmez. Kişisel veri içeren klasörlerde "
         "(06_BORDRO_PERSONEL) KVKK gereği süre sonunda imha tutanağı düzenlenir.\n",
         "## Dosya adlandırma kuralı\n",
         "```\nYYYYMMDD_TÜR_KARŞITARAF_REFERANS[_vNN].uzantı\n```\n",
         "- `YYYYMMDD` belge tarihi (işlem değil), sıralamayı tarih düzenine sokar.",
         "- `TÜR` aşağıdaki kısaltmalardan biri.",
         "- `KARŞITARAF` tedarikçi/müşteri/personel kodu (V023, C032, P045) veya `GENEL`.",
         "- `REFERANS` fatura no, ödeme no, makbuz no, kontrol kodu ya da dönem.",
         "- `_vNN` yalnızca taslaklarda; onaylı nihai belge sürüm eki taşımaz.",
         "- Türkçe karakter, boşluk ve özel karakter kullanılmaz (`ı→i`, `ş→s`, boşluk → `_`).\n",
         "Örnekler: `20250115_FAT_V023_KAY040627.pdf` · `20250131_MUT_GENEL_BANKA-TRY-2025-01.xlsx` · "
         "`20250203_GRA_V041_IBAN-DEGISIKLIGI.pdf` · `20250210_BLG_V034_OD00412-T08.docx`\n",
         md_tablo(["Kısaltma", "Belge türü"], BELGE_TURLERI),
         "## Dosyalama kuralları\n",
         "1. Belge, işlemin tamamlandığı gün dosyalanır; kontrol kanıtı kontrol çalıştırıldığı ay içinde dosyalanır.",
         "2. Onay kanıtı (e-posta, ERP ekran görüntüsü, ıslak imza taraması) belgenin yanına `ONY` türüyle konur.",
         "3. Kapanan yıl, kapanıştan sonraki Nisan ayında `99_ARSIV/{YYYY}` altına taşınır ve salt okunur yapılır.",
         "4. `06_BORDRO_PERSONEL` ve `02_SATIS_ALACAKLAR/03_Kasa` dışındaki klasörlerde kişisel veri tutulmaz.",
         "5. Erişim hakları her çeyrek K29 kapsamında gözden geçirilir.\n"]
    yaz(DOK / "05_klasor_yapisi.md", "\n".join(m))


def klasor_kur(hedef: Path, yil: int):
    acilim = [("{YYYY}-{MM}", [f"{yil}-{a:02d}" for a in range(1, 13)]),
              ("{YYYY}-Q{Q}", [f"{yil}-Q{q}" for q in range(1, 5)]),
              ("{YYYY}", [str(yil)]),
              ("{MM}", [f"{a:02d}" for a in range(1, 13)])]

    def ac(yol):
        yollar = [yol]
        for desen, degerler in acilim:
            yollar = [y.replace(desen, d, 1) if desen in y else y
                      for y in yollar for d in (degerler if desen in y else [None])]
        return yollar

    adet = 0
    for yol, acik, sakla, yaz_, oku_ in KLASORLER:
        for y in ac(yol):
            d = hedef / y
            d.mkdir(parents=True, exist_ok=True)
            adet += 1
            bilgi = d / "_BENIOKU.txt"
            if not bilgi.exists():
                bilgi.write_text(
                    f"Klasör   : {yol}\nAmaç     : {acik}\nSaklama  : {sakla or 'üst klasör'}\n"
                    f"Yazma    : {', '.join(f'{k} {rol_ad(k)}' for k in kodlar(yaz_)) or 'üst klasör'}\n"
                    f"Okuma    : {oku_}\nAdlandırma: YYYYMMDD_TÜR_KARŞITARAF_REFERANS.uzantı "
                    f"(organizasyon/05_klasor_yapisi.md)\n", encoding="utf-8")
    print(f"  klasör iskeleti: {hedef} ({adet} klasör, {yil})")


# ============================================================================ Excel
def excel(satirlar_sod):
    wb = xlsxwriter.Workbook(XLSX)
    f_b = wb.add_format({"bold": True, "font_size": 14, "font_color": "#1F3864"})
    f_alt = wb.add_format({"italic": True, "font_color": "#595959"})
    f_h = wb.add_format({"bold": True, "bg_color": "#1F3864", "font_color": "white", "border": 1,
                         "text_wrap": True, "valign": "top"})
    f_t = wb.add_format({"border": 1, "text_wrap": True, "valign": "top"})
    f_m = wb.add_format({"border": 1, "align": "center", "valign": "top"})
    f_tl = wb.add_format({"border": 1, "num_format": "#,##0", "valign": "top"})
    f_g = wb.add_format({"border": 1, "bg_color": "#FFF2CC", "font_color": "#0000FF", "num_format": "#,##0"})
    f_gm = wb.add_format({"border": 1, "bg_color": "#FFF2CC", "font_color": "#0000FF", "align": "center"})
    f_s = wb.add_format({"border": 1, "bold": True, "bg_color": "#E2EFDA"})
    f_kirmizi = wb.add_format({"bg_color": "#F8CBAD"})
    f_turuncu = wb.add_format({"bg_color": "#FCE4D6"})
    f_yesil = wb.add_format({"bg_color": "#E2EFDA"})

    def tablo(ws, r0, basliklar, satirlar, genislik, bicim=None):
        ws.write_row(r0, 0, basliklar, f_h)
        for i, s in enumerate(satirlar, r0 + 1):
            for j, v in enumerate(s):
                ws.write(i, j, v, (bicim or {}).get(j, f_t))
        for j, g in enumerate(genislik):
            ws.set_column(j, j, g)
        ws.freeze_panes(r0 + 1, 1)
        return r0 + 1 + len(satirlar)

    # Kılavuz
    ws = wb.add_worksheet("Kilavuz")
    ws.write("A1", "Finans Organizasyon Modeli", f_b)
    ws.write("A2", "Kaynak: src/organizasyon.py · Üretici: src/organizasyon_uret.py · Dokümanlar: organizasyon/",
             f_alt)
    sayfalar = [
        ("Roller", "13 rol: amaç, limit, faaliyetler, KPI, zorunlu eğitim"),
        ("Yetki_Matrisi", "Onay yetki matrisi + işlem türü ve tutara göre gereken onaylayanı bulan hesaplayıcı"),
        ("Rol_Faaliyet", "Rol × faaliyet ataması (sarı X hücreleri değiştirilebilir); SoD çatışma sayısı formülle"),
        ("SoD_Kurallari", "16 çatışma kuralı: seviye, risk ve izleyen model testleri"),
        ("SoD_Fiili", "veri/*.csv'den kullanıcıların fiilen yaptığı faaliyetler ve ihlaller"),
        ("RACI", "8 süreç × rol sorumluluk matrisi"),
        ("Kontrol_Matrisi", "30 kontrol: risk, tür, sıklık, sahibi, kanıt klasörü, model testleri"),
        ("Test_Kapsami", "Hile_Denetim_Modeli testlerinin hangi kontrol tarafından sahiplenildiği"),
        ("Egitim_Matrisi", "Rol × modül zorunlulukları ve toplam saat"),
        ("Klasor_Yapisi", "Klasör, amaç, saklama süresi, yazma/okuma yetkisi"),
    ]
    tablo(ws, 3, ["Sayfa", "İçerik"], sayfalar, [22, 100])
    ws.write(5 + len(sayfalar), 0, "Renk kodu: sarı zemin + mavi yazı = değiştirilebilir girdi; "
                                   "kırmızı = Kritik, turuncu = Yüksek.", f_alt)

    # Roller
    ws = wb.add_worksheet("Roller")
    tablo(ws, 0, ["Kod", "Rol", "Birim", "Bağlı olduğu", "Kademe", "Tek imza limiti (TL)", "Amaç",
                  "Sorumluluklar", "Faaliyetler", "KPI", "Zorunlu eğitim"],
          [[r["kod"], r["ad"], r["birim"], r["bagli"], r["kademe"], r["limit"] if r["limit"] else 0, r["amac"],
            "\n".join("• " + s for s in r["sorumluluklar"]), ", ".join(r["faaliyetler"]), "\n".join(r["kpi"]),
            ", ".join(r["egitim"])] for r in ROLLER],
          [6, 22, 18, 24, 12, 14, 45, 60, 14, 35, 16], {5: f_tl})

    # Yetki matrisi + hesaplayıcı
    ws = wb.add_worksheet("Yetki_Matrisi")
    ws.write("A1", "Onay Yetki Matrisi", f_b)
    ws.write("A2", "Alt sınır hariç, üst sınır dahil. Hesaplayıcı: sarı hücrelere işlem türü ve tutar girin.", f_alt)
    ws.write("A4", "İşlem türü", f_s)
    ws.write("A5", "Tutar (TL)", f_s)
    ws.write("A6", "Gereken onaylayan", f_s)
    ws.write("A7", "Ek şart", f_s)
    islemler = list(dict.fromkeys(s[0] for s in YETKI_MATRISI))
    ws.write("B4", "Tedarikçi ödemesi", f_gm)
    ws.data_validation("B4", {"validate": "list", "source": islemler})
    ws.write_number("B5", 180_000, f_g)
    r0, n = 9, len(YETKI_MATRISI)
    ilk, son = r0 + 2, r0 + 1 + n
    aralik = lambda c: f"${c}${ilk}:${c}${son}"  # noqa: E731
    sira = (f"SUMPRODUCT(({aralik('A')}=$B$4)*({aralik('B')}<$B$5)*({aralik('C')}>=$B$5)"
            f"*(ROW({aralik('A')})-{ilk - 1}))")
    ws.write_formula("B6", f'=IF({sira}=0,"Tanımsız",INDEX({aralik("E")},{sira}))', f_s)
    ws.write_formula("B7", f'=IF({sira}=0,"",INDEX({aralik("F")},{sira}))', f_t)
    ws.write(r0 - 1, 0, "Matris", f_b)
    tablo(ws, r0, ["İşlem türü", "Alt sınır (hariç)", "Üst sınır (dahil)", "Rol kodu", "Onaylayan", "Ek şart"],
          [[i, a, u, k, rol_ad(k), s] for i, a, u, k, s in YETKI_MATRISI],
          [34, 16, 18, 9, 24, 50], {1: f_tl, 2: f_tl})
    ws.freeze_panes(0, 0)

    # Rol × faaliyet (canlı SoD sayımı)
    ws = wb.add_worksheet("Rol_Faaliyet")
    fk = [f for f, _ in FAALIYETLER]
    ws.write("A1", "Rol × faaliyet ataması – X koyun veya silin; çatışma sayısı yeniden hesaplanır", f_b)
    ws.write_row(1, 0, ["Rol"] + fk + ["Kritik", "Yüksek", "Orta", "Durum"], f_h)
    for j, (f, ad) in enumerate(FAALIYETLER, 1):
        ws.write_comment(1, j, ad)
    from xlsxwriter.utility import xl_rowcol_to_cell as hucre
    for i, r in enumerate(ROLLER, 2):
        ws.write(i, 0, f"{r['kod']} {r['ad']}", f_t)
        for j, f in enumerate(fk, 1):
            ws.write(i, j, "X" if f in r["faaliyetler"] else "", f_gm)
        for k, seviye in enumerate(["Kritik", "Yüksek", "Orta"]):
            parcalar = [f'({hucre(i, fk.index(a) + 1)}="X")*({hucre(i, fk.index(b) + 1)}="X")'
                        for a, b, s, *_ in SOD_KURALLARI if s == seviye]
            ws.write_formula(i, len(fk) + 1 + k, "=" + "+".join(parcalar), f_m)
        c0, c1 = hucre(i, len(fk) + 1), hucre(i, len(fk) + 3)
        kabul = '"Kabul (telafi edici)"' if r["kod"] in KABUL_EDILEN_CATISMA else '"ÇATIŞMA"'
        ws.write_formula(i, len(fk) + 4, f'=IF(SUM({c0}:{c1})=0,"Uygun",{kabul})', f_m)
    son_r = 1 + len(ROLLER)
    ws.conditional_format(2, len(fk) + 1, son_r, len(fk) + 1, {"type": "cell", "criteria": ">", "value": 0,
                                                               "format": f_kirmizi})
    ws.conditional_format(2, len(fk) + 2, son_r, len(fk) + 3, {"type": "cell", "criteria": ">", "value": 0,
                                                               "format": f_turuncu})
    ws.set_column(0, 0, 26)
    ws.set_column(1, len(fk), 5)
    ws.set_column(len(fk) + 1, len(fk) + 3, 8)
    ws.set_column(len(fk) + 4, len(fk) + 4, 20)
    ws.freeze_panes(2, 1)
    ws.write(son_r + 2, 0, "Faaliyet kodları için başlık hücrelerindeki notlara bakın.", f_alt)

    # SoD kuralları
    ws = wb.add_worksheet("SoD_Kurallari")
    tablo(ws, 0, ["Faaliyet A", "Faaliyet B", "Seviye", "Risk", "Modelde izleyen test"],
          [[f"{a} {FAALIYET_AD[a]}", f"{b} {FAALIYET_AD[b]}", s, r, t] for a, b, s, r, t in SOD_KURALLARI],
          [42, 42, 10, 55, 20])
    ws.conditional_format(1, 2, len(SOD_KURALLARI), 2, {"type": "cell", "criteria": "==", "value": '"Kritik"',
                                                        "format": f_kirmizi})

    # SoD fiili
    ws = wb.add_worksheet("SoD_Fiili")
    bas = list(satirlar_sod[0])
    son = tablo(ws, 0, bas, [[s[b] for b in bas] for s in satirlar_sod],
                [10, 18, 20, 8, 30, 14, 34, 12, 16, 12, 20])
    for deger, fmt in [("Kritik", f_kirmizi), ("İhlal", f_turuncu), ("Uygun", f_yesil)]:
        ws.conditional_format(1, len(bas) - 1, son - 1, len(bas) - 1,
                              {"type": "cell", "criteria": "==", "value": f'"{deger}"', "format": fmt})
    ws.write(son + 1, 0, "Kaynak: veri/tedarikciler.csv, odemeler.csv, tahsilatlar.csv – çeyreklik K29 girdisi.",
             f_alt)

    # RACI
    ws = wb.add_worksheet("RACI")
    kullanilan = [r for r in ROLLER if any(r["kod"] in d for d in RACI.values())]
    tablo(ws, 0, ["Süreç"] + [f"{r['kod']} {r['ad']}" for r in kullanilan],
          [[f"{s} {a}"] + [RACI[s].get(r["kod"], "") for r in kullanilan] for s, a in SURECLER],
          [34] + [12] * len(kullanilan), {j: f_m for j in range(1, len(kullanilan) + 1)})
    ws.set_row(0, 45)

    # Kontrol matrisi
    ws = wb.add_worksheet("Kontrol_Matrisi")
    tablo(ws, 0, ["Kod", "Süreç", "Risk", "Kontrol", "Tür", "Yöntem", "Sıklık", "Sahibi", "Kanıt klasörü",
                  "Model testleri"],
          [[k[0], f"{k[1]} {SUREC_AD[k[1]]}", k[2], k[3], k[4], k[5], k[6], f"{k[7]} {rol_ad(k[7])}",
            "FINANS/" + k[8], k[9]] for k in KONTROLLER],
          [6, 26, 32, 55, 12, 12, 14, 22, 45, 24])
    ws.autofilter(0, 0, len(KONTROLLER), 9)

    # Test kapsamı
    ws = wb.add_worksheet("Test_Kapsami")
    eslesme = defaultdict(list)
    for k in KONTROLLER:
        for t in kodlar(k[9]):
            eslesme[t].append(k)
    tablo(ws, 0, ["Test", "Ad", "Kategori", "Kontrol(ler)", "Kontrol sahibi"],
          [[t["kod"], t["ad"], t["kategori"], ", ".join(k[0] for k in eslesme[t["kod"]]),
            ", ".join(dict.fromkeys(rol_ad(k[7]) for k in eslesme[t["kod"]]))] for t in TUM_TESTLER],
          [7, 45, 16, 16, 34])

    # Eğitim matrisi
    ws = wb.add_worksheet("Egitim_Matrisi")
    mk = [e[0] for e in EGITIM_MODULLERI]
    ws.write_row(0, 0, ["Modül", "Ad", "Süre (saat)", "Yöntem", "Tazeleme"], f_h)
    for i, e in enumerate(EGITIM_MODULLERI, 1):
        ws.write_row(i, 0, e[:5], f_t)
    r1 = len(EGITIM_MODULLERI) + 2
    ws.write_row(r1, 0, ["Rol"] + mk + ["Toplam saat"], f_h)
    for i, r in enumerate(ROLLER, r1 + 1):
        ws.write(i, 0, f"{r['kod']} {r['ad']}", f_t)
        for j, k in enumerate(mk, 1):
            ws.write(i, j, "Z" if k in r["egitim"] else "", f_gm)
    for i in range(r1 + 1, r1 + 1 + len(ROLLER)):
        ilk_h, son_h = hucre(i, 1), hucre(i, len(mk))
        ws.write_array_formula(i, len(mk) + 1, i, len(mk) + 1,
                               f'{{=SUM(({ilk_h}:{son_h}="Z")*TRANSPOSE($C$2:$C${len(mk) + 1}))}}', f_m)
    ws.set_column(0, 0, 26)
    ws.set_column(1, 1, 50)
    ws.set_column(2, len(mk) + 1, 10)

    # Klasör yapısı
    ws = wb.add_worksheet("Klasor_Yapisi")
    tablo(ws, 0, ["Klasör", "Amaç", "Saklama", "Yazma", "Okuma"],
          [list(k) for k in KLASORLER], [62, 60, 22, 16, 30])
    wb.close()
    print(f"  yazıldı: {XLSX.relative_to(KOK)}")


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klasor", type=Path, help="Klasör iskeletinin kurulacağı kök dizin")
    ap.add_argument("--yil", type=int, default=2025)
    a = ap.parse_args()

    kullanicilar = oku("kullanicilar.csv")
    tutarlilik(kullanicilar)
    sod = fiili_sod(kullanicilar, oku("odemeler.csv"), oku("tedarikciler.csv"), oku("tahsilatlar.csv"))
    md_roller(kullanicilar)
    md_yetki()
    md_sod()
    md_sod_fiili(sod)
    md_raci()
    md_kontrol()
    md_egitim()
    md_klasor()
    excel(sod)
    if a.klasor:
        klasor_kur(a.klasor, a.yil)


if __name__ == "__main__":
    main()
