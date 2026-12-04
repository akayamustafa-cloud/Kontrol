# Rol Tanımları

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Her rol için amaç, sorumluluk, yetki limiti, sistemdeki faaliyetler (SoD analizinin girdisi), performans göstergeleri, yetkinlikler ve zorunlu eğitimler verilir. Rol kodları (R01–R13) tüm matrislerde ve iş akışlarında aynıdır.

## Organizasyon şeması

```mermaid
flowchart TD
  R01["CFO<br/>Finans Yönetimi"]
  R02["Mali İşler Direktörü<br/>Finans Yönetimi"]
  R03["Finans Müdürü<br/>Hazine"]
  R04["Satınalma Müdürü<br/>Satınalma"]
  R05["Finans Şefi<br/>Hazine"]
  R06["Satınalma Şefi<br/>Satınalma"]
  R07["Muhasebe Uzmanı<br/>Muhasebe"]
  R08["Muhasebe Personeli<br/>Muhasebe"]
  R09["Kasiyer<br/>Hazine"]
  R10["Ana Veri Sorumlusu<br/>Finans Operasyon"]
  R11["Bordro Uzmanı<br/>İnsan Kaynakları"]
  R12["İç Denetçi<br/>İç Denetim"]
  R13["BT Yetki Yöneticisi<br/>Bilgi Teknolojileri"]
  R01 --> R02
  R02 --> R03
  R03 --> R05
  R04 --> R06
  R02 --> R07
  R07 --> R08
  R05 --> R09
  R03 --> R10
```

Raporlama hattı finans dışında olan roller (Satınalma Müdürü, Bordro Uzmanı, İç Denetçi, BT Yetki Yöneticisi) şemada bağımsız gösterilir; bu bağımsızlık görevler ayrılığının parçasıdır.

## Özet

| Kod | Rol | Birim | Bağlı olduğu | Tek imza limiti (TL) | Faaliyetler | Mevcut kullanıcılar |
|---|---|---|---|---|---|---|
| R01 | CFO | Finans Yönetimi | Genel Müdür / Yönetim Kurulu | 5.000.000 | F06, F14 | U08 Selin Aydın |
| R02 | Mali İşler Direktörü | Finans Yönetimi | CFO | 1.000.000 | F06, F14 | U07 Hakan Öztürk |
| R03 | Finans Müdürü | Hazine | Mali İşler Direktörü | 250.000 | F06, F07 | U05 Burak Çelik |
| R04 | Satınalma Müdürü | Satınalma | Genel Müdür Yardımcısı (Operasyon) | 250.000 | F02 | U06 Zeynep Arslan |
| R05 | Finans Şefi | Hazine | Finans Müdürü | 100.000 | F06 | U04 Elif Şahin |
| R06 | Satınalma Şefi | Satınalma | Satınalma Müdürü | 100.000 | F02 | U03 Can Yılmaz |
| R07 | Muhasebe Uzmanı | Muhasebe | Mali İşler Direktörü | 50.000 | F06, F14 | U01 Ayşe Kaya, U02 Mehmet Demir |
| R08 | Muhasebe Personeli | Muhasebe | Muhasebe Uzmanı | — | F04, F05, F08, F13 | U09 Emre Koç, U10 Deniz Kurt |
| R09 | Kasiyer | Hazine | Finans Şefi | — | F11, F12 | K1–K4 |
| R10 | Ana Veri Sorumlusu | Finans Operasyon | Finans Müdürü | — | F01, F09 | — (atanmalı) |
| R11 | Bordro Uzmanı | İnsan Kaynakları | İK Müdürü | — | F15 | — (atanmalı) |
| R12 | İç Denetçi | İç Denetim | Denetim Komitesi | — | F18 | — (atanmalı) |
| R13 | BT Yetki Yöneticisi | Bilgi Teknolojileri | BT Müdürü | — | F17 | — (atanmalı) |


## R01 · CFO

**Birim:** Finans Yönetimi · **Bağlı olduğu:** Genel Müdür / Yönetim Kurulu · **Kademe:** Üst yönetim · **Tek imza limiti:** 5.000.000 TL

