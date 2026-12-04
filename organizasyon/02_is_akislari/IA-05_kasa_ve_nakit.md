# IA-05 Kasa ve Nakit Yönetimi

**Süreç sahibi (A):** R03 Finans Müdürü · **Yürüten (R):** R09 Kasiyer, R05 Finans Şefi
**Kontroller:** K20, K21, K22 · **Model testleri:** H02, H03, H04, H05, H08
**Kanıt klasörü:** `02_SATIS_ALACAKLAR/03_Kasa/{YYYY}/{MM}` (erişim kısıtlı)

## 1. Amaç ve kapsam

Nakit ve elden çek tahsilatının makbuzlanması, kasada muhafazası ve bankaya yatırılmasıdır. Kasa, hile riskinin
en yoğun olduğu noktadır: skimming, geç yatırma ve eşik altı yapılandırma burada görülür.

**Kabul edilen çatışma:** Kasiyer hem tahsilatı kaydeder hem nakdi muhafaza eder (F11 + F12). Bu çatışma
aşağıdaki üç **telafi edici kontrol** ile kabul edilmiştir. Bu kontrollerden biri çalışmazsa kabul geçersiz olur.

| Telafi edici kontrol | Ne yakalar | Model testi |
|---|---|---|
| K20 Makbuz seri kontrolü | Makbuz kesilmeden alınan nakit (atlanan numara) | H04 |
| K21 2 iş günü içinde yatırma | Nakdin geçici kullanımı | H02 |
| K22 Sürpriz kasa sayımı (kasiyer dışı) | Kasa açığı, eşik altı ve yuvarlak tutarlı nakit | H03, H05, H08 |

## 2. Akış

```mermaid
flowchart TD
    A([Müşteri nakit / çek getirir]) --> B[R09: Seri numaralı makbuz kesilir<br/>asıl müşteriye, kopya koçanda]
    B --> C[R09: ERP tahsilat kaydı · makbuz no zorunlu alan]
    C --> D[R09: Gün sonu kasa raporu<br/>sayılan nakit = ERP bakiyesi]
    D --> E{Fark var mı?}
    E -->|Evet| F[R05'e aynı gün bildirim<br/>tutanak]
    E -->|Hayır| G[Nakit kasada kilitli]
    F --> G
    G --> H[R09: En geç 2 iş günü içinde<br/>bankaya yatırma · K21]
    H --> I[R08: Banka mutabakatında yatırmayı eşler]
    J([R05: Haftalık sürpriz sayım · K22]) -.-> D
    K([R05: Haftalık makbuz seri raporu · K20]) -.-> C
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Seri numaralı makbuz; iptal makbuzun aslı ve kopyası koçanda kalır | R09 | Makbuz koçanı | K20 | Tahsilatta |
| 2 | ERP tahsilat kaydı (makbuz no, müşteri, fatura, yöntem) | R09 | ERP | — | Tahsilatta |
| 3 | Gün sonu kasa raporu ve sayım | R09 | Kasa raporu | — | Her gün 17:30 |
| 4 | Bankaya yatırma | R09 | Banka dekontu | K21 · H02 | ≤ 2 iş günü |
| 5 | Makbuz seri boşluk raporu: her boşluk iptal makbuz aslıyla açıklanır | R05 | Model H04 | K20 | Haftalık |
| 6 | Sürpriz kasa sayımı: kasiyer dışı kişi, haber vermeden, kasiyerin yanında | R05 | Kasa sayım tutanağı (`06_sablonlar/kasa_sayim_tutanagi.md`) | K22 | Haftada en az 1, günü değişken |
| 7 | Eşik altı nakit (H03), hafta sonu/tatil tahsilatı (H05) ve yuvarlak nakit (H08) raporu | R05 | Model | K22 | Haftalık |
| 8 | Kasiyerin yıllık izni: en az 5 ardışık iş günü; yerine bakan kişi kasayı sayarak devralır | R03 | İzin planı | — | Yıllık |

## 4. İstisnalar ve eskalasyon

- **Kasa açığı:** 500 TL altı tutanakla R05'e bildirilir. 500 TL ve üzeri veya ayda ikinci kez oluşan açık aynı gün
  R03 ve R12'ye bildirilir. Kasiyer inceleme bitene kadar kasa işleminden alınır.
- **Raporlama eşiğine yakın nakit (H03):** Aynı müşteriden kısa aralıklarla eşiğin hemen altında nakit gelmesi
  yapılandırma (structuring) şüphesidir. Müşteri ilişkisinden sorumlu birim bilgilendirilir. Eşik
  (`Parametreler › Nakit_Esik`) **varsayımdır**, güncel mevzuata göre güncellenmelidir.
- **Zorunlu izin kuralı** atlanamaz. Uzun süre izin kullanmayan kasiyer, gizlenen açıkların klasik göstergesidir.

## 5. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Açıklanmamış makbuz boşluğu | 0 |
| 2 iş gününden geç yatırma (H02) | 0 |
| Sürpriz sayım sayısı / ay | ≥ 4 |
| Kasa sayım farkı | 0 TL |
