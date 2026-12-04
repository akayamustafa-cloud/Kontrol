# Çeyreklik Kullanıcı Yetki ve SoD Gözden Geçirme Formu (ONY)

**Akış:** IA-08 · **Kontrol:** K29 · **Dönem:** ______-Q__ · **Dosyalama:** `08_IC_KONTROL_DENETIM/04_SoD_ve_Yetki_Gozden_Gecirme/YYYY-QN/`

## Girdiler

- ☐ ERP kullanıcı-rol-yetki dökümü (R13, çeyrek son günü itibarıyla)
- ☐ `python src/organizasyon_uret.py` → `cikti/sod_fiili.csv` ve `organizasyon/03_yetki_ve_kontrol/sod_fiili_analiz.md`
- ☐ Çeyrek içinde işe giren / ayrılan / görev değiştiren listesi (İK)

## Kontrol soruları

| No | Soru | Sonuç | Aksiyon |
|---|---|---|---|
| 1 | Ayrılan her kullanıcının erişimi ayrılış günü kapatıldı mı? | | |
| 2 | Görev değiştirenlerin eski yetkileri kaldırıldı mı? | | |
| 3 | `sod_fiili.csv` içinde "Kritik" sonuçlu kullanıcı var mı? | | |
| 4 | Rol dışı faaliyet (RolDisiFaaliyet) var mı? | | |
| 5 | Öz onay (T09), kendi tedarikçisini onay (G09), limit aşımı (T10) sayısı 0 mı? | | |
| 6 | ERP onay limitleri `kullanicilar.csv` / rol kataloğuyla aynı mı? | | |
| 7 | Kabul edilen çatışmaların (R09 Kasiyer) telafi edici kontrolleri (K20–K22) çeyrek boyunca çalıştı mı? | | |
| 8 | Ortak / genel kullanıcı hesabı var mı? | | |
| 9 | Banka imza yetkilileri listesi güncel mi? | | |

## Kullanıcı bazında onay (her kullanıcının yöneticisi)

| Kullanıcı | Rol | Yetkiler rolüne uygun | Değişiklik talebi | Yönetici ad / imza |
|---|---|---|---|---|
| | | ☐ Evet ☐ Hayır | | |

R12 İç Denetçi: ________ · R13 BT Yetki Yöneticisi: ________ · R02 onayı: ________