**Amaç.** Finans fonksiyonunun stratejisini, sermaye yapısını ve finansal raporlamanın doğruluğunu yönetim kuruluna karşı sahiplenmek.

**Sorumluluklar**

- Finans politikalarını ve onay yetki matrisini yönetim kurulu onayına sunmak
- Yıllık bütçe, finansman ve yatırım planını onaylamak
- Finansal tabloların ve iç kontrol sisteminin etkinliğini beyan etmek
- Yüksek riskli denetim bulgularında nihai karar vermek
- Bağımsız denetçi ve vergi müfettişleriyle üst düzey ilişkiyi yürütmek

**Sistemdeki faaliyetler**

- F06 Ödeme onayı
- F14 Yevmiye fişi onayı

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F02 Satınalma talebi / sipariş oluşturma, F04 Tedarikçi faturası kaydı, F05 Ödeme talimatı hazırlama, F08 Banka mutabakatı, F13 Yevmiye fişi hazırlama, F17 Kullanıcı ve yetki tanımlama (ERP), F18 Kontrol modeli bulgusunu kapatma

**Süreçlerdeki rolü (RACI):** IA-03 Ödeme ve hazine (**I**); IA-06 Ay sonu kapanış (R2R) (**I**); IA-08 Kontrol modeli ve bulgu inceleme (**I**)

**Performans göstergeleri:** Bütçe sapması (%); Nakit dönüşüm süresi (gün); Açık yüksek riskli bulgu sayısı; Bağımsız denetim görüşü (olumlu/şartlı)

**Yetkinlikler:** Kurumsal finansman; TFRS/BOBİ FRS; Risk yönetimi ve COSO; Liderlik

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E06 Kontrol modelini kullanma ve bulgu inceleme


## R02 · Mali İşler Direktörü

**Birim:** Finans Yönetimi · **Bağlı olduğu:** CFO · **Kademe:** Direktör · **Tek imza limiti:** 1.000.000 TL

**Amaç.** Muhasebe, hazine, vergi ve satınalma finans süreçlerinin günlük yönetimini ve dönem kapanışını sahiplenmek.

**Sorumluluklar**

- Aylık kapanış takvimini yönetmek ve kapanış paketini onaylamak
- 1 milyon TL'ye kadar ödemeleri ve manuel yevmiyeleri onaylamak
- Kontrol modeli Risk_Panosu'nu aylık gözden geçirip bulgu sahiplerini atamak
- Çeyreklik kullanıcı yetki ve SoD gözden geçirmesini onaylamak
- Vergi beyanlarının zamanında ve doğru verilmesini sağlamak

**Sistemdeki faaliyetler**

- F06 Ödeme onayı
- F14 Yevmiye fişi onayı

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F02 Satınalma talebi / sipariş oluşturma, F04 Tedarikçi faturası kaydı, F05 Ödeme talimatı hazırlama, F08 Banka mutabakatı, F13 Yevmiye fişi hazırlama, F17 Kullanıcı ve yetki tanımlama (ERP), F18 Kontrol modeli bulgusunu kapatma

**Sahibi olduğu kontroller:** K23 (Manuel yevmiye fişlerinde hazırlayan ≠ onaylayan; tutar band…), K24 (Banka, cari ve ara hesap mutabakatlarının hazırlanması ve gö…), K25 (Aylık analitik inceleme: tahmin sapması, Benford ve toplam t…), K30 (Parametreler sayfasındaki eşik ve ağırlıkların yıllık gözden…)

**Süreçlerdeki rolü (RACI):** IA-02 Satınalmadan faturaya (P2P) (**I**); IA-03 Ödeme ve hazine (**C**); IA-04 Siparişten tahsilata (O2C) (**I**); IA-06 Ay sonu kapanış (R2R) (**A**); IA-07 Bordro ve personel ana veri (**A**); IA-08 Kontrol modeli ve bulgu inceleme (**A**)

**Performans göstergeleri:** Kapanış süresi (iş günü); Zamanında beyan oranı (%); Bulgu kapanma süresi (gün); Mutabakatsız hesap sayısı

