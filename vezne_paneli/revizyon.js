  // ======================== v3.3 — KURGU, GÜVENLİK, KULLANIM REVİZYONU ========================
  const bugunIso = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
  const satirSayisi = (n) => fmtNum0.format(n);

  // ---------- Rakam okuma ----------
  // "30.000" ve "1.234.567" binlik ayraçtır; "0.5" ve "196.7" ondalık kalır.
  function parseTrNumber(val) {
    if (typeof val === 'number') return isFinite(val) ? val : 0;
    let s = String(val == null ? '' : val).replace(/[₺TL\s\u00a0]/gi, '');
    if (!s || s === '-') return 0;
    const virgul = s.lastIndexOf(','), nokta = s.lastIndexOf('.');
    if (virgul >= 0 && nokta >= 0) s = virgul > nokta ? s.replace(/\./g, '').replace(',', '.') : s.replace(/,/g, '');
    else if (virgul >= 0) s = /^-?\d+,\d{1,2}$/.test(s) ? s.replace(',', '.') : s.replace(/,/g, '');
    else if (/^-?[1-9]\d{0,2}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
    const n = parseFloat(s);
    return isFinite(n) ? n : 0;
  }
  const PARA_ALANLARI = ['emNakit', 'emBanka', 'emKK', 'adjAmount', 'avAmount', 'tmAmount', 'vmDevir'];
  function paraOnizle(g) {
    const n = document.getElementById(g.id + 'Oku');
    if (n) n.textContent = g.value.trim() ? '= ' + fmtTL(parseTrNumber(g.value)) : '';
  }

  // ---------- Bağlantı ve ek güvenliği ----------
  // javascript: ve bilinmeyen şemalar bağlantı olamaz
  function normalizeFileUrl(raw) {
    const s = String(raw || '').trim();
    if (/^[a-zA-Z]:[\\/]/.test(s)) return 'file:///' + s.replace(/\\/g, '/');
    if (s.startsWith('\\\\')) return 'file:' + s.replace(/\\/g, '/');
    if (/^(https?|file):/i.test(s)) return s;
    return /^[a-z][a-z0-9+.-]*:/i.test(s) || !s ? '' : s;
  }
  const ekGuvenli = (s) => (/^data:(application\/(pdf|msword|vnd\.[\w.+-]+|octet-stream)|image\/(png|jpe?g|webp|gif))(;[\w=.+-]+)*;base64,[A-Za-z0-9+/=]*$/i.test(String(s || '')) ? s : '');

  // ---------- Elle hareket: açılış, seçilen günün açılışıdır ----------
  function elleAcilis(c, date) {
    const gun = (getLedgerCache().byCashierDay.get(kisiAnahtar(c)) || new Map()).get(date);
    if (gun && gun.hasCcbNakit) return 0; // o günün açılışı zaten ilk kayıtta
    const r = computeReconciliation(date).rows.find((x) => x.key === kisiAnahtar(c));
    return r ? r.baslangic : Number(c.devir) || 0;
  }

  // ---------- İçe aktarma: tekrarları ayıkla, geri alınabilir yap ----------
  const ccbIcerik = (r) => [r.date, normCode(r.code), r.source, r.type, r.status, r.adet, r.tutar, r.bas, r.bekKap, r.kap, r.onayB].join('|');
  const ccbKimlik = (r) => (r.no && !/^(CCB|MAN)-/.test(r.no) ? ['N', r.no, r.type, r.source, normCode(r.code), r.date].join('|') : 'I|' + ccbIcerik(r));
  const bankaKimlik = (r) => [r.date, normCode(r.code) || normTr(r.name), r.amount].join('|');
  function kayitlariBirlestir(mevcut, gelen, kimlik, icerik) {
    const yer = new Map();
    mevcut.forEach((r, i) => { const k = kimlik(r); if (yer.has(k)) yer.get(k).push(i); else yer.set(k, [i]); });
    const liste = mevcut.slice();
    const s = { liste, eklenen: 0, guncellenen: 0, ayni: 0 };
    gelen.forEach((r) => {
      const l = yer.get(kimlik(r));
      if (!l || !l.length) { liste.push(r); s.eklenen++; return; }
      const i = l.shift(); // her mevcut satır bir kez eşleşir; dosyadaki gerçek tekrarlar korunur
      if (icerik && icerik(liste[i]) !== icerik(r)) { liste[i] = r; s.guncellenen++; } else s.ayni++;
    });
    return s;
  }
  function aktarimOncesi() {
    const { ccb, banka, seedReplacedCcb, seedReplacedBanka, importHistory } = state;
    const o = { ccb, banka, seedReplacedCcb, seedReplacedBanka, importHistory: importHistory.slice(), cashiers: JSON.parse(JSON.stringify(state.cashiers)), meta: Object.assign({}, state.meta) };
    return () => {
      Object.assign(state, o);
      saveState();
      logAudit('Aktarım geri alındı', `${satirSayisi(ccb.length)} CC&B, ${satirSayisi(banka.length)} Banka Sayım satırına dönüldü`);
      renderAll();
    };
  }
  function aktarimBitti(dosya, ad, sonuc, atlanan, geri) {
    const p = sonuc.uzerine
      ? [`${satirSayisi(sonuc.eklenen)} satır yüklendi, öncekilerin yerine geçti`]
      : [sonuc.eklenen ? `${satirSayisi(sonuc.eklenen)} yeni satır` : 'yeni satır yok', sonuc.guncellenen ? `${satirSayisi(sonuc.guncellenen)} güncellenen` : '', sonuc.ayni ? `${satirSayisi(sonuc.ayni)} satır zaten kayıtlı` : ''];
    if (atlanan) p.push(`${satirSayisi(atlanan)} satır tarihsiz ya da kişisiz olduğu için atlandı`);
    const m = `${ad}: ${p.filter(Boolean).join(', ')}.`;
    logAudit('Veri aktarımı', `${dosya} · ${m}`);
    showToast(m, 'Geri Al', geri);
  }

  // ---------- Silme: her kayıt geri alınabilir ----------
  const SILINEBILIR = {
    adjustments: ['Düzeltme kaydı', (x) => `${x.name} ${fmtTL(x.amount)}`],
    advances: ['Kasa avansı', (x) => `${x.name} ${fmtTL(x.amount)}`],
    desmerLogs: ['Desmer kaydı', (x) => `${shortMuhim(x.muhim)} ${fmtDateTr(x.date)}`],
    posTerminals: ['POS terminali', (x) => `${x.terminalNo} ${shortMuhim(x.muhim)}`],
    tutanaklar: ['Tutanak', (x) => `${x.no} ${x.name}`]
  };
  function kayitSil(alan, id) {
    const i = (state[alan] || []).findIndex((x) => x.id === id);
    if (i < 0) return;
    const [ad, ozet] = SILINEBILIR[alan];
    const x = state[alan][i];
    state[alan] = state[alan].filter((y) => y !== x);
    saveState();
    logAudit(`${ad} silindi`, ozet(x));
    renderAll();
    showToast(`${ad} silindi: ${ozet(x)}`, 'Geri Al', () => {
      const l = state[alan].slice();
      l.splice(Math.min(i, l.length), 0, x);
      state[alan] = l;
      saveState();
      logAudit(`${ad} geri alındı`, ozet(x));
      renderAll();
    });
  }
  function veznedarSilinsinMi(c) {
    const n = state.ccb.filter((r) => normCode(r.code) === normCode(c.code)).length + state.banka.filter((r) => normCode(r.code) === normCode(c.code)).length;
    return !n || confirm(`${c.name} adına ${satirSayisi(n)} hareket var. Silinirse bu hareketler Mutabakat ve Genel Bakış toplamlarından düşer.\n\nİşten ayrıldıysa silmek yerine kartında Görev Durumu "Pasif" ve Ayrılış Tarihi yazmanız önerilir.\n\nYine de silinsin mi?`);
  }

  function yeniTutanakNo(tarih) {
    const yil = String(tarih || bugunIso()).slice(0, 4);
    const son = (state.tutanaklar || []).reduce((m, t) => { const e = String(t.no).match(new RegExp(`^TTN-${yil}-(\\d+)$`)); return e ? Math.max(m, +e[1]) : m; }, 0);
    return `TTN-${yil}-${String(son + 1).padStart(4, '0')}`;
  }

  // ---------- Pano aşaması güne bağlıdır ----------
  // Kapanmamış aşama ertesi güne taşınır; "Mutabık / Kapandı" taşınmaz, yeni fark yeniden inceleme bekler.
  function panoAsamalari(date) {
    const m = new Map();
    Object.keys(state.kanbanStage).forEach((k) => {
      const [d, kod] = k.split('|');
      if (!kod || d > date) return;
      const o = m.get(kod);
      if (!o || d > o.date) m.set(kod, { date: d, asama: state.kanbanStage[k] });
    });
    return (r) => {
      const a = m.get(normCode(r.code));
      if (a && a.date === date) return a.asama;
      return a && a.asama !== 'resolved' && r.overall !== 'ok' ? a.asama : '';
    };
  }
  const panoAnahtar = (code) => `${state.meta.mutabakatDate}|${normCode(code)}`;
  function panoTasi(d) {
    const eski = Object.keys(d.kanbanStage || {}).filter((k) => !k.includes('|'));
    eski.forEach((k) => { d.kanbanStage[`${d.meta.mutabakatDate}|${normCode(k)}`] = d.kanbanStage[k]; delete d.kanbanStage[k]; });
    return d;
  }
  const PANO_ILK = 18;
  const panoTumKartlar = (recon, asama) => recon.rows.filter((r) => r.overall !== 'ok' || asama(r) || r.highCash);
  function panoKartlari(recon, asama) {
    const tumu = panoTumKartlar(recon, asama);
    const ilk = ui.panoTumu ? tumu : tumu.filter((r, i) => i < PANO_ILK || asama(r));
    const s = document.getElementById('panoSayi');
    s.innerHTML = tumu.length > PANO_ILK
      ? `<span class="num">${tumu.length} karttan ${ilk.length} tanesi gösteriliyor</span> <button class="btn btn-subtle btn-sm" id="panoTumuBtn" type="button">${ui.panoTumu ? 'Yalnızca öncelikliler' : `Kalan ${tumu.length - ilk.length} kartı göster`}</button>`
      : '';
    const b = document.getElementById('panoTumuBtn');
    if (b) b.addEventListener('click', () => { ui.panoTumu = !ui.panoTumu; renderAll(); });
    return ilk;
  }

  // ---------- Raporlar yıla bağlıdır ----------
  const veriYillari = () => Array.from(new Set(getLedgerCache().availableDates.map((d) => d.slice(0, 4)))).sort().reverse();
  function raporYili() {
    const y = veriYillari();
    if (!y.includes(ui.raporYil)) ui.raporYil = y.includes(String(state.meta.mutabakatDate).slice(0, 4)) ? String(state.meta.mutabakatDate).slice(0, 4) : y[0] || bugunIso().slice(0, 4);
    return ui.raporYil;
  }
  function raporYiliYaz() {
    const yil = raporYili();
    document.querySelectorAll('[data-rapor-yil]').forEach((e) => {
      if (e.tagName === 'SELECT') e.innerHTML = veriYillari().map((y) => `<option ${y === yil ? 'selected' : ''}>${y}</option>`).join('');
      else e.textContent = yil;
    });
  }

  // ---------- Kullanıcılar: rol, ad ve durum kasada; açıkta yalnızca kullanıcı adı ve zarf ----------
  const kullaniciOzeti = ({ username, name, role, status, createdAt, lastLogin }) => ({ username, name, role, status, createdAt, lastLogin });
  function acikKullanicilar() {
    try {
      const p = JSON.parse(localStorage.getItem(USERS_KEY));
      if (p && Array.isArray(p.users)) return { users: p.users, audit: Array.isArray(p.audit) ? p.audit : [] };
    } catch (_) {}
    return { users: [], audit: [] };
  }
  function loadUsersDb() {
    const a = acikKullanicilar();
    return { users: kasa.kullanicilar || a.users, audit: kasa.denetim || a.audit };
  }
  function saveUsersDb(db) {
    // v3.1'e dönüş hâlâ mümkünse eski sürümün gerektirdiği alanlar da açıkta kalır
    const donus = eskiKayitVar();
    const acikta = kasa.kullanicilar
      ? db.users.map((u) => Object.assign(donus ? kullaniciOzeti(u) : { username: u.username }, { anahtar: u.anahtar, salt: u.salt, hash: u.hash }))
      : db.users;
    try {
      localStorage.setItem(USERS_KEY, JSON.stringify({ users: acikta, audit: kasa.denetim ? [] : db.audit }));
    } catch (e) {
      console.error('Kullanıcı listesi kaydedilemedi:', e);
      showToast('Kullanıcı listesi kaydedilirken hata oluştu.');
    }
    if (kasa.kullanicilar) {
      kasa.kullanicilar = db.users;
      kirliKullanici = true;
      kayitBaslat();
    }
  }
  async function kullanicilariYukle() {
    const acikta = acikKullanicilar().users;
    const kayit = await depoOku('kullanicilar');
    // Kasa yeni kuruluyorsa liste açıktaki kayıttan gelir; rolü bilinmeyen en düşük yetkiyle başlar
    if (!kayit) { kasa.kullanicilar = acikta.map((u) => Object.assign({ name: u.username, role: 'izleyici', status: 'Aktif' }, u)); kirliKullanici = true; return; }
    const zarflar = new Map(acikta.map((u) => [normUser(u.username), u]));
    kasa.kullanicilar = (await desifrele(kasa.anahtar, 'kullanicilar', kayit)).map((u) => {
      const a = zarflar.get(normUser(u.username)) || {};
      return Object.assign({}, u, { anahtar: a.anahtar, salt: a.salt, hash: a.hash });
    });
  }

  // ---------- İşlem günlüğü ----------
  const DENETIM_SINIR = 5000;
  const denetimKimlik = (l) => [l.time, l.user, l.action, l.detail].join('|');
  function denetimBirlestir(a, b) {
    const m = new Map();
    a.concat(b).forEach((l) => m.set(denetimKimlik(l), l));
    return Array.from(m.values()).sort((x, y) => String(y.time).localeCompare(String(x.time))).slice(0, DENETIM_SINIR);
  }
  function logAudit(action, detail) {
    const s = currentUser();
    const kayit = {
      time: new Date().toISOString(),
      user: s ? s.username : (String(detail || '').split(' ')[0] || 'sistem'),
      role: s ? s.role : 'anonim',
      action: String(action || ''),
      detail: String(detail || '')
    };
    if (kasa.denetim) {
      kasa.denetim.unshift(kayit);
      kirliDenetim = true;
      kayitBaslat();
      return;
    }
    const a = acikKullanicilar();
    a.audit = [kayit].concat(a.audit).slice(0, 200);
    try { localStorage.setItem(USERS_KEY, JSON.stringify(a)); } catch (_) {}
  }

  // ---------- Klavye ve odak ----------
  function erisimKur() {
    document.addEventListener('change', (e) => { if (e.target.matches && e.target.matches('select[data-rapor-yil]')) { ui.raporYil = e.target.value; renderMuhimRaporView(); } });
    document.addEventListener('input', (e) => { if (PARA_ALANLARI.includes(e.target.id)) paraOnizle(e.target); });
    document.addEventListener('keydown', (e) => {
      const satir = e.target.closest && e.target.closest('tr.clickable, .k-card, .list-item');
      if (satir === e.target && (e.key === 'Enter' || e.key === ' ')) {
        if (satir.matches('[data-muhim-go]')) return; // kendi işleyicisi var
        e.preventDefault();
        if (satir.matches('.k-card')) openCashierReport(satir.getAttribute('data-card-code'));
        else satir.click();
        return;
      }
      if (e.key !== 'Tab') return;
      const acik = document.querySelectorAll('.modal-backdrop.open');
      if (!acik.length) return;
      const m = acik[acik.length - 1];
      const o = Array.from(m.querySelectorAll('a[href], button, input, select, textarea, [tabindex="0"]')).filter((x) => !x.disabled && x.offsetParent !== null);
      if (!o.length) return;
      const ilk = o[0], son = o[o.length - 1];
      if (!m.contains(document.activeElement)) { e.preventDefault(); ilk.focus(); }
      else if (e.shiftKey && document.activeElement === ilk) { e.preventDefault(); son.focus(); }
      else if (!e.shiftKey && document.activeElement === son) { e.preventDefault(); ilk.focus(); }
    });
    // Pencere kapanınca odak, onu açan düğmeye döner
    document.querySelectorAll('.modal-backdrop').forEach((m) => {
      let onceki = null, acikti = false;
      new MutationObserver(() => {
        const acik = m.classList.contains('open');
        if (acik === acikti) return;
        acikti = acik;
        if (acik) {
          onceki = document.activeElement;
          m.querySelectorAll('input').forEach((g) => { if (PARA_ALANLARI.includes(g.id)) paraOnizle(g); });
        } else if (onceki && onceki.isConnected && onceki.focus) onceki.focus({ preventScroll: true });
      }).observe(m, { attributes: true, attributeFilter: ['class'] });
    });
    // Satırlar her çizimde yenilenir; klavyeyle gezilebilmeleri için işaretlenir
    let bekliyor = false;
    const isaretle = () => {
      bekliyor = false;
      document.querySelectorAll('.view-panel.active :is(tr.clickable, .list-item, .k-card):not([tabindex])').forEach((x) => { x.tabIndex = 0; });
    };
    new MutationObserver(() => { if (!bekliyor) { bekliyor = true; requestAnimationFrame(isaretle); } })
      .observe(document.querySelector('.content-scroll'), { childList: true, subtree: true });
    isaretle();
  }

  function kgkIpucuYaz() {
    const l = computeReconciliation(state.meta.mutabakatDate).rows.filter((r) => r.kgk === 'Kasa Gönderilmedi');
    document.getElementById('kgkIpucu').textContent = l.length
      ? `Seçili günde ${l.length} uyarı var; ${l.filter((r) => Math.abs(r.kapanis) < 100).length} tanesinin bakiyesi ₺100'ün altında.`
      : 'Seçili günde uyarı yok.';
  }

