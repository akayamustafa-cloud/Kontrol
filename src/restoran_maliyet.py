"""Restoran maliyet analizi ve finansal model oluşturucu (XlsxWriter).

Kaynak video: ZAM Haber (X), 01.01.2027, "Bir tabağın görünmeyen maliyeti!!" – 20 personelli, Alanya'daki
bir restoranın sahibi 13 gider kalemini sayıyor. Model bu 13 kalemi aylık gidere, tabak başına maliyete,
başabaş noktasına ve 2027 projeksiyonuna çevirir. Tüm sonuçlar canlı Excel formülüdür.

Çalıştırma:  python src/restoran_maliyet.py   ->  cikti/Restoran_Maliyet_Modeli.xlsx
"""
from __future__ import annotations

import xlsxwriter

from ortak import CIKTI

DOSYA = CIKTI / "Restoran_Maliyet_Modeli.xlsx"
TWEET = "https://x.com/zamhaberajans/status/2139002910713212946"

wb = xlsxwriter.Workbook(DOSYA, {"default_format_properties": {"font_name": "Arial", "font_size": 10}})
wb.set_properties({"title": "Restoran Maliyet Analizi ve Finansal Model",
                   "comments": "Kontrol projesi – src/restoran_maliyet.py ile üretilmiştir"})
wb.set_calc_mode("auto")

# ------------------------------------------------------------------ biçimler
LACI, ACIK, GRI, SARI = "#1F3864", "#D9E1F2", "#F2F2F2", "#FFF9D6"
MAVI_S, TURUNCU_S, MUREKKEP, IKINCIL, IZGARA = "#257DE0", "#EC4647", "#191919", "#666666", "#E7E7E7"
TL0 = '#,##0;(#,##0);"-"'
TL2 = '#,##0.00;(#,##0.00);"-"'
YZD = '0.0%;(0.0%);"-"'
SAYI = '#,##0;(#,##0);"-"'
ORAN3 = '0.000'
_bellek: dict = {}


def F(**k):
    a = tuple(sorted(k.items()))
    if a not in _bellek:
        _bellek[a] = wb.add_format(k)
    return _bellek[a]


f_baslik = F(bold=True, font_size=16, font_color=LACI)
f_alt = F(italic=True, font_color="#595959")
f_bolum = F(bold=True, font_size=11, font_color="white", bg_color=LACI)
f_h = F(bold=True, font_color="white", bg_color=LACI, text_wrap=True, valign="vcenter", align="center", border=1,
        border_color="#BFBFBF")
f_hs = F(bold=True, font_color="white", bg_color=LACI, text_wrap=True, valign="vcenter", border=1,
         border_color="#BFBFBF")
KEN = dict(border=1, border_color="#D9D9D9", valign="vcenter")
f_m = F(**KEN)
f_mw = F(text_wrap=True, indent=1, **KEN)
f_mb = F(bold=True, bg_color=ACIK, **KEN)
f_not = F(text_wrap=True, valign="top", font_color="#404040")


def hucre(fmt, renk="#000000", **k):
    return F(num_format=fmt, font_color=renk, **{**KEN, **k})


def girdi(fmt):
    return F(num_format=fmt, font_color="#0000FF", bg_color=SARI, **KEN)


YESIL = "#008000"


def sayfa(ad, renk, genislik, yatay=True):
    ws = wb.add_worksheet(ad)
    ws.hide_gridlines(2)
    ws.set_tab_color(renk)
    for i, g in enumerate(genislik):
        ws.set_column(i, i, g)
    ws.set_landscape() if yatay else ws.set_portrait()
    ws.set_paper(9)
    ws.fit_to_pages(1, 0)
    return ws


def bolum(ws, r, son, metin):
    for c in range(son + 1):
        ws.write_blank(r, c, None, f_bolum)
    ws.write(r, 0, metin, f_bolum)


OZ = sayfa("Ozet", "#257DE0", [34, 17, 17, 17, 3, 17, 17, 17, 17, 17])
VR = sayfa("Varsayimlar", "#FFC000", [43, 14, 15, 15, 14, 14, 14, 78])
VD = sayfa("Video_Giderleri", "#C00000", [5, 27, 50, 8, 17, 15, 14, 12, 58])
AM = sayfa("Aylik_Model", LACI, [46, 11, 11, 15, 15, 15, 15, 12, 13, 62])
FB = sayfa("Fiyat_Basabas", LACI, [44, 16, 16, 16, 16, 16, 16, 16])
DY = sayfa("Duyarlilik", LACI, [36, 17, 17, 17, 20, 44])
PR = sayfa("Projeksiyon_2027", LACI, [40, 15] + [12.5] * 12)
KY = sayfa("Kaynaklar", "#7F7F7F", [44, 20, 20, 16, 78])

# ================================================================== VARSAYIMLAR
VR.write(0, 0, "Varsayımlar ve girdiler", f_baslik)
VR.write(1, 0, "Yalnızca sarı zeminli, mavi yazılı hücreleri değiştirin. Siyah hücreler formüldür. "
               "Sonuçlar tüm sayfalarda kendiliğinden güncellenir.", f_alt)
VR.write(2, 0, "Kaynak türü: VIDEO = videoda söylenen rakam · VERİ = yayımlanmış veri · VARSAYIM = videoda yok, "
               "kendi rakamınızı yazın.", f_alt)
bolum(VR, 3, 7, "MODEL SEÇİCİLERİ (açılır liste)")
SECICI = [
    ("senaryo", "Aktif senaryo", "Baz", ["Kötümser", "Baz", "İyimser"],
     "Müşteri sayısı, hesap tutarı, hammadde, ücret ve elektrik fiyatını birlikte değiştirir."),
    ("yorum", "“50-55 bin” nasıl okunsun?", "Kişi başı aylık", ["Kişi başı aylık", "Günlük toplam"],
     "Tweet metni “kişi başı aylık” yazıyor; videodaki ses “aylık ortalama… günlük ortalama 50-55 bin” diyor. "
     "Gerçek bordroyla teyit edin."),
    ("sskdahil", "SSK, 50-55 bin'in içinde mi?", "Hayır", ["Hayır", "Evet"],
     "Videoda SSK ayrı kalem (4. madde). “Evet” seçilirse SSK satırı sıfırlanır ve çift sayım önlenir."),
    ("ek", "Videoda olmayan giderler eklensin mi?", "Evet", ["Evet", "Hayır"],
     "Kart komisyonu, paket ambalajı ve kıdem tazminatı karşılığı. Hammadde her durumda dahildir."),
]
S: dict[str, str] = {}
f_sec = F(bold=True, font_color="#0000FF", bg_color="#FFFF00", align="center", **KEN)
for i, (k, ad, v, liste, acik) in enumerate(SECICI):
    r = 4 + i
    VR.write(r, 0, ad, f_mb)
    VR.write(r, 1, "", f_m)
    VR.write(r, 2, "listeden seçin", F(align="center", font_color=IKINCIL, **KEN))
    VR.write(r, 3, v, f_sec)
    for c in (4, 5, 6):
        VR.write_blank(r, c, None, f_m)
    VR.write(r, 7, acik, f_mw)
    VR.data_validation(r, 3, r, 3, {"validate": "list", "source": liste})
    S[k] = f"Varsayimlar!$D${r + 1}"
VR.set_row(5, 26)
HB = 9  # başlık satırı (0 tabanlı)
for c, t in enumerate(["Varsayım", "Birim", "Kaynak türü", "AKTİF", "Kötümser", "Baz", "İyimser",
                       "Kaynak / açıklama"]):
    VR.write(HB, c, t, f_hs if c in (0, 7) else f_h)