**Yetkinlikler:** Genel muhasebe ve VUK; Dönem sonu kapanış; İç kontrol tasarımı; Ekip yönetimi

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E03 Satınalmadan ödemeye ve onay yetkileri; E05 Ay sonu kapanış ve mutabakatlar; E06 Kontrol modelini kullanma ve bulgu inceleme


## R03 · Finans Müdürü

**Birim:** Hazine · **Bağlı olduğu:** Mali İşler Direktörü · **Kademe:** Müdür · **Tek imza limiti:** 250.000 TL

**Amaç.** Nakit, banka ve ödeme süreçlerini yöneterek likiditeyi korumak ve yetkisiz ödemeyi önlemek.

**Sorumluluklar**

- Haftalık ödeme listesini hazırlatmak ve 250 bin TL'ye kadar onaylamak
- Bankada 2. imza (ödeme gönderimi) yetkisini kullanmak
- Tedarikçi IBAN değişikliklerini geri arama kanıtıyla onaylamak
- 13 haftalık nakit akış tahminini güncellemek
- Yüksek riskli ödeme bayraklarının incelemesini yürütmek

**Sistemdeki faaliyetler**

- F06 Ödeme onayı
- F07 Bankada ödeme gönderimi (2. imza)

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F02 Satınalma talebi / sipariş oluşturma, F04 Tedarikçi faturası kaydı, F05 Ödeme talimatı hazırlama, F08 Banka mutabakatı, F17 Kullanıcı ve yetki tanımlama (ERP), F18 Kontrol modeli bulgusunu kapatma

**Sahibi olduğu kontroller:** K04 (IBAN değişikliğinde kayıtlı telefondan bağımsız geri arama +…), K06 (Ana veri değişiklik log'unun aylık gözden geçirilmesi; açan …), K13 (İnternet bankacılığında çift imza: yükleyen ve gönderen fark…), K16 (Hafta sonu, resmi tatil ve mesai dışı ödemelerin haftalık gö…), K19 (Alacak düzeltmeleri yetki matrisine göre onaylanır; aylık dü…), K27 (Giriş/çıkış/ücret değişiklik raporu İK dışında (Finans Müdür…)

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**C**); IA-03 Ödeme ve hazine (**A**); IA-04 Siparişten tahsilata (O2C) (**A**); IA-05 Kasa ve nakit yönetimi (**A**); IA-07 Bordro ve personel ana veri (**R**); IA-08 Kontrol modeli ve bulgu inceleme (**C**)

**Performans göstergeleri:** Nakit tahmin sapması (%); Zamanında ödeme oranı (%); Mükerrer ödeme adedi; IBAN değişikliğinde geri arama oranı (%)

**Yetkinlikler:** Nakit ve likidite yönetimi; Bankacılık ürünleri; Kur riski; Ödeme dolandırıcılığı (BEC)

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E03 Satınalmadan ödemeye ve onay yetkileri; E04 Tahsilat, kasa ve nakit yönetimi; E06 Kontrol modelini kullanma ve bulgu inceleme


## R04 · Satınalma Müdürü

**Birim:** Satınalma · **Bağlı olduğu:** Genel Müdür Yardımcısı (Operasyon) · **Kademe:** Müdür · **Tek imza limiti:** 250.000 TL

**Amaç.** Satınalmanın rekabetçi, şeffaf ve sözleşme limitleri içinde yapılmasını sağlamak.

**Sorumluluklar**

- Yeni tedarikçi açılış taleplerini iş gerekçesiyle onaylamak
- 250 bin TL'ye kadar satınalma siparişlerini onaylamak
- Sözleşme limitlerini (T26) izlemek ve yenilemeleri başlatmak
- Yıllık tedarikçi performans ve risk değerlendirmesi yapmak

**Sistemdeki faaliyetler**

- F02 Satınalma talebi / sipariş oluşturma

**Bu role verilemeyecek faaliyetler (SoD)**: F03 Mal / hizmet kabulü, F06 Ödeme onayı

**Sahibi olduğu kontroller:** K07 (Sipariş onayı yetki matrisine göre; ±5 gün içinde aynı tedar…)

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**A**); IA-02 Satınalmadan faturaya (P2P) (**A**); IA-08 Kontrol modeli ve bulgu inceleme (**C**)

