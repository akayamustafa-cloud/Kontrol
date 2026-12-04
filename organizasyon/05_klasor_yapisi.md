# Klasör Yapısı ve Belge Yönetimi

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Finans departmanının ortak sürücü / SharePoint / DMS yapısıdır. Klasörler süreç (IA-xx) sırasını izler; her kontrolün kanıtı kontrol matrisinde belirtilen klasörde tutulur. İskeleti otomatik kurmak için:

```bash
python src/organizasyon_uret.py --klasor /hedef/yol --yil 2026
```

Her yaprak klasöre amacını, saklama süresini ve erişim yetkisini yazan bir `_BENIOKU.txt` konur.

## Ağaç

```
FINANS/   # Finans departmanı kök klasörü
    00_YONETIM/   # Politika, prosedür, yetki ve organizasyon belgeleri
        01_Politika_ve_Prosedurler/   # Onaylı politika ve iş akışı dokümanları (IA-xx)
        02_Yetki_Matrisi/   # Onay yetki matrisi, imza sirküleri, banka imza yetkileri
        03_Organizasyon_ve_Roller/   # Organizasyon şeması, rol tanımları, RACI
        04_Toplanti_Tutanaklari/   # Finans komitesi ve kapanış toplantı tutanakları
    01_SATINALMA_BORCLAR/   # Tedarikçi, sipariş, fatura ve ödeme belgeleri
        01_Tedarikci_Ana_Veri/   # Açılış formu, vergi levhası, IBAN teyidi, geri arama kayıtları
        02_Siparisler/
            {YYYY}/   # Onaylı siparişler ve teklifler
        03_Mal_Kabul/
            {YYYY}/   # İrsaliye ve mal/hizmet kabul tutanakları
        04_Faturalar/
            {YYYY}/
                {MM}/   # Tedarikçi faturaları (e-Fatura PDF/XML)
        05_Tedarikci_Mutabakatlari/
            {YYYY}/   # BA/BS ve cari mutabakat mektupları
    02_SATIS_ALACAKLAR/   # Müşteri, tahsilat ve kasa belgeleri
        01_Musteri_Ana_Veri/   # Müşteri açılış ve kredi limiti onayları
        02_Tahsilatlar/
            {YYYY}/
                {MM}/   # Tahsilat dekontları ve eşleştirme listeleri
        03_Kasa/
            {YYYY}/
                {MM}/   # Makbuz koçanları, iptal makbuzlar, kasa sayım tutanakları
        04_Cari_Mutabakat/
            {YYYY}/   # Müşteri mutabakat mektupları
        05_Alacak_Duzeltmeleri/
            {YYYY}/   # İptal/iade/iskonto onayları
    03_HAZINE_BANKA/   # Banka, ödeme ve nakit yönetimi
        01_Banka_Ekstreleri/
            {YYYY}/
                {MM}/   # Banka hesap ekstreleri
        02_Banka_Mutabakatlari/
            {YYYY}/
                {MM}/   # Günlük/aylık banka mutabakatları (imzalı)
        03_Odeme_Listeleri/
            {YYYY}/
                {MM}/   # Onaylı ödeme listeleri ve banka gönderim kanıtı
        04_Kur_Kayitlari/
            {YYYY}/   # TCMB kur arşivi ve kur farkı hesapları
        05_Kredi_ve_Teminatlar/   # Kredi sözleşmeleri, teminat mektupları
        06_Nakit_Akis_Tahmini/
            {YYYY}/   # 13 haftalık nakit akış tahminleri
    04_GENEL_MUHASEBE/   # Yevmiye, kapanış ve mutabakatlar
        01_Yevmiye_Fisleri/
            {YYYY}/
                {MM}/   # Manuel yevmiye fişleri ve destek belgeleri
        02_Ay_Sonu_Kapanis/
            {YYYY}-{MM}/   # Kapanış kontrol listesi, tahakkuklar, analitik inceleme
        03_Hesap_Mutabakatlari/
            {YYYY}-{MM}/   # Hesap bazında mutabakat formları
        04_Sabit_Kiymetler/   # Demirbaş kartları, amortisman tabloları, sayımlar
    05_VERGI/   # Vergi beyanları ve yazışmalar
        01_KDV/
            {YYYY}/   # KDV beyannameleri ve tahakkuk fişleri
        02_Muhtasar_ve_SGK/
            {YYYY}/   # Muhtasar ve prim hizmet beyannameleri
        03_Kurumlar_Vergisi/
            {YYYY}/   # Kurumlar vergisi ve geçici vergi beyanları
        04_e-Defter_Beratlari/
            {YYYY}/   # e-Defter berat dosyaları
        05_Incelemeler/   # Vergi incelemesi yazışma ve tutanakları
    06_BORDRO_PERSONEL/   # KİŞİSEL VERİ – erişim kısıtlı (KVKK)
        01_Personel_Ana_Veri/   # TCKN/IBAN doğrulama kanıtları, değişiklik formları
        02_Bordro/
            {YYYY}/
                {MM}/   # Bordro, değişiklik raporu, onay kanıtı
    07_RAPORLAMA/   # Yönetim raporları ve finansal tablolar
        01_Aylik_Yonetim_Raporlari/
            {YYYY}/   # Aylık yönetim paketi
        02_Butce/
            {YYYY}/   # Bütçe ve revizyonları
        03_Finansal_Tablolar/
            {YYYY}/   # Onaylı yıllık finansal tablolar
        04_Bagimsiz_Denetim/
            {YYYY}/   # Denetim raporu, yönetim mektubu, beyan mektupları
    08_IC_KONTROL_DENETIM/   # Kontrol modeli, bulgular ve gözden geçirmeler
        01_Kontrol_Modeli_Ciktilari/
            {YYYY}-{MM}/   # Hile_Denetim_Modeli.xlsx, dogrulama_raporu.md, py_*.csv (o ayın çalıştırması)
        02_Bulgu_Inceleme/
            {YYYY}-{MM}/   # Her bayrak için inceleme formu ve kanıtlar
        03_Aksiyon_Takibi/   # Bulgu aksiyon planı ve kapanış kanıtları
        04_SoD_ve_Yetki_Gozden_Gecirme/
            {YYYY}-Q{Q}/   # Çeyreklik yetki raporu, SoD analizi, onay imzaları
        05_Parametre_Onaylari/   # Model eşik/ağırlık değişikliklerinin onay kayıtları
    09_EGITIM/   # Eğitim materyali ve kayıtları
        01_Materyaller/   # E01–E07 modülleri ve sunumlar
        02_Katilim_ve_Sinav/
            {YYYY}/   # Katılım listeleri ve değerlendirme sonuçları
    99_ARSIV/   # Saklama süresi dolmayan kapalı yıllar (salt okunur)
```

