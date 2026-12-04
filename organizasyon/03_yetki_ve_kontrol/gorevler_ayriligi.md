# Görevler Ayrılığı (SoD)

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Görevler ayrılığı, bir işlemin başlatılması, onaylanması, kaydedilmesi ve varlığın muhafazası adımlarının aynı kişide toplanmamasıdır (COSO 2013 İlke 10). Aşağıdaki kurallar ERP rol tasarımında uygulanır ve her çeyrek fiili verilerle test edilir (K29).

## Faaliyetler

| Kod | Faaliyet |
|---|---|
| F01 | Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil) |
| F02 | Satınalma talebi / sipariş oluşturma |
| F03 | Mal / hizmet kabulü |
| F04 | Tedarikçi faturası kaydı |
| F05 | Ödeme talimatı hazırlama |
| F06 | Ödeme onayı |
| F07 | Bankada ödeme gönderimi (2. imza) |
| F08 | Banka mutabakatı |
| F09 | Müşteri ana veri / kredi limiti |
| F10 | Satış faturası düzeltme (iptal, iade, iskonto) |
| F11 | Tahsilat kaydı ve makbuz kesme |
| F12 | Nakdin fiziki muhafazası (kasa) |
| F13 | Yevmiye fişi hazırlama |
| F14 | Yevmiye fişi onayı |
| F15 | Personel ana veri (TCKN, IBAN, ücret) |
| F16 | Bordro hesaplama / onay |
| F17 | Kullanıcı ve yetki tanımlama (ERP) |
| F18 | Kontrol modeli bulgusunu kapatma |

## Çatışma kuralları

| Faaliyet A | Faaliyet B | Seviye | Risk | Modelde izleyen test |
|---|---|---|---|---|
| F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil) | F06 Ödeme onayı | Kritik | Hayali tedarikçi açıp ödemesini onaylama | G09, T16, T22 |
| F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil) | F05 Ödeme talimatı hazırlama | Kritik | Hayali tedarikçi açıp ödeme talimatı hazırlama | G09, G05 |
| F05 Ödeme talimatı hazırlama | F06 Ödeme onayı | Kritik | Kendi hazırladığı ödemeyi onaylama | T09 |
| F02 Satınalma talebi / sipariş oluşturma | F03 Mal / hizmet kabulü | Yüksek | Sipariş verip sahte mal kabulü yapma | T11, T26 |
| F02 Satınalma talebi / sipariş oluşturma | F06 Ödeme onayı | Yüksek | Kendi siparişinin ödemesini onaylama | T08, T07 |
| F04 Tedarikçi faturası kaydı | F06 Ödeme onayı | Yüksek | Fatura kaydedip onaylama (mükerrer/şişirilmiş fatura) | T01, T02, T11 |
| F06 Ödeme onayı | F08 Banka mutabakatı | Yüksek | Ödemeyi onaylayıp banka mutabakatında gizleme | — |
| F11 Tahsilat kaydı ve makbuz kesme | F12 Nakdin fiziki muhafazası (kasa) | Yüksek | Tahsilatı kaydedip nakdi elinde tutma (skimming) | H02, H03, H04 |
| F11 Tahsilat kaydı ve makbuz kesme | F10 Satış faturası düzeltme (iptal, iade, iskonto) | Yüksek | Tahsilatı başka faturaya kaydırıp alacağı düzeltme (lapping) | H01, H06 |
| F12 Nakdin fiziki muhafazası (kasa) | F08 Banka mutabakatı | Orta | Nakdi tutan kişinin banka mutabakatı yapması | H02 |
| F09 Müşteri ana veri / kredi limiti | F10 Satış faturası düzeltme (iptal, iade, iskonto) | Orta | Kredi limiti verip alacak düzeltmesi yapma | H06 |
| F13 Yevmiye fişi hazırlama | F14 Yevmiye fişi onayı | Yüksek | Kendi yevmiye fişini onaylama (yönetimin kontrolü atlaması) | S04, S09 |
| F15 Personel ana veri (TCKN, IBAN, ücret) | F16 Bordro hesaplama / onay | Kritik | Hayalet personel ekleyip bordroyu onaylama | P01, P02, P03 |
| F17 Kullanıcı ve yetki tanımlama (ERP) | F06 Ödeme onayı | Kritik | Kendine yetki verip ödeme onaylama | T10 |
| F17 Kullanıcı ve yetki tanımlama (ERP) | F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil) | Kritik | Kendine yetki verip tedarikçi açma | G09 |
| F18 Kontrol modeli bulgusunu kapatma | F06 Ödeme onayı | Yüksek | Onayladığı işlemin bulgusunu kendisi kapatma (öz denetim) | — |

## Çatışma matrisi

