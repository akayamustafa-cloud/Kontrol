"""Metin yamaları: her yama kaynakta tam bir kez eşleşmelidir."""


class YamaHatasi(SystemExit):
    pass


def tek(metin, eski, yeni, ad):
    n = metin.count(eski)
    if n != 1:
        raise YamaHatasi(f"[{ad}] kaynakta {n} kez bulundu, 1 bekleniyordu. Kaynak v2.9 mu?")
    return metin.replace(eski, yeni)


def arasi(metin, bas, son, yeni, ad):
    """bas (dahil) ile son (hariç) arasını yeni ile değiştirir."""
    if metin.count(bas) != 1:
        raise YamaHatasi(f"[{ad}] başlangıç {metin.count(bas)} kez bulundu.")
    i = metin.index(bas)
    j = metin.find(son, i + len(bas))
    if j < 0:
        raise YamaHatasi(f"[{ad}] bitiş bulunamadı.")
    return metin[:i] + yeni + metin[j:]
