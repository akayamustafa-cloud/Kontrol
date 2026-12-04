# E06 · Kontrol Modelini Kullanma ve Bulgu İnceleme

**Hedef kitle:** R01, R02, R03, R12 · **Süre:** 4 saat · **Yöntem:** Atölye (bilgisayar başında) · **Tazeleme:** Yıllık + model değiştiğinde
**Ön koşul:** E01 · **İlgili akış:** IA-08 · **Geçme notu:** %80 + uygulama ödevi

## Öğrenme hedefleri

1. Modeli kendi ERP verisiyle çalıştırır ve çıktıları dosyalar.
2. Risk_Panosu'nu okur ve risk skorunun nasıl oluştuğunu açıklar.
3. Bir bayrağı kontrol matrisi üzerinden doğru kontrol sahibine yönlendirir.
4. Bulgu inceleme formunu doldurur ve bulguyu sınıflandırır (yanlış pozitif / zafiyet / şüphe).
5. Parametre değişikliğinin etkisini ölçer ve onaya sunar.

## İçerik

### 1. Modelin mimarisi (30 dk)
README §1: Web kazıma → ERP verisi → Python analitik → Excel modeli → doğrulama. Excel sayfaları README §3.
Renk kodu: sarı zemin değiştirilebilir varsayım, kırmızı zemin tetiklenen bayrak.

### 2. Çalıştırma (30 dk)
```bash
pip install -r requirements.txt
```
```bash
python src/calistir.py --gercek-veri
```
```bash
python src/organizasyon_uret.py
```
`veri/*.csv` dosyaları aynı sütun başlıklarıyla değiştirilir. Çıktılar
`FINANS/08_IC_KONTROL_DENETIM/01_Kontrol_Modeli_Ciktilari/YYYY-MM` altına kopyalanır.

### 3. Risk skoru (45 dk)
- Skor = `SUMPRODUCT(bayraklar; ağırlıklar)`. Ağırlıklar `Parametreler` sayfasındadır.
- Kesin istisnaların ağırlığı ≥ 4 (hesaplama, mükerrer, yetki aşımı), zayıf sinyallerin 1–2'dir (hafta sonu,
  yuvarlak tutar).
- Seviyeler: Yüksek ≥ 8, Orta ≥ 4. Sentetik veride Yüksek seviyenin kesinliği %90, Orta seviyenin %68'dir
  (`dogrulama_raporu.md`).
- Bilinçli yanlış pozitif örnekleri: sabit kira (V030 → T21, G12), doğal olarak limit altında kalan ödemeler (T07).

### 4. Bayraktan aksiyona (60 dk)
1. Risk_Panosu'ndaki kaydın "tetiklenen testler" sütununu okuyun.
2. `Finans_Organizasyon_Modeli.xlsx › Test_Kapsami` sayfasından testin kontrolünü ve sahibini bulun.
3. IA-08 §4 inceleme rehberindeki "ilk bakılacak kanıt"ı toplayın.
4. `06_sablonlar/bulgu_inceleme_formu.md` formunu doldurun.
5. Sınıflandırın ve gerekiyorsa aksiyon planına bağlayın.

### 5. Parametre yönetimi (30 dk)
Bir eşik değişikliği (örnek: `Yakinlik` %10 → %5) için: değişikliği kopya dosyada yapın, Yüksek/Orta sayısındaki
değişimi ve `dogrula.py` recall/precision sonucunu karşılaştırın. Sonucu `05_Parametre_Onaylari` klasörüne
gerekçesiyle koyun. Onay R02'dedir (K30).

## Uygulama ödevi (atölye sonrası, 1 hafta)

Risk_Panosu'ndaki en riskli 20 ödemeden **5'ini** seçin ve her biri için bulgu inceleme formu doldurun. En az
birinin yanlış pozitif olarak gerekçelendirilmesi beklenir. Formlar R12 tarafından değerlendirilir.

## Değerlendirme (8 soru)

1. Model kendi ERP verisiyle hangi parametreyle çalıştırılır? Bu modda hangi adımlar atlanır?
2. Bir ödemenin skoru 9. Hangi seviyededir ve inceleme süresi nedir?
3. T21 ve G12 bayrağı alan sabit kira ödemesi nasıl sınıflandırılır? Kapanış için ne gerekir?
4. T09 bayrağı hangi kontrolün başarısız olduğunu gösterir? Sahibi kimdir?
5. Bulguyu kim kapatamaz?
6. Hile şüphesinde ilgili kişiyle görüşme yapılır mı? İlk adımlar nelerdir?
7. Satır sayısı değişince Excel modelinde ne yapılmalıdır?
8. Parametre değişikliğini kim onaylar? Kanıt nerede tutulur?

<details><summary>Cevap anahtarı</summary>

1: `--gercek-veri`; sentetik veri üretimi ve doğrulama adımı atlanır · 2: Yüksek (≥ 8); 10 iş günü · 3: Yanlış
pozitif. Sözleşme kanıtı dosyalanır; tekrar ediyorsa parametre önerisi (K30) · 4: K11 (öz onay engeli). Sahibi
R13 BT Yetki Yöneticisi · 5: İlgili işlemi onaylamış kişi (F18↔F06) · 6: Hayır. R02 ve R01'e gizli bildirim,
erişimin sessizce kısıtlanması, delilin değiştirilemez kopyası · 7: `excel_model.py` adımı yeniden
çalıştırılır (adlandırılmış aralıklar yeniden kurulur) · 8: R02; `08_IC_KONTROL_DENETIM/05_Parametre_Onaylari`.
</details>