🔴 Kritik · 🟠 Yüksek · 🟡 Orta

|  | F01 | F02 | F03 | F04 | F05 | F06 | F07 | F08 | F09 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 | ■ | · | · | · | 🔴 | 🔴 | · | · | · | · | · | · | · | · | · | · | 🔴 | · |
| F02 | · | ■ | 🟠 | · | · | 🟠 | · | · | · | · | · | · | · | · | · | · | · | · |
| F03 | · | 🟠 | ■ | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| F04 | · | · | · | ■ | · | 🟠 | · | · | · | · | · | · | · | · | · | · | · | · |
| F05 | 🔴 | · | · | · | ■ | 🔴 | · | · | · | · | · | · | · | · | · | · | · | · |
| F06 | 🔴 | 🟠 | · | 🟠 | 🔴 | ■ | · | 🟠 | · | · | · | · | · | · | · | · | 🔴 | 🟠 |
| F07 | · | · | · | · | · | · | ■ | · | · | · | · | · | · | · | · | · | · | · |
| F08 | · | · | · | · | · | 🟠 | · | ■ | · | · | · | 🟡 | · | · | · | · | · | · |
| F09 | · | · | · | · | · | · | · | · | ■ | 🟡 | · | · | · | · | · | · | · | · |
| F10 | · | · | · | · | · | · | · | · | 🟡 | ■ | 🟠 | · | · | · | · | · | · | · |
| F11 | · | · | · | · | · | · | · | · | · | 🟠 | ■ | 🟠 | · | · | · | · | · | · |
| F12 | · | · | · | · | · | · | · | 🟡 | · | · | 🟠 | ■ | · | · | · | · | · | · |
| F13 | · | · | · | · | · | · | · | · | · | · | · | · | ■ | 🟠 | · | · | · | · |
| F14 | · | · | · | · | · | · | · | · | · | · | · | · | 🟠 | ■ | · | · | · | · |
| F15 | · | · | · | · | · | · | · | · | · | · | · | · | · | · | ■ | 🔴 | · | · |
| F16 | · | · | · | · | · | · | · | · | · | · | · | · | · | · | 🔴 | ■ | · | · |
| F17 | 🔴 | · | · | · | · | 🔴 | · | · | · | · | · | · | · | · | · | · | ■ | · |
| F18 | · | · | · | · | · | 🟠 | · | · | · | · | · | · | · | · | · | · | · | ■ |

## Rol × faaliyet ataması (planlanan)

| Rol | F01 | F02 | F03 | F04 | F05 | F06 | F07 | F08 | F09 | F10 | F11 | F12 | F13 | F14 | F15 | F16 | F17 | F18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 CFO |  |  |  |  |  | X |  |  |  |  |  |  |  | X |  |  |  |  |
| R02 Mali İşler Direktörü |  |  |  |  |  | X |  |  |  |  |  |  |  | X |  |  |  |  |
| R03 Finans Müdürü |  |  |  |  |  | X | X |  |  |  |  |  |  |  |  |  |  |  |
| R04 Satınalma Müdürü |  | X |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| R05 Finans Şefi |  |  |  |  |  | X |  |  |  |  |  |  |  |  |  |  |  |  |
| R06 Satınalma Şefi |  | X |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| R07 Muhasebe Uzmanı |  |  |  |  |  | X |  |  |  |  |  |  |  | X |  |  |  |  |
| R08 Muhasebe Personeli |  |  |  | X | X |  |  | X |  |  |  |  | X |  |  |  |  |  |
| R09 Kasiyer |  |  |  |  |  |  |  |  |  |  | X | X |  |  |  |  |  |  |
| R10 Ana Veri Sorumlusu | X |  |  |  |  |  |  |  | X |  |  |  |  |  |  |  |  |  |
| R11 Bordro Uzmanı |  |  |  |  |  |  |  |  |  |  |  |  |  |  | X |  |  |  |
| R12 İç Denetçi |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | X |
| R13 BT Yetki Yöneticisi |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | X |  |

Planlanan tasarımda tek kabul edilen çatışma **R09 Kasiyer**'dedir (F11 tahsilat kaydı + F12 nakit muhafazası). Küçük kasa yapısında bu ayrım ekonomik değildir; telafi edici kontroller: makbuz seri kontrolü (K20), 2 iş günü içinde yatırma (K21) ve kasiyer dışı kişi tarafından sürpriz sayım (K22).

## Telafi edici kontrol ilkesi

Personel yetersizliği nedeniyle bir çatışma kaçınılmazsa: (1) çatışma yazılı olarak Mali İşler Direktörü tarafından kabul edilir, (2) ilgili kişinin işlemleri aylık olarak bağımsız biri tarafından gözden geçirilir, (3) kabul kaydı `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme` klasöründe saklanır.
