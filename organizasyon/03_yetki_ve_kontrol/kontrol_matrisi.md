# Kontrol Matrisi (Risk ve Kontrol Matrisi – RCM)

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Her kontrol bir sürece, bir sahibe, bir kanıt klasörüne ve (varsa) Hile_Denetim_Modeli.xlsx içindeki izleyen testlere bağlıdır. Modelde bayrak üreten her test en az bir kontrole bağlıdır; böylece bir bayrağın hangi kontrolün başarısızlığına işaret ettiği bellidir.

## IA-01 Tedarikçi ana veri yönetimi

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K01 | Hayali / hatalı tedarikçi kaydı | Açılışta VKN algoritması + GİB mükellef sorgusu; IBAN mod-97 ve banka hesap sahibi teyidi | Önleyici | BT-bağımlı | Her işlem | R10 Ana Veri Sorumlusu | `01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri` | G01, G02, G03 |
| K02 | Tedarikçi ile personel arasında çıkar çatışması | Tedarikçi IBAN/adres/telefon bilgilerinin personel verisiyle karşılaştırılması | Tespit edici | Otomatik | Aylık | R12 İç Denetçi | `08_IC_KONTROL_DENETIM/01_Kontrol_Modeli_Ciktilari` | G04, G05, G06, G07, P04, S07 |
| K03 | Yaptırımlı kişi/kuruluşla işlem | Açılışta ve aylık yaptırım listesi taraması (tam ve bulanık eşleşme) | Önleyici | Otomatik | Her işlem + aylık | R10 Ana Veri Sorumlusu | `01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri` | G08, S08 |
| K04 | IBAN değiştirilerek ödeme saptırma (BEC dolandırıcılığı) | IBAN değişikliğinde kayıtlı telefondan bağımsız geri arama + Finans Müdürü onayı | Önleyici | Manuel | Her işlem | R03 Finans Müdürü | `01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri` | — |
| K05 | Uyuyan tedarikçi üzerinden ödeme | 12 ay işlem görmeyen tedarikçilerin pasife alınması ve pasif tedarikçiye ödemenin sistemce engellenmesi | Önleyici | BT-bağımlı | Çeyreklik | R10 Ana Veri Sorumlusu | `01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri` | T17 |
| K06 | Ana veriyi değiştiren kişinin ödemeyi yönlendirmesi | Ana veri değişiklik log'unun aylık gözden geçirilmesi; açan kullanıcı ≠ onaylayan | Tespit edici | Manuel | Aylık | R03 Finans Müdürü | `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme` | G09 |

## IA-02 Satınalmadan faturaya (P2P)

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K07 | Onay limitinin bölünerek atlatılması | Sipariş onayı yetki matrisine göre; ±5 gün içinde aynı tedarikçiye limit altı siparişlerin uyarısı; sözleşme limiti takibi | Önleyici | BT-bağımlı | Her işlem | R04 Satınalma Müdürü | `01_SATINALMA_BORCLAR/02_Siparisler` | T07, T08, T26 |
| K08 | Şişirilmiş fiyat/miktar, hatalı KDV | 3'lü eşleştirme (sipariş–mal kabul–fatura) ve matrah/KDV/brüt yeniden hesaplama | Önleyici | BT-bağımlı | Her işlem | R07 Muhasebe Uzmanı | `01_SATINALMA_BORCLAR/04_Faturalar` | T11, T12, T13 |
| K09 | Mükerrer fatura ödemesi | Aynı tedarikçi + normalize fatura no + tutar kontrolü; aynı tutar tekrarı raporu | Önleyici | Otomatik | Her işlem | R07 Muhasebe Uzmanı | `01_SATINALMA_BORCLAR/04_Faturalar` | T01, T02, T21 |
| K10 | Kesim hatası / ön ödeme / geriye tarihli tedarikçi | Fatura tarihi ≤ ödeme tarihi ve tedarikçi kayıt tarihi ≤ ödeme tarihi kontrolü | Tespit edici | Otomatik | Aylık | R07 Muhasebe Uzmanı | `04_GENEL_MUHASEBE/02_Ay_Sonu_Kapanis` | T15, T16 |

