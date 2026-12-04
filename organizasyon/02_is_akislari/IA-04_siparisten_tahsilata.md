# IA-04 Siparişten Tahsilata (O2C)

**Süreç sahibi (A):** R03 Finans Müdürü · **Yürüten (R):** R08 Muhasebe Personeli, R05 Finans Şefi
**Kontroller:** K17, K18, K19 · **Model testleri:** H01, H06, H07
**Kanıt klasörleri:** `02_SATIS_ALACAKLAR/02_Tahsilatlar`, `04_Cari_Mutabakat`, `05_Alacak_Duzeltmeleri`

## 1. Amaç ve kapsam

Müşteri faturasından tahsilatın doğru faturaya kapatılmasına ve alacak düzeltmelerine kadar olan akıştır. Banka
yoluyla gelen tahsilatlar (havale/EFT, kredi kartı, çek) buradadır. Nakit tahsilat IA-05'tedir.

**Temel ilkeler:** Tahsilatı kaydeden, alacak düzeltmesi (iptal/iade/iskonto) yapamaz (F11 ↔ F10). Kredi limitini
veren, alacak düzeltemez (F09 ↔ F10).

## 2. Akış

```mermaid
flowchart TD
    A([Satış faturası kesildi]) --> B[R10: Müşteri ana veri ve kredi limiti]
    B --> C[Banka hareketi geldi]
    C --> D[R08: Tahsilatı faturaya eşler · F11]
    D --> E{Ödeyen = fatura müşterisi?<br/>K17 · H01}
    E -->|Hayır| F[R05: Müşteriden yazılı talimat iste<br/>yoksa askıda tut]
    E -->|Evet| G{Tahsilat = fatura?<br/>K18 · H06, H07}
    F --> G
    G -->|Fazla / mükerrer| H[R05: İnceleme; iade veya avans hesabı]
    G -->|Eksik| I[Kısmi kapama, kalan bakiye vadede izlenir]
    G -->|Eşit| J([Fatura kapanır])
    H & I --> J
    K([Satış: iade/iskonto talebi]) --> L{Tutar bandı · K19}
    L -->|≤ 25 bin| M[R05 onayı]
    L -->|25–250 bin| N[R03 onayı]
    L -->|> 250 bin| O[R02 onayı]
    M & N & O --> P[R08: Alacak dekontu kaydı]
```

## 3. Adımlar

| No | Adım | Sorumlu | Sistem / belge | Kontrol | Süre |
|---|---|---|---|---|---|
| 1 | Müşteri ana veri ve kredi limiti tanımı | R10 (limit onayı R03) | ERP | — | — |
| 2 | Banka hareketlerinin günlük alınması | R08 | Banka entegrasyonu | — | Her gün 10:00 |
| 3 | Tahsilatın faturaya eşlenmesi (müşteri + fatura no + tutar) | R08 | ERP | — | Aynı gün |
| 4 | Ödeyen ≠ fatura müşterisi istisna raporu | R05 | Model H01 | K17 | Haftalık |
| 5 | Fazla ve mükerrer tahsilat istisna raporu | R05 | Model H06, H07 | K18 | Haftalık |
| 6 | Alacak düzeltmeleri: yetki matrisine göre onay, gerekçe ve satış belgesi | R05 / R03 / R02 | ERP iş akışı | K19 | Talepte |
| 7 | Aylık düzeltme raporu (kullanıcı, müşteri, tutar) | R03 | ERP raporu | K19 | Ay sonu +5 |
| 8 | Çeyreklik müşteri cari mutabakatı (en büyük 20 + rastgele 10) | R05 | Mutabakat mektubu | K17 | Çeyrek sonu +15 |

## 4. Lapping neden bu akışın odağında?

Lapping'de bir müşterinin ödemesi zimmete geçirilir. Açık daha sonra başka bir müşterinin ödemesiyle kapatılır.
Bu sırada kayıtta **ödeyen ile fatura müşterisi farklı** olur (H01). Zincir, düzeltme kayıtlarıyla gizlenir.
Bu yüzden tahsilatı eşleyen kişinin düzeltme yetkisi yoktur ve cari mutabakatlar fatura bazında yapılır.
Python katmanı (`py_lapping.csv`) zincirleri yönlü graf olarak gösterir.

## 5. İstisnalar ve eskalasyon

- **Üçüncü kişi ödemesi** (grup şirketi, faktoring): Müşterinin yazılı talimatı `02_Tahsilatlar` klasörüne konur.
  Talimat yoksa tutar 30 gün askı hesabında tutulur ve R03'e raporlanır.
- **Kredi limiti aşımı:** Sevkiyat R03 onayı olmadan yapılmaz.
- **Aynı kullanıcının aynı müşteriye ayda 2'den fazla düzeltme yapması** R12'ye raporlanır.

## 6. Performans göstergeleri

| Gösterge | Hedef |
|---|---|
| Eşleşmemiş tahsilat yaşı | ≤ 5 iş günü |
| H01 istisnalarının yazılı talimatla açıklanma oranı | %100 |
| DSO (alacak devir süresi) | Bütçe hedefi |
| Mutabakat cevap oranı | ≥ %80 |