`{YYYY}` yıl, `{MM}` ay (01–12), `{YYYY}-{MM}` dönem, `Q{Q}` çeyrek (1–4) ile açılır.

## Saklama süresi ve erişim

| Klasör | Saklama | Yazma | Okuma |
|---|---|---|---|
| `FINANS` | üst klasör | üst klasör | Tüm finans |
| `FINANS/00_YONETIM` | Yürürlükten kalkınca +10 yıl | R01 CFO, R02 Mali İşler Direktörü | Tüm finans |
| `FINANS/00_YONETIM/01_Politika_ve_Prosedurler` | üst klasör | R02 Mali İşler Direktörü | Tüm finans |
| `FINANS/00_YONETIM/02_Yetki_Matrisi` | üst klasör | R01 CFO, R02 Mali İşler Direktörü | Tüm finans |
| `FINANS/00_YONETIM/03_Organizasyon_ve_Roller` | üst klasör | R02 Mali İşler Direktörü | Tüm finans |
| `FINANS/00_YONETIM/04_Toplanti_Tutanaklari` | 10 yıl | R02 Mali İşler Direktörü | R01, R02, R03 |
| `FINANS/01_SATINALMA_BORCLAR` | 10 yıl | üst klasör | Tüm finans |
| `FINANS/01_SATINALMA_BORCLAR/01_Tedarikci_Ana_Veri` | İlişki bitişi +10 yıl | R10 Ana Veri Sorumlusu, R03 Finans Müdürü | Tüm finans |
| `FINANS/01_SATINALMA_BORCLAR/02_Siparisler/{YYYY}` | 10 yıl | R06 Satınalma Şefi, R04 Satınalma Müdürü | Tüm finans |
| `FINANS/01_SATINALMA_BORCLAR/03_Mal_Kabul/{YYYY}` | 10 yıl | R06 Satınalma Şefi | Tüm finans |
| `FINANS/01_SATINALMA_BORCLAR/04_Faturalar/{YYYY}/{MM}` | 10 yıl | R08 Muhasebe Personeli, R07 Muhasebe Uzmanı | Tüm finans |
| `FINANS/01_SATINALMA_BORCLAR/05_Tedarikci_Mutabakatlari/{YYYY}` | 10 yıl | R07 Muhasebe Uzmanı | Tüm finans |
| `FINANS/02_SATIS_ALACAKLAR` | 10 yıl | üst klasör | Tüm finans |
| `FINANS/02_SATIS_ALACAKLAR/01_Musteri_Ana_Veri` | İlişki bitişi +10 yıl | R10 Ana Veri Sorumlusu | Tüm finans |
| `FINANS/02_SATIS_ALACAKLAR/02_Tahsilatlar/{YYYY}/{MM}` | 10 yıl | R08 Muhasebe Personeli, R05 Finans Şefi | Tüm finans |
| `FINANS/02_SATIS_ALACAKLAR/03_Kasa/{YYYY}/{MM}` | 10 yıl | R09 Kasiyer, R05 Finans Şefi | R05, R03, R02, R12 |
| `FINANS/02_SATIS_ALACAKLAR/04_Cari_Mutabakat/{YYYY}` | 10 yıl | R05 Finans Şefi | Tüm finans |
| `FINANS/02_SATIS_ALACAKLAR/05_Alacak_Duzeltmeleri/{YYYY}` | 10 yıl | R05 Finans Şefi, R03 Finans Müdürü | Tüm finans |
| `FINANS/03_HAZINE_BANKA` | 10 yıl | üst klasör | R03, R05, R02, R01, R12 |
| `FINANS/03_HAZINE_BANKA/01_Banka_Ekstreleri/{YYYY}/{MM}` | 10 yıl | R05 Finans Şefi | R03, R05, R02, R01, R12 |
| `FINANS/03_HAZINE_BANKA/02_Banka_Mutabakatlari/{YYYY}/{MM}` | 10 yıl | R08 Muhasebe Personeli, R05 Finans Şefi | R03, R05, R02, R01, R12 |
| `FINANS/03_HAZINE_BANKA/03_Odeme_Listeleri/{YYYY}/{MM}` | 10 yıl | R08 Muhasebe Personeli, R03 Finans Müdürü | R03, R05, R02, R01, R12 |
| `FINANS/03_HAZINE_BANKA/04_Kur_Kayitlari/{YYYY}` | 10 yıl | R05 Finans Şefi | R03, R05, R02, R12 |
| `FINANS/03_HAZINE_BANKA/05_Kredi_ve_Teminatlar` | Vade +10 yıl | R03 Finans Müdürü | R03, R02, R01 |
| `FINANS/03_HAZINE_BANKA/06_Nakit_Akis_Tahmini/{YYYY}` | 5 yıl | R03 Finans Müdürü | R03, R02, R01 |
| `FINANS/04_GENEL_MUHASEBE` | 10 yıl | üst klasör | Tüm finans |
| `FINANS/04_GENEL_MUHASEBE/01_Yevmiye_Fisleri/{YYYY}/{MM}` | 10 yıl | R07 Muhasebe Uzmanı, R08 Muhasebe Personeli | Tüm finans |
| `FINANS/04_GENEL_MUHASEBE/02_Ay_Sonu_Kapanis/{YYYY}-{MM}` | 10 yıl | R07 Muhasebe Uzmanı | Tüm finans |
| `FINANS/04_GENEL_MUHASEBE/03_Hesap_Mutabakatlari/{YYYY}-{MM}` | 10 yıl | R07 Muhasebe Uzmanı | Tüm finans |
| `FINANS/04_GENEL_MUHASEBE/04_Sabit_Kiymetler` | Elden çıkış +10 yıl | R07 Muhasebe Uzmanı | Tüm finans |
| `FINANS/05_VERGI` | 10 yıl | R07 Muhasebe Uzmanı, R02 Mali İşler Direktörü | R07, R02, R01, R12 |
| `FINANS/05_VERGI/01_KDV/{YYYY}` | 10 yıl | R07 Muhasebe Uzmanı | R07, R02, R01, R12 |
| `FINANS/05_VERGI/02_Muhtasar_ve_SGK/{YYYY}` | 10 yıl | R07 Muhasebe Uzmanı, R11 Bordro Uzmanı | R07, R02, R01, R12 |
| `FINANS/05_VERGI/03_Kurumlar_Vergisi/{YYYY}` | 10 yıl | R07 Muhasebe Uzmanı | R07, R02, R01, R12 |
| `FINANS/05_VERGI/04_e-Defter_Beratlari/{YYYY}` | 10 yıl | R07 Muhasebe Uzmanı | R07, R02, R12 |
| `FINANS/05_VERGI/05_Incelemeler` | Kesinleşme +10 yıl | R02 Mali İşler Direktörü | R02, R01 |
| `FINANS/06_BORDRO_PERSONEL` | 10 yıl (5510 md. 86) | R11 Bordro Uzmanı | R11, R03, R02, R12 |
| `FINANS/06_BORDRO_PERSONEL/01_Personel_Ana_Veri` | Ayrılış +10 yıl | R11 Bordro Uzmanı | R11, R03, R12 |
| `FINANS/06_BORDRO_PERSONEL/02_Bordro/{YYYY}/{MM}` | 10 yıl | R11 Bordro Uzmanı | R11, R03, R02, R12 |
| `FINANS/07_RAPORLAMA` | 10 yıl | R02 Mali İşler Direktörü | R01, R02, R03, R12 |
| `FINANS/07_RAPORLAMA/01_Aylik_Yonetim_Raporlari/{YYYY}` | 10 yıl | R02 Mali İşler Direktörü | R01, R02, R03, R12 |
| `FINANS/07_RAPORLAMA/02_Butce/{YYYY}` | 10 yıl | R02 Mali İşler Direktörü | R01, R02, R03, R04, R12 |
| `FINANS/07_RAPORLAMA/03_Finansal_Tablolar/{YYYY}` | 10 yıl | R02 Mali İşler Direktörü | R01, R02, R12 |
| `FINANS/07_RAPORLAMA/04_Bagimsiz_Denetim/{YYYY}` | 10 yıl | R01 CFO, R02 Mali İşler Direktörü | R01, R02, R12 |
| `FINANS/08_IC_KONTROL_DENETIM` | 10 yıl | R12 İç Denetçi | R12, R02, R01 |
| `FINANS/08_IC_KONTROL_DENETIM/01_Kontrol_Modeli_Ciktilari/{YYYY}-{MM}` | 10 yıl | R12 İç Denetçi | R12, R02, R01, R03 |
| `FINANS/08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme/{YYYY}-{MM}` | 10 yıl | R12 İç Denetçi, R03 Finans Müdürü | R12, R02, R01 |
| `FINANS/08_IC_KONTROL_DENETIM/03_Aksiyon_Takibi` | 10 yıl | R12 İç Denetçi | R12, R02, R01, R03, R04 |
| `FINANS/08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme/{YYYY}-Q{Q}` | 10 yıl | R12 İç Denetçi, R13 BT Yetki Yöneticisi | R12, R02, R01 |
| `FINANS/08_IC_KONTROL_DENETIM/05_Parametre_Onaylari` | 10 yıl | R12 İç Denetçi | R12, R02, R01 |
| `FINANS/09_EGITIM` | Ayrılış +5 yıl | R02 Mali İşler Direktörü | Tüm finans |
| `FINANS/09_EGITIM/01_Materyaller` | üst klasör | R02 Mali İşler Direktörü, R12 İç Denetçi | Tüm finans |
| `FINANS/09_EGITIM/02_Katilim_ve_Sinav/{YYYY}` | Ayrılış +5 yıl | R02 Mali İşler Direktörü | R02, R12 |
| `FINANS/99_ARSIV` | Süre sonunda imha tutanağı | R02 Mali İşler Direktörü | Tüm finans |

