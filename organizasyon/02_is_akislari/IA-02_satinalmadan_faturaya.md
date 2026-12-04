# IA-02 Satınalmadan Faturaya (P2P)

**Süreç sahibi (A):** R04 Satınalma Müdürü · **Yürüten (R):** R06 Satınalma Şefi, R07 Muhasebe Uzmanı, R08 Muhasebe Personeli
**Kontroller:** K07, K08, K09, K10 · **Model testleri:** T01, T02, T07, T08, T11–T13, T15, T16, T21, T26
**Kanıt klasörleri:** `01_SATINALMA_BORCLAR/02_Siparisler`, `03_Mal_Kabul`, `04_Faturalar`

## 1. Amaç ve kapsam

Satınalma talebinden faturanın muhasebeleşmesine kadar olan akıştır. Ödeme IA-03'te başlar. Amaç, yalnızca
onaylı ihtiyaç için, yetkili kişinin onayladığı fiyattan, teslim alınmış mal/hizmetin faturasının bir kez
kaydedilmesidir.

**Temel ilkeler:** Siparişi veren mal kabul yapamaz (F02 ↔ F03). Faturayı kaydeden ödemeyi onaylayamaz
(F04 ↔ F06). Onay limiti siparişi bölerek atlatılamaz.

## 2. Akış

```mermaid
flowchart TD
    A([Talep eden birim: satınalma talebi]) --> B[R06: Teklif toplama<br/>25 bin TL üstü en az 3 teklif]
    B --> C[R06: Sipariş oluşturma]
    C --> D{Tutar bandı<br/>Yetki matrisi}
    D -->|≤ 100 bin| E[R06 onayı]
    D -->|100–250 bin| F[R04 onayı]
    D -->|> 250 bin| G[R02 / R01 / YK onayı]
    E & F & G --> H{ERP: ±5 gün aynı tedarikçi<br/>limit altı sipariş var mı? K07}
    H -->|Evet| I[Bir üst kademeye yönlenir]
    H -->|Hayır| J[Sipariş tedarikçiye]
    I --> J
    J --> K[Talep eden birim / depo:<br/>mal-hizmet kabul · F03]
    K --> L[R08: e-Fatura alımı ve kaydı · F04]
    L --> M{3'lü eşleştirme<br/>sipariş = kabul = fatura? K08}
    M -->|Fark > tolerans| N[R07: istisna çözümü<br/>tedarikçi / satınalma ile]
    N --> M
    M -->|Uyumlu| O{Mükerrer fatura kontrolü K09}
    O -->|Şüpheli| P[R07 inceleme, kayıt bekletilir]
    O -->|Temiz| Q([Fatura ödemeye hazır → IA-03])
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Satınalma talebi (bütçe kodu, masraf merkezi, gerekçe) | Talep eden birim | ERP talep | — | — |
| 2 | Teklif toplama: 25 bin TL üstü en az 3 teklif; tek kaynaksa gerekçe | R06 | Teklif karşılaştırma tablosu | — | 3 iş günü |
| 3 | Sipariş oluşturma ve yetki matrisine göre onay | R06 / R04 / R02 / R01 | ERP sipariş · `onay_yetki_matrisi.md` | K07 · T07, T08 | 1 iş günü |
| 4 | Sözleşme limiti kontrolü (kümülatif sipariş ≤ sözleşme limiti) | R04 | ERP / model `T_Odeme` T26 | K07 · T26 | Her sipariş |
| 5 | Mal/hizmet kabulü (sipariş vermeyen kişi) | Talep eden birim / depo | İrsaliye, kabul tutanağı | — | Teslimde |
| 6 | e-Fatura kaydı | R08 | ERP / e-Fatura portalı | — | 2 iş günü |
| 7 | 3'lü eşleştirme: miktar, birim fiyat, matrah, KDV, brüt | ERP + R07 istisna | ERP eşleştirme raporu | K08 · T11, T12, T13 | Kayıtta |
| 8 | Mükerrer fatura kontrolü (tam ve normalize fatura no, aynı tutar) | ERP + R07 | Model T01, T02, T21 | K09 | Kayıtta |
| 9 | Tarih kontrolü: fatura tarihi ≤ ödeme tarihi; tedarikçi kaydı ≤ fatura tarihi | ERP + R07 | Model T15, T16 | K10 | Ay sonu |

## 4. Toleranslar

| Kontrol | Tolerans | Kaynak |
|---|---|---|
| Matrah / KDV / brüt yeniden hesaplama | ±1 TL | `Parametreler › Hesap_Tol` |
| Fiyat farkı (sipariş ↔ fatura) | %2 veya 500 TL'den küçük olanı | Kurum politikası (varsayım) |
| Miktar farkı | 0 (eksik teslim ayrı kabul gerektirir) | — |

## 5. İstisnalar ve eskalasyon

- **Siparişsiz fatura** (kira, enerji, abonelik gibi): Yalnızca sözleşmeye bağlı kalemlerde kabul edilir. Fatura
  bütçe sahibinin onayıyla kaydedilir. Yıllık sözleşme tutarı yetki matrisine göre onaylanmış olmalıdır.
- **Acil satınalma:** Sipariş en geç 2 iş günü içinde sonradan oluşturulur ve bir üst kademe onaylar. Ayda 3'ten
  fazla acil sipariş veren birim R02'ye raporlanır.
- **Bölünmüş sipariş uyarısı (T08):** Uyarı kapatılamaz; bir üst kademe "tek ihtiyaç değil" gerekçesini yazarak onaylar.

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Siparişli fatura oranı (sözleşmeli kalemler hariç) | ≥ %95 |
| 3'lü eşleştirme ilk seferde uyum | ≥ %90 |
| Mükerrer ödeme (T01/T02 doğrulanmış) | 0 |
| Fatura kayıt süresi | ≤ 2 iş günü |
