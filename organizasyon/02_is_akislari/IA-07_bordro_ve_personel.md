# IA-07 Bordro ve Personel Ana Veri

**Süreç sahibi (A):** R02 Mali İşler Direktörü · **Yürüten (R):** R11 Bordro Uzmanı, R03 Finans Müdürü
**Kontroller:** K26, K27 · **Model testleri:** P01, P02, P03, P04
**Kanıt klasörü:** `06_BORDRO_PERSONEL` (KVKK: erişim kısıtlı)

## 1. Amaç ve kapsam

Personel ana verisinin (TCKN, IBAN, ücret) güncellenmesi, bordronun hesaplanması, onaylanması ve ödenmesidir.
Hayalet personel (ACFE: *ghost employee*) ve yetkisiz ücret artışı bu süreçteki başlıca risklerdir.

**Temel ilke:** Personel ana verisini değiştiren bordroyu onaylayamaz (F15 ↔ F16). Bordro İK'da hesaplanır,
ödemesi Finans'ta onaylanır.

## 2. Akış

```mermaid
flowchart TD
    A([İK: işe giriş / çıkış / ücret değişikliği<br/>imzalı form]) --> B[R11: Personel ana veri güncellemesi · F15]
    B --> C[ERP: TCKN algoritması + IBAN mod-97<br/>+ ortak IBAN kontrolü · K26]
    C -->|Hata| B
    C --> D[R11: Bordro hesaplama]
    D --> E[ERP: Değişiklik raporu<br/>önceki ay ↔ bu ay]
    E --> F[R03: Değişiklik raporunu imzalı formlarla<br/>karşılaştırır ve bordro ödemesini onaylar · K27]
    F --> G[R08: Banka bordro dosyası yükleme · 1. imza]
    G --> H[R03 / R02: Gönderim · 2. imza]
    H --> I([SGK ve muhtasar beyanı → 05_VERGI])
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | İşe giriş: nüfus kaydı, SGK girişi, IBAN'ın personel adına olduğunun banka teyidi | R11 | Personel formu | K26 · P01, P03 | Giriş günü |
| 2 | Ortak IBAN ve personel–tedarikçi bağlantı kontrolü | ERP / R12 | Model P02, P04 | K26, K02 | Her bordro |
| 3 | Ücret değişikliği: İK müdürü + bütçe sahibi imzalı form | İK | Form | K27 | — |
| 4 | Bordro hesaplama | R11 | Bordro yazılımı | — | Ayın 25'i |
| 5 | Değişiklik raporu: yeni giren, çıkan, ücreti değişen, IBAN'ı değişen | R11 hazırlar | Bordro raporu | K27 | Ayın 26'sı |
| 6 | Değişiklik raporunun formlarla karşılaştırılması ve ödeme onayı | R03 | İmzalı rapor | K27 | Ayın 27'si |
| 7 | Banka yükleme ve gönderim (çift imza) | R08, R03 | İnternet bankacılığı | K13 | Ödeme günü |
| 8 | Yıllık: personel listesi ↔ fiili kadro (birim müdürlerinden teyit) | R12 | Kadro teyit formu | K26 | Yıllık |

## 4. İstisnalar ve eskalasyon

- **IBAN değişikliği:** Personelin kendisinin imzalı talebi ve banka teyidi olmadan yapılmaz. E-postayla gelen
  IBAN değişikliği geçersizdir (IA-01 ile aynı ilke).
- **Ayrılan personel:** Çıkış tarihinden sonra ödeme yapılmaması için çıkış formu bordro kesiminden önce
  işlenir. Geç gelen form R02'ye raporlanır.
- **P02 ortak IBAN:** Aile bireyleri dahil iki personelin aynı IBAN'ı kullanması kabul edilmez. Bulgu R12'ye
  iletilir.

## 5. KVKK

Bordro ve personel verisi özel nitelikli veriler içerebilir. Erişim yalnızca R11, R03, R02 ve R12'ye açıktır. Bu
veriler e-postayla gönderilmez, kontrol modeli çıktılarında yalnızca personel ID'si gösterilir. Saklama süresi
sonunda imha tutanağı düzenlenir.

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| P01–P03 bayrağı alan aktif personel | 0 |
| Değişiklik raporu imzasız ödenen bordro | 0 |
| Ayrılan personele yapılan ödeme | 0 |