**Performans göstergeleri:** Sözleşmeli harcama oranı (%); Teklif sayısı / sipariş; Sözleşme limiti aşımı adedi; Tedarikçi teslim performansı

**Yetkinlikler:** Satınalma ve ihale yönetimi; Sözleşme yönetimi; Tedarikçi riski; Etik

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E02 Tedarikçi ana veri ve kimlik doğrulama; E03 Satınalmadan ödemeye ve onay yetkileri


## R05 · Finans Şefi

**Birim:** Hazine · **Bağlı olduğu:** Finans Müdürü · **Kademe:** Şef · **Tek imza limiti:** 100.000 TL

**Amaç.** Ödeme ve tahsilat operasyonlarının günlük doğruluğunu ve banka mutabakatlarını sağlamak.

**Sorumluluklar**

- 100 bin TL'ye kadar ödemeleri onaylamak
- Muhasebe Personeli'nin hazırladığı günlük banka mutabakatını gözden geçirip imzalamak
- Tahsilat eşleştirme istisnalarını (H01, H06, H07) çözmek
- Kasa sayımlarını sürpriz olarak yapmak

**Sistemdeki faaliyetler**

- F06 Ödeme onayı

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F02 Satınalma talebi / sipariş oluşturma, F04 Tedarikçi faturası kaydı, F05 Ödeme talimatı hazırlama, F08 Banka mutabakatı, F17 Kullanıcı ve yetki tanımlama (ERP), F18 Kontrol modeli bulgusunu kapatma

**Sahibi olduğu kontroller:** K14 (Döviz ödemelerinde kullanılan kurun TCMB kuru ile karşılaştı…), K15 (Günlük banka mutabakatı onay yetkisi olmayan Muhasebe Person…), K17 (Ödeyen ≠ fatura müşterisi istisna raporu ve müşteri cari mut…), K18 (Tahsilat > fatura ve mükerrer tahsilat istisna raporu), K20 (Makbuz numara serisi kontrolü; iptal makbuz asıllarının sakl…), K21 (Nakit tahsilatın en geç 2 iş günü içinde bankaya yatırıldığı…), K22 (Kasiyer dışı kişi tarafından sürpriz kasa sayımı; eşik altı …)

**Süreçlerdeki rolü (RACI):** IA-03 Ödeme ve hazine (**R**); IA-04 Siparişten tahsilata (O2C) (**R**); IA-05 Kasa ve nakit yönetimi (**R**); IA-06 Ay sonu kapanış (R2R) (**C**)

**Performans göstergeleri:** Mutabakat farkı (TL); Eşleşmemiş tahsilat yaşı (gün); Kasa sayım farkı

**Yetkinlikler:** Banka işlemleri; Cari hesap yönetimi; Excel/veri analizi

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E03 Satınalmadan ödemeye ve onay yetkileri; E04 Tahsilat, kasa ve nakit yönetimi; E05 Ay sonu kapanış ve mutabakatlar


## R06 · Satınalma Şefi

**Birim:** Satınalma · **Bağlı olduğu:** Satınalma Müdürü · **Kademe:** Şef · **Tek imza limiti:** 100.000 TL

**Amaç.** Satınalma taleplerini siparişe dönüştürmek ve teklif sürecini yönetmek.

**Sorumluluklar**

- Satınalma siparişlerini oluşturmak ve 100 bin TL'ye kadar onaylamak
- En az 3 teklif kuralını uygulamak ve belgelemek
- Bölünmüş sipariş (T08) uyarılarını incelemek

**Sistemdeki faaliyetler**

- F02 Satınalma talebi / sipariş oluşturma

**Bu role verilemeyecek faaliyetler (SoD)**: F03 Mal / hizmet kabulü, F06 Ödeme onayı

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**C**); IA-02 Satınalmadan faturaya (P2P) (**R**)

**Performans göstergeleri:** Sipariş döngü süresi (gün); Teklif kuralı uyum oranı (%); Acil sipariş oranı (%)

**Yetkinlikler:** Satınalma operasyonu; Pazarlık; ERP satınalma modülü

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E02 Tedarikçi ana veri ve kimlik doğrulama; E03 Satınalmadan ödemeye ve onay yetkileri


