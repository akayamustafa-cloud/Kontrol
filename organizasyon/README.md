# Finans Organizasyonu: İş Akışları, Roller, Eğitim ve Klasör Yapısı

Bu klasör, `cikti/Hile_Denetim_Modeli.xlsx` kontrol modelinin dayandığı **kurumsal çerçeveyi** tanımlar: kim
neyi yapar, kim onaylar, hangi kontrol hangi riski karşılar, kanıt nerede tutulur ve personel nasıl eğitilir.
Modeldeki her test bir kontrole, her kontrol bir sürece, bir sahibe ve bir klasöre bağlıdır.

```
Rol (R01–R13) ──yapar──▶ Faaliyet (F01–F18) ──SoD kuralı──▶ Çatışma
     │                                                     │
     └─sahibidir─▶ Kontrol (K01–K30) ◀──izler── Model testi (T/H/G/P/S, 59 adet)
                        │
                        ├─ ait olduğu süreç ─▶ İş akışı (IA-01–IA-08)
                        └─ kanıtı ─────────▶ Klasör (FINANS/…)
Rol ──zorunlu──▶ Eğitim modülü (E01–E07)
```

## İçerik

| Bölüm | Dosya | Tür |
|---|---|---|
| **Rol tanımları** | [01_rol_tanimlari.md](01_rol_tanimlari.md): 13 rol, organizasyon şeması, sorumluluk, limit, KPI, yetkinlik | Üretilir |
| **İş akışları** | [IA-01 Tedarikçi ana veri](02_is_akislari/IA-01_tedarikci_ana_veri.md) · [IA-02 Satınalmadan faturaya](02_is_akislari/IA-02_satinalmadan_faturaya.md) · [IA-03 Ödeme ve hazine](02_is_akislari/IA-03_odeme_ve_hazine.md) · [IA-04 Siparişten tahsilata](02_is_akislari/IA-04_siparisten_tahsilata.md) · [IA-05 Kasa ve nakit](02_is_akislari/IA-05_kasa_ve_nakit.md) · [IA-06 Ay sonu kapanış](02_is_akislari/IA-06_ay_sonu_kapanis.md) · [IA-07 Bordro ve personel](02_is_akislari/IA-07_bordro_ve_personel.md) · [IA-08 Kontrol modeli ve bulgu](02_is_akislari/IA-08_kontrol_modeli_ve_bulgu.md) | Elle yazılır |
| **Yetki ve kontrol** | [Onay yetki matrisi](03_yetki_ve_kontrol/onay_yetki_matrisi.md) · [Görevler ayrılığı](03_yetki_ve_kontrol/gorevler_ayriligi.md) · [Fiili SoD analizi](03_yetki_ve_kontrol/sod_fiili_analiz.md) · [RACI](03_yetki_ve_kontrol/raci.md) · [Kontrol matrisi](03_yetki_ve_kontrol/kontrol_matrisi.md) | Üretilir |
| **Eğitim** | [Eğitim programı](04_egitim/egitim_programi.md) (rol × modül, 30-60-90, yıllık takvim) ve 7 modül: [E01](04_egitim/E01_ic_kontrol_ve_hile_farkindaligi.md) · [E02](04_egitim/E02_tedarikci_ana_veri.md) · [E03](04_egitim/E03_satinalmadan_odemeye.md) · [E04](04_egitim/E04_tahsilat_ve_kasa.md) · [E05](04_egitim/E05_ay_sonu_kapanis.md) · [E06](04_egitim/E06_kontrol_modeli_ve_bulgu_inceleme.md) · [E07](04_egitim/E07_ileri_veri_analitigi.md) | Program üretilir, modüller elle |
| **Klasör yapısı** | [05_klasor_yapisi.md](05_klasor_yapisi.md): ağaç, saklama süreleri, erişim, adlandırma kuralı | Üretilir |
| **Şablonlar** | [Tedarikçi açılış](06_sablonlar/tedarikci_acilis_formu.md) · [IBAN geri arama](06_sablonlar/iban_degisikligi_geri_arama_formu.md) · [Kasa sayım](06_sablonlar/kasa_sayim_tutanagi.md) · [Bulgu inceleme](06_sablonlar/bulgu_inceleme_formu.md) · [Kapanış kontrol listesi](06_sablonlar/ay_sonu_kapanis_kontrol_listesi.md) · [SoD gözden geçirme](06_sablonlar/sod_gozden_gecirme_formu.md) | Elle yazılır |
| **Excel** | [`cikti/Finans_Organizasyon_Modeli.xlsx`](../cikti/Finans_Organizasyon_Modeli.xlsx): roller, yetki hesaplayıcı, canlı SoD matrisi, RACI, kontrol matrisi, test kapsamı, eğitim matrisi, klasörler | Üretilir |