V: dict[str, int] = {}   # anahtar -> excel satırı
GIRDILER = [
    "CİRO",
    ("gun", "Aylık çalışma günü", "gün", "VARSAYIM", SAYI, None, 30, None, "Haftanın 7 günü açık varsayıldı."),
    ("musteri", "Günlük müşteri (tabak) sayısı", "kişi/gün", "VARSAYIM", SAYI, 240, 300, 350,
     "Videoda yok. 20 personel için personel başına günde 15 müşteri varsayıldı. Adisyon sayınızla değiştirin."),
    ("fis", "Kişi başı hesap (KDV dahil)", "TL", "VARSAYIM", TL0, 430, 450, 480,
     "Videoda yok. Alanya'da döner, tantuni ve pide menüleri 235-560 TL aralığında listeleniyor (bkz. Kaynaklar)."),
    ("kdv", "Satış KDV oranı", "%", "VIDEO", YZD, None, 0.10, None, "“Yüzde 1 giriyor, yüzde 10 çıkıyor.”"),
    ("paket", "Online platform satışlarının ciro payı", "%", "VARSAYIM", YZD, None, 0.25, None,
     "Videoda yok. Platform panelinizdeki aylık satış ÷ toplam ciro."),
    "HAMMADDE (videoda sayılmıyor: tabağın “görünen” maliyeti)",
    ("gida", "Tabak başına hammadde (KDV hariç)", "TL", "VARSAYIM", TL0, 140, 130, 125,
     "Net hesabın yaklaşık %32'si. Sektör rehberleri %28-35 aralığını veriyor. Reçete maliyetinizle değiştirin."),
    ("gidakdv", "Hammadde alış KDV oranı", "%", "VIDEO", YZD, None, 0.01, None,
     "“Yüzde 1 giriyor, yüzde 10 çıkıyor.”"),
    "PERSONEL VE SSK",
    ("kisi", "Personel sayısı", "kişi", "VIDEO", SAYI, None, 20, None, "“Bizde 20 tane var.”"),
    ("ucret", "Personel gideri (“50-55 bin”)", "TL", "VIDEO", TL0, 55000, 52500, 50000,
     "“50-55 bin civarı gideri.” Baz değer aralığın ortası, senaryolar aralığın uçlarıdır."),
    ("ssk", "SSK primi (kişi başı, aylık)", "TL", "VIDEO", TL0, None, 15300, None,
     "“SSK bizim 12 liraydı, şu anda 15 bin 300.” Asgari ücret üzerinden toplam primle uyumlu (bkz. Kaynaklar)."),
    "KİRA VE STOPAJ",
    ("kira", "Ev sahibine ödenen net kira", "TL/ay", "VARSAYIM", TL0, None, 150000, None,
     "Tutar videoda yok. Ocak 2026'da Alanya'da 201 m² restoran ilanı 100.000 TL; artış ve büyüklük payı eklendi."),
    ("stopaj", "Kira stopajı (brüt kira üzerinden)", "%", "VERİ", YZD, None, 0.20, None,
     "GVK md. 94. Brüt = net ÷ (1 − %20). Ev sahibi şirketse stopaj yerine %20 KDV'li fatura olur."),
    "ENERJİ VE SU",
    ("dolap", "Soğutucu dolap sayısı", "adet", "VIDEO", SAYI, None, 8, None, "“Sekiz dolap var işte.” Soğuk hava dahil."),
    ("dolapkwh", "Dolap başına tüketim", "kWh/gün", "VARSAYIM", SAYI, None, 15, None,
     "Soğuk hava deposu dahil ortalama. Sayaçtan ya da etiketten doğrulayın."),
    ("klima", "48.000 BTU klima sayısı", "adet", "VIDEO", SAYI, None, 3, None,
     "“Üç tane 48'lik klima var.” Yaz kış çalıştığını söylüyor."),
    ("klimakw", "Klima gücü", "kW", "VERİ", '0.0', None, 5.0, None,
     "48.000 BTU salon tipi klimaların katalog değeri 4,5-5,4 kW."),
    ("klimasaat", "Klima çalışma süresi", "saat/gün", "VARSAYIM", SAYI, None, 12, None, "Açılış-kapanış süresi."),
    ("klimayuk", "Klima ortalama yükü", "%", "VARSAYIM", YZD, None, 0.60, None, "Kompresör sürekli tam güçte çalışmaz."),
    ("digerkwh", "Diğer elektrik (fırın, davlumbaz, aydınlatma)", "kWh/gün", "VARSAYIM", SAYI, None, 60, None,
     "Videoda yok."),
    ("ptf", "Elektrik piyasa fiyatı (PTF)", "TL/kWh", "VERİ", ORAN3, 3.50, 2.9521, None,
     "Kasım 2026 ortalaması 295,21 kuruş/kWh. Kötümser değer varsayımdır."),
    ("yekdem", "YEKDEM bedeli", "TL/kWh", "VERİ", ORAN3, None, 0.48886, None, "Kasım 2026: 48,886 kuruş/kWh."),
    ("kbk", "SKTT katsayısı (ticarethane)", "çarpan", "VERİ", '0.0000', None, 1.0938, None,
     "Yılda 15.000 kWh üstü tüketen ticarethane, ulusal tarife yerine son kaynak tarifesinden (SKTT) öder."),
    ("dagitim", "Dağıtım bedeli", "TL/kWh", "VERİ", TL2, None, 2.48, None, "Nisan 2026 ticarethane AG tarifesi."),
    ("btv", "Elektrik tüketim vergisi", "%", "VERİ", YZD, None, 0.05, None, "Enerji bedeli üzerinden."),
    ("gaz", "Doğal gaz / LPG / odun (KDV hariç)", "TL/ay", "VARSAYIM", TL0, None, 45000, None,
     "Videoda yok. Fırın ve döner ocağı için varsayıldı; son 12 faturanızın ortalamasını yazın."),
    ("sum3", "Su tüketimi", "m³/ay", "VARSAYIM", SAYI, None, 150, None, "Müşteri başına yaklaşık 17 litre."),
    ("sufiyat", "Su ve atık su birim fiyatı", "TL/m³", "VERİ", TL2, None, 119.66, None,
     "ASAT 2026, Alanya konut tarifesinin en üst kademesi. İşyeri üst kademesi bulunamadı; faturadan teyit edin."),
    "DİĞER VİDEO KALEMLERİ (KDV hariç kabul edildi)",
    ("reklam", "Reklam ve sosyal medya", "TL/ay", "VARSAYIM", TL0, None, 30000, None, "Videoda tutar yok."),
    ("muhasebe", "Muhasebe", "TL/ay", "VARSAYIM", TL0, None, 15000, None,
     "Tutar yok: “kardeşimize fazla para vermiyoruz.” 20 kişilik bordro dahil varsayıldı."),
    ("komisyon", "Online platform komisyonu (KDV hariç)", "%", "VIDEO", YZD, None, 0.14, None,
     "“Yüzde 14… yüzde 2,8'ini devlet alıyor, toplam yüzde 16,8.” KDV'si indirilebildiği için gidere %14 yazıldı."),
    ("amort", "Amortisman / yıllık yenileme", "TL/yıl", "VIDEO", TL0, None, 1000000, None,
     "“Yıllık 1 milyon gideri var; bir yıl sandalye, bir yıl masa.” Nakit yenileme harcaması olarak işlendi."),
    ("kiyafet", "Personel kılık kıyafet", "TL", "VIDEO", TL0, None, 150000, None, "“Personel kılık kıyafet 150 bin.”"),
    ("kiyafetay", "Kıyafet tutarı kaç aylık?", "ay", "VARSAYIM", SAYI, None, 12, None,
     "Videoda dönem söylenmiyor. Yıllık sayıldı (kişi başı 7.500 TL/yıl). Aylıksa 1 yazın."),
    ("temizlik", "Temizlik malzemesi", "TL/ay", "VARSAYIM", TL0, None, 20000, None, "Videoda tutar yok."),
    "VİDEODA OLMAYAN GİDERLER",
    ("kart", "Kart / yemek kartı komisyonu (salon satışları)", "%", "VARSAYIM", YZD, None, 0.025, None,
     "Karışık ortalama. Yemek kartında yasal üst sınır %6 (Ağustos 2026)."),
    ("ambalaj", "Paket sipariş başına ambalaj", "TL", "VARSAYIM", TL0, None, 12, None, "Kap, poşet, çatal-bıçak."),
    ("kidem", "Kıdem tazminatı karşılığı", "% brüt", "VARSAYIM", '0.00%', None, "=1/12", None,
     "Her yıl için 30 günlük brüt ücret. Videoda sayılmayan gerçek bir yükümlülük."),
    ("asgari", "Brüt asgari ücret 2027", "TL", "VERİ", TL0, None, 42966, None,
     "Net 36.521,10 TL. Kıdem karşılığı ve SSK sağlaması bu tutardan hesaplanır."),
    "VERGİ VE PROJEKSİYON",
    ("gkdv", "Genel gider KDV oranı", "%", "VERİ", YZD, None, 0.20, None,
     "Enerji, reklam, muhasebe, platform, demirbaş, temizlik, ambalaj."),
    ("ikdv", "Su ve giyim KDV oranı", "%", "VARSAYIM", YZD, None, 0.10, None, "Faturadan teyit edin."),
    ("kv", "Kurumlar vergisi oranı", "%", "VARSAYIM", YZD, None, 0.25, None,
     "İşletmenin şirket olduğu varsayıldı. Şahıs işletmesinde gelir vergisi dilimleri geçerlidir."),
    ("enf", "2027 yıl sonu enflasyon beklentisi", "%", "VERİ", YZD, None, 0.2411, None,
     "TCMB Piyasa Katılımcıları Anketi, Aralık 2026."),
    ("yansit", "Enflasyonun menü fiyatına yansıtılması", "%", "VARSAYIM", YZD, 0.50, 0.75, 1.00,
     "%100 = menü fiyatı enflasyon kadar artar."),
    ("arazam", "Temmuz ücret ara zammı", "%", "VARSAYIM", YZD, None, 0.0, None,
     "0 = yıl içinde zam yok. Ücret ve SSK birlikte artar."),
    ("acilis", "Yıl başı kasa / banka", "TL", "VARSAYIM", TL0, None, 500000, None, "Nakit akışının başlangıcı."),
    ("hedef", "Hedef vergi öncesi kâr marjı", "%", "VARSAYIM", YZD, None, 0.15, None,
     "Net ciroya göre. Fiyat_Basabas sayfasındaki hedef fiyat bunu kullanır."),
]
r = HB + 1
f_tur = {"VIDEO": F(bold=True, align="center", font_color="#FFFFFF", bg_color="#257DE0", **KEN),
         "VERİ": F(align="center", bg_color=ACIK, **KEN),
         "VARSAYIM": F(align="center", bg_color="#FCE4D6", **KEN)}
for g in GIRDILER:
    if isinstance(g, str):
        for c in range(8):
            VR.write_blank(r, c, None, f_mb)
        VR.write(r, 0, g, f_mb)
        r += 1
        continue
    k, ad, birim, tur, fmt, kotu, baz, iyi, acik = g
    x = r + 1
    V[k] = x
    VR.write(r, 0, ad, f_m)
    VR.write(r, 1, birim, F(align="center", **KEN))
    VR.write(r, 2, "VİDEO" if tur == "VIDEO" else tur, f_tur[tur])
    VR.write_formula(r, 3, f"=INDEX($E{x}:$G{x},MATCH($D$5,$E${HB + 1}:$G${HB + 1},0))", hucre(fmt, bold=True))
    for c, v in ((4, kotu), (5, baz), (6, iyi)):
        if v is None:
            VR.write_formula(r, c, f"=$F{x}", hucre(fmt))
        elif isinstance(v, str):
            VR.write_formula(r, c, v, girdi(fmt))
        else:
            VR.write_number(r, c, v, girdi(fmt))
    VR.write(r, 7, acik, f_mw)
    if len(acik) > 88:
        VR.set_row(r, 26)
    r += 1
VR.freeze_panes(HB + 1, 1)
VR.repeat_rows(HB)