## R07 · Muhasebe Uzmanı

**Birim:** Muhasebe · **Bağlı olduğu:** Mali İşler Direktörü · **Kademe:** Uzman · **Tek imza limiti:** 50.000 TL

**Amaç.** Muhasebe kayıtlarının doğruluğunu gözden geçirmek; 3'lü eşleştirme istisnalarını çözmek ve küçük tutarlı ödemeleri onaylamak.

**Sorumluluklar**

- 3'lü eşleştirme istisnalarını çözmek; Muhasebe Personeli'nin kaydettiği faturaları örneklemle gözden geçirmek
- 50 bin TL'ye kadar ödemeleri onaylamak (fatura kaydı ve talimat başkasınca yapılmış)
- 250 bin TL'ye kadar manuel yevmiye fişlerini onaylamak
- Ay sonu mutabakatlarını gözden geçirmek; KDV ve muhtasar beyan hazırlığını yürütmek

**Sistemdeki faaliyetler**

- F06 Ödeme onayı
- F14 Yevmiye fişi onayı

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F02 Satınalma talebi / sipariş oluşturma, F04 Tedarikçi faturası kaydı, F05 Ödeme talimatı hazırlama, F08 Banka mutabakatı, F13 Yevmiye fişi hazırlama, F17 Kullanıcı ve yetki tanımlama (ERP), F18 Kontrol modeli bulgusunu kapatma

**Sahibi olduğu kontroller:** K08 (3'lü eşleştirme (sipariş–mal kabul–fatura) ve matrah/KDV/brü…), K09 (Aynı tedarikçi + normalize fatura no + tutar kontrolü; aynı …), K10 (Fatura tarihi ≤ ödeme tarihi ve tedarikçi kayıt tarihi ≤ öde…)

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**I**); IA-02 Satınalmadan faturaya (P2P) (**R**); IA-03 Ödeme ve hazine (**R**); IA-06 Ay sonu kapanış (R2R) (**R**)

**Performans göstergeleri:** Fatura kayıt süresi (gün); Eşleştirme istisna oranı (%); Hatalı kayıt düzeltme adedi

**Yetkinlikler:** VUK ve KDV mevzuatı; e-Fatura / e-Defter; Hesap mutabakatı

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E02 Tedarikçi ana veri ve kimlik doğrulama; E03 Satınalmadan ödemeye ve onay yetkileri; E05 Ay sonu kapanış ve mutabakatlar


## R08 · Muhasebe Personeli

**Birim:** Muhasebe · **Bağlı olduğu:** Muhasebe Uzmanı · **Kademe:** Personel · **Tek imza limiti:** — TL

**Amaç.** Fatura, ödeme talimatı, banka mutabakatı ve günlük muhasebe kayıtlarını hazırlamak.

**Sorumluluklar**

- Tedarikçi faturalarını 3'lü eşleştirme sonrası kaydetmek
- Vadesi gelen onaylı faturalardan ödeme talimatı hazırlamak
- Günlük banka mutabakatını hazırlamak (onay yetkisi olmadığı için bağımsızdır)
- Tahsilatları banka hareketleriyle eşleştirmek; yevmiye fişi hazırlamak
- Belgeleri klasör yapısına göre arşivlemek

**Sistemdeki faaliyetler**

- F04 Tedarikçi faturası kaydı
- F05 Ödeme talimatı hazırlama
- F08 Banka mutabakatı
- F13 Yevmiye fişi hazırlama

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F06 Ödeme onayı, F12 Nakdin fiziki muhafazası (kasa), F14 Yevmiye fişi onayı

**Süreçlerdeki rolü (RACI):** IA-03 Ödeme ve hazine (**R**); IA-04 Siparişten tahsilata (O2C) (**R**); IA-06 Ay sonu kapanış (R2R) (**R**)

**Performans göstergeleri:** Talimat hata oranı (%); Arşiv uyum oranı (%)

**Yetkinlikler:** Temel muhasebe; ERP kullanımı; Belge yönetimi

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E03 Satınalmadan ödemeye ve onay yetkileri; E04 Tahsilat, kasa ve nakit yönetimi


## R09 · Kasiyer