Saklama süreleri: VUK md. 253 (5 yıl), TTK md. 82 (10 yıl) ve 5510 sayılı Kanun md. 86 (10 yıl). Çakışmada **uzun olan** süre uygulanır ve süre belgenin ait olduğu takvim yılını izleyen yıldan başlar. Vergi incelemesi veya dava süren belgeler süre dolsa da imha edilmez. Kişisel veri içeren klasörlerde (06_BORDRO_PERSONEL) KVKK gereği süre sonunda imha tutanağı düzenlenir.

## Dosya adlandırma kuralı

```
YYYYMMDD_TÜR_KARŞITARAF_REFERANS[_vNN].uzantı
```

- `YYYYMMDD` belge tarihi (işlem değil), sıralamayı tarih düzenine sokar.
- `TÜR` aşağıdaki kısaltmalardan biri.
- `KARŞITARAF` tedarikçi/müşteri/personel kodu (V023, C032, P045) veya `GENEL`.
- `REFERANS` fatura no, ödeme no, makbuz no, kontrol kodu ya da dönem.
- `_vNN` yalnızca taslaklarda; onaylı nihai belge sürüm eki taşımaz.
- Türkçe karakter, boşluk ve özel karakter kullanılmaz (`ı→i`, `ş→s`, boşluk → `_`).