def v(k, kol="D", mutlak=True):
    """Varsayım hücresine başvuru. Aylik_Model ile sütun harfleri (D-G) aynıdır."""
    return f"Varsayimlar!{'$' if mutlak else ''}{kol}${V[k]}"


# ================================================================== AYLIK MODEL
AM.write(0, 0, "Aylık maliyet ve kârlılık modeli", f_baslik)
AM.write(1, 0, "TL, aksi belirtilmedikçe KDV hariç. Dört sütun aynı formülleri kullanır; yalnızca varsayım sütunu değişir.",
         f_alt)
for c, t in enumerate(["Kalem", "Birim", "Tür", "AKTİF", "Kötümser", "Baz", "İyimser", "Aktif: net ciro %",
                       "Aktif: tabak başına TL", "Nasıl hesaplandı"]):
    AM.write(3, c, t, f_hs if c in (0, 9) else f_h)
AM.set_row(3, 30)
M: dict[str, int] = {}
yorum_kisi = f'{S["yorum"]}="Kişi başı aylık"'
ek = f'({S["ek"]}="Evet")'
# (anahtar, ad, birim, tür, formül, açıklama, biçim, vurgulu)   {x} -> varsayım, [x] -> bu sayfadaki satır
SATIR = [
    "CİRO",
    ("tabak", "Aylık müşteri (tabak)", "kişi", "", "{musteri}*{gun}", "Günlük müşteri × çalışma günü", SAYI, 0),
    ("brut", "Ciro (KDV dahil)", "TL", "", "[tabak]*{fis}", "Müşteri × kişi başı hesap", TL0, 0),
    ("hkdv", "Hesaplanan KDV", "TL", "", "[brut]-[brut]/(1+{kdv})", "Müşteriden tahsil edilen %10 KDV", TL0, 0),
    ("net", "Net ciro", "TL", "", "[brut]-[hkdv]", "İşletmenin gerçek geliri", TL0, 1),
    ("pbrut", "  Online platform satışları (KDV dahil)", "TL", "", "[brut]*{paket}", "Ciro × platform payı", TL0, 0),
    "HAMMADDE (görünen maliyet)",
    ("gida", "Hammadde", "TL", "Değişken", "[tabak]*{gida}", "Müşteri × tabak başına hammadde", TL0, 1),
    "VİDEODAKİ 13 KALEM (görünmeyen maliyet)",
    ("v1", "1. Kira", "TL", "Sabit", "{kira}", "Ev sahibine ödenen net kira", TL0, 0),
    ("v2", "2. Stopaj", "TL", "Sabit", "{kira}/(1-{stopaj})*{stopaj}", "Brüt kira × %20; kiracı öder", TL0, 0),
    ("v3", "3. Personel", "TL", "Sabit", f"IF({yorum_kisi},{{kisi}}*{{ucret}},{{ucret}}*{{gun}})",
     "Seçime göre: kişi × aylık ücret ya da günlük toplam × gün", TL0, 0),
    ("v4", "4. SSK", "TL", "Sabit", f'IF({S["sskdahil"]}="Evet",0,{{kisi}}*{{ssk}})', "Personel × kişi başı prim", TL0, 0),
    ("v5", "5. Vergi (KDV farkı)", "TL", "Geçiş", "0",
     "Net ciro KDV'siz olduğu için gidere eklenmez. Ödenecek tutar aşağıda, KDV bölümünde.", TL0, 0),
    ("v6", "6. Enerji: elektrik", "TL", "Sabit", "[kwh]*[kwhtl]", "kWh × SKTT birim fiyatı (altta)", TL0, 0),
    ("v6b", "6. Enerji: gaz / yakıt", "TL", "Sabit", "{gaz}", "Aylık varsayım", TL0, 0),
    ("v7", "7. Su", "TL", "Sabit", "{sum3}*{sufiyat}", "m³ × birim fiyat", TL0, 0),
    ("v8", "8. Reklam ve sosyal medya", "TL", "Sabit", "{reklam}", "Aylık varsayım", TL0, 0),
    ("v9", "9. Muhasebe", "TL", "Sabit", "{muhasebe}", "Aylık varsayım", TL0, 0),
    ("v10", "10. Online platform", "TL", "Değişken", "[pbrut]*{komisyon}", "Platform satışı × %14 (KDV hariç)", TL0, 0),
    ("v11", "11. Amortisman / yenileme", "TL", "Sabit", "{amort}/12", "Yıllık 1 milyon ÷ 12", TL0, 0),
    ("v12", "12. Personel kılık kıyafet", "TL", "Sabit", "{kiyafet}/{kiyafetay}", "150 bin ÷ dönem (ay)", TL0, 0),
    ("v13", "13. Temizlik malzemesi", "TL", "Sabit", "{temizlik}", "Aylık varsayım", TL0, 0),
    ("vt", "13 kalem toplamı", "TL", "", "SUM([v1]:[v13])", "", TL0, 1),
    "VİDEODA OLMAYAN GİDERLER",
    ("e1", "Kart / yemek kartı komisyonu", "TL", "Değişken", f"([brut]-[pbrut])*{{kart}}*{ek}", "Salon satışı × oran", TL0, 0),
    ("e2", "Paket ambalajı", "TL", "Değişken", f"[tabak]*{{paket}}*{{ambalaj}}*{ek}", "Paket sipariş × birim maliyet", TL0, 0),
    ("e3", "Kıdem tazminatı karşılığı", "TL", "Sabit", f"{{kisi}}*{{asgari}}*{{kidem}}*{ek}",
     "Personel × brüt asgari ücret ÷ 12", TL0, 0),
    ("et", "Ek giderler toplamı", "TL", "", "SUM([e1]:[e3])", "", TL0, 1),
    "SONUÇ",
    ("top", "TOPLAM GİDER", "TL", "", "[gida]+[vt]+[et]", "", TL0, 1),
    ("vok", "Vergi öncesi kâr / (zarar)", "TL", "", "[net]-[top]", "", TL0, 1),
    ("kv", "Kurumlar vergisi", "TL", "", "MAX(0,[vok])*{kv}", "Yalnızca kâr varsa", TL0, 0),
    ("nk", "NET KÂR / (ZARAR)", "TL", "", "[vok]-[kv]", "", TL0, 1),
    "TABAK BAŞINA",
    ("t1", "Satış fiyatı (KDV dahil)", "TL", "", "{fis}", "", TL2, 0),
    ("t2", "Net satış (KDV hariç)", "TL", "", "[net]/[tabak]", "", TL2, 0),
    ("t3", "Toplam maliyet", "TL", "", "[top]/[tabak]", "", TL2, 1),
    ("t4", "  görünen: hammadde", "TL", "", "[gida]/[tabak]", "", TL2, 0),
    ("t5", "  görünmeyen: diğer tüm giderler", "TL", "", "([vt]+[et])/[tabak]", "", TL2, 0),
    ("t6", "Net kâr / (zarar)", "TL", "", "[nk]/[tabak]", "", TL2, 1),
    "BAŞABAŞ VE ORANLAR",
    ("deg", "Değişken giderler", "TL", "", "[gida]+[v10]+[e1]+[e2]", "Müşteri sayısıyla artan giderler", TL0, 0),
    ("sab", "Sabit giderler", "TL", "", "[top]-[deg]", "Kapı açıkken müşteri gelmese de ödenen", TL0, 0),
    ("katki", "Tabak başına katkı payı", "TL", "", "([net]-[deg])/[tabak]", "Sabit gideri karşılamak için kalan", TL2, 0),
    ("bb", "Başabaş müşteri (günlük)", "kişi/gün", "", "IF([katki]>0,[sab]/[katki]/{gun},0)", "Sabit gider ÷ katkı ÷ gün", '#,##0.0', 1),
    ("o1", "Hammadde ÷ net ciro", "%", "", "[gida]/[net]", "Sektör rehberi: %28-35", YZD, 0),
    ("o2", "Personel + SSK ÷ net ciro", "%", "", "([v3]+[v4])/[net]", "Sektör rehberi: %25-30", YZD, 0),
    ("o3", "Hammadde + personel (prime cost) ÷ net ciro", "%", "", "[o1]+[o2]", "Sektör rehberi: %60-65'i aşmamalı", YZD, 0),
    ("o4", "Kira + stopaj ÷ net ciro", "%", "", "([v1]+[v2])/[net]", "Sektör rehberi: %10-15'i aşmamalı", YZD, 0),
    ("o5", "Vergi öncesi kâr marjı", "%", "", "[vok]/[net]", "", YZD, 1),
    "KDV (5. kalem: “yüzde 1 giriyor, yüzde 10 çıkıyor”)",
    ("k1", "Hesaplanan KDV (satış)", "TL", "", "[hkdv]", "Müşteriden tahsil edilen", TL0, 0),
    ("k2", "İndirilecek KDV: hammadde", "TL", "", "[gida]*{gidakdv}", "Hammadde × %1", TL0, 0),
    ("k3", "İndirilecek KDV: diğer giderler", "TL", "",
     "([v6]+[v6b]+[v8]+[v9]+[v10]+[v11]+[v13]+[e2])*{gkdv}+([v7]+[v12])*{ikdv}",
     "Kira (stopajlı), personel, SSK, kart komisyonu ve kıdemde KDV yok", TL0, 0),
    ("k4", "Ödenecek KDV", "TL", "", "MAX(0,[k1]-[k2]-[k3])", "Ertesi ay vergi dairesine yatırılır", TL0, 1),
    ("k5", "Ödenecek KDV ÷ KDV dahil ciro", "%", "", "[k4]/[brut]", "", YZD, 0),
    "ELEKTRİK HESABI",
    ("kwh", "Aylık elektrik tüketimi", "kWh", "", "({dolap}*{dolapkwh}+{klima}*{klimakw}*{klimasaat}*{klimayuk}+{digerkwh})*{gun}",
     "(8 dolap + 3 klima + diğer) × gün", SAYI, 0),
    ("kwhtl", "SKTT birim fiyatı (KDV hariç)", "TL/kWh", "", "({ptf}+{yekdem})*{kbk}*(1+{btv})+{dagitim}",
     "(PTF + YEKDEM) × katsayı × (1 + vergi) + dağıtım", TL2, 0),
]
import re  # noqa: E402

