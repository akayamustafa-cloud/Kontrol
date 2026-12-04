# IA-01 Tedarikçi Ana Veri Yönetimi

**Süreç sahibi (A):** R04 Satınalma Müdürü · **Yürüten (R):** R10 Ana Veri Sorumlusu
**Kontroller:** K01, K02, K03, K04, K05, K06 · **Model testleri:** G01–G09, P04, S07, S08, T16, T17
**Kanıt klasörü:** `FINANS/01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri`

## 1. Amaç ve kapsam

Tedarikçi kaydı, ödemenin nereye gideceğini belirler. Hayali tedarikçi, sahte IBAN ve çıkar çatışması
hileleri bu adımda başlar (ACFE: *shell company*, *billing schemes*). Bu akış tedarikçi açılışını, banka
bilgisi değişikliğini ve tedarikçinin pasife alınmasını kapsar. Müşteri ana verisi de aynı ilkelerle,
R10 tarafından yönetilir.

**Temel ilke:** Tedarikçiyi açan kişi ödeme talimatı hazırlayamaz ve ödeme onaylayamaz (SoD F01 ↔ F05/F06).

## 2. Akış

```mermaid
flowchart TD
    A([Talep eden birim]) -->|Tedarikçi açılış formu + iş gerekçesi| B{R04 Satınalma Müdürü<br/>talebi onaylar mı?}
    B -->|Hayır| X([Talep reddi, talep edene bildirim])
    B -->|Evet| C[R10: VKN algoritması + GİB mükellef sorgusu<br/>K01]
    C --> D[R10: IBAN mod-97 + banka hesap sahibi teyidi<br/>K01]
    D --> E[R10: Yaptırım listesi taraması<br/>K03]
    E --> F[R10: Personel verisiyle IBAN/adres/telefon karşılaştırması<br/>K02]
    F --> G{Uyuşmazlık var mı?}
    G -->|Evet| H[R03 Finans Müdürü + R12 İç Denetçi<br/>inceleme]
    H -->|Açıklanamadı| X
    H -->|Açıklandı ve belgelendi| I
    G -->|Hayır| I[R10: ERP kaydı, durum = Aktif]
    I --> J[Belgeler TED türüyle dosyalanır]
    J --> K([Tedarikçi siparişe açık])
```

### Banka bilgisi (IBAN) değişikliği

```mermaid
flowchart LR
    A([Tedarikçiden değişiklik talebi]) --> B[R10: Talebi kaydeder,<br/>ERP'ye GİRMEZ]
    B --> C[R10: ERP'de KAYITLI telefondan geri arama<br/>talepteki numara kullanılmaz · K04]
    C --> D{Teyit edildi mi?}
    D -->|Hayır| E([Red + R03 ve R12'ye olay bildirimi])
    D -->|Evet| F[R03 Finans Müdürü onayı]
    F --> G[R10: ERP güncellemesi]
    G --> H[İlk ödeme öncesi tedarikçiye<br/>bilgilendirme e-postası]
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Açılış talebi: ünvan, VKN, vergi dairesi, adres, telefon, IBAN, kategori, sözleşme limiti, iş gerekçesi | Talep eden birim | Tedarikçi açılış formu (`06_sablonlar/tedarikci_acilis_formu.md`) | — | — |
| 2 | Talebin iş gerekçesi ve mükerrer tedarikçi olup olmadığı yönünden onayı | R04 | ERP iş akışı | K07 (dolaylı) | 1 iş günü |
| 3 | VKN kontrol hanesi ve GİB mükellef sorgusu; mükerrer VKN taraması | R10 | GİB İnteraktif VD, ERP | K01 · G01, G02 | Aynı gün |
| 4 | IBAN mod-97 kontrolü; hesap sahibinin tedarikçi ünvanı olduğunun banka teyidi | R10 | Banka IBAN doğrulama servisi | K01 · G03, G04 | Aynı gün |
| 5 | Yaptırım listesi taraması (tam + bulanık ünvan) | R10 | `dis_veri/yaptirim.csv` / tarama aracı | K03 · G08, S08 | Aynı gün |
| 6 | Personel IBAN/adres/telefon karşılaştırması | R10 | Kontrol modeli `T_Org` | K02 · G05–G07, P04 | Aynı gün |
| 7 | ERP kaydı; açan kullanıcı otomatik loglanır | R10 | ERP | K06 · G09 | Aynı gün |
| 8 | Belgelerin dosyalanması (vergi levhası, imza sirküleri, IBAN teyidi, tarama çıktıları) | R10 | Klasör `01_Tedarikci_Ana_Veri/<TedarikciID>` | — | 1 iş günü |
| 9 | Aylık: ana veri değişiklik log'u gözden geçirmesi | R03 | ERP log raporu | K06 | Ay sonu +5 iş günü |
| 10 | Çeyreklik: 12 ay işlem görmeyen tedarikçilerin pasife alınması | R10 | ERP | K05 · T17 | Çeyrek sonu +10 iş günü |

## 4. İstisnalar ve eskalasyon

- **Acil tedarikçi açılışı:** Yalnızca Mali İşler Direktörü'nün yazılı onayıyla, K01 ve K03 tamamlanmadan
  **açılamaz**. Acil durum yalnızca 2. adımı hızlandırır.
- **Yaptırım eşleşmesi:** Olası eşleşmede kayıt dondurulur, R12 İç Denetçi ve hukuk birimine 24 saat içinde
  bildirilir. Tedarikçiye gerekçe açıklanmaz.
- **Tedarikçi = personel bağlantısı (G05–G07):** Otomatik red değildir; ilgili personelin çıkar çatışması
  beyanı alınır ve satınalma sürecinden çekilmesi sağlanır. Karar R02 tarafından verilir.
- **IBAN değişikliği e-postayla geldiyse** ve geri arama yapılamıyorsa değişiklik yapılmaz. Bu, iş e-postası
  ele geçirme (BEC) dolandırıcılığına karşı birincil kontroldür.

## 5. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Eksik belgeyle açılan tedarikçi oranı | %0 |
| IBAN değişikliklerinde geri arama kanıtı oranı | %100 |
| Modelde G01–G08 bayrağı alan aktif tedarikçi | 0 |
| Açılış süresi (talep → aktif) | ≤ 3 iş günü |

## 6. Mevcut durum notu

`sod_fiili_analiz.md` bugün tedarikçilerin Muhasebe Personeli (U09, U10) ile satınalma kullanıcıları (U03, U06)
tarafından açıldığını gösteriyor. U03 kendi açtığı tedarikçinin 33 ödemesini onaylamış (G09). Bu akışın
uygulanması için önce **R10 Ana Veri Sorumlusu** rolü atanmalı ve F01 yetkisi diğer kullanıcılardan
alınmalıdır.
