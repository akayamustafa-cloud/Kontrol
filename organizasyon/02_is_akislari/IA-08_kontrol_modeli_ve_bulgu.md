# IA-08 Kontrol Modeli ve Bulgu İnceleme

**Süreç sahibi (A):** R02 Mali İşler Direktörü · **Yürüten (R):** R12 İç Denetçi
**Danışılan (C):** R03 Finans Müdürü, R04 Satınalma Müdürü, R13 BT Yetki Yöneticisi
**Kontroller:** K28, K29, K30 · **Model:** `cikti/Hile_Denetim_Modeli.xlsx` (59 test)
**Kanıt klasörü:** `FINANS/08_IC_KONTROL_DENETIM`

## 1. Amaç ve kapsam

Bu depodaki hile denetim modelinin her ay çalıştırılması, bayrakların incelenmesi, bulguların aksiyona
bağlanması ve kontrol sisteminin (yetki, SoD, parametreler) periyodik gözden geçirilmesidir. Model diğer yedi
sürecin kontrollerinin **çalışıp çalışmadığını** veriden test eder. Her bayrak, `kontrol_matrisi.md` içindeki
test → kontrol eşlemesiyle sorumlu kontrol sahibine yönlenir.

**Temel ilke:** Bayrak, hile kanıtı değil inceleme önceliğidir (ISA 240). Bulguyu, ilgili işlemi onaylamamış
biri kapatır (F18 ↔ F06).

## 2. Akış

```mermaid
flowchart TD
    A([Ayın İG+3'ü]) --> B[R12: ERP dökümünü veri/*.csv'ye aktar]
    B --> C["R12: python src/calistir.py --gercek-veri"]
    C --> D[Çıktıları 01_Kontrol_Modeli_Ciktilari/YYYY-MM'e kopyala]
    D --> E[Risk_Panosu: Yüksek ve Orta riskli kayıtlar]
    E --> F{Seviye}
    F -->|Yüksek ≥ 8| G[10 iş günü içinde inceleme]
    F -->|Orta 4–7| H[Örneklem: %25, en az 10 kayıt]
    F -->|Düşük| I[İnceleme yok, trend izlenir]
    G & H --> J[Kontrol sahibine yönlendir<br/>Test_Kapsami sayfası]
    J --> K[Kontrol sahibi: açıklama + kanıt<br/>Bulgu inceleme formu]
    K --> L{R12 değerlendirmesi}
    L -->|Açıklandı – yanlış pozitif| M[Kapat; tekrar ediyorsa parametre önerisi → K30]
    L -->|Kontrol zafiyeti| N[Aksiyon planı, sahibi, tarih → 03_Aksiyon_Takibi]
    L -->|Hile şüphesi| O[R02 + R01'e gizli bildirim<br/>delil koruma, hukuk]
    M & N & O --> P[Aylık bulgu özeti → R02]
```

## 3. Adımlar

| No | Adım | Sorumlu | Çıktı | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | ERP dökümünü `veri/*.csv` biçiminde alma (aynı sütun başlıkları) | R12 (BT desteği R13) | CSV dosyaları | — | İG+3 |
| 2 | Modeli çalıştırma: `python src/calistir.py --gercek-veri` | R12 | Excel + `py_*.csv` | K28 | İG+3 |
| 3 | Fiili SoD analizi: `python src/organizasyon_uret.py` | R12 | `sod_fiili.csv`, `sod_fiili_analiz.md` | K29 | Çeyrek sonu |
| 4 | Çıktıların değiştirilemez kopyasını dosyalama | R12 | `01_Kontrol_Modeli_Ciktilari/YYYY-MM` | — | İG+3 |
| 5 | Yüksek riskli kayıtların kontrol sahiplerine atanması | R12 | Bulgu listesi | K28 | İG+4 |
| 6 | Kayıt bazında inceleme ve kanıt | Kontrol sahibi | Bulgu inceleme formu | K28 | Atamadan +10 iş günü |
| 7 | Değerlendirme ve sınıflandırma (yanlış pozitif / zafiyet / şüphe) | R12 | Form sonuç bölümü | K28 | +3 iş günü |
| 8 | Aylık bulgu özeti ve açık aksiyonlar | R12 → R02 | Özet rapor | — | İG+15 |
| 9 | Çeyreklik kullanıcı yetki ve SoD gözden geçirmesi | R12, R13 | SoD gözden geçirme formu | K29 | Çeyrek sonu +15 |
| 10 | Yıllık parametre (eşik/ağırlık) gözden geçirmesi | R12 önerir, R02 onaylar | Parametre onay kaydı | K30 | Ocak |

## 4. Bayrak inceleme rehberi

| Bayrak grubu | İlk bakılacak kanıt | Tipik yanlış pozitif |
|---|---|---|
| Mükerrer (T01, T02, T21) | İki ödemenin dekontları, tedarikçi ekstresi, iade kaydı | Taksitli sözleşme, sabit kira |
| Limit / bölme (T07, T08, T10) | Siparişler, ihtiyaç belgesi, onay log'u | Gerçekten ayrı ihtiyaçlar (belgelenmeli) |
| SoD (T09, G09) | ERP kullanıcı log'u, yetki tanımı | — (her zaman zafiyettir) |
| Hesaplama (T11–T14) | Fatura aslı, kur tablosu | Kuruş yuvarlama (tolerans içi) |
| Tedarikçi (G01–G08, T16–T18, T22, T23) | Açılış dosyası, GİB sorgusu, banka teyidi | Yeni ve hızlı büyüyen gerçek tedarikçi |
| İstatistik (T19, T20, T24, T25, S-serisi) | Kaydın ticari gerekçesi, sözleşme | Yıllık lisans, mevsimsel alım |
| Tahsilat (H01–H08) | Makbuz koçanı, müşteri talimatı, yatırma dekontu | Grup şirketi ödemesi (talimatlı) |
| Personel (P01–P04) | Nüfus kaydı, banka teyidi | Veri giriş hatası (yine de düzeltilmeli) |

## 5. Gizlilik ve delil

- Hile şüphesinde ilgili kişiyle görüşme yapılmaz, sistem erişimi R13 aracılığıyla sessizce kısıtlanır ve
  belgeler değiştirilemez kopya (PDF/hash) olarak saklanır.
- Bulgu formları "Gizli" etiketiyle `02_Bulgu_Inceleme` klasöründe tutulur. Erişim R12, R02 ve R01 ile sınırlıdır.

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Model aylık çalıştırma zamanında | %100 (İG+3) |
| Yüksek riskli bayrak inceleme süresi | ≤ 10 iş günü |
| Vadesi geçmiş aksiyon | 0 |
| Yanlış pozitif oranı (trend) | Azalan |