r = 4
for s in SATIR:
    if not isinstance(s, str):
        M[s[0]] = r + 1
    r += 1


def coz(f, kol, sutun_mutlak=False):
    d = "$" if sutun_mutlak else ""
    f = re.sub(r"\{(\w+)\}", lambda m: f"Varsayimlar!{d}{kol}${V[m[1]]}", f)
    return re.sub(r"\[(\w+)\]", lambda m: f"{kol}{M[m[1]]}", f)


r = 4
TL_KALEM = {s[0] for s in SATIR if not isinstance(s, str) and s[2] == "TL"}
for s in SATIR:
    if isinstance(s, str):
        for c in range(10):
            AM.write_blank(r, c, None, f_mb)
        AM.write(r, 0, s, f_mb)
        r += 1
        continue
    k, ad, birim, tur, f, acik, fmt, vurgu = s
    st = dict(bold=True, bg_color=GRI) if vurgu else {}
    AM.write(r, 0, ad, F(**KEN, **st))
    AM.write(r, 1, birim, F(align="center", **KEN, **st))
    AM.write(r, 2, tur, F(align="center", font_color=IKINCIL, **KEN, **st))
    saf = bool(re.fullmatch(r"\{\w+\}", f))
    for kol, c in zip("DEFG", range(3, 7)):
        AM.write_formula(r, c, "=" + coz(f, kol), hucre(fmt, YESIL if saf else "#000000", **st))
    x = r + 1
    if k in TL_KALEM and k not in {"t1", "t2", "t3", "t4", "t5", "t6", "katki"}:
        AM.write_formula(r, 7, f"=D{x}/D${M['net']}", hucre(YZD, **st))
        AM.write_formula(r, 8, f"=D{x}/D${M['tabak']}", hucre(TL2, **st))
    else:
        AM.write_blank(r, 7, None, F(**KEN, **st))
        AM.write_blank(r, 8, None, F(**KEN, **st))
    AM.write(r, 9, acik, F(text_wrap=True, indent=1, font_color="#404040", **KEN, **st))
    r += 1
AM.freeze_panes(4, 1)
AM.repeat_rows(3)
kirmizi = F(font_color="#C00000")
for k in ("vok", "nk", "t6", "o5"):
    AM.conditional_format(M[k] - 1, 3, M[k] - 1, 8, {"type": "cell", "criteria": "<", "value": 0, "format": kirmizi})


def m(k, kol="D"):
    return f"Aylik_Model!${kol}${M[k]}"


# ================================================================== VIDEO GİDERLERİ
VD.write(0, 1, "Videodaki 13 kalem ve modeldeki karşılığı", f_baslik)
VD.write_url(1, 1, TWEET, F(font_color="#0563C1", underline=1), "ZAM Haber, X, 01.01.2027: “Bir tabağın görünmeyen maliyeti!!” (2 dk 59 sn)")
VD.write(2, 1, "İfadeler videonun sesinden yazıya döküldü, okunurluk için hafifçe düzeltildi. Tutarı söylenmeyen kalemler "
               "Varsayimlar sayfasındaki değerlerle hesaplanır.", f_alt)
for c, t in enumerate(["No", "Kalem", "Videoda ne deniyor?", "Süre", "Videoda tutar var mı?", "Aylık gider (TL)",
                       "Tabak başına (TL)", "Net ciro %", "Modelde nasıl işlendi / dikkat"]):
    VD.write(4, c, t, f_h)
VD.set_row(4, 30)
VIDEO = [
    (1, "Kira", "“Birinci giderimiz kira gideri.”", "0:08", "Hayır", "v1", "Tutar söylenmiyor. Net kira varsayımı."),
    (2, "Stopaj", "“İkinci stopaj.”", "0:11", "Hayır", "v2", "Kiradan hesaplanır: net kira ÷ 0,80 × %20."),
    (3, "Personel", "“Bizde 20 tane var. Aylık ortalama… günlük ortalama 50-55 bin civarı gideri.”", "0:14", "Evet", "v3",
     "Ses “günlük”, tweet metni “kişi başı aylık” diyor. Baz: kişi başı aylık. Ozet sayfasında üç okuma yan yana."),
    (4, "SSK", "“SSK bizim 12 liraydı, şu anda 15 bin 300'e oluyor. Hizmet gideri olunca biraz daha pahalı oluyormuş.”",
     "0:26", "Evet", "v4", "Kişi başı aylık toplam prim. 2026'da yaklaşık 12 bin, 2027'de 15,3 bin: asgari ücret primiyle uyumlu."),
    (5, "Vergi", "“Yüzde 1 giriyor, yüzde 10 çıkıyor.”", "0:54", "Oran", "v5",
     "KDV müşteriden tahsil edilir, bu yüzden gider değil nakit yüküdür. Tutar: Aylik_Model, Ödenecek KDV satırı."),
    (6, "Enerji", "“8 tane dolap var… Klima, üç tane 48'lik klima var burada… Yaz kış bir enerji giderimiz var.”", "1:19", "Adet",
     "v6+v6b", "Cihaz adetleri videodan, tüketim ve birim fiyat varsayım/veriden. Gaz ayrıca varsayıldı."),
    (7, "Su", "“Su, Alanya'da şeyle yarışıyor şu anda… elektrikle.”", "2:06", "Hayır", "v7", "Tutar söylenmiyor. m³ varsayım, fiyat ASAT 2026."),
    (8, "Reklam, sosyal medya", "“Artık sosyal medyasız olmuyor.”", "2:15", "Hayır", "v8", "Aylık varsayım."),
    (9, "Muhasebe", "“Kardeşimize fazla para vermiyoruz. En çok onlar hak ediyor aslında.”", "2:26", "Hayır", "v9", "Aylık varsayım."),
    (10, "Online platform", "“Canımızı alıyorlar. Yüzde 14… yüzde 2,8'ini devlet alıyor. Toplam yüzde 16,8 sattığımızdan alıyorlar.”",
     "2:30", "Oran", "v10", "%14 komisyon videodan, platformun ciro payı varsayım. Tweet metninde bu oran yok."),
    (11, "Amortisman", "“Yıllık 1 milyon gideri var, net. Bir yıl bu sandalye, bir yıl masa.”", "2:45", "Evet", "v11",
     "Yıllık yenileme harcaması ÷ 12."),
    (12, "Personel kılık kıyafet", "“Personel kılık kıyafet 150 bin.”", "2:52", "Evet", "v12", "Dönem söylenmiyor; yıllık sayıldı."),
    (13, "Temizlik malzemesi", "“Temizlik malzemesi. Hepsi bu kadar.”", "2:54", "Hayır", "v13", "Aylık varsayım."),
]
orta = F(align="center", **KEN)
f_var = {"Evet": F(align="center", bold=True, font_color="#FFFFFF", bg_color="#257DE0", **KEN),
         "Oran": F(align="center", bold=True, font_color="#FFFFFF", bg_color="#257DE0", **KEN),
         "Adet": F(align="center", bg_color=ACIK, **KEN), "Hayır": F(align="center", bg_color="#FCE4D6", **KEN)}
for i, (no, ad, soz, sure, var, kk, dikkat) in enumerate(VIDEO):
    r = 5 + i
    x = r + 1
    VD.set_row(r, 38 if len(soz) > 95 or len(dikkat) > 100 else 27)
    VD.write(r, 0, no, orta)
    VD.write(r, 1, ad, F(bold=True, **KEN))
    VD.write(r, 2, soz, f_mw)
    VD.write(r, 3, sure, orta)
    VD.write(r, 4, var, f_var[var])
    VD.write_formula(r, 5, "=" + "+".join(m(q) for q in kk.split("+")), hucre(TL0, YESIL))
    VD.write_formula(r, 6, f"=F{x}/{m('tabak')}", hucre(TL2))
    VD.write_formula(r, 7, f"=F{x}/{m('net')}", hucre(YZD))
    VD.write(r, 8, dikkat, f_mw)
r = 18
tf = dict(bold=True, bg_color=GRI)
VD.write(r, 0, "", F(**KEN, **tf))
VD.write(r, 1, "13 kalem toplamı", F(**KEN, **tf))
for c in (2, 3, 4, 8):
    VD.write(r, c, "", F(**KEN, **tf))
VD.write_formula(r, 5, "=SUM(F6:F18)", hucre(TL0, **tf))
VD.write_formula(r, 6, "=SUM(G6:G18)", hucre(TL2, **tf))
VD.write_formula(r, 7, "=SUM(H6:H18)", hucre(YZD, **tf))
VD.write(20, 1, "Videoda eksik: hammadde", F(bold=True, valign="top"))
VD.merge_range(20, 2, 20, 8, "Listede et, sebze ve ekmek gibi hammadde yok; sahibi “görünmeyen” giderleri sayıyor. Model tabak maliyetine hammaddeyi, "
               "kart komisyonunu, ambalajı ve kıdem karşılığını ayrıca ekler.", f_not)
VD.set_row(20, 28)
VD.freeze_panes(5, 2)

