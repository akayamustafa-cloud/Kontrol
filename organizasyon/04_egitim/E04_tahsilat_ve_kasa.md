# E04 · Tahsilat, Kasa ve Nakit Yönetimi

**Hedef kitle:** R03, R05, R08, R09 · **Süre:** 2 saat · **Yöntem:** Uygulamalı · **Tazeleme:** Yıllık (Haziran)
**Ön koşul:** E01 · **İlgili akışlar:** IA-04, IA-05 · **Geçme notu:** %80

## Öğrenme hedefleri

1. Skimming, lapping ve yapılandırma (structuring) hilelerini ayırt eder.
2. Makbuz seri kontrolünü ve iptal makbuz kuralını uygular.
3. Sürpriz kasa sayımını tutanağa uygun yapar.
4. Ödeyen ≠ fatura müşterisi istisnasını çözer.

## İçerik

### 1. Nakit hileleri (40 dk)
| Hile | Nasıl yapılır | İz | Test |
|---|---|---|---|
| Skimming | Makbuz kesilmeden nakit alınır | Makbuz serisinde atlama, iptal makbuzlarda artış | H04 |
| Geç yatırma | Nakit birkaç gün kişisel olarak kullanılır | Tahsilat ile yatırma arasında gün farkı | H02 |
| Lapping | A müşterisinin ödemesi alınır, açık B müşterisinin ödemesiyle kapatılır | Ödeyen ≠ fatura müşterisi, zincirleme | H01 |
| Yapılandırma | Eşiğe takılmamak için nakit parçalanır | Eşiğin hemen altında tekrarlayan tutarlar | H03 |

### 2. Kasiyerin günü (30 dk)
IA-05 adımları: makbuz → ERP → gün sonu sayım → ≤2 iş günü yatırma. Zorunlu 5 gün ardışık izin kuralı ve
nedeni: Uzun süre izin kullanılmaması, gizlenen kasa açıklarının klasik göstergesidir.

### 3. Sürpriz sayım (30 dk)
`06_sablonlar/kasa_sayim_tutanagi.md` ile canlı uygulama: banknot kupür dökümü, çek listesi, makbuz koçanı son
numarası, ERP bakiyesi, fark, imzalar.

## Uygulama (20 dk)

`veri/tahsilatlar.csv` içinde Ağustos 2025'te **K3** kasiyerinin kaydettiği TH00406, TH00416, TH00430, TH00446 ve
TH00456 tahsilatlarını inceleyin:

| Tahsilat | Ödeyen | Fatura müşterisi |
|---|---|---|
| TH00406 | C012 | C011 |
| TH00416 | C013 | C012 |
| TH00430 | C014 | C013 |
| TH00446 | C015 | C014 |
| TH00456 | C016 | C015 |

1. Örüntüyü tarif edin. Zincirin başındaki C011'in parası nereye gitmiş olabilir?
2. `cikti/py_lapping.csv` dosyasında bu zincir nasıl görünüyor?
3. Hangi SoD kuralı bu hileyi zorlaştırır?

## Değerlendirme (8 soru)

1. Makbuz serisinde 100245 numarası yok. İlk adımınız nedir?
2. Nakit en geç kaç iş günü içinde bankaya yatırılmalıdır?
3. Sürpriz sayımı kim yapar? Kasiyerin bulunması gerekir mi?
4. 700 TL kasa açığı çıktı. Kimlere, ne zaman bildirilir?
5. Bir müşteri 3 gün arka arkaya eşiğin hemen altında nakit ödüyor. Bu ne olabilir? Hangi test?
6. Ödeyen ≠ fatura müşterisi. Hangi belge olmadan eşleştirme kalıcı yapılmaz?
7. Kasiyer rolündeki çatışma neden kabul edilmiştir? Hangi şartla geçerlidir?
8. Tahsilatı kaydeden kişi alacak iptali yapabilir mi?

<details><summary>Cevap anahtarı</summary>

1: İptal makbuzun aslını ve kopyasını koçanda aramak; yoksa R05'e bildirmek (K20) · 2: 2 iş günü (K21 / H02) ·
3: Kasiyer dışı kişi (R05). Sayım kasiyerin yanında yapılır, kasiyerin imzası alınır · 4: 500 TL ve üzeri
olduğu için aynı gün R03 ve R12'ye bildirilir · 5: Yapılandırma (structuring); H03 · 6: Müşterinin yazılı
ödeme talimatı · 7: Küçük kasada ayrım ekonomik değildir. K20, K21 ve K22 çalıştığı sürece geçerlidir ·
8: Hayır, F11↔F10.
</details>
