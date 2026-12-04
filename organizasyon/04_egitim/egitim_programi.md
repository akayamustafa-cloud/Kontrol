# Eğitim Programı

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Eğitim modülleri rol bazında zorunludur. Her modül öğrenme hedefleri, içerik, bu depodaki verilerle uygulama ve cevap anahtarlı değerlendirme içerir. Geçme notu %80'dir; geçemeyen katılımcı 30 gün içinde tekrar eder. Katılım ve sınav kayıtları `FINANS/09_EGITIM/02_Katilim_ve_Sinav/{YYYY}` altında saklanır.

## Modüller

| Kod | Modül | Süre (saat) | Yöntem | Tazeleme | Doküman |
|---|---|---|---|---|---|
| E01 | İç kontrol, görevler ayrılığı ve hile farkındalığı | 3 | Sınıf + vaka | Yıllık | [E01_ic_kontrol_ve_hile_farkindaligi.md](E01_ic_kontrol_ve_hile_farkindaligi.md) |
| E02 | Tedarikçi ana veri ve kimlik doğrulama | 2 | Uygulamalı | Yıllık | [E02_tedarikci_ana_veri.md](E02_tedarikci_ana_veri.md) |
| E03 | Satınalmadan ödemeye ve onay yetkileri | 3 | Uygulamalı | Yıllık | [E03_satinalmadan_odemeye.md](E03_satinalmadan_odemeye.md) |
| E04 | Tahsilat, kasa ve nakit yönetimi | 2 | Uygulamalı | Yıllık | [E04_tahsilat_ve_kasa.md](E04_tahsilat_ve_kasa.md) |
| E05 | Ay sonu kapanış ve mutabakatlar | 3 | Uygulamalı | Yıllık | [E05_ay_sonu_kapanis.md](E05_ay_sonu_kapanis.md) |
| E06 | Kontrol modelini kullanma ve bulgu inceleme | 4 | Atölye | Yıllık + model değişikliğinde | [E06_kontrol_modeli_ve_bulgu_inceleme.md](E06_kontrol_modeli_ve_bulgu_inceleme.md) |
| E07 | İleri veri analitiği: Benford, Isolation Forest, ağ analizi | 4 | Atölye | 2 yılda bir | [E07_ileri_veri_analitigi.md](E07_ileri_veri_analitigi.md) |

## Rol × modül matrisi

**Z** zorunlu · boş: gerekmez

| Rol | E01 | E02 | E03 | E04 | E05 | E06 | E07 | Toplam saat |
|---|---|---|---|---|---|---|---|---|
| R01 CFO | Z |  |  |  |  | Z |  | 7 |
| R02 Mali İşler Direktörü | Z |  | Z |  | Z | Z |  | 13 |
| R03 Finans Müdürü | Z |  | Z | Z |  | Z |  | 12 |
| R04 Satınalma Müdürü | Z | Z | Z |  |  |  |  | 8 |
| R05 Finans Şefi | Z |  | Z | Z | Z |  |  | 11 |
| R06 Satınalma Şefi | Z | Z | Z |  |  |  |  | 8 |
| R07 Muhasebe Uzmanı | Z | Z | Z |  | Z |  |  | 11 |
| R08 Muhasebe Personeli | Z |  | Z | Z |  |  |  | 8 |
| R09 Kasiyer | Z |  |  | Z |  |  |  | 5 |
| R10 Ana Veri Sorumlusu | Z | Z |  |  |  |  |  | 5 |
| R11 Bordro Uzmanı | Z |  |  |  |  |  |  | 3 |
| R12 İç Denetçi | Z |  |  |  |  | Z | Z | 11 |
| R13 BT Yetki Yöneticisi | Z |  |  |  |  |  |  | 3 |

## İşe başlangıç planı (30-60-90 gün)

| Dönem | Hedef | Faaliyetler | Çıktı / kanıt |
|---|---|---|---|
| 1. hafta | Erişim ve tanışma | Rol tanımını okuma ve imzalama; ERP yetkisinin rol kataloğuna göre açılması (R13); E01 modülü | İmzalı rol tanımı, E01 sınav sonucu |
| 30 gün | Süreci gözlem altında yürütme | Rolünün iş akışlarını (IA-xx) okuma; rolüne ait zorunlu modüller; her işlemin kıdemli biri tarafından ikinci kontrolü | Modül sınav sonuçları, gözlem kontrol listesi |
| 60 gün | Bağımsız çalışma | İkinci kontrol örnekleme düşer (%20); sahibi olduğu kontrollerin kanıtını klasör yapısına göre dosyalama | Kanıt klasörü örneklemi (yöneticinin incelemesi) |
| 90 gün | Yetkinlik onayı | Yöneticiyle KPI değerlendirmesi; onay limiti varsa limitin sistemde aktive edilmesi | İmzalı yetkinlik formu; limit aktivasyon kaydı |

## Yıllık takvim

| Ay | Faaliyet |
|---|---|
| Ocak | Yetki matrisi ve parametre (K30) gözden geçirmesi sonrası E06 tazeleme |
| Mart | E01 yıllık hile farkındalığı (tüm finans + satınalma) |
| Haziran | E03 / E04 süreç tazelemeleri |
| Eylül | E02 ana veri ve E05 kapanış tazelemeleri |
| Kasım | E07 ileri analitik (2 yılda bir); yıl sonu kapanış hazırlığı |