# ================================================================== FİYAT VE BAŞABAŞ
FB.write(0, 0, "Fiyatlama ve başabaş analizi", f_baslik)
FB.write(1, 0, "Aktif senaryoya göre. Tablolardaki çarpanlar (sarı hücreler) değiştirilebilir.", f_alt)
bolum(FB, 3, 7, "BAŞABAŞ NOKTASI")
B: dict[str, str] = {}
fb = [
    ("sab", "Aylık sabit gider", f"={m('sab')}", TL0, YESIL),
    ("bir", "Tabak başına sabit tutarlı değişken (hammadde + ambalaj)", f"=({m('gida')}+{m('e2')})/{m('tabak')}", TL2, "#000000"),
    ("or", "Fiyata bağlı değişken (platform + kart), hesabın %'si", f"=({m('v10')}+{m('e1')})/{m('brut')}", YZD, "#000000"),
    ("kat", "Tabak başına katkı payı", f"={v('fis')}/(1+{v('kdv')})-{{bir}}-{v('fis')}*{{or}}", TL2, "#000000"),
    ("bbg", "Başabaş müşteri (günlük)", "=IF({kat}>0,{sab}/{kat}/" + v("gun") + ",0)", '#,##0.0', "#000000"),
    ("mev", "Modeldeki günlük müşteri", f"={v('musteri')}", SAYI, YESIL),
    ("guv", "Güvenlik payı (müşteri ne kadar düşerse kâr sıfırlanır)", "=1-{bbg}/{mev}", YZD, "#000000"),
    ("bbf", "Mevcut müşteriyle başabaş hesap (KDV dahil)",
     f"=({{bir}}+{{sab}}/{m('tabak')})/(1/(1+{v('kdv')})-{{or}})", TL2, "#000000"),
    ("hdf", "Hedef kâr marjı için gereken hesap (KDV dahil)",
     f"=({{bir}}+{{sab}}/{m('tabak')})/((1-{v('hedef')})/(1+{v('kdv')})-{{or}})", TL2, "#000000"),
    ("zam", "Hedef için gereken fiyat değişimi", f"={{hdf}}/{v('fis')}-1", YZD, "#000000"),
]
for i, (k, ad, f, fmt, renk) in enumerate(fb):
    B[k] = f"$B${5 + i}"
for i, (k, ad, f, fmt, renk) in enumerate(fb):
    kalin = dict(bold=True, bg_color=GRI) if k in ("bbg", "bbf", "hdf") else {}
    FB.write(4 + i, 0, ad, F(text_wrap=True, **KEN, **kalin))
    FB.write_formula(4 + i, 1, f.format(**B) if "{" in f else f, hucre(fmt, renk, **kalin))
    if len(ad) > 46:
        FB.set_row(4 + i, 26)

r0 = 16
bolum(FB, r0, 7, "AYLIK VERGİ ÖNCESİ KÂR: HESAP TUTARI × GÜNLÜK MÜŞTERİ (TL)")
FB.write(r0 + 1, 0, "Günlük müşteri çarpanı →", f_mb)
FB.write(r0 + 1, 1, "", f_mb)
for j, c in enumerate([0.6, 0.8, 0.9, 1.0, 1.2, 1.4]):
    FB.write_number(r0 + 1, 2 + j, c, girdi('0%'))
FB.write(r0 + 2, 0, "Kişi başı hesap (KDV dahil) ↓  |  müşteri →", f_hs)
FB.write(r0 + 2, 1, "çarpan", f_h)
hb = F(num_format=TL0, bold=True, font_color="white", bg_color=LACI, align="center", border=1, border_color="#BFBFBF")
for j in range(6):
    kol = "CDEFGH"[j]
    FB.write_formula(r0 + 2, 2 + j, f"=ROUND({v('musteri')}*{kol}${r0 + 2},0)", hb)
for i, c in enumerate([0.8, 0.9, 1.0, 1.1, 1.2, 1.3]):
    rr = r0 + 3 + i
    FB.write_formula(rr, 0, f"={v('fis')}*$B{rr + 1}", hucre(TL0, bold=True, align="left"))
    FB.write_number(rr, 1, c, girdi('0%'))
    for j in range(6):
        kol = "CDEFGH"[j]
        FB.write_formula(rr, 2 + j, f"={kol}${r0 + 3}*{v('gun')}*($A{rr + 1}/(1+{v('kdv')})-{B['bir']}-$A{rr + 1}*{B['or']})-{B['sab']}",
                         hucre(TL0))
zarar = F(bg_color="#FBE3DC", font_color="#9C2A10")
FB.conditional_format(r0 + 3, 2, r0 + 8, 7, {"type": "cell", "criteria": "<", "value": 0, "format": zarar})
FB.write(r0 + 9, 0, "Parantez içi ve renkli hücreler zarar demektir. %100 × %100 kesişimi aktif senaryodur.", f_alt)

r1 = r0 + 12
bolum(FB, r1, 7, "GEREKEN HESAP TUTARI: GÜNLÜK MÜŞTERİ × HEDEF KÂR MARJI (TL, KDV dahil)")
FB.write(r1 + 1, 0, "Günlük müşteri ↓  |  vergi öncesi kâr marjı →", f_hs)
FB.write(r1 + 1, 1, "çarpan", f_h)
for j, c in enumerate([0, 0.05, 0.10, 0.15, 0.20, 0.25]):
    FB.write_number(r1 + 1, 2 + j, c, girdi('0%'))
for i, c in enumerate([0.6, 0.8, 0.9, 1.0, 1.2, 1.4]):
    rr = r1 + 2 + i
    FB.write_formula(rr, 0, f"=ROUND({v('musteri')}*$B{rr + 1},0)", hucre(SAYI, bold=True, align="left"))
    FB.write_number(rr, 1, c, girdi('0%'))
    for j in range(6):
        kol = "CDEFGH"[j]
        FB.write_formula(rr, 2 + j, f"=({B['bir']}+{B['sab']}/($A{rr + 1}*{v('gun')}))/((1-{kol}${r1 + 2})/(1+{v('kdv')})-{B['or']})",
                         hucre(TL0))
FB.write(r1 + 8, 0, "Örnek okuma: müşteri azaldıkça aynı sabit gider daha az tabağa bölünür, gereken fiyat yükselir.", f_alt)

# ================================================================== DUYARLILIK
DY.write(0, 0, "Kârı en çok ne değiştiriyor?", f_baslik)
DY.write(1, 0, "Her kalem tek başına değişirken aylık vergi öncesi kârdaki fark (TL). Aktif senaryo.", f_alt)
DY.write(2, 0, "Değişim oranı", f_mb)
DY.write_number(2, 1, 0.10, girdi('0%'))
for c, t in enumerate(["Kalem", "Aktif değer", "Azalırsa (TL/ay)", "Artarsa (TL/ay)", "Kârı sıfırlayan değişim", "Not"]):
    DY.write(4, c, t, f_hs if c in (0, 5) else f_h)
DY.set_row(4, 28)
suruc = [
    ("Kişi başı hesap (fiyat)", v("fis"), TL0, f"{m('net')}-{m('v10')}-{m('e1')}", "Müşteri sayısı sabit kalırsa"),
    ("Günlük müşteri", v("musteri"), SAYI, f"{m('net')}-{m('deg')}", "Katkı payı kadar etkiler"),
    ("Hammadde", m("gida"), TL0, f"-{m('gida')}", "Fire ve porsiyon kontrolü burada"),
    ("Personel gideri", m("v3"), TL0, f"-{m('v3')}", "SSK hariç"),
    ("SSK", m("v4"), TL0, f"-{m('v4')}", ""),
    ("Kira + stopaj", f"{m('v1')}+{m('v2')}", TL0, f"-({m('v1')}+{m('v2')})", ""),
    ("Online platform", m("v10"), TL0, f"-{m('v10')}", "Komisyon oranı ya da platform payı"),
    ("Enerji + su", f"{m('v6')}+{m('v6b')}+{m('v7')}", TL0, f"-({m('v6')}+{m('v6b')}+{m('v7')})", ""),
    ("Amortisman / yenileme", m("v11"), TL0, f"-{m('v11')}", ""),
]
for i, (ad, akt, fmt, tam, nt) in enumerate(suruc):
    r = 5 + i
    x = r + 1
    DY.write(r, 0, ad, F(bold=True, **KEN))
    DY.write_formula(r, 1, f"={akt}", hucre(fmt, YESIL))
    DY.write_formula(r, 2, f"=-$B$3*({tam})", hucre(TL0))
    DY.write_formula(r, 3, f"=$B$3*({tam})", hucre(TL0))
    DY.write_formula(r, 4, f'=IF(D{x}=0,"-",-{m("vok")}/(D{x}/$B$3))', F(num_format='+0.0%;-0.0%;0.0%', align="right", **KEN))
    DY.write(r, 5, nt, f_mw)
DY.write(15, 0, "“Kârı sıfırlayan değişim”: diğer her şey sabitken kârı sıfıra getiren yüzde değişim. Zarar durumunda kâra geçiş için gereken değişimdir.", f_alt)


def grafik_stili(ch, baslik, lejant=True):
    ch.set_title({"name": baslik, "overlay": False,
                  "name_font": {"name": "Arial", "size": 12, "bold": True, "color": MUREKKEP}})
    ch.set_legend({"position": "bottom", "font": {"name": "Arial", "size": 9, "color": IKINCIL}} if lejant else {"none": True})
    ch.set_chartarea({"border": {"none": True}, "fill": {"color": "#FFFFFF"}})
    ch.set_plotarea({"fill": {"color": "#FFFFFF"}})


eksen_font = {"name": "Arial", "size": 9, "color": IKINCIL}
ch = wb.add_chart({"type": "bar"})
for c, renk, ad in ((2, TURUNCU_S, "Azalırsa"), (3, MAVI_S, "Artarsa")):
    ch.add_series({"name": ad, "categories": ["Duyarlilik", 5, 0, 13, 0], "values": ["Duyarlilik", 5, c, 13, c],
                   "fill": {"color": renk}, "gap": 60, "overlap": 100})
grafik_stili(ch, "Kalem bazında kâr etkisi (TL/ay)")
ch.set_y_axis({"reverse": True, "label_position": "low", "num_font": eksen_font, "line": {"color": "#BFBFBF"},
               "major_tick_mark": "none"})
ch.set_x_axis({"num_format": '#,##0', "num_font": eksen_font, "major_gridlines": {"visible": True, "line": {"color": IZGARA, "width": 0.5}},
               "line": {"none": True}})
ch.set_size({"width": 860, "height": 400})
DY.insert_chart(17, 0, ch, {"description": "Kalemlerin yüzde 10 değişiminin aylık kâra etkisini gösteren çubuk grafik"})