## Üretme ve kurulum

"Üretilir" işaretli dosyaların tek kaynağı [`src/organizasyon.py`](../src/organizasyon.py)'dir. Bir rol, limit,
kontrol, eğitim veya klasör değişecekse yalnızca o dosya düzenlenir, ardından:

```bash
python src/organizasyon_uret.py
```

Klasör iskeletini paylaşılan sürücüye / SharePoint senkron klasörüne kurmak için (her klasöre amaç, saklama ve
erişim bilgisini yazan `_BENIOKU.txt` konur; var olan dosyalara dokunulmaz):

```bash
python src/organizasyon_uret.py --klasor /yol/paylasim --yil 2026
```

Betik çalışmadan önce tutarlılığı denetler ve hata varsa durur:
- 59 model testinin her biri en az bir kontrole bağlı olmalıdır.
- Her süreçte tek bir "A" (hesap veren) bulunmalıdır.
- Rol limitleri `veri/kullanicilar.csv` ve yetki matrisiyle aynı olmalıdır.
- Yetki matrisi bantları 0'dan sınırsıza boşluksuz uzanmalıdır.
- Kontrol kanıt klasörleri klasör yapısında bulunmalıdır.
- Rol tasarımında kabul edilmemiş SoD çatışması olmamalıdır.

## Mevcut durumdan çıkan öncelikler

[`sod_fiili_analiz.md`](03_yetki_ve_kontrol/sod_fiili_analiz.md), planlanan rol tasarımıyla `veri/*.csv`
içindeki fiili işlemleri karşılaştırır. Sentetik veride çıkan sonuçlar:

1. **Tedarikçi açma yetkisi dağınık.** Tedarikçileri Muhasebe Personeli (U09, U10) ve satınalma yöneticileri
   (U03, U06) açıyor. → **R10 Ana Veri Sorumlusu** atanmalı, F01 yetkisi diğer kullanıcılardan alınmalı.
2. **U03 Satınalma Şefi** bir tedarikçi açmış (V061) ve o tedarikçiye giden 33 ödemeyi hem hazırlamış hem
   onaylamış. V061'in IBAN'ı personel P017 ile aynı. → Hile şüphesi olarak IA-08 §5'e göre ele alınmalı.
3. **Muhasebe Uzmanları (U01, U02)** hem talimat hazırlıyor hem onaylıyor. 8 öz onay ve 5 limit aşımı var.
   → ERP'de K11 (öz onay engeli) ve K12 (limit) sistem kuralı olarak açılmalı. Talimat hazırlama yalnız R08'de kalmalı.

## Uygulama yol haritası

| Faz | Süre | İş | Sorumlu |
|---|---|---|---|
| 1. Acil | 0–30 gün | R10 atanması; F01 yetkisinin kaldırılması; ERP'de K11/K12 kuralları; V061 incelemesi | R02, R13, R12 |
| 2. Kurulum | 30–60 gün | Klasör iskeletinin kurulması ve erişim hakları; yetki matrisinin YK onayı; E01 tüm personele | R02, R13 |
| 3. Yürürlük | 60–90 gün | IA-01–IA-08'in onaylanıp yayımlanması; rol bazlı E02–E05; ilk aylık model çalıştırma | R02, R12 |
| 4. İzleme | 90+ gün | İlk çeyreklik SoD gözden geçirmesi (K29); E06/E07; parametre gözden geçirmesi (K30) | R12, R02 |

> Kişi ve şirket adları ile veriler sentetiktir. Limitler, eşikler ve saklama süreleri kurum politikası ve güncel
> mevzuata göre gözden geçirilmelidir.
