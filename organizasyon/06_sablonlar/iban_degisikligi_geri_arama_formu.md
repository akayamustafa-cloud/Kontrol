# IBAN / Banka Bilgisi Değişikliği – Geri Arama Formu (GRA)

**Akış:** IA-01 (tedarikçi), IA-07 (personel) · **Kontrol:** K04 · **Dosyalama:** `01_Tedarikci_Ana_Veri/<TedarikciID>/YYYYMMDD_GRA_<TedarikciID>_IBAN-DEGISIKLIGI.pdf`

| Alan | Değer |
|---|---|
| Tedarikçi / personel ID ve ünvan | |
| Talep nasıl geldi? | ☐ E-posta ☐ Yazı ☐ Portal ☐ Diğer |
| Talebi gönderen (ad, e-posta / adres) | |
| Gönderen alan adı ERP'deki kayıtla aynı mı? | ☐ Evet ☐ Hayır → **şüpheli** |
| Mevcut IBAN (ERP) | |
| Talep edilen yeni IBAN | |
| Yeni IBAN mod-97 | ☐ Geçerli ☐ Geçersiz |
| Yeni IBAN hesap sahibi = ünvan (banka teyidi) | ☐ Evet ☐ Hayır |

## Geri arama

> Yalnızca **ERP'de zaten kayıtlı** telefon aranır. Talep yazısındaki/e-postadaki numara **aranmaz**.

| Alan | Değer |
|---|---|
| Aranan numara (ERP'deki) | |
| Tarih / saat | |
| Görüşülen kişi ve ünvanı | |
| Teyit edilen bilgiler (yeni IBAN'ın son 4 hanesi, değişiklik nedeni) | |
| Sonuç | ☐ Teyit edildi ☐ Teyit edilmedi → **değişiklik yapılmaz, R03 + R12'ye bildirilir** |
| Arayan (R10) ad / imza | |

## Onay ve uygulama

| | Ad | Tarih | İmza |
|---|---|---|---|
| Onay – R03 Finans Müdürü | | | |
| ERP güncellemesi – R10 | | | |
| İlk ödeme öncesi tedarikçiye bilgilendirme e-postası gönderildi | ☐ | | |
