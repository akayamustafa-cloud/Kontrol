# Fiili SoD Analizi (veri/*.csv)

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

Planlanan rol tasarımı ile sistemde **gerçekten yapılan** işlemler karşılaştırılır. Kaynak: `tedarikciler.csv` (Olusturan → F01), `odemeler.csv` (Olusturan → F05, Onaylayan → F06), `tahsilatlar.csv` (Kasiyer → F11, F12). Kendi ERP dökümünüzle `python src/organizasyon_uret.py` çalıştırıldığında yenilenir. Çeyreklik K29 gözden geçirmesinin girdisidir.

| Kullanıcı | Rol | Yaptığı faaliyetler (adet) | Rol dışı | SoD çatışması | Öz onay (T09) | Kendi açtığı tedarikçiyi onay (G09) | Limit aşımı (T10) | Sonuç |
|---|---|---|---|---|---|---|---|---|
| U01 Ayşe Kaya | Muhasebe Uzmanı | F05×339, F06×499 | F05 | F05+F06 (Kritik) | 2 | 0 | 2 | **Kritik** |
| U02 Mehmet Demir | Muhasebe Uzmanı | F05×357, F06×505 | F05 | F05+F06 (Kritik) | 6 | 0 | 3 | **Kritik** |
| U03 Can Yılmaz | Satınalma Şefi | F01×1, F05×33, F06×131 | F01, F05, F06 | F01+F06 (Kritik); F01+F05 (Kritik); F05+F06 (Kritik) | 33 | 33 | 2 | **Kritik** |
| U04 Elif Şahin | Finans Şefi | F06×78 | — | — | 0 | 0 | 0 | **Uygun** |
| U05 Burak Çelik | Finans Müdürü | F06×58 | — | — | 0 | 0 | 0 | **Uygun** |
| U06 Zeynep Arslan | Satınalma Müdürü | F01×1, F06×67 | F01, F06 | F01+F06 (Kritik) | 0 | 0 | 0 | **Kritik** |
| U07 Hakan Öztürk | Mali İşler Direktörü | F06×57 | — | — | 0 | 0 | 0 | **Uygun** |
| U08 Selin Aydın | CFO | F06×40 | — | — | 0 | 0 | 0 | **Uygun** |
| U09 Emre Koç | Muhasebe Personeli | F01×36, F05×368 | F01 | F01+F05 (Kritik) | 0 | 0 | 0 | **Kritik** |
| U10 Deniz Kurt | Muhasebe Personeli | F01×29, F05×338 | F01 | F01+F05 (Kritik) | 0 | 0 | 0 | **Kritik** |
| K1 Kasiyer K1 | Kasiyer | F11×192, F12×192 | — | F11+F12 (Yüksek) | 0 | 0 | 0 | **Kabul (telafi edici)** |
| K2 Kasiyer K2 | Kasiyer | F11×170, F12×170 | — | F11+F12 (Yüksek) | 0 | 0 | 0 | **Kabul (telafi edici)** |
| K3 Kasiyer K3 | Kasiyer | F11×172, F12×172 | — | F11+F12 (Yüksek) | 0 | 0 | 0 | **Kabul (telafi edici)** |
| K4 Kasiyer K4 | Kasiyer | F11×171, F12×171 | — | F11+F12 (Yüksek) | 0 | 0 | 0 | **Kabul (telafi edici)** |


## Bulgular ve öneriler

- **Rol dışı faaliyet:** U01 (Muhasebe Uzmanı) → F05; U02 (Muhasebe Uzmanı) → F05; U03 (Satınalma Şefi) → F01, F05, F06; U06 (Satınalma Müdürü) → F01, F06; U09 (Muhasebe Personeli) → F01; U10 (Muhasebe Personeli) → F01. Özellikle F01 (tedarikçi açma) yetkisi muhasebe/satınalma kullanıcılarından alınıp önerilen **R10 Ana Veri Sorumlusu** rolüne taşınmalıdır.
- **Aynı kişide talimat hazırlama + onay (F05+F06):** U01, U02, U03. Kişi aynı işlemi hem hazırlayıp hem onaylamasa bile, iki kişi birbirinin işlemini onaylayarak kontrolü dolaşabilir. ERP'de talimat hazırlama yetkisi yalnız R08 Muhasebe Personeli'ne bırakılmalıdır.
- **Öz onay:** 41 işlem (U01×2, U02×6, U03×33). Önleyici kontrol: K11 (sistem kuralı). Her işlem `08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme` altında E06 inceleme formuyla kapatılmalıdır.
- **Kendi açtığı tedarikçinin ödemesini onaylama:** 33 işlem (U03×33). Önleyici kontrol: K06. Her işlem `08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme` altında E06 inceleme formuyla kapatılmalıdır.
- **Yetki limitini aşan onay:** 7 işlem (U01×2, U02×3, U03×2). Önleyici kontrol: K12 (sistem limiti). Her işlem `08_IC_KONTROL_DENETIM/02_Bulgu_Inceleme` altında E06 inceleme formuyla kapatılmalıdır.
- **Kasiyerler (K1–K4):** F11+F12 birlikte; rol tasarımında kabul edilmiş çatışma. Telafi edici kontrollerin (K20–K22) çalıştığı çeyreklik olarak test edilmelidir.
