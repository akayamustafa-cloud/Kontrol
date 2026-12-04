# Onay Yetki Matrisi (DoA)

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Tutar bantlarında alt sınır **hariç**, üst sınır **dahil**dir. Bir üst kademe her zaman alt kademenin yetkisini de kullanabilir. Tutarlar KDV dahil TL karşılığıdır; dövizli işlemde işlem günü TCMB döviz alış kuru kullanılır (K14).

**Genel kurallar**

1. Hazırlayan ile onaylayan aynı kişi olamaz (K11, model testi T09).
2. Bankadan çıkan her ödeme iki farklı kullanıcının imzasını taşır (K13).
3. Aynı tedarikçiye ±5 gün içindeki limit altı ödemeler toplanarak değerlendirilir; bölme yasaktır (K07, T08).
4. Onaylayan izindeyse yetki **bir üst** kademeye geçer; aynı veya alt kademeye devredilemez.
5. Yönetim kurulu bu matrisi yılda bir onaylar; değişiklikler `FINANS/00_YONETIM/02_Yetki_Matrisi` klasöründe saklanır.

## Tedarikçi ödemesi

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| 0 – 50.000 | R07 Muhasebe Uzmanı | Hazırlayan ≠ onaylayan; bankada 2. imza |
| 50.000 – 100.000 | R05 Finans Şefi | Bankada 2. imza |
| 100.000 – 250.000 | R03 Finans Müdürü | Bankada 2. imza |
| 250.000 – 1.000.000 | R02 Mali İşler Direktörü | Bankada 2. imza (A grubu) |
| 1.000.000 – 5.000.000 | R01 CFO | Bankada 2. imza (A grubu) |
| 5.000.000 üzeri | R01 CFO | Yönetim kurulu kararı + CFO |

## Satınalma siparişi

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| 0 – 100.000 | R06 Satınalma Şefi | En az 3 teklif (25 bin TL üstü) |
| 100.000 – 250.000 | R04 Satınalma Müdürü | En az 3 teklif |
| 250.000 – 1.000.000 | R02 Mali İşler Direktörü | Satınalma Müdürü ön onayı |
| 1.000.000 – 5.000.000 | R01 CFO | Satınalma Müdürü + MİD ön onayı |
| 5.000.000 üzeri | R01 CFO | Yönetim kurulu kararı |

## Alacak düzeltme (iptal/iade/iskonto)

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| 0 – 25.000 | R05 Finans Şefi | Satış belgesi + gerekçe |
| 25.000 – 250.000 | R03 Finans Müdürü | Satış müdürü görüşü |
| 250.000 üzeri | R02 Mali İşler Direktörü | CFO bilgisi |

## Manuel yevmiye fişi

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| 0 – 250.000 | R07 Muhasebe Uzmanı | Hazırlayan ≠ onaylayan |
| 250.000 – 1.000.000 | R02 Mali İşler Direktörü | Destek belgesi zorunlu |
| 1.000.000 üzeri | R01 CFO | Destek belgesi zorunlu |

## Tedarikçi IBAN değişikliği

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| Tüm tutarlar | R03 Finans Müdürü | Kayıtlı telefondan geri arama kanıtı |

## Yeni tedarikçi açılışı

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| Tüm tutarlar | R04 Satınalma Müdürü | Ana Veri Sorumlusu kaydeder; K01 ve K03 kanıtı |

## Bordro ödemesi

| Tutar aralığı (TL) | Onaylayan | Ek şart |
|---|---|---|
| Tüm tutarlar | R03 Finans Müdürü | İK onaylı değişiklik raporu; Bordro Uzmanı onaylayamaz |


Excel sürümünde (`cikti/Finans_Organizasyon_Modeli.xlsx` › `Yetki_Matrisi`) işlem türü ve tutar girildiğinde gereken onaylayan formülle bulunur.
