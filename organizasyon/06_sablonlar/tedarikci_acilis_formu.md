# Tedarikçi Açılış Formu (TED)

**Akış:** IA-01 · **Kontroller:** K01, K02, K03 · **Dosyalama:** `FINANS/01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri/<TedarikciID>/YYYYMMDD_TED_<TedarikciID>_ACILIS.pdf`

## A. Talep (talep eden birim doldurur)

| Alan | Değer |
|---|---|
| Ünvan (vergi levhasındaki gibi) | |
| VKN / TCKN | |
| Vergi dairesi | |
| Adres | |
| Telefon (sabit hat tercih edilir) | |
| IBAN | |
| Kategori | |
| Para birimi | |
| Öngörülen yıllık hacim (TL) | |
| Sözleşme limiti (TL) | |
| İş gerekçesi / neden mevcut tedarikçi değil | |
| Talep eden (ad, birim, tarih, imza) | |

**Çıkar çatışması beyanı:** Talep eden olarak bu tedarikçiyle akrabalık, ortaklık veya çalışma ilişkim yoktur. ☐

## B. Onay (R04 Satınalma Müdürü)

☐ Onaylandı ☐ Reddedildi · Gerekçe: ____________ · Ad / tarih / imza: ____________

## C. Doğrulama (R10 Ana Veri Sorumlusu)

| Kontrol | Sonuç | Kanıt dosyası |
|---|---|---|
| K01 VKN kontrol hanesi | ☐ Geçerli ☐ Geçersiz | |
| K01 GİB mükellef sorgusu (faal mi?) | ☐ Faal ☐ Terk / kayıt yok | |
| K01 Mükerrer VKN taraması (G02) | ☐ Yok ☐ Var: ______ | |
| K01 IBAN mod-97 | ☐ Geçerli ☐ Geçersiz | |
| K01 Banka hesap sahibi teyidi = ünvan | ☐ Evet ☐ Hayır | |
| K02 Personel IBAN / adres / telefon eşleşmesi (G05–G07) | ☐ Yok ☐ Var: ______ | |
| K02 Diğer tedarikçilerle ortak IBAN (G04) | ☐ Yok ☐ Var: ______ | |
| K03 Yaptırım listesi (tam + bulanık) | ☐ Eşleşme yok ☐ Olası eşleşme | |

**Ekler:** ☐ Vergi levhası ☐ İmza sirküleri ☐ Ticaret sicil gazetesi ☐ Banka hesap teyit yazısı ☐ Sözleşme

Kayıt tarihi: ________ · ERP TedarikciID: ________ · R10 ad / imza: ________

> R10, bu tedarikçi için ödeme talimatı hazırlayamaz ve ödeme onaylayamaz (SoD F01 ↔ F05/F06).