# ================================================================== PROJEKSİYON
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
GUNLER = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
MEVSIM = [0.70, 0.70, 0.80, 0.95, 1.10, 1.20, 1.30, 1.35, 1.25, 1.10, 0.80, 0.75]
PR.write(0, 0, "2027 aylık gelir tablosu ve nakit akışı", f_baslik)
PR.write(1, 0, "Aktif senaryo. TL, KDV hariç. Mevsim katsayıları Alanya turizm sezonu için varsayımdır; ortalaması 1'e eşitlenir.", f_alt)
PR.write(3, 0, "Kalem", f_hs)
PR.write(3, 1, "2027 TOPLAM", f_h)
for j, a in enumerate(AYLAR):
    PR.write(3, 2 + j, a, f_h)
P: dict[str, int] = {}
K = lambda k, c: f"{c}${P[k]}"  # noqa: E731
psat = [
    "SÜRÜCÜLER",
    ("ay", "Ay no", None, SAYI, "", 0),
    ("gun", "Gün sayısı", None, SAYI, "T", 0),
    ("mev", "Mevsim katsayısı (girdi)", None, '0.00', "O", 0),
    ("enf", "Maliyet endeksi (Ocak = 1)", f"(1+{v('enf')})^(([ay]-1)/12)", ORAN3, "", 0),
    ("fen", "Menü fiyat endeksi (Ocak = 1)", f"(1+{v('enf')}*{v('yansit')})^(([ay]-1)/12)", ORAN3, "", 0),
    ("uen", "Ücret endeksi", f"IF([ay]>=7,1+{v('arazam')},1)", ORAN3, "", 0),
    ("mus", "Müşteri (tabak)", f"{v('musteri')}*({v('gun')}*12/SUM($C${{gun}}:$N${{gun}}))*[gun]*[mev]/AVERAGE($C${{mev}}:$N${{mev}})", SAYI, "T", 0),
    "GELİR TABLOSU",
    ("brut", "Ciro (KDV dahil)", f"[mus]*{v('fis')}*[fen]", TL0, "T", 0),
    ("net", "Net ciro", f"[brut]/(1+{v('kdv')})", TL0, "T", 1),
    ("gida", "Hammadde", f"[mus]*{v('gida')}*[enf]", TL0, "T", 0),
    ("pers", "Personel + SSK + kıdem", f"({m('v3')}+{m('v4')}+{m('e3')})*[uen]", TL0, "T", 0),
    ("kira", "Kira + stopaj", f"{m('v1')}+{m('v2')}", TL0, "T", 0),
    ("ener", "Enerji + su", f"({m('v6')}+{m('v6b')}+{m('v7')})*[enf]", TL0, "T", 0),
    ("plat", "Online platform + kart komisyonu", f"[brut]*({m('v10')}+{m('e1')})/{m('brut')}", TL0, "T", 0),
    ("amor", "Amortisman / yenileme", f"{m('v11')}*[enf]", TL0, "T", 0),
    ("dig", "Reklam, muhasebe, kıyafet, temizlik, ambalaj",
     f"(({m('v8')}+{m('v9')}+{m('v12')}+{m('v13')})+{m('e2')}*[mus]/{m('tabak')})*[enf]", TL0, "T", 0),
    ("top", "Toplam gider", "SUM([gida]:[dig])", TL0, "T", 1),
    ("vok", "Vergi öncesi kâr / (zarar)", "[net]-[top]", TL0, "T", 1),
    ("kum", "Birikimli vergi öncesi kâr", "SUM($C[vok#]:[vok])", TL0, "", 0),
    ("vrg", "Kurumlar vergisi (birikimli kâr üzerinden)", "#VERGI", TL0, "T", 0),
    ("nk", "Net kâr / (zarar)", "[vok]-[vrg]", TL0, "T", 1),
    "NAKİT AKIŞI",
    ("ac", "Dönem başı nakit", "#ACILIS", TL0, "", 0),
    ("fa", "Vergi öncesi kâr", "[vok]", TL0, "T", 0),
    ("kdk", "+ Nakde dönmeyen kıdem karşılığı", f"{m('e3')}*[uen]", TL0, "T", 0),
    ("kdt", "+ Bu ay tahsil edilen net KDV",
     f"[brut]-[net]-[gida]*{v('gidakdv')}-({m('k3')}-({m('v10')}+{m('e2')})*{v('gkdv')})*[enf]-({m('v10')}*[brut]/{m('brut')}+{m('e2')}*[mus]/{m('tabak')}*[enf])*{v('gkdv')}",
     TL0, "T", 0),
    ("kdo", "− Geçen ayın KDV ödemesi", "#KDV", TL0, "T", 0),
    ("gv", "− Geçici vergi (Mayıs, Ağustos, Kasım)", "#GECICI", TL0, "T", 0),
    ("kn", "Dönem sonu nakit", "SUM([ac]:[gv])", TL0, "", 1),
]
r = 4
for s in psat:
    if not isinstance(s, str):
        P[s[0]] = r + 1
    r += 1
KOL = "CDEFGHIJKLMN"
r = 4
for s in psat:
    if isinstance(s, str):
        for c in range(14):
            PR.write_blank(r, c, None, f_mb)
        PR.write(r, 0, s, f_mb)
        r += 1
        continue
    k, ad, f, fmt, tip, vurgu = s
    st = dict(bold=True, bg_color=GRI) if vurgu else {}
    PR.write(r, 0, ad, F(**KEN, **st))
    x = r + 1
    if tip == "T":
        PR.write_formula(r, 1, f"=SUM(C{x}:N{x})", hucre(fmt, bold=True, bg_color=GRI))
    elif tip == "O":
        PR.write_formula(r, 1, f"=AVERAGE(C{x}:N{x})", hucre(fmt, bold=True, bg_color=GRI))
    elif k == "kn":
        PR.write_formula(r, 1, f"=N{x}", hucre(fmt, bold=True, bg_color=GRI))
    else:
        PR.write_blank(r, 1, None, F(bg_color=GRI, **KEN))
    for j, c in enumerate(KOL):
        on = KOL[j - 1] if j else None
        if k == "ay":
            PR.write_number(r, 2 + j, j + 1, hucre(fmt))
            continue
        if k == "gun":
            PR.write_number(r, 2 + j, GUNLER[j], hucre(fmt))
            continue
        if k == "mev":
            PR.write_number(r, 2 + j, MEVSIM[j], girdi(fmt))
            continue
        if f == "#VERGI":
            g = f"=MAX(0,{c}{P['kum']})*{v('kv')}-" + (f"SUM($C{x}:{on}{x})" if on else "0")
        elif f == "#ACILIS":
            g = f"={v('acilis')}" if not on else f"={on}{P['kn']}"
        elif f == "#KDV":
            g = "=0" if not on else f"=-MAX(0,{on}{P['kdt']})"
        elif f == "#GECICI":
            g = (f"=IF(OR({c}{P['ay']}=5,{c}{P['ay']}=8,{c}{P['ay']}=11),-MAX(0,MAX(0,INDEX($C{P['kum']}:$N{P['kum']},MAX(1,{c}{P['ay']}-2)))*{v('kv')}+"
                 + (f"SUM($C{x}:{on}{x})" if on else "0") + "),0)")
        else:
            g = re.sub(r"\[(\w+)#\]", lambda q: str(P[q[1]]), f)
            g = "=" + re.sub(r"\[(\w+)\]", lambda q: f"{c}{P[q[1]]}", g)
            g = re.sub(r"\{(\w+)\}", lambda q: str(P[q[1]]), g)
        PR.write_formula(r, 2 + j, g, hucre(fmt, **st))
    if k in ("vok", "nk", "kn", "kum"):
        PR.conditional_format(r, 1, r, 13, {"type": "cell", "criteria": "<", "value": 0, "format": kirmizi})
    r += 1
son = r
PR.write(son, 0, "Ocak KDV ödemesi (Aralık 2026 dönemi) ve 4. dönem geçici vergi ile yıllık beyan farkı (2028'de ödenir) nakit akışında yoktur. "
                 "Maliyet endeksi kira ve ücrete uygulanmaz.", f_alt)
PR.freeze_panes(4, 2)
for idx, (k, ad, renk) in enumerate((("vok", "Aylık vergi öncesi kâr / zarar (TL)", MAVI_S), ("kn", "Ay sonu nakit (TL)", MAVI_S))):
    ch = wb.add_chart({"type": "column"})
    ch.add_series({"name": ad, "categories": ["Projeksiyon_2027", 3, 2, 3, 13],
                   "values": ["Projeksiyon_2027", P[k] - 1, 2, P[k] - 1, 13], "fill": {"color": renk}, "gap": 70,
                   "invert_if_negative": True, "invert_if_negative_color": TURUNCU_S})
    grafik_stili(ch, ad, lejant=False)
    ch.set_x_axis({"label_position": "low", "num_font": eksen_font, "line": {"color": "#BFBFBF"}, "major_tick_mark": "none"})
    ch.set_y_axis({"num_format": '#,##0', "num_font": eksen_font, "major_gridlines": {"visible": True, "line": {"color": IZGARA, "width": 0.5}},
                   "line": {"none": True}})
    ch.set_size({"width": 660, "height": 300})
    PR.insert_chart(son + 2, 0 if idx == 0 else 6, ch, {"description": ad})


def p(k, kol="B"):
    return f"Projeksiyon_2027!${kol}${P[k]}"


