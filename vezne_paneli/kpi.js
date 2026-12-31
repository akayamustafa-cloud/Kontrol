  // ======================== v3.1 — KPI & RİSK KARNESİ ========================
  // Tek yerde duran eşikler: hem hesap hem sayfadaki yöntem açıklaması buradan beslenir.
  // kademe: [alt sınır, puan] çiftleri, büyükten küçüğe; ilk tutan geçer.
  const KPI = {
    ilk: 10,
    kadroGun: 10,        // bir işletmede kadro sayılmak için en az iş günü
    ayrilikGun: 60,      // bu kadar takvim günü hareketi olmayan "ayrılmış" tahmin edilir
    olayTL: 50,          // bunun altındaki fark, kuruş yuvarlaması sayılır
    kapanmaGun: 10,      // bu kadar iş gününde ters yönde aynı tutarla kapanan fark, kayıt sırası sayılır
    sabitCalisma: 2,     // sabit devir ancak kişi o günlerin en az bu kadarında çalıştıysa puan getirir
    sistemselOran: 0.15, // aynı gün çalışanların bu oranından fazlasında sayım farkı varsa gün kişiye yazılmaz
    yuksek: 40,
    orta: 20,
    acilisTL: 500,       // ilk çalışma gününde bundan büyük fark: eksik açılış devri
    acikFark: [[25000, 12], [5000, 10], [500, 7], [50, 3]],
    olay: 2, olayTavan: 10,
    sayimGun: 2, sayimTutar: [[100000, 8], [10000, 4]], sayimTavan: 13,
    sabitYuksek: 12, sabitOrta: 6,
    kasaLimit: 13, kasa1000: 7, kasaAz: 3,
    iptalAdet: 6, iptalTavan: 12, iptalTutar: [[10000, 8], [1000, 4]],
    noksanAdet: 6, fazlaAdet: 3, tutanakTavan: 14, tutanakTutar: [[1000, 6], [100, 3]]
  };
  const KPI_BILESEN = [
    { id: 'mutabakat', ad: 'Mutabakat farkı', renk: '#3b82f6', tavan: 35 },
    { id: 'suistimal', ad: 'Suistimal göstergesi', renk: '#e0487a', tavan: 25 },
    { id: 'iptal', ad: 'İptal talebi', renk: '#d9820a', tavan: 20 },
    { id: 'tutanak', ad: 'Noksan / fazla tutanağı', renk: '#8b5cf6', tavan: 20 }
  ];
  const KPI_TUR = { 'Tahsilat İptal Talebi': 'iptal', 'Kasa Noksanı': 'noksan', 'Kasa Fazlası': 'fazla' };

  const kademe = (deger, liste) => (liste.find(([alt]) => deger >= alt) || [0, 0])[1];
  const gunFarki = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 86400000);
  const kisiAnahtar = (c) => normCode(c.code) || normTr(c.name);
  const subeAdi = (kaynak) => shortMuhim(String(kaynak || '').replace(/\s*(Nakit|Kredi Kartı)$/i, ''));
  const kpiSeviye = (p) => (p >= KPI.yuksek ? 'Yüksek' : p >= KPI.orta ? 'Orta' : p > 0 ? 'Düşük' : 'Bulgu yok');

  // Kurulumla gelen ve hiç değiştirilmemiş tutanaklar: gerçek olup olmadığı bilinemez
  let kurulumTutanak = null;
  function kurulumKaydiMi(t) {
    if (!kurulumTutanak) kurulumTutanak = new Map((state.kurulumTutanak || createSeedTutanaklar()).map((x) => [x.id, x]));
    const k = kurulumTutanak.get(t.id);
    return !!k && ['no', 'date', 'type', 'code', 'amount', 'reason', 'status'].every((a) => String(k[a]) === String(t[a]));
  }

  function kpiKisiGunleri(cache, c, E, yilBasi) {
    const devirDate = c.devirDate || state.meta.devirDate || '2025-12-31';
    const gunler = Array.from((cache.byCashierDay.get(kisiAnahtar(c)) || new Map()).values())
      .filter((g) => g.date > devirDate && g.date <= E)
      .sort((a, b) => a.date.localeCompare(b.date));
    const duzeltme = (state.adjustments || [])
      .filter((a) => { const x = findCashier(cache.idx, a.code, a.name); return x && kisiAnahtar(x) === kisiAnahtar(c); })
      .map((a) => [a.date || '', Number(a.amount) || 0]);
    const tol = Number(state.settings.tolerance) || 0.5;
    const s = { nakit: 0, kk: 0, sayim: [], calisilan: [] };
    const olaylar = [];
    let hareket = Number(c.devir) || 0;
    let tasinan = 0;
    let ilkGun = true;
    gunler.forEach((g) => {
      const acilis = hareket + duzeltme.reduce((t, [d, tutar]) => t + (d <= g.date ? tutar : 0), 0);
      const kapanis = acilis + g.nakit - g.banka;
      hareket += g.nakit - g.banka;
      if (g.date >= yilBasi) {
        s.nakit += g.nakit;
        s.kk += g.kk;
        if (g.nakit > 0 || g.kk > 0 || g.banka > 0) s.calisilan.push(g.date);
        const sayim = (g.hasCcbNakit || g.ccbOnayB > 0 || g.banka > 0) ? g.ccbOnayB - g.banka : 0;
        if (Math.abs(sayim) > tol) s.sayim.push({ date: g.date, tutar: Math.abs(sayim) });
      }
      if (!g.hasCcbNakit) return;
      // Bir kez oluşan devir farkı sonraki her güne taşınır; yalnızca değiştiği an olaydır.
      const devirFark = g.ccbBas - acilis;
      const kapanisFark = g.ccbKap - kapanis;
      [[devirFark - tasinan, ilkGun], [kapanisFark - devirFark, false]].forEach(([tutar, acilisMi]) => {
        if (Math.abs(tutar) > KPI.olayTL) olaylar.push({ date: g.date, sira: cache.gunSira.get(g.date), tutar, acilisMi });
      });
      tasinan = kapanisFark;
      ilkGun = false;
    });
    // Ters yönde aynı tutarla kapanan farkları eşleştir (açılış devri için süre sınırı yok)
    olaylar.forEach((o, i) => {
      if (o.kapandi) return;
      const es = olaylar.slice(i + 1).find((x) => !x.kapandi && Math.abs(x.tutar + o.tutar) <= 1 && (o.acilisMi || x.sira - o.sira <= KPI.kapanmaGun));
      if (es) { o.kapandi = true; es.kapandi = true; }
    });
    // İlk çalışma gününde oluşan ve kapanmayan fark: panelde eksik açılış devri, kişiye yazılmaz
    const acilis = olaylar.find((o) => o.acilisMi && !o.kapandi);
    s.acilisFark = acilis && Math.abs(acilis.tutar) >= KPI.acilisTL && Math.abs(tasinan - acilis.tutar) < Math.abs(tasinan) ? acilis.tutar : 0;
    s.acikFark = tasinan - s.acilisFark;
    s.ccbFark = tasinan;
    s.olaylar = olaylar.filter((o) => !o.kapandi && !o.acilisMi && o.date >= yilBasi);
    // Aynı gün aynı tutar hem kapanış hem sayım farkı olarak görünür; bir kez sayılır
    s.sayim = s.sayim.filter((x) => x.tutar > KPI.olayTL && !olaylar.some((o) => o.date === x.date && Math.abs(Math.abs(o.tutar) - x.tutar) <= 1));
    return s;
  }

  function kpiTurnover(cache, E, yilBasi) {
    const veriBasi = cache.availableDates.find((d) => d >= yilBasi) || yilBasi;
    const kayit = new Map(); // "kişi|işletme" -> { c, sube, gunler:Set }
    const ekle = (c, sube) => {
      const k = kisiAnahtar(c) + '|' + sube;
      if (!kayit.has(k)) kayit.set(k, { c, sube, gunler: new Set() });
      return kayit.get(k);
    };
    state.ccb.forEach((r) => {
      if (!r.date || r.date < yilBasi || r.date > E || !(Number(r.tutar) > 0)) return;
      if (r.type !== 'NAKİT TAHSİLAT' && r.type !== 'KREDIKARTI') return;
      const c = findCashier(cache.idx, r.code, r.name);
      if (c && !isCenterDept(c.dept)) ekle(c, subeAdi(r.source)).gunler.add(r.date);
    });
    const kesin = (c) => c.girisTarihi || c.cikisTarihi || c.status === 'Pasif';
    state.cashiers.forEach((c) => { if (!isCenterDept(c.dept) && (c.girisTarihi || c.cikisTarihi)) ekle(c, shortMuhim(c.dept)); });

    const degerlendir = (c, gunler, kadrolu) => {
      const g = Array.from(gunler).sort();
      if (g.length < KPI.kadroGun && !(kadrolu && kesin(c))) return null;
      const ilk = (kadrolu && c.girisTarihi) || g[0] || c.cikisTarihi;
      if (!ilk || ilk > E) return null;
      const son = (kadrolu && c.cikisTarihi) || g[g.length - 1] || E;
      const girdi = kadrolu && c.girisTarihi ? c.girisTarihi >= yilBasi : gunFarki(veriBasi, ilk) > KPI.ayrilikGun;
      let ayrildi;
      if (kadrolu && c.cikisTarihi) ayrildi = c.cikisTarihi <= E;
      else if (kadrolu && c.status === 'Pasif') ayrildi = true;
      else {
        const izinde = c.status === 'İzinli' || (c.attendance && c.attendance !== 'Görevde');
        ayrildi = !(kadrolu && izinde) && gunFarki(son, E) > KPI.ayrilikGun;
      }
      // Önceki yıl ayrılmış kişi bu yılın kadrosunda değildir
      if (ayrildi && son < yilBasi) return null;
      return { c, ilk, son, girdi, ayrildi, tahmin: !(kadrolu && kesin(c)) };
    };
    const ozet = (liste) => {
      const giren = liste.filter((x) => x.girdi), ayrilan = liste.filter((x) => x.ayrildi);
      const bas = liste.length - giren.length, son = liste.length - ayrilan.length;
      const ort = (bas + son) / 2;
      return { bas, kadro: son, giren, ayrilan, oran: ort > 0 ? (ayrilan.length / ort) * 100 : 0 };
    };

    const kisiler = new Map();
    const subeler = new Map();
    kayit.forEach(({ c, sube, gunler }) => {
      const k = kisiAnahtar(c);
      if (!kisiler.has(k)) kisiler.set(k, { c, gunler: new Set() });
      gunler.forEach((d) => kisiler.get(k).gunler.add(d));
    });
    const genelListe = Array.from(kisiler.values()).map((x) => degerlendir(x.c, x.gunler, true)).filter(Boolean);
    const genelDurum = new Map(genelListe.map((x) => [kisiAnahtar(x.c), x]));
    kayit.forEach(({ c, sube, gunler }) => {
      const d = degerlendir(c, gunler, asciiFold(sube) === asciiFold(shortMuhim(c.dept)));
      if (!d) return;
      const g = genelDurum.get(kisiAnahtar(c));
      d.gecis = d.ayrildi && !!g && !g.ayrildi; // kurumda çalışıyor, bu işletmeden ayrılmış
      const a = asciiFold(sube);
      if (!subeler.has(a)) subeler.set(a, []);
      subeler.get(a).push(d);
    });
    return { genel: ozet(genelListe), sube: (ad) => ozet(subeler.get(asciiFold(ad)) || []) };
  }

  function kpiHesapla(E) {
    const cache = getLedgerCache();
    if (!cache.kpi) cache.kpi = new Map();
    if (cache.kpi.has(E)) return cache.kpi.get(E);
    if (!cache.gunSira) cache.gunSira = new Map(cache.availableDates.map((d, i) => [d, i]));
    const yilBasi = E.slice(0, 4) + '-01-01';
    const recon = computeReconciliation(E);
    const audit = computeFraudAudit(recon);
    const satir = new Map(recon.rows.map((r) => [r.key, r]));
    const sabit = new Map(audit.repeatCarryovers.map((x) => [normCode(x.code) || normTr(x.name), x]));
    const bekleyen = new Map(audit.unsentCash.map((x) => [normCode(x.code) || normTr(x.name), x]));
    const ornekDahil = state.settings.kpiOrnek === true;

    const tutanaklar = (state.tutanaklar || [])
      .filter((t) => KPI_TUR[t.type] && (!t.date || (t.date >= yilBasi && t.date <= E)))
      .map((t) => ({ t, tur: KPI_TUR[t.type], tutar: Math.abs(Number(t.amount) || 0), ornek: kurulumKaydiMi(t), sube: shortMuhim(t.dept) }));
    const kisiTutanak = new Map();
    tutanaklar.forEach((x) => {
      const c = findCashier(cache.idx, x.t.code, x.t.name);
      if (!c) return;
      const k = kisiAnahtar(c);
      if (!kisiTutanak.has(k)) kisiTutanak.set(k, []);
      kisiTutanak.get(k).push(x);
    });

    const gorulen = new Set();
    const kisiler = [];
    state.cashiers.forEach((c) => {
      const k = kisiAnahtar(c);
      if (isCenterDept(c.dept) || gorulen.has(k)) return;
      gorulen.add(k);
      kisiler.push(Object.assign({ k, code: c.code, name: c.name, dept: c.dept, sube: shortMuhim(c.dept) }, kpiKisiGunleri(cache, c, E, yilBasi)));
    });

    // Çok kişide aynı gün çıkan sayım farkı kişiye değil güne aittir
    const gunCalisan = new Map(), gunFarkli = new Map();
    kisiler.forEach((p) => {
      p.calisilan.forEach((d) => gunCalisan.set(d, (gunCalisan.get(d) || 0) + 1));
      p.sayim.forEach((s) => gunFarkli.set(s.date, (gunFarkli.get(s.date) || 0) + 1));
    });
    const sistemsel = Array.from(gunFarkli)
      .filter(([d, n]) => n >= 5 && n / Math.max(1, gunCalisan.get(d) || 0) > KPI.sistemselOran)
      .sort((a, b) => a[0].localeCompare(b[0]));
    const sistemselGun = new Set(sistemsel.map(([d]) => d));

    const yuksekKasa = Number(state.settings.highBalanceLimit) || 10000;
    kisiler.forEach((p) => {
      const nedenler = [];
      const neden = (puan, metin) => { if (puan > 0) nedenler.push([puan, metin]); return puan; };
      const kisisel = p.sayim.filter((s) => !sistemselGun.has(s.date));
      const enBuyuk = kisisel.reduce((m, s) => Math.max(m, s.tutar), 0);
      p.sayimGun = kisisel.length;
      p.sayimEnBuyuk = enBuyuk;
      p.tutanak = kisiTutanak.get(p.k) || [];
      const say = (tur, puanlik) => p.tutanak.filter((x) => x.tur === tur && (!puanlik || ((ornekDahil || !x.ornek) && x.t.status !== 'Reddedildi')));
      const topla = (l) => l.reduce((s, x) => s + x.tutar, 0);
      ['iptal', 'noksan', 'fazla'].forEach((tur) => {
        const l = say(tur);
        p[tur] = { adet: l.length, tutar: topla(l), ornek: l.length > 0 && l.every((x) => x.ornek) };
      });
      p.sabit = sabit.get(p.k) || null;
      p.bekleyen = bekleyen.get(p.k) || null;
      p.gosterge = (p.sabit ? 1 : 0) + (p.bekleyen ? 1 : 0);
      p.kapanis = satir.has(p.k) ? satir.get(p.k).kapanis : 0;

      const iptal = say('iptal', true), noksan = say('noksan', true), fazla = say('fazla', true);
      // Kasa, CC&B'nin gördüğü tutarla sınırlanır: kayıt farkı ayrıca "gönderilmeyen para" sayılmaz
      const kasa = p.bekleyen ? Math.min(p.bekleyen.kapanis, p.bekleyen.kapanis + p.ccbFark) : 0;
      const kasaPuan = kasa < (Number(state.settings.fraudUnsentMin) || 100) ? 0 : kasa >= yuksekKasa ? KPI.kasaLimit : kasa >= 1000 ? KPI.kasa1000 : KPI.kasaAz;
      const fark = Math.abs(p.acikFark);
      const sabitSon = p.sabit ? cache.gunSira.get(p.sabit.sequence[p.sabit.sequence.length - 1].date) : 0;
      const sabitCalisma = p.sabit ? p.calisilan.filter((d) => { const s = cache.gunSira.get(d); return s <= sabitSon && s > sabitSon - p.sabit.streakDays; }).length : 0;
      const sabitPuan = sabitCalisma < KPI.sabitCalisma ? 0 : p.sabit.risk === 'Yüksek' ? KPI.sabitYuksek : KPI.sabitOrta;
      const olayTL = p.olaylar.reduce((s, o) => s + Math.abs(o.tutar), 0);
      p.sonHareket = p.calisilan[p.calisilan.length - 1] || '';
      p.puan = {
        mutabakat: neden(kademe(fark, KPI.acikFark), `Açık devir farkı ${fmtTL(p.acikFark, 0)}`)
          + neden(Math.min(KPI.olayTavan, p.olaylar.length * KPI.olay), `${p.olaylar.length} kapanmayan fark kaydı · ${fmtTL(olayTL, 0)}`)
          + neden(Math.min(KPI.sayimTavan, p.sayimGun * KPI.sayimGun + kademe(enBuyuk, KPI.sayimTutar)),
            `${p.sayimGun} gün sayım farkı · en çok ${fmtTL(enBuyuk, 0)}`),
        suistimal: neden(sabitPuan, p.sabit ? `${p.sabit.streakDays} gün sabit devir · ${fmtTL(p.sabit.maxBal, 0)}` : '')
          + neden(kasaPuan, `Gönderilmeyen kasa ${fmtTL(kasa, 0)}`),
        iptal: iptal.length ? neden(Math.min(KPI.iptalTavan, iptal.length * KPI.iptalAdet) + kademe(topla(iptal), KPI.iptalTutar), `${iptal.length} iptal talebi · ${fmtCompactTL(topla(iptal))}`) : 0,
        tutanak: noksan.length + fazla.length ? neden(Math.min(KPI.tutanakTavan, noksan.length * KPI.noksanAdet + fazla.length * KPI.fazlaAdet) + kademe(topla(noksan) + topla(fazla), KPI.tutanakTutar),
          `${noksan.length} noksan, ${fazla.length} fazla tutanağı · ${fmtTL(topla(noksan) + topla(fazla), 0)}`) : 0
      };
      p.toplam = KPI_BILESEN.reduce((s, b) => s + p.puan[b.id], 0);
      p.seviye = kpiSeviye(p.toplam);
      p.nedenler = nedenler.sort((a, b) => b[0] - a[0]).map(([, m]) => m);
    });
    kisiler.sort((a, b) => b.toplam - a.toplam || Math.abs(b.acikFark) - Math.abs(a.acikFark) || (b.nakit + b.kk) - (a.nakit + a.kk) || a.name.localeCompare(b.name, 'tr'));

    // İşletme tahsilatı kaynağa (gişeye) göre: MUHİM Raporları ile aynı toplam
    const tahsilat = new Map();
    const merkez = { nakit: 0, kk: 0 };
    state.ccb.forEach((r) => {
      if (!r.date || r.date < yilBasi || r.date > E) return;
      const alan = r.type === 'NAKİT TAHSİLAT' ? 'nakit' : r.type === 'KREDIKARTI' ? 'kk' : '';
      if (!alan || !(r.source || '').trim()) return;
      const tutar = Number(r.tutar) || 0;
      const a = asciiFold(subeAdi(r.source));
      if (!tahsilat.has(a)) tahsilat.set(a, { nakit: 0, kk: 0 });
      tahsilat.get(a)[alan] += tutar;
      const c = findCashier(cache.idx, r.code, r.name);
      if (!c || isCenterDept(c.dept)) merkez[alan] += tutar;
    });
    const turnover = kpiTurnover(cache, E, yilBasi);
    const topla = (l, alan) => ({ adet: l.reduce((s, p) => s + p[alan].adet, 0), tutar: l.reduce((s, p) => s + p[alan].tutar, 0) });
    const tutanakOzet = (l) => {
      const o = {};
      ['iptal', 'noksan', 'fazla'].forEach((tur) => {
        const x = l.filter((t) => t.tur === tur);
        o[tur] = { adet: x.length, tutar: x.reduce((s, t) => s + t.tutar, 0), acik: x.filter((t) => t.t.status === 'Açık / İncelemede').length };
      });
      return o;
    };
    const ozet = (liste, para, to, tut) => Object.assign({
      nakit: para.nakit, kk: para.kk, turnover: to,
      sabit: liste.filter((p) => p.sabit).length, bekleyen: liste.filter((p) => p.bekleyen).length,
      gosterge: liste.reduce((s, p) => s + p.gosterge, 0),
      yuksek: liste.filter((p) => p.seviye === 'Yüksek').length, orta: liste.filter((p) => p.seviye === 'Orta').length
    }, tutanakOzet(tut));
    const adlar = Array.from(new Map(getAllMuhims().filter((m) => !isCenterDept(m)).map((m) => [asciiFold(shortMuhim(m)), shortMuhim(m)])).values());
    const subeler = adlar.map((ad) => {
      const a = asciiFold(ad);
      return Object.assign({ ad }, ozet(kisiler.filter((p) => asciiFold(p.sube) === a), tahsilat.get(a) || { nakit: 0, kk: 0 }, turnover.sube(ad), tutanaklar.filter((t) => asciiFold(t.sube) === a)));
    }).sort((a, b) => b.turnover.oran - a.turnover.oran || b.nakit - a.nakit);
    const hepsi = { nakit: 0, kk: 0 };
    tahsilat.forEach((x) => { hepsi.nakit += x.nakit; hepsi.kk += x.kk; });

    const sonuc = { E, yilBasi, kisiler, subeler, genel: ozet(kisiler, hepsi, turnover.genel, tutanaklar), merkez, sistemsel, ornekler: tutanaklar.filter((t) => t.ornek).map((t) => t.t), ornekDahil };
    cache.kpi.set(E, sonuc);
    return sonuc;
  }

  const yuzde = (n) => '%' + n.toFixed(1).replace('.', ',');
  const bosHucre = '<span class="bos">—</span>';

  function kpiKisiSatiri(p, sira, E) {
    const uzakta = p.sonHareket && gunFarki(p.sonHareket, E) > KPI.ayrilikGun;
    const cubuk = KPI_BILESEN.filter((b) => p.puan[b.id] > 0).map((b) => `<i style="width:${p.puan[b.id]}%;background:${b.renk}"></i>`).join('');
    const dokum = KPI_BILESEN.map((b) => `${b.ad}: ${p.puan[b.id]}/${b.tavan}`).join('\n');
    const cls = p.seviye === 'Yüksek' ? 'val-neg' : p.seviye === 'Orta' ? 'val-warn' : '';
    const tut = (x) => (x.adet ? `<strong>${x.adet}</strong><small>${fmtCompactTL(x.tutar)}${x.ornek ? ' · kurulum' : ''}</small>` : bosHucre);
    const gos = [p.sabit ? 'sabit' : '', p.bekleyen ? 'kasa' : ''].filter(Boolean).join(', ');
    return `
      <tr class="clickable" data-open-kisi="${esc(p.code)}">
        <td class="kpi-sira num">${sira}</td>
        <td>
          <div class="cell-user">
            <div class="avatar" style="background:${avatarBg(p.code)}">${esc(initials(p.name))}</div>
            <div><div class="cell-user-name">${esc(p.name)}</div><div class="cell-user-sub">${esc(p.sube)} · ${esc(p.code)}</div>${uzakta ? `<div class="cell-user-sub val-warn">Son hareket ${fmtDateTr(p.sonHareket)}</div>` : ''}</div>
          </div>
        </td>
        <td><div class="kpi-puan" title="${esc(dokum)}"><b class="num">${p.toplam}</b><span><span class="kpi-cubuk">${cubuk}</span><em class="${cls}">${p.seviye}</em></span></div></td>
        <td><div class="kpi-neden num" title="${esc(p.nedenler.join('\n'))}">${p.nedenler.length ? p.nedenler.map(esc).join('<br>') : bosHucre}</div></td>
        <td class="right num">${p.nakit ? fmtTL(p.nakit, 0) : bosHucre}</td>
        <td class="right num">${p.kk ? fmtTL(p.kk, 0) : bosHucre}</td>
        <td class="right num">${tut(p.iptal)}</td>
        <td class="right num">${tut(p.noksan)}</td>
        <td class="right num">${tut(p.fazla)}</td>
        <td class="right num">${p.gosterge ? `<strong>${p.gosterge}</strong><small>${gos}</small>` : bosHucre}</td>
      </tr>`;
  }

  function kpiSubeSatiri(s, enYuksek) {
    const t = s.turnover;
    const acik = ui.kpiAcik === s.ad;
    const tut = (x) => (x.adet ? `<strong>${x.adet}</strong><small>${fmtCompactTL(x.tutar)}</small>` : bosHucre);
    const gecis = t.ayrilan.filter((x) => x.gecis).length;
    const liste = (l, tarih, bos) => l.length
      ? l.slice().sort((a, b) => b[tarih].localeCompare(a[tarih])).map((x) => `<button type="button" data-open-kisi="${esc(x.c.code)}">${esc(x.c.name)} <span class="num">· ${tarih === 'son' ? 'son' : 'ilk'} ${x.tahmin ? 'hareket' : 'gün'} ${fmtDateTr(x[tarih])}${x.gecis ? ' · başka işletmeye geçti' : ''}</span></button>`).join('')
      : `<span class="bos">${bos}</span>`;
    return `
      <tr>
        <td><button class="kpi-ac" type="button" data-kpi-sube="${esc(s.ad)}" aria-expanded="${acik}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>${esc(s.ad)}</button></td>
        <td class="right num">${t.kadro}</td>
        <td class="right num">${t.giren.length || bosHucre}</td>
        <td class="right num">${t.ayrilan.length ? `<strong>${t.ayrilan.length}</strong>${gecis ? `<small>${gecis} geçiş</small>` : ''}` : bosHucre}</td>
        <td><div class="kpi-oran"><i><i style="width:${enYuksek > 0 ? ((t.oran / enYuksek) * 100).toFixed(1) : 0}%"></i></i><b class="num">${yuzde(t.oran)}</b></div></td>
        <td class="right num">${fmtTL(s.nakit, 0)}</td>
        <td class="right num">${s.kk ? fmtTL(s.kk, 0) : bosHucre}</td>
        <td class="right num">${tut(s.iptal)}</td>
        <td class="right num">${tut(s.noksan)}</td>
        <td class="right num">${tut(s.fazla)}</td>
        <td class="right num">${s.gosterge || bosHucre}</td>
        <td class="right num"><span class="${s.yuksek ? 'val-neg' : 'bos'}">${s.yuksek}</span> / <span class="${s.orta ? 'val-warn' : 'bos'}">${s.orta}</span></td>
      </tr>
      <tr class="kpi-detay" ${acik ? '' : 'hidden'}><td colspan="12"><div class="kpi-hareket">
        <div><h4>Ayrılan (${t.ayrilan.length})</h4>${liste(t.ayrilan, 'son', 'Ayrılan yok')}</div>
        <div><h4>Giren (${t.giren.length})</h4>${liste(t.giren, 'ilk', 'Giren yok')}</div>
      </div></td></tr>`;
  }

  function renderKpiView(recon) {
    const k = kpiHesapla(recon.date);
    if (ui.kpiMuhim && !k.subeler.some((s) => s.ad === ui.kpiMuhim)) ui.kpiMuhim = '';
    const o = ui.kpiMuhim ? k.subeler.find((s) => s.ad === ui.kpiMuhim) : k.genel;
    const kisiler = ui.kpiMuhim ? k.kisiler.filter((p) => p.sube === ui.kpiMuhim) : k.kisiler;
    const id = (x) => document.getElementById(x);

    id('kpiMuhim').innerHTML = `<option value="">Tüm işletmeler (${k.subeler.length})</option>` +
      k.subeler.map((s) => s.ad).sort((a, b) => a.localeCompare(b, 'tr')).map((ad) => `<option value="${esc(ad)}" ${ad === ui.kpiMuhim ? 'selected' : ''}>${esc(ad)}</option>`).join('');
    id('kpiDonem').textContent = `${fmtDateTr(k.yilBasi)} – ${fmtDateTr(k.E)}`;

    const t = o.turnover;
    const tahsilat = o.nakit + o.kk;
    id('kpiKareler').innerHTML = [
      ['raporlar', 'Nakit Tahsilat', fmtCompactTL(o.nakit), `tahsilat payı ${yuzde(tahsilat ? (o.nakit / tahsilat) * 100 : 0)}`],
      ['raporlar', 'Kredi Kartı', fmtCompactTL(o.kk), `tahsilat payı ${yuzde(tahsilat ? (o.kk / tahsilat) * 100 : 0)}`],
      ['', 'Turnover (tahmini)', yuzde(t.oran), `${t.ayrilan.length} ayrılan · ${t.giren.length} giren`],
      ['iptal', 'İptal Talebi', o.iptal.adet, o.iptal.adet ? `${fmtCompactTL(o.iptal.tutar)} · ${o.iptal.acik} açık` : 'kayıt yok'],
      ['kasafark', 'Noksan / Fazla', `${o.noksan.adet} / ${o.fazla.adet}`, `${fmtTL(o.noksan.tutar, 0)} / ${fmtTL(o.fazla.tutar, 0)}`],
      ['suistimal', 'Suistimal Göstergesi', o.gosterge, `${o.sabit} sabit · ${o.bekleyen} bekleyen`]
    ].map(([git, ad, deger, alt]) => `<button class="card kpi-kare" type="button" data-kpi-git="${git}"><span>${ad}</span><strong class="num">${deger}</strong><span class="num" title="${alt}">${alt}</span></button>`).join('');

    const orn = k.ornekler;
    id('kpiOrnek').innerHTML = !orn.length ? '' : `
      <div class="alert-banner" style="margin-top:0;">
        <span>${k.ornekDahil
          ? `Kurulumla gelen ${orn.length} tutanak puana dahil edildi.`
          : `<strong>${orn.length} tutanak puana katılmadı.</strong> ${esc(orn.map((x) => x.no).join(', '))} panelin kurulumuyla geldi ve hiç değiştirilmedi. Gerçek kayıtlarsa puana katın, örnekse ilgili ekrandan silin.`}</span>
        <button class="btn btn-subtle btn-sm" id="kpiOrnekBtn" type="button">${k.ornekDahil ? 'Puandan çıkar' : 'Gerçek kayıtlar, puana kat'}</button>
      </div>`;
    const ornBtn = id('kpiOrnekBtn');
    if (ornBtn) ornBtn.addEventListener('click', () => {
      if (!requirePerm('edit', 'Kurulum Tutanaklarını Puana Katma')) return;
      state.settings.kpiOrnek = !k.ornekDahil;
      saveState();
      logAudit('KPI tutanak kapsamı değişti', state.settings.kpiOrnek ? 'Kurulum tutanakları puana katıldı' : 'Kurulum tutanakları puandan çıkarıldı');
      renderAll();
    });

    const ilk = kisiler.filter((p) => p.toplam > 0).slice(0, KPI.ilk);
    const kalan = kisiler.slice(ilk.length);
    id('kpiListeBaslik').textContent = ilk.length === KPI.ilk || !ilk.length ? `Dikkat Edilecek ${KPI.ilk} Personel` : `Dikkat Edilecek ${ilk.length} Personel`;
    id('kpiLejant').innerHTML = KPI_BILESEN.map((b) => `<span><i style="background:${b.renk}"></i>${b.ad}</span>`).join('');
    id('kpiIlk').innerHTML = ilk.length ? ilk.map((p, i) => kpiKisiSatiri(p, i + 1, k.E)).join('') : '<tr><td colspan="10" class="empty-state">Bu işletmede bulgusu olan personel yok.</td></tr>';
    const acik = !!ui.kpiTumu && kalan.length > 0;
    id('kpiKalan').innerHTML = acik ? kalan.map((p, i) => kpiKisiSatiri(p, ilk.length + i + 1, k.E)).join('') : '';
    id('kpiKalan').hidden = !acik;
    id('kpiListeKutu').classList.toggle('acik', acik);
    const btn = id('kpiKalanBtn');
    btn.parentElement.hidden = kalan.length === 0;
    btn.setAttribute('aria-expanded', String(acik));
    btn.textContent = acik ? `Kalan ${kalan.length} personeli gizle` : `Kalan ${kalan.length} personeli göster`;

    const eksikDevir = kisiler.filter((p) => p.acilisFark).sort((a, b) => Math.abs(b.acilisFark) - Math.abs(a.acilisFark));
    id('kpiVeriNotu').innerHTML = eksikDevir.length
      ? `<strong>Puana katılmadı:</strong> ${eksikDevir.length} kişide ilk çalışma gününde oluşan fark var; panelde açılış devri eksik görünüyor. ${eksikDevir.slice(0, 5).map((p) => `${esc(p.name)} ${fmtTL(p.acilisFark, 0)}`).join(', ')}${eksikDevir.length > 5 ? ` ve ${eksikDevir.length - 5} kişi daha` : ''}.`
      : '';

    const enYuksek = Math.max(...k.subeler.map((s) => s.turnover.oran));
    const subeler = ui.kpiMuhim ? [o] : k.subeler;
    const g = k.genel;
    id('kpiSubeAlt').textContent = 'Turnover sırasıyla · giren ve ayrılanları görmek için işletmeye tıklayın';
    id('kpiSube').innerHTML = subeler.map((s) => kpiSubeSatiri(s, enYuksek)).join('') + (ui.kpiMuhim ? '' : `
      <tr class="row-subtotal">
        <td>Toplam (${k.subeler.length} işletme)</td>
        <td class="right num">${g.turnover.kadro}</td><td class="right num">${g.turnover.giren.length}</td><td class="right num">${g.turnover.ayrilan.length}</td>
        <td class="num">${yuzde(g.turnover.oran)}</td>
        <td class="right num">${fmtTL(g.nakit, 0)}</td><td class="right num">${fmtTL(g.kk, 0)}</td>
        <td class="right num">${g.iptal.adet}</td><td class="right num">${g.noksan.adet}</td><td class="right num">${g.fazla.adet}</td>
        <td class="right num">${g.gosterge}</td><td class="right num">${g.yuksek} / ${g.orta}</td>
      </tr>`);
    id('kpiDipnot').innerHTML = [
      'İşletmeler arası geçişler işletme satırında sayılır, kurum toplamında sayılmaz; bu yüzden toplam, satırların toplamından farklı olabilir.',
      k.merkez.nakit + k.merkez.kk > 0 ? `Tahsilat gişeye göredir ve MUHİM Raporları ile aynıdır. ${fmtTL(k.merkez.nakit, 0)} nakit ve ${fmtTL(k.merkez.kk, 0)} kredi kartı, personel listesinde olmayan Genel / Merkez kullanıcılarına aittir.` : ''
    ].filter(Boolean).join('<br>');

    const kad = (l) => l.map(([alt, p]) => `≥ ${fmtTL(alt, 0)}: ${p}`).join(' · ');
    id('kpiYontem').innerHTML = `
      <p>Puan 0–100 arasıdır. ${KPI.yuksek} ve üzeri Yüksek, ${KPI.orta} ve üzeri Orta kabul edilir. Tahsilat tutarı tek başına puan getirmez.</p>
      <table>
        <tr><td>Mutabakat: bugün hâlâ açık devir farkı</td><td>${kad(KPI.acikFark)}</td></tr>
        <tr><td>Mutabakat: yıl içinde oluşan ve kapanmayan fark (${fmtTL(KPI.olayTL, 0)} üstü). Sonraki günlere taşınan fark tek sayılır, ${KPI.kapanmaGun} iş gününde ters kayıtla kapanan sayılmaz</td><td>kayıt başına ${KPI.olay}, en çok ${KPI.olayTavan}</td></tr>
        <tr><td>Mutabakat: kişisel sayım farkı günü (${fmtTL(KPI.olayTL, 0)} üstü)</td><td>gün başına ${KPI.sayimGun} + en büyük tutar ${kad(KPI.sayimTutar)}, en çok ${KPI.sayimTavan}</td></tr>
        <tr><td>Suistimal: son 30 iş gününde sabit devir. Kişi o günlerin en az ${KPI.sabitCalisma} gününde çalıştıysa sayılır</td><td>Yüksek risk ${KPI.sabitYuksek} · Orta ${KPI.sabitOrta}</td></tr>
        <tr><td>Suistimal: seçili günde gönderilmeyen kasa. CC&amp;B kapanışını aşan kısım kayıt farkıdır, burada sayılmaz</td><td>≥ ${fmtTL(Number(state.settings.highBalanceLimit) || 10000, 0)}: ${KPI.kasaLimit} · ≥ ₺1.000: ${KPI.kasa1000} · altı: ${KPI.kasaAz}</td></tr>
        <tr><td>İptal talebi (reddedilenler hariç)</td><td>adet × ${KPI.iptalAdet}, en çok ${KPI.iptalTavan} + tutar ${kad(KPI.iptalTutar)}</td></tr>
        <tr><td>Kasa tutanağı</td><td>noksan × ${KPI.noksanAdet}, fazla × ${KPI.fazlaAdet}, en çok ${KPI.tutanakTavan} + tutar ${kad(KPI.tutanakTutar)}</td></tr>
      </table>
      ${k.sistemsel.length ? `<p><strong>Kişiye yazılmayan günler:</strong> ${k.sistemsel.map(([d, n]) => `${fmtDateTr(d)} (${n} kişi)`).join(', ')}. Aynı gün çok sayıda kişide sayım farkı çıktığı için veri veya aktarım kaynaklı sayıldı.</p>` : ''}
      <p><strong>Turnover</strong> = ayrılan ÷ ortalama kadro. Panelde işe giriş ve ayrılış tarihi tutulmadığı için tahsilat hareketinden tahmin edilir: bir işletmede en az ${KPI.kadroGun} iş günü çalışan kadro sayılır, ${KPI.ayrilikGun} günden uzun süredir hareketi olmayan ayrılmış, yılın ilk ${KPI.ayrilikGun} gününden sonra başlayan yeni girmiş kabul edilir. İzinli, raporlu ve geçici görevdeki kişiler ayrılmış sayılmaz. Veznedar kartına “İşe Giriş” ve “Ayrılış” tarihi yazılırsa tahmin yerine o tarih kullanılır.</p>`;
  }

  function exportKpiExcel() {
    const k = kpiHesapla(state.meta.mutabakatDate);
    const y = (n) => Number((n || 0).toFixed(2));
    const kisiler = ui.kpiMuhim ? k.kisiler.filter((p) => p.sube === ui.kpiMuhim) : k.kisiler;
    const personel = [['SIRA', 'KOD', 'VEZNEDAR', 'MUHİM', 'PUAN (0-100)', 'SEVİYE', ...KPI_BILESEN.map((b) => `${b.ad.toLocaleUpperCase('tr')} PUANI (${b.tavan})`), 'NEDENLER', 'NAKİT (TL)', 'KREDİ KARTI (TL)', 'İPTAL ADET', 'İPTAL TUTARI (TL)', 'NOKSAN ADET', 'NOKSAN TUTARI (TL)', 'FAZLA ADET', 'FAZLA TUTARI (TL)', 'SABİT DEVİR (GÜN)', 'GÖNDERİLMEYEN KASA (TL)', 'AÇIK DEVİR FARKI (TL)', 'KAPANMAYAN FARK KAYDI', 'KİŞİSEL SAYIM FARKI (GÜN)', 'EKSİK AÇILIŞ DEVRİ (TL, PUANSIZ)', 'SON HAREKET']]
      .concat(kisiler.map((p, i) => [i + 1, p.code, p.name, p.dept, p.toplam, p.seviye, ...KPI_BILESEN.map((b) => p.puan[b.id]), p.nedenler.join('; '), y(p.nakit), y(p.kk), p.iptal.adet, y(p.iptal.tutar), p.noksan.adet, y(p.noksan.tutar), p.fazla.adet, y(p.fazla.tutar), p.sabit ? p.sabit.streakDays : 0, p.bekleyen ? y(p.bekleyen.kapanis) : 0, y(p.acikFark), p.olaylar.length, p.sayimGun, y(p.acilisFark), p.sonHareket ? fmtDateTr(p.sonHareket) : '']));
    const subeSatir = (ad, s) => [ad, s.turnover.bas, s.turnover.kadro, s.turnover.giren.length, s.turnover.ayrilan.length, y(s.turnover.oran), y(s.nakit), y(s.kk), s.iptal.adet, y(s.iptal.tutar), s.noksan.adet, y(s.noksan.tutar), s.fazla.adet, y(s.fazla.tutar), s.sabit, s.bekleyen, s.yuksek, s.orta];
    const isletme = [['İŞLETME', 'DÖNEM BAŞI KADRO', 'KADRO', 'GİREN', 'AYRILAN', 'TURNOVER (%)', 'NAKİT (TL)', 'KREDİ KARTI (TL)', 'İPTAL ADET', 'İPTAL TUTARI (TL)', 'NOKSAN ADET', 'NOKSAN TUTARI (TL)', 'FAZLA ADET', 'FAZLA TUTARI (TL)', 'SABİT DEVİR (KİŞİ)', 'GÖNDERİLMEYEN KASA (KİŞİ)', 'YÜKSEK PUANLI', 'ORTA PUANLI']]
      .concat((ui.kpiMuhim ? k.subeler.filter((s) => s.ad === ui.kpiMuhim) : k.subeler).map((s) => subeSatir(s.ad, s)), ui.kpiMuhim ? [] : [subeSatir('TOPLAM', k.genel)]);
    const hareket = [['İŞLETME', 'HAREKET', 'KOD', 'VEZNEDAR', 'TARİH', 'KAYNAK', 'AÇIKLAMA']];
    (ui.kpiMuhim ? k.subeler.filter((s) => s.ad === ui.kpiMuhim) : k.subeler).forEach((s) => {
      s.turnover.ayrilan.forEach((x) => hareket.push([s.ad, 'Ayrılan', x.c.code, x.c.name, fmtDateTr(x.son), x.tahmin ? 'Hareketten tahmin' : 'Veznedar kartı', x.gecis ? 'Başka işletmeye geçti' : '']));
      s.turnover.giren.forEach((x) => hareket.push([s.ad, 'Giren', x.c.code, x.c.name, fmtDateTr(x.ilk), x.tahmin ? 'Hareketten tahmin' : 'Veznedar kartı', '']));
    });
    const ad = `KPI_Risk_Karnesi_${ui.kpiMuhim ? ui.kpiMuhim + '_' : ''}${k.E}`;
    if (typeof window.XLSX === 'undefined') { exportSheetFile(ad, 'Personel', personel); return; }
    const yontem = [['Dönem', `${fmtDateTr(k.yilBasi)} – ${fmtDateTr(k.E)}`], ['Uyarı', 'Puan inceleme önceliğidir, suistimal kanıtı değildir.']]
      .concat(k.ornekler.length ? [['Kurulum tutanakları', `${k.ornekler.map((x) => x.no).join(', ')} — ${k.ornekDahil ? 'puana dahil' : 'puana katılmadı'}`]] : [], Array.from(document.querySelectorAll('#kpiYontem p, #kpiYontem tr'), (e) =>
        (e.tagName === 'TR' ? Array.from(e.cells, (h) => h.textContent.trim()) : ['Not', e.textContent.replace(/\s+/g, ' ').trim()])));
    const wb = window.XLSX.utils.book_new();
    [['Personel', personel], ['İşletme', isletme], ['Personel Değişimi', hareket], ['Yöntem', yontem]].forEach(([isim, veri]) => {
      const ws = window.XLSX.utils.aoa_to_sheet(veri);
      ws['!cols'] = veri[0].map((_, i) => ({ wch: Math.min(60, Math.max(10, ...veri.slice(0, 60).map((r) => String(r[i] == null ? '' : r[i]).length + 1))) }));
      window.XLSX.utils.book_append_sheet(wb, ws, isim);
    });
    window.XLSX.writeFile(wb, ad + '.xlsx');
    logAudit('Excel indirildi', ad);
    showToast(`${ad}.xlsx indirildi.`);
  }

  function kpiKur() {
    document.getElementById('kpiMuhim').addEventListener('change', (e) => { ui.kpiMuhim = e.target.value; ui.kpiAcik = ''; renderAll(); });
    document.getElementById('kpiExcelBtn').addEventListener('click', exportKpiExcel);
    document.getElementById('kpiKalanBtn').addEventListener('click', () => {
      ui.kpiTumu = !ui.kpiTumu;
      renderAll();
      if (!ui.kpiTumu) document.getElementById('kpiListeKutu').scrollTop = 0;
    });
    document.getElementById('kpiKareler').addEventListener('click', (e) => {
      const b = e.target.closest('[data-kpi-git]');
      if (!b) return;
      const git = b.getAttribute('data-kpi-git');
      if (git) switchView(git, { drill: true });
      else document.getElementById('kpiSube').closest('.card').scrollIntoView({ behavior: azHareket.matches ? 'auto' : 'smooth', block: 'start' });
    });
    document.getElementById('kpiSube').addEventListener('click', (e) => {
      const b = e.target.closest('[data-kpi-sube]');
      if (!b) return;
      const ad = b.getAttribute('data-kpi-sube');
      ui.kpiAcik = ui.kpiAcik === ad ? '' : ad;
      document.querySelectorAll('#kpiSube [data-kpi-sube]').forEach((x) => {
        const acik = x.getAttribute('data-kpi-sube') === ui.kpiAcik;
        x.setAttribute('aria-expanded', String(acik));
        x.closest('tr').nextElementSibling.hidden = !acik;
      });
    });
  }

