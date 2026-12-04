# E07 · İleri Veri Analitiği: Benford, Isolation Forest, Ağ Analizi

**Hedef kitle:** R12 (zorunlu); R02, R03 (önerilen) · **Süre:** 4 saat · **Yöntem:** Atölye · **Tazeleme:** 2 yılda bir
**Ön koşul:** E06, temel Python veya Excel · **Geçme notu:** %80

## Öğrenme hedefleri

1. Benford testlerinin (ilk hane, ilk iki hane, son iki hane, toplam) uygulanabilirlik koşullarını sayar.
2. χ², MAD ve KS sonuçlarını Nigrini sınıflarına göre yorumlar.
3. Isolation Forest skorunun ne anlama geldiğini ve özelliklerini açıklar.
4. Varlık ağındaki bir kümeyi okuyup çıkar çatışması hipotezi kurar.
5. Bu yöntemlerin sınırlarını ve yanlış pozitif kaynaklarını bilir.

## İçerik

### 1. Benford yasası (75 dk)
- Uygulanabilirlik: Doğal olarak oluşan, birkaç basamak büyüklüğüne yayılan, üst sınırı olmayan ve
  atanmamış sayılar. Fatura no, fiyat listesi ve sabit ücret **uygun değildir**.
- **İlk iki hane (S02)** en güçlü testtir. Limit altına yığılma (45–49) ve uydurulmuş tutarlar burada görünür.
- **Son iki hane (S03):** Tekdüze olmalıdır. 00 ve 50'deki fazlalık uydurma veya tahmin gösterir.
- **Toplam testi (S09):** Az sayıda ama büyük uydurma tutarları yakalar.
- MAD sınıfları (Nigrini, ilk iki hane): < 0,0012 yakın uyum · < 0,0018 kabul edilebilir · < 0,0022 marjinal ·
  üzeri uyumsuz.
- Büyük örneklemde χ² neredeyse her zaman anlamlı çıkar. Bu yüzden MAD esas alınır.
- Tedarikçi bazlı Benford (G11/T24) yalnızca n ≥ 30 ve p < 0,001 şartıyla kullanılır.

### 2. Isolation Forest (S06) (60 dk)
- Aykırı gözlem, rastgele bölmelerle **daha az adımda** izole edilir. Ortalama yol uzunluğu kısaldıkça skor yükselir.
- Modeldeki 9 özellik: log tutar, saat, gün, kayıttan geçen süre, tedarikçi içi Z, yuvarlaklık, aynı tutar
  tekrarı, fatura→ödeme gün farkı, onay limit oranı.
- Sentetik veride işaretlenen aykırıların %71'i ekilmiş senaryodur. Model kural tabanlı testlerin **yerine değil,
  yanına** konur.
- `cikti/py_isolation.csv`: skor ve en çok katkı veren özellik.

### 3. Varlık ağı (S07) ve bulanık eşleşme (S08) (45 dk)
- Tedarikçi ve personel düğümleri, ortak IBAN/adres/telefon/VKN kenarlarıyla birleştirilir (union-find).
- Personel içeren her küme çıkar çatışması hipotezidir. Aile bağı, ortak adres veya eski çalışan olabilir.
- Bulanık ünvan eşleşmesi: "Mavi Ufuk Danışmanlık Ltd. Şti." ile "Mavi Ufuk Danismanlik LTD" aynıdır.

### 4. Sınırlar (20 dk)
- Sentetik veri doğrulaması gerçek performansı garanti etmez.
- Analitik bulgu kanıt değildir. İnceleme her zaman belgeye dayanır.
- Kişisel veriler (KVKK): Analizlerde personel ID'si kullanılır, ad/TCKN raporlara taşınmaz.

## Uygulama (40 dk)

1. `cikti/py_benford_ozet.csv`: Popülasyonun ilk iki hane MAD değeri ve Nigrini sınıfı nedir?
2. `cikti/py_ag.csv`: Personel içeren kümeleri listeleyin. V061'in kümesinde kimler var?
3. `cikti/py_isolation.csv`: En yüksek skorlu 10 ödemeden kaçı Excel'de de Yüksek risk seviyesinde? Uyuşmayanlar
   için hipotez kurun.

## Değerlendirme (6 soru)

1. Benford analizine uygun olmayan iki veri türü örneği verin.
2. Büyük örneklemde neden χ² yerine MAD esas alınır?
3. Son iki hane testinde 00'da yığılma neyi düşündürür?
4. Isolation Forest skoru yüksek bir ödemede hiçbir kural testi tetiklenmemiş. Ne yaparsınız?
5. Varlık ağında bir tedarikçi ile personel aynı adreste. Bu kesin bir çıkar çatışması mıdır?
6. Tedarikçi bazlı Benford neden n ≥ 30 şartıyla yapılır?

<details><summary>Cevap anahtarı</summary>

1: Fatura/makbuz numaraları, fiyat listesi, sabit ücret/kira, üst sınırlı tutarlar (herhangi ikisi) · 2: χ² örneklem
büyüdükçe küçük sapmaları da anlamlı bulur; MAD örneklemden bağımsızdır · 3: Uydurma veya tahmini tutar ·
4: En çok katkı veren özelliğe bakılır, belge incelenir. Yeni bir kural testi gerekip gerekmediği K30
kapsamında değerlendirilir · 5: Hayır, hipotezdir. Beyan alınır ve belgeyle doğrulanır · 6: Küçük örneklemde
dağılım güvenilmezdir ve yanlış pozitif oranı yüksektir.
</details>