# ================================================================== ÖZET
OZ.write(0, 0, "Bir tabağın görünmeyen maliyeti: restoran maliyet modeli", f_baslik)
OZ.write_url(1, 0, TWEET, F(font_color="#0563C1", underline=1), "Kaynak video: ZAM Haber (X), 01.01.2027")
OZ.write_formula(2, 0, f'="Aktif senaryo: "&{S["senaryo"]}&"  ·  “50-55 bin”: "&{S["yorum"]}&"  ·  Değiştirmek için: Varsayimlar sayfası, D5:D8"', f_alt)
kutu = [("Kişi başı hesap (KDV dahil)", f"={m('t1')}", TL0), ("Tabak başına toplam maliyet", f"={m('t3')}", TL0),
        ("bunun görünmeyen kısmı (hammadde dışı)", f"={m('t5')}", TL0), ("Aylık toplam gider", f"={m('top')}", TL0),
        ("Aylık net kâr / (zarar)", f"={m('nk')}", TL0), ("Başabaş müşteri (günlük)", f"=ROUNDUP({m('bb')},0)", SAYI)]
f_ke = F(font_size=9, font_color=IKINCIL, bg_color=GRI, align="center", valign="vcenter", text_wrap=True, top=2, top_color=MAVI_S)
f_kd = lambda fmt: F(font_size=17, bold=True, font_color=MUREKKEP, bg_color=GRI, align="center", valign="vcenter", num_format=fmt)  # noqa: E731
kk = [0, 1, 2, 5, 6, 7]
OZ.set_row(4, 28)
OZ.set_row(5, 32)
for c, (e, f, fmt) in zip([0, 1, 2, 3, 5, 6], kutu):
    OZ.write(4, c, e, f_ke)
    OZ.write_formula(5, c, f, f_kd(fmt))
OZ.write(4, 4, "", F())
OZ.write(6, 0, "Tutarlar TL. Maliyetler KDV hariçtir.", f_alt)

N = 7
R = 15
for c, t in enumerate(["Müşterinin ödediği 100 TL nereye gidiyor?", "100 TL'de", "Tabak başına (TL)", "Aylık (TL)"]):
    OZ.write(R, c, t, f_hs if c == 0 else f_h)
OZ.set_row(R, 28)
dag = [
    ("Personel + SSK", f"{m('v3')}+{m('v4')}"), ("Hammadde", m("gida")), ("KDV", m("hkdv")),
    ("Kira + stopaj", f"{m('v1')}+{m('v2')}"), ("Kart, ambalaj, kıdem (videoda yok)", m("et")),
    ("Online platform", m("v10")), ("Enerji + su", f"{m('v6')}+{m('v6b')}+{m('v7')}"),
    ("Amortisman / yenileme", m("v11")), ("Reklam, muhasebe, kıyafet, temizlik", f"{m('v8')}+{m('v9')}+{m('v12')}+{m('v13')}"),
    ("Kurumlar vergisi", m("kv")), ("Net kâr / (zarar)", m("nk")),
]
for i, (ad, f) in enumerate(dag):
    r = R + 1 + i
    x = r + 1
    st = dict(bold=True, bg_color=GRI) if i == len(dag) - 1 else {}
    OZ.write(r, 0, ad, F(**KEN, **st))
    OZ.write_formula(r, 1, f"=D{x}/{m('brut')}*100", hucre('0.0;(0.0);"-"', **st))
    OZ.write_formula(r, 2, f"=D{x}/{m('tabak')}", hucre(TL2, **st))
    OZ.write_formula(r, 3, f"={f}", hucre(TL0, YESIL, **st))
rt = R + 1 + len(dag)
OZ.write(rt, 0, "Toplam (KDV dahil ciro)", F(**KEN, bold=True, top=2))
for c, fmt in ((1, '0.0'), (2, TL2), (3, TL0)):
    kol = "ABCD"[c]
    OZ.write_formula(rt, c, f"=SUM({kol}{R + 2}:{kol}{rt})", hucre(fmt, bold=True, top=2))
ch = wb.add_chart({"type": "bar"})
ch.add_series({"name": "100 TL'de", "categories": ["Ozet", R + 1, 0, rt - 1, 0], "values": ["Ozet", R + 1, 1, rt - 1, 1],
               "fill": {"color": MAVI_S}, "gap": 45, "invert_if_negative": True, "invert_if_negative_color": TURUNCU_S,
               "data_labels": {"value": True, "num_format": '0.0', "font": {"name": "Arial", "size": 9, "color": MUREKKEP}}})
grafik_stili(ch, "100 TL'lik hesabın dağılımı (TL)", lejant=False)
ch.set_y_axis({"reverse": True, "label_position": "low", "num_font": eksen_font, "line": {"color": "#BFBFBF"}, "major_tick_mark": "none"})
ch.set_x_axis({"visible": False, "major_gridlines": {"visible": False}})
ch.set_size({"width": 490, "height": 296})
OZ.insert_chart(R, 5, ch, {"description": "Müşterinin ödediği 100 TL'nin gider kalemlerine dağılımı"})

Q = rt + 3
bolum(OZ, Q, 3, "“50-55 BİN” CÜMLESİNİN ÜÇ OKUMASI (aktif senaryo)")
OZ.set_row(Q + 1, 40)
for c, t in enumerate(["", "Kişi başı aylık, SSK ayrı", "Kişi başı aylık, SSK dahil", "20 kişi için günlük toplam, SSK ayrı"]):
    OZ.write(Q + 1, c, t, f_h)
pk = {"B": f"{v('kisi')}*({v('ucret')}+{v('ssk')})", "C": f"{v('kisi')}*{v('ucret')}", "D": f"{v('ucret')}*{v('gun')}+{v('kisi')}*{v('ssk')}"}
okuma = [
    ("Aylık personel + SSK", lambda c: f"={pk[c]}", TL0, 0),
    ("Kişi başına düşen aylık maliyet", lambda c: f"={c}{Q + 3}/{v('kisi')}", TL0, 0),
    ("Tabak başına toplam maliyet", lambda c: f"=({m('top')}-{m('v3')}-{m('v4')}+{c}{Q + 3})/{m('tabak')}", TL0, 0),
    ("Vergi öncesi kâr / (zarar)", lambda c: f"={m('vok')}+{m('v3')}+{m('v4')}-{c}{Q + 3}", TL0, 1),
    ("Başabaş müşteri (günlük)", lambda c: f"=ROUNDUP(({m('sab')}-{m('v3')}-{m('v4')}+{c}{Q + 3})/{m('katki')}/{v('gun')},0)", SAYI, 0),
    ("Personel + SSK ÷ net ciro", lambda c: f"={c}{Q + 3}/{m('net')}", YZD, 0),
]
for i, (ad, fn, fmt, vur) in enumerate(okuma):
    r = Q + 2 + i
    st = dict(bold=True, bg_color=GRI) if vur else {}
    OZ.write(r, 0, ad, F(**KEN, **st))
    for c in "BCD":
        OZ.write_formula(r, "ABCD".index(c), fn(c), hucre(fmt, **st))
OZ.conditional_format(Q + 5, 1, Q + 5, 3, {"type": "cell", "criteria": "<", "value": 0, "format": kirmizi})

for c in range(5, 9):
    OZ.write_blank(Q, c, None, f_bolum)
OZ.write(Q, 5, "SENARYO KARŞILAŞTIRMASI", f_bolum)
for c, t in enumerate(["", "Kötümser", "Baz", "İyimser"]):
    OZ.write(Q + 1, 5 + c, t, f_h)
sen = [("Günlük müşteri", None, SAYI), ("Net ciro (aylık)", "net", TL0), ("Toplam gider (aylık)", "top", TL0),
       ("Net kâr / (zarar)", "nk", TL0), ("Tabak maliyeti", "t3", TL0), ("Başabaş müşteri", "bb", SAYI), ("Kâr marjı (v.ö.)", "o5", YZD)]
for i, (ad, k, fmt) in enumerate(sen):
    r = Q + 2 + i
    st = dict(bold=True, bg_color=GRI) if k == "nk" else {}
    OZ.write(r, 5, ad, F(**KEN, **st))
    for j, kol in enumerate("EFG"):
        f = f"={v('musteri', kol)}" if k is None else (f"=ROUNDUP({m(k, kol)},0)" if k == "bb" else f"={m(k, kol)}")
        OZ.write_formula(r, 6 + j, f, hucre(fmt, YESIL, **st))
OZ.conditional_format(Q + 2, 6, Q + 8, 8, {"type": "cell", "criteria": "<", "value": 0, "format": kirmizi})

bolum(OZ, N, 8, "SONUÇLAR (aktif senaryoya göre kendiliğinden yazılır)")
TLM = '"#,##0"'
vid = f"({m('v3')}+{m('v4')}+{m('v10')}+{m('v11')}+{m('v12')})"
notlar = [
    f'="• Müşterinin ödediği "&TEXT({m("t1")},{TLM})&" TL\'nin "&TEXT({m("t4")},{TLM})&" TL\'si hammadde, "&TEXT({m("t5")},{TLM})&" TL\'si hammadde dışındaki (görünmeyen) giderler, "&TEXT({m("hkdv")}/{m("tabak")},{TLM})&" TL\'si KDV. İşletmeye tabak başına "&TEXT({m("t6")},{TLM})&" TL net kâr kalıyor."',
    f'="• Kapıyı açık tutmanın aylık sabit maliyeti "&TEXT({m("sab")},{TLM})&" TL. Zarar etmemek için günde "&TEXT(ROUNDUP({m("bb")},0),{TLM})&" müşteri gerekiyor; modeldeki müşteri sayısı "&TEXT({v("musteri")},{TLM})&"."',
    f'="• Hedeflenen %"&TEXT({v("hedef")}*100,"0")&" kâr marjı için kişi başı hesabın "&TEXT(Fiyat_Basabas!{B["hdf"]},{TLM})&" TL olması gerekir."',
    f'="• Mevsim etkisiyle 2027 yılı vergi öncesi sonucu "&TEXT({p("vok")},{TLM})&" TL, en düşük ay sonu nakit "&TEXT(MIN(Projeksiyon_2027!$C${P["kn"]}:$N${P["kn"]}),{TLM})&" TL."',
    f'="• Aylık giderin %"&TEXT({vid}/{m("top")}*100,"0")&" kadarı videoda söylenen bir rakama dayanıyor; kalanı varsayım ya da yayımlanmış veri. Müşteri sayısı ve kişi başı hesap tamamen varsayımdır."',
]
for i, f in enumerate(notlar):
    OZ.merge_range(N + 1 + i, 0, N + 1 + i, 8, "", f_not)
    OZ.write_formula(N + 1 + i, 0, f, f_not)
    OZ.set_row(N + 1 + i, 29 if i in (0, 4) else 17)
