  // ======================== v3.2 — ŞİFRELİ KASA ========================
  // Kayıt: IndexedDB (yoksa localStorage). Her şey rastgele bir kasa anahtarıyla
  // AES-256-GCM ile şifrelenir. Bu anahtar, dosya parolası ve her kullanıcının kendi
  // şifresiyle ayrı ayrı "zarflanır"; böylece dosya parolası bir bilgisayarda bir kez sorulur.
  const KASA_TUR = 600000; // PBKDF2-SHA256
  const ANAHTAR_KEY = 'veznepro_anahtar'; // sessionStorage: yalnızca bu sekme, yalnızca oturum boyunca
  const kasa = { ham: null, anahtar: null, var: false, no: 0, satirlar: null, zaman: '', boyut: 0, denetim: null, kullanicilar: null, oturum: null, dosyaParola: '' };

  const metindenBayt = (s) => new TextEncoder().encode(s);
  const bayttanMetin = (b) => new TextDecoder().decode(b);
  function b64Yaz(veri) {
    const b = new Uint8Array(veri);
    let s = '';
    for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode.apply(null, b.subarray(i, i + 32768));
    return btoa(s);
  }
  function b64Oku(s) {
    const ham = atob(s);
    const b = new Uint8Array(ham.length);
    for (let i = 0; i < ham.length; i++) b[i] = ham.charCodeAt(i);
    return b;
  }
  const akistanGecir = async (bayt, akis) => new Uint8Array(await new Response(new Blob([bayt]).stream().pipeThrough(akis)).arrayBuffer());

  async function paroladanAnahtar(parola, tuz, tur) {
    const ham = await crypto.subtle.importKey('raw', metindenBayt(String(parola).normalize('NFKC')), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt: tuz, iterations: tur }, ham, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  }
  async function zarfla(ham, parola) {
    const tuz = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
    const veri = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await paroladanAnahtar(parola, tuz, KASA_TUR), ham);
    return { tuz: b64Yaz(tuz), tur: KASA_TUR, iv: b64Yaz(iv), veri: b64Yaz(veri) };
  }
  // Yanlış parolada null döner
  async function zarfAc(zarf, parola) {
    const anahtar = await paroladanAnahtar(parola, b64Oku(zarf.tuz), zarf.tur);
    try { return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64Oku(zarf.iv) }, anahtar, b64Oku(zarf.veri))); } catch (_) { return null; }
  }
  const anahtarYap = (ham) => crypto.subtle.importKey('raw', ham, 'AES-GCM', false, ['encrypt', 'decrypt']);

  async function sifrele(anahtar, ad, deger) {
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const acik = await akistanGecir(metindenBayt(JSON.stringify(deger)), new CompressionStream('gzip'));
    return { iv, veri: new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: metindenBayt(ad) }, anahtar, acik)) };
  }
  async function desifrele(anahtar, ad, kayit) {
    const acik = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: kayit.iv, additionalData: metindenBayt(ad) }, anahtar, kayit.veri);
    return JSON.parse(bayttanMetin(await akistanGecir(acik, new DecompressionStream('gzip'))));
  }

  // ---------- Depo ----------
  class CakismaHatasi extends Error {}
  let depoSozu = null;
  function depo() {
    if (!depoSozu) depoSozu = new Promise((tamam) => {
      let istek;
      try { istek = indexedDB.open('veznepro', 1); } catch (_) { tamam(null); return; }
      istek.onupgradeneeded = () => istek.result.createObjectStore('kasa');
      istek.onsuccess = () => tamam(istek.result);
      istek.onerror = () => tamam(null); // IndexedDB kapalıysa localStorage kullanılır
    });
    return depoSozu;
  }
  const YEDEK_DEPO = 'veznepro_kasa_';
  const ikili = (k, v) => (v instanceof Uint8Array ? { $b: b64Yaz(v) } : v);
  const ikiliCoz = (k, v) => (v && typeof v === 'object' && typeof v.$b === 'string' ? b64Oku(v.$b) : v);

  async function depoOku(ad) {
    const db = await depo();
    if (!db) return JSON.parse(localStorage.getItem(YEDEK_DEPO + ad) || 'null', ikiliCoz);
    return new Promise((tamam, hata) => {
      const i = db.transaction('kasa').objectStore('kasa').get(ad);
      i.onsuccess = () => tamam(i.result || null);
      i.onerror = () => hata(i.error);
    });
  }
  // Tek işlemde yazar. beklenen verilirse, kayıt başka sekmede değişmişse hiçbir şey yazmaz.
  async function depoYaz(kayitlar, beklenen) {
    const db = await depo();
    const cakisti = (durum) => beklenen !== undefined && durum && durum.no !== beklenen;
    if (!db) {
      if (cakisti(await depoOku('durum'))) throw new CakismaHatasi();
      Object.keys(kayitlar).forEach((ad) => localStorage.setItem(YEDEK_DEPO + ad, JSON.stringify(kayitlar[ad], ikili)));
      return;
    }
    await new Promise((tamam, hata) => {
      const islem = db.transaction('kasa', 'readwrite', { durability: 'strict' });
      const k = islem.objectStore('kasa');
      let neden = null;
      const yaz = () => Object.keys(kayitlar).forEach((ad) => k.put(kayitlar[ad], ad));
      if (beklenen === undefined) yaz();
      else {
        const i = k.get('durum');
        i.onsuccess = () => {
          try {
            if (cakisti(i.result)) throw new CakismaHatasi();
            yaz();
          } catch (e) { neden = e; islem.abort(); }
        };
      }
      islem.oncomplete = () => tamam();
      islem.onabort = islem.onerror = () => hata(neden || islem.error || new Error('Kayıt işlemi durduruldu'));
    });
  }

  // ---------- Kaydetme ----------
  let kayitIsi = null;
  let kirliDurum = false, kirliDenetim = false, kirliKullanici = false;

  function saveState() {
    invalidateLedgerCache();
    kirliDurum = true;
    kayitBaslat();
  }
  function kayitBaslat() {
    if (kayitIsi || !kasa.anahtar || !kasa.var) return;
    kayitIsi = (async () => {
      await null; // aynı tıklamadaki art arda kayıtları birleştir
      while (kirliDurum || kirliDenetim || kirliKullanici) await kasayaYaz();
      uyariKaldir('kayit');
    })().catch((e) => {
      console.error('Kayıt hatası:', e);
      kirliDurum = true;
      kirliDenetim = !!kasa.denetim;
      kirliKullanici = !!kasa.kullanicilar;
      kayitUyarisi(e);
    }).finally(() => { kayitIsi = null; });
  }
  const kayitBitsin = () => kayitIsi || Promise.resolve();

  async function kasayaYaz(zorla) {
    const kayitlar = {};
    if (kirliDenetim) {
      kirliDenetim = false;
      // İki sekme açıkken birinin günlüğü ötekininkini silmesin
      const eski = await depoOku('denetim');
      kasa.denetim = denetimBirlestir(kasa.denetim, eski ? await desifrele(kasa.anahtar, 'denetim', eski) : []);
      kayitlar.denetim = await sifrele(kasa.anahtar, 'denetim', kasa.denetim);
    }
    if (kirliKullanici) {
      kirliKullanici = false;
      kayitlar.kullanicilar = await sifrele(kasa.anahtar, 'kullanicilar', kasa.kullanicilar.map(kullaniciOzeti));
    }
    if (kirliDurum) {
      kirliDurum = false;
      const { ccb, banka, ...gerisi } = state;
      // Satırlar büyüktür ve yalnızca aktarımda/elle eklemede değişir
      const imza = [ccb, ccb.length, banka, banka.length];
      const satirDegisti = !kasa.satirlar || imza.some((x, i) => x !== kasa.satirlar[i]);
      const zaman = new Date().toISOString();
      const [d, s] = await Promise.all([sifrele(kasa.anahtar, 'durum', gerisi), satirDegisti ? sifrele(kasa.anahtar, 'satirlar', { ccb, banka }) : null]);
      kayitlar.durum = Object.assign(d, { no: kasa.no + 1, zaman, satirBoyut: s ? s.veri.length : kasa.satirBoyut });
      if (s) kayitlar.satirlar = s;
      await depoYaz(kayitlar, zorla ? undefined : kasa.no);
      kasa.no++;
      kasa.zaman = zaman;
      kasa.satirlar = imza;
      kasa.satirBoyut = kayitlar.durum.satirBoyut;
      kasa.boyut = d.veri.length + kasa.satirBoyut;
      kasaDurumuYaz();
    } else {
      await depoYaz(kayitlar);
    }
  }

  function kayitUyarisi(e) {
    if (e instanceof CakismaHatasi) {
      uyariGoster('kayit', '<strong>Bu sekmedeki son değişiklik kaydedilmedi.</strong> Panel başka bir sekmede de açık ve orada değişiklik yapılmış.', [
        ['Sayfayı yenile, oradakini kullan', () => { kirliDurum = false; location.reload(); }],
        ['Bu sekmedekini kaydet', async () => {
          try {
            kasa.no = (await depoOku('durum')).no;
            kasa.satirlar = null;
            kirliDurum = true;
            kayitBaslat();
          } catch (h) { kayitUyarisi(h); }
        }]
      ]);
      return;
    }
    const dolu = e && e.name === 'QuotaExceededError';
    uyariGoster('kayit', `<strong>Son değişiklikler kaydedilemedi${dolu ? ', tarayıcı alanı dolu' : ''}.</strong> Sayfayı kapatmadan yedek indirin.`, [
      ['Yedek indir', sifreliYedekIndir],
      ['Yeniden dene', () => { kirliDurum = true; kayitBaslat(); }]
    ]);
  }
  window.addEventListener('beforeunload', (e) => { if (kayitIsi || kirliDurum) e.preventDefault(); });

  // ---------- Uyarı şeridi ----------
  const uyarilar = new Map();
  function uyariGoster(id, html, dugmeler) { uyarilar.set(id, { html, dugmeler }); uyarilariCiz(); }
  function uyariKaldir(id) { if (uyarilar.delete(id)) uyarilariCiz(); }
  function uyarilariCiz() {
    const kutu = document.getElementById('kasaUyari');
    kutu.textContent = '';
    uyarilar.forEach(({ html, dugmeler }, id) => {
      const s = document.createElement('div');
      s.className = 'alert-banner kasa-serit';
      s.setAttribute('role', id === 'kayit' ? 'alert' : 'status');
      s.innerHTML = `<span>${html}</span>`;
      dugmeler.forEach(([ad, f]) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'btn btn-subtle btn-sm';
        b.textContent = ad;
        b.addEventListener('click', f);
        s.appendChild(b);
      });
      kutu.appendChild(s);
    });
  }

  // ---------- Dosyadaki şifreli veri ----------
  const tohumEk = (ad, bos) => {
    const s = window.VEZNE_SEED;
    return s && s.ekler && s.ekler[ad] ? JSON.parse(JSON.stringify(s.ekler[ad])) : bos;
  };
  const dosyaVerisi = () => JSON.parse(document.getElementById('kasaVerisi').textContent);
  async function dosyaVerisiniAc(parola) {
    if (window.VEZNE_SEED) return true;
    const d = dosyaVerisi();
    const ham = await zarfAc(d.dosya, parola);
    if (!ham) return false;
    const acik = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64Oku(d.iv) }, await anahtarYap(ham), b64Oku(d.veri));
    window.VEZNE_SEED = tohumKur(JSON.parse(bayttanMetin(await akistanGecir(acik, new DecompressionStream('gzip')))));
    return true;
  }
  // Satırlar dosyada sıra numaralarıyla sıkıştırılmıştır (gün, kişi, kaynak, tür, durum)
  function tohumKur({ D, S, ST, TP, C, CCB, BNK, meta, ekler }) {
    return {
      meta,
      ekler,
      cashiers: C.map((x) => ({ code: x[0], name: x[1], dept: x[2], muhim: x[3], devir: x[4], devirDate: meta.devirDate, status: 'Aktif', attendance: x[5], attendanceNote: x[6], note: '' })),
      ccb: CCB.map((r) => ({ no: r[11], date: D[r[0]], status: ST[r[10]] || '', code: C[r[1]][0], name: C[r[1]][1], source: S[r[2]] || '', type: TP[r[3]], bas: r[5], adet: r[9], tutar: r[4], bekKap: r[6], kap: r[7], fark: 0, onayB: r[8] })),
      banka: BNK.map((r) => ({ date: D[r[0]], code: C[r[1]][0], name: C[r[1]][1], amount: r[2], muhim: S[r[3]] || '' }))
    };
  }

  // ---------- Kasayı kurma ve açma ----------
  const eskiKayitVar = () => { try { return localStorage.getItem(STORAGE_KEY) !== null; } catch (_) { return false; } };

  function durumuTamamla(kayit) {
    const temel = createInitialState();
    const d = Object.assign(temel, kayit);
    d.settings = Object.assign(createInitialState().settings, kayit.settings || {});
    ['cashiers', 'ccb', 'banka', 'adjustments', 'advances', 'desmerLogs', 'tutanaklar', 'posTerminals', 'importHistory'].forEach((a) => { if (!Array.isArray(d[a])) d[a] = []; });
    if (!d.kanbanStage || typeof d.kanbanStage !== 'object') d.kanbanStage = {};
    return panoTasi(d);
  }

  async function kasayiKur() {
    loadState(); // dosyadaki veri + varsa v2.4–v3.1 kaydındaki değişiklikler
    state.kurulumTutanak = createSeedTutanaklar();
    panoTasi(state);
    kasa.no = 0;
    kasa.satirlar = null;
    await depoYaz({ zarf: { v: 1, dosya: await zarfla(kasa.ham, kasa.dosyaParola) }, denetim: await sifrele(kasa.anahtar, 'denetim', []) });
    kirliDurum = true;
    await kasayaYaz(true);
    // Eski kayıt ancak yeni kayıt okunup sayıları tutunca gereksiz sayılır
    const beklenen = [state.cashiers.length, state.ccb.length, state.banka.length].join();
    const [d, s] = await kasadanOku();
    if ([d.cashiers.length, s.ccb.length, s.banka.length].join() !== beklenen) throw new Error('Kayıt doğrulanamadı');
    kasa.var = true;
    if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
  }
  async function kasadanOku() {
    const [d, s] = await Promise.all([depoOku('durum'), depoOku('satirlar')]);
    const acik = await Promise.all([desifrele(kasa.anahtar, 'durum', d), desifrele(kasa.anahtar, 'satirlar', s)]);
    return [acik[0], acik[1], d];
  }
  async function kasayiYukle() {
    invalidateLedgerCache();
    const [d, s, kayit] = await kasadanOku();
    state = durumuTamamla(Object.assign(d, s));
    kasa.no = kayit.no;
    kasa.zaman = kayit.zaman;
    kasa.satirBoyut = kayit.satirBoyut || 0;
    kasa.boyut = kayit.veri.length + kasa.satirBoyut;
    kasa.satirlar = [state.ccb, state.ccb.length, state.banka, state.banka.length];
    kasa.var = true;
  }
  async function kasaAnahtarla(ham) {
    kasa.ham = ham;
    kasa.anahtar = await anahtarYap(ham);
  }
  async function denetimiYukle() {
    const kayit = await depoOku('denetim');
    const eski = kayit ? await desifrele(kasa.anahtar, 'denetim', kayit) : [];
    const acikta = acikKullanicilar().audit; // giriş öncesi denemeler ve eski sürümün günlüğü
    kasa.denetim = denetimBirlestir(acikta, eski);
    if (acikta.length) kirliDenetim = true;
  }

  // ---------- Giriş akışı ----------
  const tekSefer = (dugmeId, f) => {
    let mesgul = false;
    return async (e) => {
      e.preventDefault();
      if (mesgul) return;
      mesgul = true;
      const d = document.getElementById(dugmeId);
      const ad = d.textContent;
      d.textContent = 'Açılıyor…';
      d.disabled = true;
      try { await f(e); } finally { mesgul = false; d.textContent = ad; d.disabled = false; }
    };
  };
  function girisFormu(id) {
    ['dosyaForm', 'authLoginForm', 'authSetupForm'].forEach((x) => { document.getElementById(x).style.display = x === id ? 'flex' : 'none'; });
    const ilk = { dosyaForm: 'dosyaPass', authLoginForm: 'authUser', authSetupForm: 'setupName' }[id];
    if (ilk) document.getElementById(ilk).focus();
  }
  const alanHatasi = (id, msg) => {
    const e = document.getElementById(id);
    e.textContent = msg;
    e.style.display = msg ? 'block' : 'none';
  };

  let bekleyenGiris = null; // şifresi doğru ama bu bilgisayarda zarfı olmayan kullanıcı
  async function dosyaKilidiniAc() {
    const parola = document.getElementById('dosyaPass').value.trim();
    alanHatasi('dosyaError', '');
    if (!parola) { alanHatasi('dosyaError', 'Dosya parolasını girin.'); return; }
    if (kasa.var) {
      const ham = await zarfAc((await depoOku('zarf')).dosya, parola);
      if (!ham) { alanHatasi('dosyaError', 'Parola hatalı. Dosya parolası sonradan değiştiyse, bu bilgisayarda ilk kullanılan parolayı deneyin.'); return; }
      await kasaAnahtarla(ham);
    } else {
      if (!(await dosyaVerisiniAc(parola))) { alanHatasi('dosyaError', 'Dosya parolası hatalı.'); return; }
      kasa.dosyaParola = parola;
      if (!kasa.anahtar) await kasaAnahtarla(crypto.getRandomValues(new Uint8Array(32)));
    }
    document.getElementById('dosyaPass').value = '';
    if (bekleyenGiris) {
      const g = bekleyenGiris;
      bekleyenGiris = null;
      await oturumAc(g.db, g.user, g.pw, 'dosyaError');
    } else {
      girisFormu(acikKullanicilar().users.length ? 'authLoginForm' : 'authSetupForm');
    }
  }

  async function attemptLogin(usernameRaw, pw) {
    const uname = normUser(usernameRaw);
    alanHatasi('authError', '');
    if (!uname || !pw) { alanHatasi('authError', 'Kullanıcı adı ve şifre zorunludur.'); return; }
    const locks = loadAuthLocks();
    const entry = locks[uname] || { fails: 0, lockUntil: 0 };
    if (entry.lockUntil && Date.now() < entry.lockUntil) {
      const remMin = Math.max(1, Math.ceil((entry.lockUntil - Date.now()) / 60000));
      alanHatasi('authError', `Çok fazla hatalı deneme. ${remMin} dk sonra tekrar deneyin.`);
      return;
    }

    const db = acikKullanicilar();
    const user = db.users.find((u) => normUser(u.username) === uname);
    let ham = null, valid = false;
    if (user && user.status !== 'Pasif') { // rol ve durumun aslı kasadadır, aşağıda yeniden bakılır
      if (user.anahtar) { ham = await zarfAc(user.anahtar, pw); valid = !!ham; }
      else valid = !!user.hash && hashPassword(pw, user.salt) === user.hash;
    }
    if (!valid) {
      entry.fails = (entry.fails || 0) + 1;
      const kilit = entry.fails >= MAX_FAIL_ATTEMPTS;
      if (kilit) { entry.lockUntil = Date.now() + LOCK_DURATION_MS; entry.fails = 0; }
      locks[uname] = entry;
      saveAuthLocks(locks);
      logAudit(kilit ? 'Hesap geçici kilitlendi' : 'Hatalı giriş denemesi', uname);
      alanHatasi('authError', kilit ? 'Çok fazla hatalı deneme. 5 dk sonra tekrar deneyin.' : 'Kullanıcı adı veya şifre hatalı.');
      return;
    }
    delete locks[uname];
    saveAuthLocks(locks);
    if (ham && !kasa.anahtar) await kasaAnahtarla(ham);
    await oturumAc(db, user, pw, 'authError');
  }

  async function oturumAc(db, user, pw, hataAlani) {
    const dosyaParolasiSor = () => {
      bekleyenGiris = { db, user, pw };
      kasa.anahtar = null;
      girisFormu('dosyaForm');
    };
    if (!kasa.anahtar || (!kasa.var && !window.VEZNE_SEED)) { dosyaParolasiSor(); return; }
    const ilkKurulum = !kasa.var;
    try {
      if (ilkKurulum) await kasayiKur();
      else await kasayiYukle();
    } catch (e) {
      console.error('Kasa açılamadı:', e);
      // Kullanıcının zarfı eski bir kasaya aitse dosya parolasıyla yenilenir
      if (kasa.var && user.anahtar && !bekleyenGiris && e.name === 'OperationError') { delete user.anahtar; dosyaParolasiSor(); return; }
      alanHatasi(hataAlani, 'Tarayıcıdaki kayıt açılamadı: ' + (e.message || e.name));
      return;
    }
    await kullanicilariYukle();
    const yeniKisi = !db.users.includes(user);
    if (yeniKisi) kasa.kullanicilar.push(user);
    const rolsuz = ilkKurulum && !yeniKisi && !user.role; // tarayıcı kaydı silinmiş; dosya parolasını bilen yeniden kurar
    const ben = kasa.kullanicilar.find((u) => normUser(u.username) === normUser(user.username));
    if (!ben || ben.status === 'Pasif') {
      kasa.anahtar = kasa.ham = kasa.kullanicilar = null;
      alanHatasi(hataAlani, 'Bu hesap pasif. Sistem yöneticinize başvurun.');
      return;
    }
    if (rolsuz) ben.role = 'admin';
    // Şifreyle doğrulama artık zarfın açılmasıdır; zayıf özet, geri dönüş gerekmiyorsa silinir
    ben.anahtar = user.anahtar && !ilkKurulum ? user.anahtar : await zarfla(kasa.ham, pw);
    if (!eskiKayitVar()) { delete ben.salt; delete ben.hash; }
    ben.lastLogin = new Date().toISOString();
    kasa.oturum = ben;
    await denetimiYukle();
    setSession(ben);
    try { sessionStorage.setItem(ANAHTAR_KEY, b64Yaz(kasa.ham)); } catch (_) {}
    saveUsersDb(loadUsersDb());
    if (yeniKisi) logAudit('İlk kurulum', `Sistem yöneticisi oluşturuldu: ${ben.username}`);
    else logAudit('Giriş', `${ben.username} (${ROLE_LABELS[ben.role] || ben.role})`);
    kasa.dosyaParola = '';
    applyTheme();
    startApp();
    eskiKayitUyarisi();
  }

  function eskiKayitUyarisi() {
    if (!eskiKayitVar() || !can('settings')) return;
    uyariGoster('eski', '<strong>Kayıtlarınız şifreli kasaya taşındı ve doğrulandı.</strong> Önceki sürümün şifresiz kaydı bu tarayıcıda hâlâ duruyor. Silerseniz eski sürüme dönüldüğünde o kayıt bulunmaz.', [
      ['Şifresiz eski kaydı sil', () => {
        if (!requirePerm('settings', 'Eski Kaydı Silme')) return;
        localStorage.removeItem(STORAGE_KEY);
        kasa.kullanicilar.forEach((u) => { if (u.anahtar) { delete u.salt; delete u.hash; } });
        saveUsersDb(loadUsersDb());
        logAudit('Şifresiz eski kayıt silindi', 'v3.1 ve öncesi');
        uyariKaldir('eski');
        showToast('Şifresiz eski kayıt silindi.');
      }]
    ]);
  }

  // ---------- Parola penceresi ----------
  function parolaPenceresi({ baslik, aciklama, yeni, dugme, tamam }) {
    const m = document.getElementById('kasaModal');
    const id = (x) => document.getElementById(x);
    id('kasaModalBaslik').textContent = baslik;
    id('kasaModalAciklama').textContent = aciklama;
    id('kasaYeniAlan').style.display = yeni ? '' : 'none';
    ['kasaParola', 'kasaYeni1', 'kasaYeni2'].forEach((x) => { id(x).value = ''; });
    alanHatasi('kasaModalHata', '');
    id('kasaModalTamam').textContent = dugme;
    kasaModalIsi = async () => {
      const hata = await tamam(id('kasaParola').value.trim(), id('kasaYeni1').value.trim(), id('kasaYeni2').value.trim());
      if (hata) alanHatasi('kasaModalHata', hata);
      else m.classList.remove('open');
    };
    m.classList.add('open');
    focusFirst(m);
  }
  let kasaModalIsi = null;

  function tohumlaDevam(aciklama, f) {
    if (window.VEZNE_SEED) { f(); return; }
    parolaPenceresi({
      baslik: 'Dosya Parolası', aciklama, dugme: 'Devam Et',
      tamam: async (p) => {
        if (!(await dosyaVerisiniAc(p))) return 'Dosya parolası hatalı.';
        f();
        return '';
      }
    });
  }

  function dosyaParolasiniDegistir() {
    if (!requirePerm('settings', 'Dosya Parolası Değiştirme')) return;
    parolaPenceresi({
      baslik: 'Dosya Parolasını Değiştir', yeni: true, dugme: 'Değiştir ve Dosyayı İndir',
      aciklama: 'Yeni parolayla açılan bir panel dosyası indirilir. Eski dosya ve kopyaları eski parolayla açılmaya devam eder; onları silin.',
      tamam: async (eski, y1, y2) => {
        if (y1.length < 12) return 'Yeni dosya parolası en az 12 karakter olmalıdır.';
        if (y1 !== y2) return 'Yeni parolalar birbiriyle eşleşmiyor.';
        const d = dosyaVerisi();
        const ham = await zarfAc(d.dosya, eski);
        if (!ham) return 'Şimdiki dosya parolası hatalı.';
        d.dosya = await zarfla(ham, y1);
        const bas = '<script type="application/json" id="kasaVerisi">';
        const i = KAYNAK_HTML.indexOf(bas) + bas.length;
        const html = KAYNAK_HTML.slice(0, i) + JSON.stringify(d) + KAYNAK_HTML.slice(KAYNAK_HTML.indexOf('</' + 'script>', i));
        await depoYaz({ zarf: { v: 1, dosya: await zarfla(kasa.ham, y1) } });
        dosyaIndir(html, 'text/html', `Vezne_Yonetim_Paneli_${APP_VERSION}.html`);
        logAudit('Dosya parolası değiştirildi', 'Yeni panel dosyası indirildi');
        showToast('Yeni panel dosyası indirildi. Eski dosyayı silin.');
        return '';
      }
    });
  }

  // ---------- Yedek ----------
  function dosyaIndir(icerik, tur, ad) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([icerik], { type: tur }));
    a.download = ad;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  }
  async function sifreliYedekIndir() {
    try {
      const s = await sifrele(kasa.anahtar, 'yedek', state);
      const zarf = await depoOku('zarf');
      const y = { bicim: 'veznepro-yedek', v: 1, surum: APP_VERSION, tarih: new Date().toISOString(), dosya: zarf.dosya, iv: b64Yaz(s.iv), veri: b64Yaz(s.veri) };
      dosyaIndir(JSON.stringify(y), 'application/json', `VeznePro_Yedek_${state.meta.mutabakatDate}.json`);
      logAudit('Yedek indirildi', `${satirSayisi(state.ccb.length + state.banka.length)} satır, şifreli`);
      showToast('Şifreli yedek indirildi. Dosya parolasıyla açılır.');
    } catch (e) { showToast('Yedek hazırlanırken hata oluştu: ' + e.message); }
  }
  function yedektenDon(kayit, ad) {
    if (!kayit || !Array.isArray(kayit.cashiers) || !Array.isArray(kayit.ccb)) throw new Error('Geçersiz yedek formatı');
    const kurulum = state.kurulumTutanak;
    state = durumuTamamla(kayit);
    if (!state.kurulumTutanak) state.kurulumTutanak = kurulum;
    saveState();
    logAudit('Yedek geri yüklendi', ad);
    renderAll();
    showToast(`Yedek geri yüklendi: ${state.ccb.length} CC&B, ${state.banka.length} Banka Sayım satırı.`);
  }
  async function yedekDosyasiSecildi(f) {
    try {
      const y = JSON.parse(await f.text());
      if (y.bicim !== 'veznepro-yedek') { yedektenDon(y, f.name); return; }
      const kayit = { iv: b64Oku(y.iv), veri: b64Oku(y.veri) };
      try {
        yedektenDon(await desifrele(kasa.anahtar, 'yedek', kayit), f.name);
      } catch (e) {
        if (e.name !== 'OperationError') throw e;
        parolaPenceresi({
          baslik: 'Yedeğin Parolası', dugme: 'Yedeği Aç',
          aciklama: 'Bu yedek başka bir tarayıcıda alınmış. Alındığı sırada geçerli olan dosya parolasını girin.',
          tamam: async (p) => {
            const ham = await zarfAc(y.dosya, p);
            if (!ham) return 'Parola hatalı.';
            yedektenDon(await desifrele(await anahtarYap(ham), 'yedek', kayit), f.name);
            return '';
          }
        });
      }
    } catch (e) { showToast('Yedek dosyası okunamadı: ' + e.message); }
  }

  function kasaDurumuYaz() {
    const e = document.getElementById('kasaDurum');
    if (!e || !state) return;
    const mb = (kasa.boyut / 1048576).toFixed(2).replace('.', ',');
    e.textContent = `${fmtNum0.format(state.ccb.length + state.banka.length)} satır · ${mb} MB · son kayıt ${kasa.zaman ? new Date(kasa.zaman).toLocaleString('tr-TR') : '—'}`;
  }

  function kasaOlaylariniBagla() {
    document.getElementById('kasaForm').addEventListener('submit', tekSefer('kasaModalTamam', async () => { if (kasaModalIsi) await kasaModalIsi(); }));
    document.getElementById('dosyaParolaBtn').addEventListener('click', dosyaParolasiniDegistir);
    document.getElementById('backupJsonBtn').addEventListener('click', sifreliYedekIndir);
  }

  // ---------- Açılış ----------
  async function basla() {
    ['appVersionTag', 'authVersionTag'].forEach((x) => { document.getElementById(x).textContent = APP_VERSION; });
    applyTheme();
    document.body.classList.add('auth-locked');
    wireAuthEvents();
    try {
      const m = sessionStorage.getItem(LOGOUT_MSG_KEY);
      if (m) { sessionStorage.removeItem(LOGOUT_MSG_KEY); alanHatasi('authInfo', m); }
    } catch (_) {}
    if (!window.crypto || !crypto.subtle || typeof DecompressionStream === 'undefined') {
      girisFormu('');
      alanHatasi('authInfo', 'Bu tarayıcı şifreli dosyayı açamıyor. Dosyayı bilgisayara kaydedip güncel Chrome veya Edge ile açın.');
      return;
    }
    const kullanicilar = acikKullanicilar().users;
    kasa.var = !!(await depoOku('zarf')) && !!(await depoOku('durum'));
    const s = getSession();
    let ham = null;
    try { ham = sessionStorage.getItem(ANAHTAR_KEY); } catch (_) {}
    if (s && ham && kasa.var) {
      try {
        await kasaAnahtarla(b64Oku(ham));
        await kasayiYukle();
        await kullanicilariYukle();
        kasa.oturum = kasa.kullanicilar.find((u) => normUser(u.username) === normUser(s.username) && u.status !== 'Pasif') || null;
        if (!kasa.oturum) throw new Error('Kullanıcı bulunamadı');
        await denetimiYukle();
        startApp();
        eskiKayitUyarisi();
        return;
      } catch (e) {
        console.error('Oturum sürdürülemedi:', e);
        kasa.anahtar = null;
        kasa.denetim = kasa.kullanicilar = kasa.oturum = null;
      }
    }
    clearSession();
    girisFormu(kasa.var && kullanicilar.length ? 'authLoginForm' : 'dosyaForm');
  }

