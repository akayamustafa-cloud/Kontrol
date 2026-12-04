# E03 · Satınalmadan Ödemeye ve Onay Yetkileri

**Hedef kitle:** R02, R03, R04, R05, R06, R07, R08 · **Süre:** 3 saat · **Yöntem:** Uygulamalı · **Tazeleme:** Yıllık (Haziran)
**Ön koşul:** E01 · **İlgili akışlar:** IA-02, IA-03 · **Geçme notu:** %80

## Öğrenme hedefleri

1. Bir tutar ve işlem türü için gereken onaylayanı yetki matrisinden bulur.
2. Bölünmüş sipariş/ödeme örüntüsünü tanır ve neden yasak olduğunu açıklar.
3. 3'lü eşleştirmeyi ve toleransları uygular.
4. Mükerrer faturanın normalize fatura numarasıyla nasıl gizlendiğini gösterir.
5. Haftalık ödeme döngüsündeki çift imza ve mutabakat adımlarını sırasıyla anlatır.

## İçerik

### 1. Yetki matrisi (40 dk)
- `03_yetki_ve_kontrol/onay_yetki_matrisi.md`: Tedarikçi ödemesi bantları 50 bin / 100 bin / 250 bin / 1 milyon / 5 milyon TL.
- Alt sınır hariç, üst sınır dahil. Örnek: 50.000 TL → R07; 50.000,01 TL → R05.
- Excel hesaplayıcı: `Finans_Organizasyon_Modeli.xlsx › Yetki_Matrisi` (B4 işlem türü, B5 tutar).
- Vekâlet kuralı: yetki yalnızca **üst** kademeye geçer.

### 2. Limit atlatma (40 dk)
- **T07 limit altı:** Limitin %10 altına yığılma. Tek başına zayıf sinyaldir.
- **T08 bölünmüş ödeme:** Aynı tedarikçiye ±5 gün içinde limit altı ödemelerin toplamı limiti aşar. Güçlü sinyaldir.
- **T26 sözleşme limiti:** Kümülatif ödeme sözleşme limitini aşar.

### 3. 3'lü eşleştirme ve mükerrer fatura (40 dk)
- Sipariş = mal kabul = fatura. Toleranslar IA-02 §4.
- T11–T13 yeniden hesaplama: Miktar × Birim fiyat = Matrah; Matrah × KDV oranı = KDV; Matrah + KDV = Brüt.
- T02 bulanık mükerrer: `KAY-040627`, `KAY040627` ve `0040627` normalize edildiğinde aynı numaradır.

### 4. Ödeme döngüsü (30 dk)
IA-03: liste (R08) → onay (bant) → kur kontrolü (R05) → 1. imza (R08) → 2. imza (R03) → mutabakat (R08 hazırlar, R05 imzalar).

## Uygulama (30 dk)

1. Hesaplayıcıyla bulun: 49.999 TL ödeme, 180.000 TL ödeme, 30.000 TL alacak düzeltmesi, 300.000 TL manuel fiş.
2. `cikti/Hile_Denetim_Modeli.xlsx › T_Odeme` sayfasında V048'e yapılan OD00034, OD00049 ve OD00052 ödemelerini
   bulun. Tarih ve tutarları yan yana yazın. T08 neden tetiklendi?
3. V058'e yapılan OD00563 ve OD00677 ödemelerinin fatura numaralarını karşılaştırın. T01 değil de T02 neden tetiklendi?

## Değerlendirme (8 soru)

1. 250.000 TL'lik tedarikçi ödemesini kim onaylar? 250.001 TL'yi kim onaylar?
2. Finans Müdürü izinde. 200.000 TL'lik ödemeyi Finans Şefi onaylayabilir mi?
3. T07 ile T08'in farkı nedir? Hangisinin ağırlığı daha yüksektir?
4. Faturayı kaydeden kişi aynı faturanın ödemesini onaylayabilir mi? Hangi SoD kuralı?
5. Fatura birim fiyatı siparişten %1, toplamda 300 TL fazla. Fatura kaydedilir mi?
6. Siparişsiz fatura hangi durumda kabul edilir?
7. Bankada ödemeyi gönderen kişi aynı zamanda yükleyen kişi olabilir mi?
8. Dövizli ödemede hangi kur esas alınır ve tolerans nedir?

<details><summary>Cevap anahtarı</summary>

1: R03 Finans Müdürü; R02 Mali İşler Direktörü · 2: Hayır. Yetki yalnızca üst kademeye (R02) geçer · 3: T07
tek ödemenin limitin hemen altında olmasıdır (ağırlık 3). T08 birden fazla ödemenin toplamının limiti
aşmasıdır (ağırlık 5) · 4: Hayır, F04↔F06 · 5: Evet. %2 veya 500 TL'den küçük olan tolerans içinde
(300 TL < 500 TL ve %1 < %2) · 6: Sözleşmeye bağlı kira, enerji, abonelik gibi kalemlerde, bütçe sahibi onayıyla ·
7: Hayır, çift imza (K13) · 8: İşlem günü TCMB döviz alış kuru, ±%0,5 (K14 / T14).
</details>
