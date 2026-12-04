# IA-06 Ay Sonu Kapanış (R2R)

**Süreç sahibi (A):** R02 Mali İşler Direktörü · **Yürüten (R):** R07 Muhasebe Uzmanı, R08 Muhasebe Personeli
**Kontroller:** K10, K23, K24, K25 · **Model testleri:** T15, T16, S01–S05, S09
**Kanıt klasörleri:** `04_GENEL_MUHASEBE/01_Yevmiye_Fisleri`, `02_Ay_Sonu_Kapanis/{YYYY}-{MM}`, `03_Hesap_Mutabakatlari`

## 1. Amaç ve kapsam

Ayın kayıtlarının tamamlanması, tahakkukların yapılması, bakiyelerin mutabakatı, analitik incelemesi ve yönetim
raporunun yayımlanmasıdır. Hedef kapanış süresi **iş günü 5 (İG+5)**'tir.

**Temel ilke:** Manuel yevmiye fişini hazırlayan onaylayamaz (F13 ↔ F14). Manuel kayıtlar, yönetimin kontrolü
atlaması (*management override*, ISA 240) riskinin ana aracıdır.

## 2. Kapanış takvimi

| İş günü | Kayıt | Mutabakat | İnceleme | Raporlama |
|---|---|---|---|---|
| İG+1 | Kesim (cut-off) | — | — | — |
| İG+2 | Tahakkuk, kur değerlemesi, amortisman | Banka mutabakatları | — | — |
| İG+3 | Gecikmiş kayıtlar | Cari ve ara hesaplar | Kontrol modeli çalıştırma (IA-08) | — |
| İG+4 | Düzeltme kayıtları | Mutabakatların gözden geçirilmesi | Analitik inceleme, manuel fiş raporu | — |
| İG+5 | Dönem kilitlenir | — | — | Yönetim raporu, R02 onayı |

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Kesim: son gün teslim/fatura/tahsilatların doğru döneme alınması | R08 | Kesim kontrol listesi | K10 · T15 | İG+1 |
| 2 | Tahakkuklar (fatura beklenen giderler, prim, faiz) | R08 hazırlar, R07 onaylar | Yevmiye fişi + hesaplama | K23 | İG+2 |
| 3 | Kur değerlemesi (TCMB ay sonu döviz alış) | R08 hazırlar, R07 onaylar | Kur tablosu | K23 | İG+2 |
| 4 | Banka mutabakatları (tüm hesaplar) | R08 hazırlar, R05 imzalar | Mutabakat formu | K15, K24 | İG+2 |
| 5 | Cari, ara hesap, KDV, SGK hesapları mutabakatı | R08 hazırlar, R07 gözden geçirir | Hesap mutabakat formu | K24 | İG+4 |
| 6 | Manuel fiş raporu: hazırlayan = onaylayan, hafta sonu/gece kaydı, yuvarlak tutar, nadir hesap çifti | R07, > 250 bin R02 | ERP fiş raporu | K23 | İG+4 |
| 7 | Analitik inceleme: aylık tahmin sapması, Benford, ödeme–tahsilat korelasyonu | R07 hazırlar, R02 gözden geçirir | Model `Istatistik`, `Benford` sayfaları | K25 · S01–S05, S09 | İG+4 |
| 8 | Kontrol modeli aylık çalıştırma (IA-08) | R12 | `Hile_Denetim_Modeli.xlsx` | K28 | İG+4 |
| 9 | Kapanış kontrol listesinin imzalanması ve yönetim raporu | R02 | `06_sablonlar/ay_sonu_kapanis_kontrol_listesi.md` | — | İG+5 |

## 4. Hesap mutabakatı standardı

Her bilanço hesabı için mutabakat formu şunları içerir: ERP bakiyesi, bağımsız kaynak (ekstre, mutabakat mektubu,
yardımcı defter), fark, farkın kalem kalem açıklaması, düzeltme kaydı numarası, hazırlayan ve gözden geçiren
imzası, tarih. **Açıklanmayan fark "önemsiz" diye kapatılamaz.** Önemlilik eşiğini R02 yıllık olarak belirler.

## 5. İstisnalar ve eskalasyon

- İG+5'e yetişmeyen mutabakat, kapanış raporunda "açık kalem" olarak gösterilir. İki ay üst üste açık kalan
  hesap R01'e raporlanır.
- Kapanıştan sonra döneme kayıt atılması (dönem açma) yalnızca R02 onayıyla yapılır ve loglanır.
- S04 tahmin sapması > %30 olan aylarda yönetim raporuna sapma açıklaması eklenir.

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Kapanış süresi | ≤ İG+5 |
| Mutabakatsız hesap sayısı | 0 |
| Kapanış sonrası düzeltme kaydı | ≤ 2 / ay |
| Öz onaylı manuel fiş | 0 |