## IA-03 Ödeme ve hazine

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K11 | Kendi hazırladığı ödemeyi onaylama | ERP'de hazırlayan kullanıcı ödeme onayı veremez (sistem kuralı) | Önleyici | Otomatik | Sürekli | R13 BT Yetki Yöneticisi | `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme` | T09 |
| K12 | Yetki limitini aşan onay | Onaylayanın limiti ERP'de tanımlı; limit üstü ödeme bir üst kademeye yönlenir | Önleyici | Otomatik | Sürekli | R13 BT Yetki Yöneticisi | `00_YONETIM/02_Yetki_Matrisi` | T10, T07 |
| K13 | Tek kişinin bankadan ödeme çıkarması | İnternet bankacılığında çift imza: yükleyen ve gönderen farklı kullanıcı | Önleyici | BT-bağımlı | Sürekli | R03 Finans Müdürü | `03_HAZINE_BANKA/03_Odeme_Listeleri` | — |
| K14 | Kur manipülasyonu | Döviz ödemelerinde kullanılan kurun TCMB kuru ile karşılaştırılması (%0,5 tolerans) | Tespit edici | Otomatik | Her işlem | R05 Finans Şefi | `03_HAZINE_BANKA/04_Kur_Kayitlari` | T14 |
| K15 | Yetkisiz ödemenin gizlenmesi | Günlük banka mutabakatı onay yetkisi olmayan Muhasebe Personeli tarafından hazırlanır, Finans Şefi imzalar | Tespit edici | Manuel | Günlük | R05 Finans Şefi | `03_HAZINE_BANKA/02_Banka_Mutabakatlari` | — |
| K16 | Kontrol dışı zamanda işlem | Hafta sonu, resmi tatil ve mesai dışı ödemelerin haftalık gözden geçirilmesi | Tespit edici | Otomatik | Haftalık | R03 Finans Müdürü | `08_IC_KONTROL_DENETIM/01_Kontrol_Modeli_Ciktilari` | T03, T04, T05 |

## IA-04 Siparişten tahsilata (O2C)

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K17 | Lapping (tahsilatın başka müşteriye kaydırılması) | Ödeyen ≠ fatura müşterisi istisna raporu ve müşteri cari mutabakatı | Tespit edici | Otomatik | Haftalık | R05 Finans Şefi | `02_SATIS_ALACAKLAR/04_Cari_Mutabakat` | H01 |
| K18 | Fazla / mükerrer tahsilat kaydı | Tahsilat > fatura ve mükerrer tahsilat istisna raporu | Tespit edici | Otomatik | Haftalık | R05 Finans Şefi | `02_SATIS_ALACAKLAR/02_Tahsilatlar` | H06, H07 |
| K19 | Yetkisiz alacak iptali / iskonto | Alacak düzeltmeleri yetki matrisine göre onaylanır; aylık düzeltme raporu | Önleyici | BT-bağımlı | Her işlem | R03 Finans Müdürü | `02_SATIS_ALACAKLAR/05_Alacak_Duzeltmeleri` | — |

## IA-05 Kasa ve nakit yönetimi

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K20 | Makbuz kesilmeden tahsilat (skimming) | Makbuz numara serisi kontrolü; iptal makbuz asıllarının saklanması | Tespit edici | Otomatik | Haftalık | R05 Finans Şefi | `02_SATIS_ALACAKLAR/03_Kasa` | H04 |
| K21 | Nakdin geç yatırılması / geçici kullanımı | Nakit tahsilatın en geç 2 iş günü içinde bankaya yatırıldığının kontrolü | Tespit edici | Otomatik | Günlük | R05 Finans Şefi | `02_SATIS_ALACAKLAR/03_Kasa` | H02 |
| K22 | Kasa açığı, eşik altı nakit yapılandırma | Kasiyer dışı kişi tarafından sürpriz kasa sayımı; eşik altı ve yuvarlak nakit raporu | Tespit edici | Manuel | Haftalık (sürpriz) | R05 Finans Şefi | `02_SATIS_ALACAKLAR/03_Kasa` | H03, H05, H08 |

## IA-06 Ay sonu kapanış (R2R)

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K23 | Yönetimin kontrolü atlaması (manuel kayıt) | Manuel yevmiye fişlerinde hazırlayan ≠ onaylayan; tutar bandına göre onay | Önleyici | BT-bağımlı | Her işlem | R02 Mali İşler Direktörü | `04_GENEL_MUHASEBE/01_Yevmiye_Fisleri` | — |
| K24 | Mutabakatsız bakiye | Banka, cari ve ara hesap mutabakatlarının hazırlanması ve gözden geçirilmesi | Tespit edici | Manuel | Aylık | R02 Mali İşler Direktörü | `04_GENEL_MUHASEBE/03_Hesap_Mutabakatlari` | — |
| K25 | Dönem sonu manipülasyonu / anormal dağılım | Aylık analitik inceleme: tahmin sapması, Benford ve toplam testleri, korelasyon | Tespit edici | Otomatik | Aylık | R02 Mali İşler Direktörü | `04_GENEL_MUHASEBE/02_Ay_Sonu_Kapanis` | S01, S02, S03, S04, S05, S09 |

## IA-07 Bordro ve personel ana veri

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K26 | Hayalet personel | TCKN algoritması, IBAN doğrulama ve personeller arası ortak IBAN kontrolü | Önleyici | Otomatik | Her bordro | R11 Bordro Uzmanı | `06_BORDRO_PERSONEL/02_Bordro` | P01, P02, P03 |
| K27 | Yetkisiz ücret değişikliği | Giriş/çıkış/ücret değişiklik raporu İK dışında (Finans Müdürü) onaylanır | Önleyici | Manuel | Her bordro | R03 Finans Müdürü | `06_BORDRO_PERSONEL/02_Bordro` | — |

## IA-08 Kontrol modeli ve bulgu inceleme