**Birim:** Hazine · **Bağlı olduğu:** Finans Şefi · **Kademe:** Personel · **Tek imza limiti:** — TL

**Amaç.** Nakit ve çek tahsilatlarını makbuzla kayıt altına almak ve aynı gün bankaya yatırmak.

**Sorumluluklar**

- Her tahsilat için seri numaralı makbuz kesmek
- Nakdi en geç 2 iş günü içinde bankaya yatırmak (H02)
- Gün sonu kasa raporunu hazırlamak; iptal makbuzları saklamak

**Sistemdeki faaliyetler**

- F11 Tahsilat kaydı ve makbuz kesme
- F12 Nakdin fiziki muhafazası (kasa)

**Bu role verilemeyecek faaliyetler (SoD)**: F08 Banka mutabakatı, F10 Satış faturası düzeltme (iptal, iade, iskonto)

> **Not:** F11+F12 birlikte: küçük kasada kabul edilen çatışma. Telafi edici kontrol K20, K21, K22.

**Süreçlerdeki rolü (RACI):** IA-05 Kasa ve nakit yönetimi (**R**)

**Performans göstergeleri:** Kasa sayım farkı (TL); Yatırma gecikmesi (gün); Makbuz boşluğu adedi

**Yetkinlikler:** Nakit işlemleri; Sahte para / çek farkındalığı

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E04 Tahsilat, kasa ve nakit yönetimi


## R10 · Ana Veri Sorumlusu

**Birim:** Finans Operasyon · **Bağlı olduğu:** Finans Müdürü · **Kademe:** Uzman · **Tek imza limiti:** — TL

**Amaç.** Tedarikçi ve müşteri ana verisini tek elden, doğrulanmış ve izlenebilir biçimde yönetmek. (ÖNERİLEN YENİ ROL – bugün tedarikçiler muhasebe personeli tarafından açılıyor.)

**Sorumluluklar**

- Satınalma onaylı talep olmadan tedarikçi açmamak
- VKN, IBAN ve yaptırım kontrollerini (K01, K03) açılış anında yapmak
- IBAN değişikliğinde kayıtlı telefondan geri arama yapmak (K04)
- 12 ay işlem görmeyen tedarikçileri pasife almak (K05)

**Sistemdeki faaliyetler**

- F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil)
- F09 Müşteri ana veri / kredi limiti

**Bu role verilemeyecek faaliyetler (SoD)**: F05 Ödeme talimatı hazırlama, F06 Ödeme onayı, F10 Satış faturası düzeltme (iptal, iade, iskonto), F17 Kullanıcı ve yetki tanımlama (ERP)

**Sahibi olduğu kontroller:** K01 (Açılışta VKN algoritması + GİB mükellef sorgusu; IBAN mod-97…), K03 (Açılışta ve aylık yaptırım listesi taraması (tam ve bulanık …), K05 (12 ay işlem görmeyen tedarikçilerin pasife alınması ve pasif…)

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**R**)

**Performans göstergeleri:** Açılışta eksik belge oranı (%); Geri arama kanıtı oranı (%); Mükerrer kayıt adedi

**Yetkinlikler:** Ana veri yönetimi; VKN/IBAN doğrulama; KVKK

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E02 Tedarikçi ana veri ve kimlik doğrulama


## R11 · Bordro Uzmanı

**Birim:** İnsan Kaynakları · **Bağlı olduğu:** İK Müdürü · **Kademe:** Uzman · **Tek imza limiti:** — TL

**Amaç.** Bordroyu doğru hesaplamak; personel ana verisini İK onaylı belgelerle güncellemek.

**Sorumluluklar**

- İşe giriş/çıkış ve ücret değişikliklerini belgeye dayanarak kaydetmek
- Bordroyu hesaplamak; onayı Finans'a sunmak (kendisi onaylamaz)
- Personel TCKN/IBAN doğrulamasını yapmak (K26)

**Sistemdeki faaliyetler**

- F15 Personel ana veri (TCKN, IBAN, ücret)

**Bu role verilemeyecek faaliyetler (SoD)**: F16 Bordro hesaplama / onay

**Sahibi olduğu kontroller:** K26 (TCKN algoritması, IBAN doğrulama ve personeller arası ortak …)

