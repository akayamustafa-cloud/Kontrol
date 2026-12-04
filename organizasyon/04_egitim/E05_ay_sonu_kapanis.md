# E05 · Ay Sonu Kapanış ve Mutabakatlar

**Hedef kitle:** R02, R05, R07 · **Süre:** 3 saat · **Yöntem:** Uygulamalı · **Tazeleme:** Yıllık (Eylül)
**Ön koşul:** E01 · **İlgili akış:** IA-06 · **Geçme notu:** %80

## Öğrenme hedefleri

1. İG+5 kapanış takvimini ve her günün çıktısını sayar.
2. Standarda uygun bir hesap mutabakat formu hazırlar ve gözden geçirir.
3. Riskli manuel yevmiye fişlerini seçme kriterlerini uygular (ISA 240 A44).
4. Aylık analitik incelemede tahmin sapması ve Benford sonuçlarını yorumlar.

## İçerik

### 1. Kapanış takvimi ve kesim (30 dk)
IA-06 §2 takvimi. Kesim hataları: Aralık'ta teslim alınıp Ocak'ta faturalanan mal (tahakkuk gerekir) ve fatura
tarihi ödemeden sonra olan kayıtlar (T15).

### 2. Mutabakat standardı (45 dk)
- Bağımsız kaynak şarttır. ERP'den alınan bir raporla ERP bakiyesi "mutabık" sayılmaz.
- Fark kalem kalem açıklanır. "Diğer farklar" satırı kabul edilmez.
- Hazırlayan ve gözden geçiren ayrı kişilerdir. Gözden geçiren, kanıtı **örnekleyerek** kontrol eder.

### 3. Manuel fiş incelemesi (45 dk)
ISA 240 A44 seçim kriterleri: dönem sonu ve kapanış sonrası kayıtlar, hafta sonu ve gece kayıtları, yuvarlak
tutarlar, nadir kullanılan hesap çiftleri, açıklaması boş veya belirsiz fişler, hazırlayan = onaylayan, üst
yönetimin girdiği fişler.

### 4. Analitik inceleme (30 dk)
- **S04 tahmin sapması:** Her ay yalnızca önceki aylarla `FORECAST.LINEAR` tahmini yapılır. %30 üstü sapma
  açıklanır.
- **S01/S02 Benford:** Popülasyon dağılımı. MAD sınıfı "uyumsuz" ise tutar aralıkları incelenir.
- **S05 korelasyon:** Ödemeler ile tahsilatların aylık birlikte hareketi. Kopma, nakit sıkışmasını veya kayıt
  dışılığı gösterebilir.

## Uygulama (30 dk)

1. `cikti/Hile_Denetim_Modeli.xlsx › Istatistik` sayfasında aylık tahmin sapması tablosunu bulun. Eşiği aşan ay
   var mı? Yönetim raporuna hangi açıklamayı yazardınız?
2. `Benford` sayfasında (veya `cikti/py_benford_detay.csv`) ilk iki hanede anlamlı sapmaları bulun. 45 ve 47'deki
   fazlalığın onay limiti 50.000 TL ile ilişkisi nedir? En büyük çıkıntı olan 85'in (Z = 5,3) kaynağı nedir?
   (İpucu: V030'a her ay ödenen 85.000 TL kira.) Bu ikisinden hangisi kontrol zafiyeti, hangisi açıklanabilir
   bir örüntüdür?
3. Bir banka hesabı için `06_sablonlar/ay_sonu_kapanis_kontrol_listesi.md` içindeki mutabakat satırını doldurun.

## Değerlendirme (6 soru)

1. Banka mutabakatını kim hazırlar, kim imzalar? Neden bu ayrım yapılır?
2. ERP yardımcı defter raporu ile ana hesap bakiyesi aynıysa hesap mutabık mıdır?
3. ISA 240'a göre riskli manuel fiş seçim kriterlerinden dördünü yazın.
4. 1,2 milyon TL'lik manuel yevmiye fişini kim onaylar?
5. Kapanıştan sonra döneme kayıt atmak gerekirse ne yapılır?
6. İlk iki hane Benford grafiğinde 48–49'da çıkıntı var. Hangi kontrolün zayıfladığını düşünürsünüz?

<details><summary>Cevap anahtarı</summary>

1: R08 hazırlar, R05 imzalar. Ödeme onay yetkisi olmayan kişinin hazırlaması, yetkisiz ödemenin gizlenmesini
önler (F06↔F08) · 2: Hayır, bağımsız kaynak gerekir · 3: Dönem sonu/kapanış sonrası, hafta sonu/gece, yuvarlak
tutar, nadir hesap çifti, açıklamasız, hazırlayan = onaylayan, üst yönetim fişi (herhangi dördü) · 4: R01 CFO ·
5: R02 onayıyla dönem açılır ve işlem loglanır · 6: Onay limitinin (50.000 TL) altında tutma eğilimi; K07/K12
ve T07/T08 incelenir.
</details>
