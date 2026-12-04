# E02 · Tedarikçi Ana Veri ve Kimlik Doğrulama

**Hedef kitle:** R02, R04, R06, R07, R10 · **Süre:** 2 saat · **Yöntem:** Uygulamalı · **Tazeleme:** Yıllık (Eylül)
**Ön koşul:** E01 · **İlgili akış:** IA-01 · **Geçme notu:** %80

## Öğrenme hedefleri

1. VKN, TCKN ve IBAN doğrulama algoritmalarının **ne kontrol ettiğini** ve ne kontrol etmediğini ayırt eder.
2. Tedarikçi açılışında K01–K03 kontrollerini sırasıyla uygular.
3. IBAN değişikliğinde geri arama kuralını (K04) uygular ve BEC dolandırıcılığını tanır.
4. Kontrol modelindeki `T_Org` sayfasında G01–G09 bayraklarını okur.

## İçerik

### 1. Algoritmalar (40 dk)
| Kimlik | Algoritma | Neyi yakalar | Neyi yakalamaz |
|---|---|---|---|
| VKN (10 hane) | GİB kontrol hanesi (`ortak.py › vkn_kontrol_hanesi`) | Yazım hatası, uydurulmuş numara | Gerçek ama başkasına ait VKN, kapanmış mükellef → **GİB sorgusu gerekir** |
| TCKN (11 hane) | 10. ve 11. hane kuralı | Uydurulmuş numara | Başkasına ait geçerli TCKN |
| IBAN (TR, 26 karakter) | ISO 13616 mod-97 | Yazım hatası | Hesabın kime ait olduğu → **banka teyidi gerekir** |

**Ana mesaj:** Algoritma *biçimi* doğrular, *sahipliği* doğrulamaz. Bu yüzden K01 iki adımlıdır.

### 2. Açılış kontrolleri (30 dk)
`IA-01` akışı adım adım: talep → R04 onayı → K01 → K03 → K02 → kayıt → dosyalama.
Mükerrer kayıt (G02) ve ortak IBAN (G04) neden tehlikelidir? Aynı tedarikçinin iki kartı, mükerrer ödemenin
(T01/T02) zeminini hazırlar.

### 3. IBAN değişikliği ve BEC (30 dk)
- Senaryo: Tedarikçinin "yeni banka hesabı" e-postası gelir. Ekte antetli bir yazı vardır. Alan adı tek harf farklıdır.
- Kural: Değişiklik, ERP'de **zaten kayıtlı** telefondan geri arama ile teyit edilir. E-postadaki numara aranmaz.
- Geri arama kaydı `GRA` türüyle dosyalanır (`06_sablonlar/iban_degisikligi_geri_arama_formu.md`).

## Uygulama (20 dk)

1. `veri/tedarikciler.csv` dosyasını açın. `cikti/Hile_Denetim_Modeli.xlsx › T_Org` sayfasında G01, G03 ve
   G05 bayrağı alan tedarikçileri bulun.
2. Python ile kontrol edin:
   ```bash
   python -c "import sys; sys.path.insert(0,'src'); from ortak import vkn_gecerli, iban_gecerli; print(vkn_gecerli('1375593792'), iban_gecerli('TR190001009603660463979609'))"
   ```
   İkisi de `True` döner. Şimdi IBAN'ın son hanesini değiştirip tekrar deneyin.
3. V061'in açılış dosyasında K02 yapılmış olsaydı hangi alan eşleşme verirdi?

## Değerlendirme (8 soru)

1. Mod-97 kontrolünden geçen bir IBAN'ın tedarikçiye ait olduğu kesin midir? Neden?
2. Yeni tedarikçiyi ERP'ye kim kaydeder? a) Satınalma Şefi b) Muhasebe Personeli c) Ana Veri Sorumlusu d) Finans Müdürü
3. IBAN değişikliği e-postasında yazan telefon numarasını aramak doğru mudur?
4. G05 bayrağı neyi gösterir?
5. Yaptırım listesinde olası eşleşme çıktı. İlk iki adımınız nedir?
6. 12 ay işlem görmeyen tedarikçiye ne yapılır? Hangi kontrol? Hangi test?
7. Acil tedarikçi açılışında hangi kontroller atlanabilir?
8. VKN algoritması geçerli, GİB sorgusu "terk" dönüyor. Kayıt açılır mı?

<details><summary>Cevap anahtarı</summary>

1: Hayır. Mod-97 yalnızca biçimi doğrular; sahiplik banka teyidiyle doğrulanır · 2-c · 3: Hayır. ERP'de
kayıtlı numara aranır (K04) · 4: Tedarikçi IBAN'ı bir personelin IBAN'ıyla aynı · 5: Kaydı dondurmak, R12 ve
hukuka 24 saat içinde bildirmek · 6: Pasife alınır; K05; T17 · 7: Hiçbiri. Acil durum yalnızca onay adımını
hızlandırır · 8: Hayır. Mükellefiyeti sona ermiş tedarikçi açılmaz.
</details>
