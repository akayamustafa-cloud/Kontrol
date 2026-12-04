# IA-03 Ödeme ve Hazine

**Süreç sahibi (A):** R03 Finans Müdürü · **Yürüten (R):** R08 Muhasebe Personeli, R07 Muhasebe Uzmanı, R05 Finans Şefi
**Kontroller:** K11, K12, K13, K14, K15, K16 · **Model testleri:** T03, T04, T05, T07, T09, T10, T14
**Kanıt klasörleri:** `03_HAZINE_BANKA/02_Banka_Mutabakatlari`, `03_Odeme_Listeleri`, `04_Kur_Kayitlari`

## 1. Amaç ve kapsam

Ödemeye hazır faturadan (IA-02 çıktısı) bankadan paranın çıkışına ve banka mutabakatına kadar olan akıştır.
Havale/EFT, çek ve DBS ödemelerini kapsar. Bordro ödemesi IA-07'dedir.

**Temel ilkeler:** Hazırlayan ≠ onaylayan ≠ mutabakatı hazırlayan. Bankadan çıkan her ödeme iki imza taşır.
Ödeme yalnızca haftalık ödeme gününde yapılır, istisnalar onaya tabidir.

## 2. Akış

```mermaid
flowchart TD
    A([Vadesi gelen onaylı faturalar]) --> B[R08: Ödeme talimatı / haftalık liste hazırlar · F05]
    B --> C{ERP: hazırlayan = onaylayan?<br/>K11}
    C -->|Evet| C1([Sistem engeller])
    C -->|Hayır| D{Tutar bandı · K12}
    D -->|≤ 50 bin| E[R07 onayı]
    D -->|50–100 bin| F[R05 onayı]
    D -->|100–250 bin| G[R03 onayı]
    D -->|> 250 bin| H[R02 / R01 / YK]
    E & F & G & H --> I{Döviz mi?}
    I -->|Evet| J[R05: TCMB kuru ile karşılaştırma · K14]
    I -->|Hayır| K
    J --> K[R08: Banka sistemine yükleme · 1. imza]
    K --> L[R03: Bankada gönderim · 2. imza · K13]
    L --> M[R08: Ertesi gün banka mutabakatı · F08]
    M --> N[R05: Mutabakatı gözden geçirir ve imzalar · K15]
    N --> O([Dosyalama: ODM + DEK + MUT])
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Vadesi gelen faturalardan haftalık ödeme listesi (her Çarşamba) | R08 | ERP ödeme önerisi | — | Salı 17:00 |
| 2 | Ödeme talimatı oluşturma; hazırlayan kullanıcı loglanır | R08 | ERP | K11 · T09 | — |
| 3 | Yetki matrisine göre onay; limit üstü otomatik üst kademeye | R07 / R05 / R03 / R02 / R01 | ERP iş akışı | K12 · T10, T07 | Çarşamba 12:00 |
| 4 | Dövizli ödemede kullanılan kurun TCMB döviz alış kuru ile karşılaştırılması (±%0,5) | R05 | `Kur_Kayitlari`, model T14 | K14 | Gönderim öncesi |
| 5 | Banka sistemine yükleme (1. imza) | R08 | İnternet bankacılığı | K13 | Çarşamba 14:00 |
| 6 | Gönderim (2. imza, A/B grubu imza yetkisine göre) | R03 (> 250 bin: R02/R01) | İnternet bankacılığı | K13 | Çarşamba 16:00 |
| 7 | Banka mutabakatı: ERP ödeme kaydı ↔ banka ekstresi | R08 | Mutabakat formu | K15 | Ertesi iş günü |
| 8 | Mutabakatın gözden geçirilmesi ve imzası | R05 | Mutabakat formu | K15 | Ertesi iş günü |
| 9 | Haftalık: hafta sonu, tatil ve mesai dışı ödeme raporunun incelenmesi | R03 | Model T03–T05 | K16 | Pazartesi |
| 10 | 13 haftalık nakit akış tahmininin güncellenmesi | R03 | Nakit akış modeli | — | Haftalık |

## 4. İstisnalar ve eskalasyon

- **Ödeme günü dışı (acil) ödeme:** Talep eden birim müdürü gerekçe yazar, R03 onaylar. Ayda 5'ten fazla acil
  ödeme R02'ye raporlanır. Acil ödeme limit ve SoD kurallarından muaf **değildir**.
- **Hafta sonu / tatil / mesai dışı işlem (T03–T05):** Planlı değilse 1 iş günü içinde R03'e açıklama yazılır.
- **Bankada tek imza ile ödeme denemesi** veya imza yetkisi dışında kullanıcı: Banka yetki tanımı derhal
  düzeltilir, R12'ye olay bildirilir.
- **Mutabakat farkı:** 3 iş günü içinde açıklanamayan her fark R03'e, 10 iş günü içinde açıklanamayan fark R02'ye
  eskale edilir.

## 5. Çek ve DBS

- Çek koçanları kasada kilitli tutulur; kullanılan, iptal edilen ve boş çek sayısı ayda bir R05 tarafından sayılır.
- İptal edilen çek "İPTAL" kaşesiyle aslı saklanır.
- DBS limitleri tedarikçi sözleşme limitini aşamaz (T26 ile izlenir).

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Öz onay (T09) | 0 |
| Yetki aşımı (T10) | 0 |
| Mutabakatın ertesi iş günü tamamlanma oranı | ≥ %98 |
| Acil ödeme oranı | ≤ %5 |
| Vadesinde ödeme oranı | ≥ %95 |