OZ.print_area(0, 0, Q + 8, 8)
OZ.fit_to_pages(1, 1)

# ================================================================== KAYNAKLAR VE KONTROLLER
KY.write(0, 0, "Kaynaklar, sağlama ve model kontrolleri", f_baslik)
KY.write(1, 0, "Haber ve sektör sayfalarındaki rakamlar arama sonuçlarındaki özetlerden alındı; resmî tebliğ metinleri açılıp doğrulanmadı.", f_alt)
bolum(KY, 3, 4, "VİDEODAKİ RAKAMLARIN SAĞLAMASI")
for c, t in enumerate(["Kontrol", "Videodaki", "Hesaplanan", "Fark", "Yorum"]):
    KY.write(4, c, t, f_h)
sag = [
    ("SSK 2027: brüt asgari ücret × %36,75", f"={v('ssk', 'F')}", f"={v('asgari', 'F')}*0.3675", TL0,
     "İşçi %15 + işveren %21,75 + işsizlik %2 − 2 puan indirim. 15.300 TL, asgari ücretten bildirilen primle uyumlu. "
     "Ücretin tamamı (50-55 bin) bildirilirse prim daha yüksek olur."),
    ("SSK 2026: 33.030 TL × %36,75", 12000, "=33030*0.3675", TL0, "“12 liraydı” ifadesi 2026'nın 12 bin TL civarındaki primiyle uyumlu."),
    ("Platform: %14 + KDV", 0.168, f"={v('komisyon', 'F')}*(1+{v('gkdv', 'F')})", YZD, "“Toplam yüzde 16,8” aritmetik olarak doğru."),
    ("Asgari ücretlinin işverene maliyeti", f"={v('ucret', 'F')}", f"={v('asgari', 'F')}*(1+0.2175+0.02-0.02)", TL0,
     "50-55 bin, SGK dahil asgari ücretli maliyetine de (52.311 TL) denk geliyor. Bu yüzden “SSK dahil” okuması seçenek olarak eklendi."),
]
for i, (ad, a, b, fmt, y) in enumerate(sag):
    r = 5 + i
    x = r + 1
    KY.write(r, 0, ad, f_mw)
    (KY.write_formula if isinstance(a, str) else KY.write_number)(r, 1, a, hucre(fmt, YESIL if isinstance(a, str) else "#0000FF"))
    KY.write_formula(r, 2, b, hucre(fmt))
    KY.write_formula(r, 3, f"=B{x}/C{x}-1", F(num_format='+0.0%;-0.0%;0.0%', **KEN))
    KY.write(r, 4, y, f_mw)
    KY.set_row(r, 40 if len(y) > 150 else 27)
r = 11
bolum(KY, r, 4, "MODEL KONTROLLERİ")
akol = f'INDEX(Aylik_Model!$E${M["nk"]}:$G${M["nk"]},MATCH({S["senaryo"]},Varsayimlar!$E${HB + 1}:$G${HB + 1},0))'
kontrol = [
    ("100 TL dağılımı 100'e eşit", f"=ABS(Ozet!$B${rt + 1}-100)", "Özet tablosu ciroyu eksiksiz dağıtıyor"),
    ("Aktif sütun seçilen senaryoya eşit", f"=ABS({m('nk')}-{akol})", "Net kâr karşılaştırması"),
    ("Başabaş müşteride kâr sıfır", f"=ABS({m('bb')}*{v('gun')}*{m('katki')}-{m('sab')})", "Katkı payı × başabaş = sabit gider"),
    ("Başabaş fiyatta kâr sıfır",
     f"=ABS({m('tabak')}*(Fiyat_Basabas!{B['bbf']}/(1+{v('kdv')})-Fiyat_Basabas!{B['bir']}-Fiyat_Basabas!{B['bbf']}*Fiyat_Basabas!{B['or']})-{m('sab')})",
     "Fiyat formülünün sağlaması"),
    ("Video_Giderleri toplamı = Aylik_Model", f"=ABS(Video_Giderleri!$F$19-{m('vt')})", "13 kalem iki sayfada aynı"),
    ("Nakit mutabakatı",
     f"=ABS({v('acilis')}+{p('fa')}+{p('kdk')}+{p('kdt')}+{p('kdo')}+{p('gv')}-{p('kn')})", "Açılış + hareketler = kapanış"),
]
for c, t in enumerate(["Kontrol", "Fark", "Durum", "", "Ne kontrol ediliyor?"]):
    KY.write(r + 1, c, t, f_h)
for i, (ad, f, y) in enumerate(kontrol):
    rr = r + 2 + i
    KY.write(rr, 0, ad, f_m)
    KY.write_formula(rr, 1, f, hucre('0.00'))
    KY.write_formula(rr, 2, f'=IF(B{rr + 1}<0.5,"TAMAM","HATA")', F(bold=True, align="center", **KEN))
    KY.write(rr, 3, "", f_m)
    KY.write(rr, 4, y, f_m)
KY.conditional_format(r + 2, 2, r + 1 + len(kontrol), 2, {"type": "cell", "criteria": "==", "value": '"HATA"',
                                                       "format": F(bg_color="#C00000", font_color="#FFFFFF")})
r = r + 2 + len(kontrol) + 1
bolum(KY, r, 4, "KAYNAKLAR")
for c, t in enumerate(["Konu", "Değer", "Kaynak", "Dönem", "Adres"]):
    KY.write(r + 1, c, t, f_h)
kayn = [
    ("Gider kalemleri, 20 personel, 50-55 bin, SSK, %16,8", "Video ve tweet", "ZAM Haber (X)", "01.01.2027", TWEET),
    ("Asgari ücret 2027", "Brüt 42.966 / net 36.521,10 TL", "Alomaliye", "2027", "https://www.alomaliye.com/asgari-ucret/"),
    ("İşveren maliyeti, 2 puan indirimle", "52.311,11 TL", "CNBC-e", "2027",
     "https://www.cnbce.com/haberler/2027-asgari-ucretinin-detaylari-belli-oldu-iste-isverene-yuku-ve-calisan-kesintisi-h44626"),
    ("SGK işveren payı (imalat dışı)", "%21,75 − 2 puan; işsizlik %2", "Verginet", "2027", "https://www.verginet.net/dtt/11/sgk-2027-1.aspx"),
    ("SGK primi 2026 (indirimsiz)", "12.799,13 TL", "İşletme Rotası", "2026", "https://isletmerotasi.com.tr/blog/sgk-prim-tutarlari-2027/"),
    ("Kira stopajı", "%20", "Paraşüt", "2026", "https://www.parasut.com/stopaj-hesaplama"),
    ("Yeme-içme KDV oranı", "%10", "TBMM soru önergesi", "Mart 2026",
     "https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y4/T2/WebOnergeMetni/a4c267b4-7d7f-49a8-87d8-4340d4391f58.pdf"),
    ("PTF, YEKDEM, SKTT katsayısı", "2,952 / 0,489 TL / 1,0938", "Mullinix Elektro", "Kasım 2026",
     "https://mullinixelectro.com/blog/icerik/sktt-son-kaynak-tedarik-tarifesi"),
    ("Ticarethane dağıtım bedeli", "2,48 TL/kWh", "Mullinix Elektro", "Nisan 2026",
     "https://mullinixelectro.com/blog/icerik/elektrik-kwh-fiyati-elektrik-faturasi-nasil-hesaplanir"),
    ("48.000 BTU klima gücü", "4,5-5,4 kW", "Epey (Midea MFM-48)", "-", "https://www.epey.com/klima/midea-mfm-48.html"),
    ("Su tarifesi, Alanya (konut üst kademe)", "119,66 TL/m³", "Yeni Alanya", "2026",
     "https://www.yenialanya.com/alanya-dahil-tum-antalyada-yeni-su-tarifesi-belli-oldu"),
    ("Alanya restoran kirası", "201 m²: 100.000 TL", "Hepsiemlak", "Ocak 2026", "https://www.hepsiemlak.com/alanya-kiralik/dukkan-magaza"),
    ("Alanya menü fiyatları", "235-335 TL (tantuni)", "Değer mi", "tarihsiz", "https://degermi.com/venues/6224/"),
    ("Alanya menü fiyatları (pide)", "300-560 TL", "Es Şirin Pide Kebap", "tarihsiz", "https://www.sirinpidetantuni.com/"),
    ("Sektör oranları: gıda %28-35, prime cost %60-65", "Rehber değer", "Restajet, CEA", "2026",
     "https://cea.net.tr/restoran/blog/prime-cost-nedir-restoran"),
    ("Yemek kartı komisyon sınırı", "%6", "Oksijen", "26.08.2026",
     "https://gazeteoksijen.com/ekonomi/bakanliktan-yemek-kartlarina-siki-denetim-komisyon-orani-sinirlandirildi-287267"),
    ("2027 enflasyon beklentisi", "%24,11", "Forbes Türkiye (TCMB anketi)", "Aralık 2026",
     "https://www.forbes.com.tr/ekonomi/yil-sonu-enflasyon-beklentisi-yuzde-29-93-e-geriledi-12-ay-sonrasi-icin-yukseldi"),
]
for i, (a, b, c_, d, u) in enumerate(kayn):
    rr = r + 2 + i
    for c, t in enumerate((a, b, c_, d)):
        KY.write(rr, c, t, f_mw)
    KY.write_url(rr, 4, u, F(font_color="#0563C1", underline=1, font_size=9, **KEN), u)
    KY.set_row(rr, 27)

OZ.activate()
wb.close()
print(f"Yazıldı: {DOSYA}")