**Süreçlerdeki rolü (RACI):** IA-07 Bordro ve personel ana veri (**R**)

**Performans göstergeleri:** Bordro düzeltme adedi; SGK bildirge zamanında oranı (%)

**Yetkinlikler:** İş ve SGK mevzuatı; Bordro yazılımı; KVKK

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı


## R12 · İç Denetçi

**Birim:** İç Denetim · **Bağlı olduğu:** Denetim Komitesi · **Kademe:** Uzman · **Tek imza limiti:** — TL

**Amaç.** Kontrollerin etkinliğini bağımsız olarak test etmek; kontrol modelini çalıştırmak ve bulguları raporlamak.

**Sorumluluklar**

- Kontrol modelini aylık çalıştırmak ve Risk_Panosu'nu yayımlamak (K28)
- Çeyreklik SoD ve kullanıcı yetki analizini yapmak (K29)
- Parametreleri yıllık gözden geçirmeyi önermek (K30)
- Bulguların kapanışını doğrulamak (kendisi işlem yapmaz)

**Sistemdeki faaliyetler**

- F18 Kontrol modeli bulgusunu kapatma

**Bu role verilemeyecek faaliyetler (SoD)**: F06 Ödeme onayı

**Sahibi olduğu kontroller:** K02 (Tedarikçi IBAN/adres/telefon bilgilerinin personel verisiyle…), K28 (Kontrol modelinin aylık çalıştırılması; Yüksek riskli kayıtl…), K29 (Çeyreklik kullanıcı yetki ve fiili SoD analizi (sod_fiili_an…)

**Süreçlerdeki rolü (RACI):** IA-01 Tedarikçi ana veri yönetimi (**I**); IA-02 Satınalmadan faturaya (P2P) (**I**); IA-03 Ödeme ve hazine (**I**); IA-04 Siparişten tahsilata (O2C) (**I**); IA-05 Kasa ve nakit yönetimi (**I**); IA-06 Ay sonu kapanış (R2R) (**I**); IA-07 Bordro ve personel ana veri (**I**); IA-08 Kontrol modeli ve bulgu inceleme (**R**)

**Performans göstergeleri:** Planlanan denetim gerçekleşme (%); Bulgu tekrar oranı (%); Modelin yanlış pozitif oranı

**Yetkinlikler:** IIA standartları; Veri analitiği (Python/Excel); Hile incelemesi (ACFE)

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı; E06 Kontrol modelini kullanma ve bulgu inceleme; E07 İleri veri analitiği: Benford, Isolation Forest, ağ analizi


## R13 · BT Yetki Yöneticisi

**Birim:** Bilgi Teknolojileri · **Bağlı olduğu:** BT Müdürü · **Kademe:** Uzman · **Tek imza limiti:** — TL

**Amaç.** ERP kullanıcılarını ve yetkilerini onaylı talebe göre tanımlamak; finansal işlem yapmamak.

**Sorumluluklar**

- Yetki taleplerini rol kataloğuna göre uygulamak
- İşten ayrılanların erişimini aynı gün kapatmak
- Çeyreklik yetki raporunu İç Denetim'e sağlamak

**Sistemdeki faaliyetler**

- F17 Kullanıcı ve yetki tanımlama (ERP)

**Bu role verilemeyecek faaliyetler (SoD)**: F01 Tedarikçi ana veri oluşturma / değiştirme (IBAN dahil), F06 Ödeme onayı

**Sahibi olduğu kontroller:** K11 (ERP'de hazırlayan kullanıcı ödeme onayı veremez (sistem kura…), K12 (Onaylayanın limiti ERP'de tanımlı; limit üstü ödeme bir üst …)

**Süreçlerdeki rolü (RACI):** IA-08 Kontrol modeli ve bulgu inceleme (**C**)

**Performans göstergeleri:** Ayrılan personel erişim kapama süresi (saat); Rol dışı yetki adedi

**Yetkinlikler:** ERP yetki yönetimi; Bilgi güvenliği (ISO 27001)

**Zorunlu eğitimler:** E01 İç kontrol, görevler ayrılığı ve hile farkındalığı
