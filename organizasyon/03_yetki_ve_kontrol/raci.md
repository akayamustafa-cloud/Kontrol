# RACI Matrisi

> Bu dosya `src/organizasyon_uret.py` tarafından `src/organizasyon.py` kaynağından üretilir. Elle düzenlemeyin; kaynağı değiştirip betiği yeniden çalıştırın.

**R** Sorumlu (işi yapar) · **A** Hesap veren (onaylar, süreçte tek) · **C** Danışılan · **I** Bilgilendirilen

| Süreç | R01 CFO | R02 Mali İşler Direktörü | R03 Finans Müdürü | R04 Satınalma Müdürü | R05 Finans Şefi | R06 Satınalma Şefi | R07 Muhasebe Uzmanı | R08 Muhasebe Personeli | R09 Kasiyer | R10 Ana Veri Sorumlusu | R11 Bordro Uzmanı | R12 İç Denetçi | R13 BT Yetki Yöneticisi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IA-01 Tedarikçi ana veri yönetimi |  |  | C | A |  | C | I |  |  | R |  | I |  |
| IA-02 Satınalmadan faturaya (P2P) |  | I |  | A |  | R | R |  |  |  |  | I |  |
| IA-03 Ödeme ve hazine | I | C | A |  | R |  | R | R |  |  |  | I |  |
| IA-04 Siparişten tahsilata (O2C) |  | I | A |  | R |  |  | R |  |  |  | I |  |
| IA-05 Kasa ve nakit yönetimi |  |  | A |  | R |  |  |  | R |  |  | I |  |
| IA-06 Ay sonu kapanış (R2R) | I | A |  |  | C |  | R | R |  |  |  | I |  |
| IA-07 Bordro ve personel ana veri |  | A | R |  |  |  |  |  |  |  | R | I |  |
| IA-08 Kontrol modeli ve bulgu inceleme | I | A | C | C |  |  |  |  |  |  |  | R | C |

Ayrıntılı adım bazında sorumlular her iş akışı dokümanında (`02_is_akislari/IA-xx`) verilir.