| Kod | Risk | Kontrol | Tür | Yöntem | Sıklık | Sahibi | Kanıt | Model testi |
|---|---|---|---|---|---|---|---|---|
| K28 | Kural tabanlı kontrollerin kaçırdığı anomaliler | Kontrol modelinin aylık çalıştırılması; Yüksek riskli kayıtların 10 iş günü içinde incelenmesi | Tespit edici | Otomatik | Aylık | R12 İç Denetçi | `08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme` | T06, T18, T19, T20, T22, T23, T24, T25, G10, G11, G12, S06 |
| K29 | Birikmiş yetki / SoD çatışması | Çeyreklik kullanıcı yetki ve fiili SoD analizi (sod_fiili_analiz) | Tespit edici | Manuel | Çeyreklik | R12 İç Denetçi | `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme` | T09, G09 |
| K30 | Eşiklerin güncelliğini yitirmesi | Parametreler sayfasındaki eşik ve ağırlıkların yıllık gözden geçirilmesi ve onayı | Önleyici | Manuel | Yıllık | R02 Mali İşler Direktörü | `08_IC_KONTROL_DENETIM/05_Parametre_Onaylari` | — |

## Test → kontrol eşlemesi

| Test | Ad | Kontrol(ler) |
|---|---|---|
| T01 | Mükerrer ödeme (tam eşleşme) | K09 |
| T02 | Mükerrer ödeme (bulanık fatura no) | K09 |
| T03 | Hafta sonu ödemesi | K16 |
| T04 | Resmi tatil ödemesi | K16 |
| T05 | Mesai dışı kayıt | K16 |
| T06 | Yuvarlak tutar | K28 |
| T07 | Onay limitinin hemen altı | K07, K12 |
| T08 | Bölünmüş ödeme (limit kaçırma) | K07 |
| T09 | Görevler ayrılığı ihlali (oluşturan = onaylayan) | K11, K29 |
| T10 | Onay yetkisi aşımı | K12 |
| T11 | Matrah hesaplama hatası | K08 |
| T12 | KDV hesaplama hatası | K08 |
| T13 | Brüt tutar hatası | K08 |
| T14 | Kur / TL çevrim hatası | K14 |
| T15 | Fatura tarihi ödeme tarihinden sonra | K10 |
| T16 | Tedarikçi kaydından önce ödeme | K10 |
| T17 | Pasif tedarikçiye ödeme | K05 |
| T18 | Riskli tedarikçi (organizasyon testi) | K28 |
| T19 | Tedarikçi içi log-Z skoru aşımı | K28 |
| T20 | Genel aykırı değer (IQR uç çit) | K28 |
| T21 | Aynı tutarın tekrarı | K09 |
| T22 | Yeni tedarikçiye yüksek ödeme | K28 |
| T23 | Kabuk şirket örüntüsü (ardışık fatura no) | K28 |
| T24 | Benford uyumsuz tedarikçi | K28 |
| T25 | Göreli büyüklük faktörü (RSF) | K28 |
| T26 | Sözleşme limiti aşımı (kümülatif) | K07 |
| H01 | Lapping (ödeyen ≠ fatura müşterisi) | K17 |
| H02 | Nakdin bankaya geç yatırılması | K21 |
| H03 | Nakit raporlama eşiğinin hemen altı | K22 |
| H04 | Makbuz numarası boşluğu | K20 |
| H05 | Hafta sonu / tatil tahsilatı | K22 |
| H06 | Fazla tahsilat (tahsilat > fatura) | K18 |
| H07 | Mükerrer tahsilat kaydı | K18 |
| H08 | Yuvarlak nakit tahsilat | K22 |
| G01 | VKN kontrol hanesi geçersiz | K01 |
| G02 | Mükerrer VKN (çift tedarikçi kaydı) | K01 |
| G03 | IBAN mod-97 geçersiz | K01 |
| G04 | Tedarikçiler arası ortak IBAN | K02 |
| G05 | Tedarikçi IBAN = personel IBAN | K02 |
| G06 | Tedarikçi adresi = personel adresi | K02 |
| G07 | Tedarikçi telefonu = personel telefonu | K02 |
| G08 | Yaptırım listesi eşleşmesi | K03 |
| G09 | Tedarikçiyi açan kullanıcı ödemesini onaylıyor | K06, K29 |
| G10 | Ardışık fatura numarası (kabuk şirket) | K28 |
| G11 | Benford uyumsuzluğu (tedarikçi) | K28 |
| G12 | Yüksek yuvarlak tutar oranı | K28 |
| P01 | TCKN algoritması geçersiz | K26 |
| P02 | Personeller arası ortak IBAN | K26 |
| P03 | Personel IBAN geçersiz | K26 |
| P04 | Personel–tedarikçi bağlantısı | K02 |
| S01 | Benford ilk hane (popülasyon) | K25 |
| S02 | Benford ilk iki hane | K25 |
| S03 | Son iki hane tekdüzelik | K25 |
| S04 | Aylık tahmin sapması | K25 |
| S05 | Ödeme–tahsilat korelasyonu | K25 |
| S06 | Isolation Forest (çok değişkenli) | K28 |
| S07 | Varlık ağı (ortak IBAN/adres/telefon/VKN) | K02 |
| S08 | Bulanık ünvan eşleşmesi | K03 |
| S09 | Benford toplam (summation) testi | K25 |