Örnekler: `20250115_FAT_V023_KAY040627.pdf` · `20250131_MUT_GENEL_BANKA-TRY-2025-01.xlsx` · `20250203_GRA_V041_IBAN-DEGISIKLIGI.pdf` · `20250210_BLG_V034_OD00412-T08.docx`

| Kısaltma | Belge türü |
|---|---|
| FAT | Fatura |
| SIP | Satınalma siparişi |
| IRS | İrsaliye / mal kabul |
| ODM | Ödeme listesi / talimat |
| DEK | Banka dekontu |
| MUT | Mutabakat |
| MAK | Makbuz |
| SAY | Sayım tutanağı |
| YEV | Yevmiye fişi |
| BYN | Beyanname |
| SOZ | Sözleşme |
| TED | Tedarikçi açılış/değişiklik formu |
| GRA | Geri arama kaydı |
| BLG | Bulgu inceleme formu |
| ONY | Onay / imza kaydı |
| TUT | Tutanak |

## Dosyalama kuralları

1. Belge, işlemin tamamlandığı gün dosyalanır; kontrol kanıtı kontrol çalıştırıldığı ay içinde dosyalanır.
2. Onay kanıtı (e-posta, ERP ekran görüntüsü, ıslak imza taraması) belgenin yanına `ONY` türüyle konur.
3. Kapanan yıl, kapanıştan sonraki Nisan ayında `99_ARSIV/{YYYY}` altına taşınır ve salt okunur yapılır.
4. `06_BORDRO_PERSONEL` ve `02_SATIS_ALACAKLAR/03_Kasa` dışındaki klasörlerde kişisel veri tutulmaz.
5. Erişim hakları her çeyrek K29 kapsamında gözden geçirilir.
