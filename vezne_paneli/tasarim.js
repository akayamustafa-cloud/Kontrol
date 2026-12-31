  // ======================== v3.0 — CAM & ADA GÖRÜNÜM KATMANI ========================
  // Görünüm tercihi kişiseldir: ayrı anahtarda tutulur, yedek/sıfırlama verisini etkilemez.
  const GORUNUM_KEY = 'veznepro_gorunum_v1';
  const GORUNUM_VARSAYILAN = { duvar: 'kure', vurgu: 'mavi', cam: 'buzlu', opak: false, ray: false, tema: 'dark' };
  const azHareket = window.matchMedia('(prefers-reduced-motion: reduce)');
  const koyuSistem = window.matchMedia('(prefers-color-scheme: dark)');

  // c: dolgu (beyaz yazıyla ≥4,5:1) · a: açık ton · y/yl: koyu/açık temada vurgu yazısı
  const VURGULAR = {
    mavi: { ad: 'Mavi', c: '#2563eb', a: '#3b82f6', rgb: '59, 130, 246', y: '#7db0ff', yl: '#1d4ed8' },
    mor: { ad: 'Mor', c: '#7c3aed', a: '#8b5cf6', rgb: '139, 92, 246', y: '#b9a3ff', yl: '#6d28d9' },
    pembe: { ad: 'Pembe', c: '#d31f66', a: '#ec4886', rgb: '236, 72, 134', y: '#ff9cc2', yl: '#b3154f' },
    turuncu: { ad: 'Turuncu', c: '#c2410c', a: '#ea6a1f', rgb: '234, 106, 31', y: '#ffb07c', yl: '#a83608' },
    yesil: { ad: 'Yeşil', c: '#15803d', a: '#22a053', rgb: '34, 160, 83', y: '#74dd9b', yl: '#126a33' },
    gri: { ad: 'Gri', c: '#565b66', a: '#7b818e', rgb: '123, 129, 142', y: '#c3c8d2', yl: '#454a54' }
  };

  // tur: kure | dalga | duz · cam: koyu temada cam yüzeyin rengi
  const DUVARLAR = {
    kure: { ad: 'Küreler', tur: 'kure', cam: '14, 18, 28' },
    kul: { ad: 'Kül', tur: 'duz', cam: '31, 32, 39', k: ['#262a2e', '#17191d', '#3a3f48'], l: ['#f1f3f6', '#e3e7ec', '#ffffff'] },
    kum: { ad: 'Kum', tur: 'duz', cam: '38, 31, 23', k: ['#33291c', '#1b150e', '#58452a'], l: ['#f7f1e6', '#ebe1cf', '#ffffff'] },
    adacayi: { ad: 'Adaçayı', tur: 'duz', cam: '24, 33, 27', k: ['#22302a', '#111915', '#3a5245'], l: ['#eef4ee', '#dde8df', '#ffffff'] },
    aurora: { ad: 'Aurora', tur: 'dalga', cam: '14, 18, 40', k: ['#0a1038', '#050818'], b: [['#1d2f9e', '#0b1660'], ['#2447d8', '#3b1f9c'], ['#0b1450', '#16308e']] },
    gelgit: { ad: 'Gelgit', tur: 'dalga', cam: '14, 20, 42', k: ['#0b2a7a', '#071238'], b: [['#0ea5c9', '#2547e8'], ['#2b3df0', '#6a2bd6'], ['#0b1f66', '#1746b8']] },
    cicek: { ad: 'Çiçek', tur: 'dalga', cam: '33, 17, 42', k: ['#3b1a7a', '#1a0b38'], b: [['#8b3fe0', '#e0457c'], ['#f0703c', '#c2307e'], ['#4a1f96', '#7c2fc0']] },
    kor: { ad: 'Kor', tur: 'dalga', cam: '38, 19, 14', k: ['#5a1a10', '#210a06'], b: [['#f08a24', '#d63c1c'], ['#c42c18', '#7c1810'], ['#5c140c', '#a83214']] },
    koru: { ad: 'Koru', tur: 'dalga', cam: '13, 31, 22', k: ['#0c4030', '#051a12'], b: [['#2fb45c', '#0f7a4c'], ['#138a5a', '#0a5a48'], ['#07382a', '#127048']] },
    alaca: { ad: 'Alaca', tur: 'dalga', cam: '33, 27, 37', k: ['#3a2c42', '#17111c'], b: [['#6a4f70', '#4a3a5c'], ['#8a5c62', '#54405e'], ['#2c2234', '#54394e']] }
  };

  function duvarSvg(id, acik) {
    const d = DUVARLAR[id];
    const zemin = (a, b) => `<linearGradient id="z" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
    let tanim = '', cizim = '';
    if (d.tur === 'kure') {
      tanim = zemin(acik ? '#f1f4f9' : '#070a12', acik ? '#e4eaf3' : '#03050a');
      // x, y, yarıçap, [ışık, ana renk, gölge]
      [[1318, 150, 172, ['#eeb866', '#d2842a', '#8a4c12']],
        [118, 720, 312, ['#5aa0ff', '#1a5fe0', '#0a2f8c']],
        [842, 800, 124, ['#6fe09b', '#23a35c', '#0d5a30']],
        [1462, 838, 236, ['#6fe3f2', '#1fb0cc', '#0c6480']]
      ].forEach(([x, y, r, c], i) => {
        tanim += `<radialGradient id="k${i}" cx=".5" cy=".5" r=".5" fx=".3" fy=".24"><stop stop-color="${c[0]}"/><stop offset=".55" stop-color="${c[1]}"/><stop offset="1" stop-color="${c[2]}"/></radialGradient>`;
        cizim += `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#k${i})" stroke="#fff" stroke-opacity=".28" stroke-width="1.5" opacity="${acik ? 0.5 : 0.94}"/>`;
      });
    } else if (d.tur === 'duz') {
      const r = acik ? d.l : d.k;
      tanim = zemin(r[0], r[1]) + `<radialGradient id="p" cx=".72" cy="0" r=".85"><stop stop-color="${r[2]}" stop-opacity=".75"/><stop offset="1" stop-color="${r[2]}" stop-opacity="0"/></radialGradient>`;
      cizim = '<path d="M0 0h1600v1000H0z" fill="url(#p)"/>';
    } else {
      tanim = zemin(d.k[0], d.k[1]);
      [['M0 300C340 60 640 470 1010 250S1440 40 1600 120V1000H0Z'],
        ['M0 610C300 380 640 760 1000 500S1420 330 1600 400V1000H0Z'],
        ['M0 860C380 660 700 980 1080 770S1460 640 1600 700V1000H0Z']
      ].forEach(([yol], i) => {
        const [a, b] = d.b[i];
        tanim += `<linearGradient id="d${i}" x1="0" y1="0" x2="1" y2=".6"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
        cizim += `<path d="${yol}" fill="url(#d${i})" stroke="#fff" stroke-opacity=".16" stroke-width="2"/>`;
      });
    }
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice"><defs>${tanim}</defs><path d="M0 0h1600v1000H0z" fill="url(#z)"/>${cizim}</svg>`;
    return `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
  }

  function gorunumOku() {
    const g = Object.assign({}, GORUNUM_VARSAYILAN);
    try { Object.assign(g, JSON.parse(localStorage.getItem(GORUNUM_KEY)) || {}); } catch (_) {}
    if (!DUVARLAR[g.duvar]) g.duvar = GORUNUM_VARSAYILAN.duvar;
    if (!VURGULAR[g.vurgu]) g.vurgu = GORUNUM_VARSAYILAN.vurgu;
    return g;
  }

  let gorunum = gorunumOku();
  let gorunumImza = '';

  function gorunumDegistir(yama) {
    Object.assign(gorunum, yama);
    try { localStorage.setItem(GORUNUM_KEY, JSON.stringify(gorunum)); } catch (_) {}
    gorunumUygula();
  }

  function etkinTema() {
    // Girişten önce ayarlar şifrelidir; son tema görünüm tercihinden okunur
    const t = state && state.settings ? state.settings.theme : gorunum.tema;
    if (t === 'auto') return koyuSistem.matches ? 'dark' : 'light';
    return t === 'light' ? 'light' : 'dark';
  }

  function gorunumUygula() {
    const acik = etkinTema() === 'light';
    const imza = JSON.stringify([gorunum, acik]);
    if (imza === gorunumImza) return;
    gorunumImza = imza;
    const kok = document.documentElement;
    const v = VURGULAR[gorunum.vurgu], d = DUVARLAR[gorunum.duvar];
    const yaz = (ad, deger) => kok.style.setProperty(ad, deger);
    yaz('--vurgu', v.c);
    yaz('--vurgu-acik', v.a);
    yaz('--vurgu-rgb', v.rgb);
    yaz('--vurgu-yazi', acik ? v.yl : v.y);
    yaz('--cam-rgb', d.cam);
    yaz('--duvar', duvarSvg(gorunum.duvar, acik));
    // Dalgalı duvarlar canlıdır; kart dışındaki başlıklar okunsun diye perdelenir.
    yaz('--perde', d.tur !== 'dalga' ? 'transparent' : (acik ? 'rgba(244, 247, 251, 0.8)' : 'rgba(4, 6, 11, 0.46)'));
    kok.setAttribute('data-cam', gorunum.cam);
    kok.setAttribute('data-opak', gorunum.opak ? '1' : '0');
    const kabuk = document.querySelector('.app-shell');
    if (kabuk) kabuk.classList.toggle('ray', !!gorunum.ray);
    gorunumKartiGuncelle();
  }

  function applyTheme() {
    if (state && state.settings && gorunum.tema !== state.settings.theme) gorunumDegistir({ tema: state.settings.theme });
    const tema = etkinTema();
    document.documentElement.setAttribute('data-theme', tema);
    const sw = document.getElementById('themeSwitch');
    if (sw) {
      sw.classList.toggle('on', tema !== 'light');
      sw.setAttribute('aria-checked', String(tema !== 'light'));
    }
    gorunumUygula();
  }

  // ---------- Ayarlar > Görünüm kartı ----------
  const ONAY_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';

  function gorunumKartiKur() {
    const secenek = (ad, deger, ic, sinif, ek) =>
      `<label class="${sinif}"${ek || ''}><input class="gor-radyo" type="radio" name="${ad}" value="${deger}" />${ic}</label>`;
    document.getElementById('gorDuvarlar').innerHTML = Object.keys(DUVARLAR)
      .map((id) => secenek('gorDuvar', id, `<i data-duvar="${id}"></i>${DUVARLAR[id].ad}`, 'duvar')).join('');
    document.getElementById('gorVurgular').innerHTML = Object.keys(VURGULAR)
      .map((id) => secenek('gorVurgu', id, `<i style="background:${VURGULAR[id].c}">${ONAY_SVG}</i>`, 'vurgu', ` title="${VURGULAR[id].ad}" aria-label="${VURGULAR[id].ad}"`)).join('');
    document.getElementById('gorTema').innerHTML = [['light', 'Açık'], ['dark', 'Koyu'], ['auto', 'Otomatik']]
      .map(([id, ad]) => secenek('gorTema', id, `<i>${ad}</i>`, '')).join('');
    document.getElementById('gorCam').innerHTML = [['seffaf', 'Şeffaf'], ['buzlu', 'Buzlu']]
      .map(([id, ad]) => secenek('gorCam', id, `<i>${ad}</i>`, '')).join('');

    document.getElementById('gorunumKart').addEventListener('change', (e) => {
      const { name, value } = e.target;
      if (name === 'gorDuvar') gorunumDegistir({ duvar: value });
      else if (name === 'gorVurgu') gorunumDegistir({ vurgu: value });
      else if (name === 'gorCam') gorunumDegistir({ cam: value });
      else if (name === 'gorTema') {
        state.settings.theme = value;
        saveState();
        applyTheme();
      }
    });
    document.getElementById('gorOpak').addEventListener('click', () => gorunumDegistir({ opak: !gorunum.opak }));
    gorunumKartiGuncelle();
  }

  function gorunumKartiGuncelle() {
    const kart = document.getElementById('gorunumKart');
    if (!kart || !kart.querySelector('input')) return;
    const acik = etkinTema() === 'light';
    kart.querySelectorAll('[data-duvar]').forEach((i) => { i.style.backgroundImage = duvarSvg(i.getAttribute('data-duvar'), acik); });
    const sec = { gorDuvar: gorunum.duvar, gorVurgu: gorunum.vurgu, gorCam: gorunum.cam, gorTema: state.settings.theme === 'auto' ? 'auto' : etkinTema() };
    kart.querySelectorAll('input[type="radio"]').forEach((r) => { r.checked = sec[r.name] === r.value; });
    kart.querySelectorAll('input[name="gorCam"]').forEach((r) => { r.disabled = gorunum.opak; });
    document.getElementById('gorCam').style.opacity = gorunum.opak ? '0.45' : '';
    document.getElementById('gorDuvarAd').textContent = DUVARLAR[gorunum.duvar].ad;
    document.getElementById('gorVurguAd').textContent = VURGULAR[gorunum.vurgu].ad;
    const opak = document.getElementById('gorOpak');
    opak.classList.toggle('on', gorunum.opak);
    opak.setAttribute('aria-checked', String(!!gorunum.opak));
  }

  // ---------- Kabuk: kayan menü göstergesi, ikon rayı, ipucu, imleç ışığı ----------
  function kaydiriciyiGuncelle() {
    const nav = document.querySelector('.sidebar-nav');
    const aktif = nav && nav.querySelector('.nav-item.active');
    const k = document.getElementById('navKaydirici');
    if (!aktif || !k || !aktif.offsetHeight) return;
    k.style.width = aktif.offsetWidth + 'px';
    k.style.height = aktif.offsetHeight + 'px';
    k.style.transform = `translate(${aktif.offsetLeft}px, ${aktif.offsetTop}px)`;
    if (!k.classList.contains('hazir')) requestAnimationFrame(() => requestAnimationFrame(() => k.classList.add('hazir')));
  }

  function ipucuGoster(hedef, deger, etiket, yan) {
    const t = document.getElementById('ipucu');
    t.textContent = '';
    if (deger) { const s = document.createElement('strong'); s.textContent = deger; t.appendChild(s); }
    const e = document.createElement('span');
    e.textContent = etiket;
    if (!deger) e.style.color = '#fff';
    t.appendChild(e);
    const r = hedef.getBoundingClientRect();
    const x = yan ? r.right + 12 : r.left + r.width / 2 - t.offsetWidth / 2;
    const y = yan ? r.top + r.height / 2 - t.offsetHeight / 2 : r.top - t.offsetHeight - 6;
    t.style.transform = `translate(${Math.max(8, Math.min(x, innerWidth - t.offsetWidth - 8))}px, ${Math.max(8, y)}px)`;
    t.classList.add('acik');
  }
  function ipucuGizle() { document.getElementById('ipucu').classList.remove('acik'); }

  function kabukKur() {
    gorunumKartiKur();
    erisimKur();

    document.getElementById('rayBtn').addEventListener('click', () => {
      ipucuGizle();
      gorunumDegistir({ ray: !gorunum.ray });
      rayDurumu();
    });
    const rayDurumu = () => {
      const b = document.getElementById('rayBtn');
      b.setAttribute('aria-expanded', String(!gorunum.ray));
      b.setAttribute('aria-label', gorunum.ray ? 'Menüyü genişlet' : 'Menüyü daralt');
      b.title = b.getAttribute('aria-label');
      requestAnimationFrame(kaydiriciyiGuncelle);
    };
    rayDurumu();
    if ('ResizeObserver' in window) new ResizeObserver(kaydiriciyiGuncelle).observe(document.querySelector('.sidebar-nav'));

    // Dar rayda menü adları ipucu olarak görünür
    document.querySelectorAll('.nav-item[data-view]').forEach((n) => {
      const ad = VIEW_SHORT_NAMES[n.getAttribute('data-view')];
      const goster = () => {
        if (!gorunum.ray || innerWidth <= 880) return;
        const rozet = n.querySelector('.nav-badge');
        ipucuGoster(n, '', rozet && rozet.textContent ? `${ad} · ${rozet.textContent}` : ad, true);
      };
      n.addEventListener('mouseenter', goster);
      n.addEventListener('focus', goster);
      n.addEventListener('mouseleave', ipucuGizle);
      n.addEventListener('blur', ipucuGizle);
    });

    let bekleyen = false;
    document.addEventListener('pointermove', (e) => {
      if (bekleyen || e.pointerType !== 'mouse') return;
      bekleyen = true;
      requestAnimationFrame(() => {
        bekleyen = false;
        const k = e.target.closest ? e.target.closest('.card, .audit-mini-card') : null;
        if (!k) return;
        const r = k.getBoundingClientRect();
        k.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        k.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    }, { passive: true });

    koyuSistem.addEventListener('change', () => { if (state.settings.theme === 'auto') applyTheme(); });

    // Grafikler gerçek genişliğe göre çizilir; pencere değişince animasyonsuz yenilenir
    let boyut = null;
    window.addEventListener('resize', () => {
      clearTimeout(boyut);
      boyut = setTimeout(() => {
        if (ui.view === 'kisi') { renderKisiRapor(); return; }
        if (ui.view !== 'raporlar' || ui.raporTab !== 'chart') return;
        renderMonthlyCompareChart();
        document.getElementById('monthlyCompareChartBox').firstElementChild.classList.add('mc-sabit');
      }, 160);
    });

    oturumAdasiKur();
  }

  function selamla() {
    const s = new Date().getHours();
    const k = currentUser();
    const ad = k ? String(k.name || k.username).trim().split(/\s+/)[0] : '';
    const selam = s < 5 ? 'İyi geceler' : s < 12 ? 'Günaydın' : s < 18 ? 'İyi günler' : s < 23 ? 'İyi akşamlar' : 'İyi geceler';
    return ad ? `${selam}, ${ad}` : selam;
  }

  // ---------- Dinamik ada: bildirim ----------
  const ADA_SIMGE = {
    tamam: ONAY_SVG,
    hata: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M7 7l10 10M17 7L7 17"/></svg>',
    uyari: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M12 6v7M12 17.5v.01"/></svg>',
    bilgi: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 20h14"/></svg>'
  };
  function bildirimTuru(msg) {
    if (/^UYARI/.test(msg)) return 'uyari';
    if (/okunamadı|hata|bulunamadı|yetkiniz yok|gerektirir|engelledi|silemezsiniz|zorunludur|zaten kayıtlı|bulunmalıdır/i.test(msg)) return 'hata';
    if (/okunuyor|hazırlandı|tarandı/.test(msg)) return 'bilgi';
    return 'tamam';
  }

  function showToast(msg, undoLabel, undoFn) {
    const bar = document.getElementById('toastBar');
    const btn = document.getElementById('toastUndoBtn');
    const tur = bildirimTuru(String(msg));
    bar.setAttribute('data-tur', tur);
    document.getElementById('adaSimge').innerHTML = ADA_SIMGE[tur];
    document.getElementById('toastText').textContent = msg;
    if (undoLabel && typeof undoFn === 'function') {
      btn.textContent = undoLabel;
      btn.style.display = 'inline-block';
      ui.undoAction = undoFn;
    } else {
      btn.style.display = 'none';
      ui.undoAction = null;
    }
    bar.classList.add('show');
    clearTimeout(ui.toastTimer);
    ui.toastTimer = setTimeout(() => { bar.classList.remove('show'); }, ui.undoAction ? 12000 : 5200);
  }

  // ---------- Dinamik ada: oturum kapanmadan önceki 2 dakika ----------
  const OTURUM_UYARI_MS = 2 * 60 * 1000;
  function oturumAdasiKur() {
    const ada = document.getElementById('oturumAda');
    const cevre = 2 * Math.PI * 16;
    const halka = document.getElementById('oturumHalka');
    halka.setAttribute('stroke-dasharray', cevre.toFixed(2));
    setInterval(() => {
      let s = null;
      try { s = JSON.parse(sessionStorage.getItem(SESSION_KEY)); } catch (_) {}
      if (!s) return;
      const kalan = SESSION_TIMEOUT_MS - (Date.now() - (s.lastActive || s.loginAt || 0));
      if (kalan <= 0) { logout('Oturum zaman aşımı nedeniyle kapatıldı.'); return; }
      const goster = kalan <= OTURUM_UYARI_MS;
      ada.classList.toggle('acik', goster);
      if (!goster) return;
      const sn = Math.ceil(kalan / 1000);
      document.getElementById('oturumSayac').textContent = `${Math.floor(sn / 60)}:${String(sn % 60).padStart(2, '0')}`;
      halka.setAttribute('stroke-dashoffset', (cevre * (1 - kalan / OTURUM_UYARI_MS)).toFixed(2));
    }, 1000);
  }

  // ---------- Genel Bakış: halkalar + nakit akışı ----------
  const HALKALAR = [
    { id: 'Mutabik', r: 60 },
    { id: 'Sayim', r: 45 },
    { id: 'Kgk', r: 30 }
  ];
  function halkalariCiz(recon, mutabik, toplam) {
    const degerler = [
      mutabik,
      recon.rows.filter((r) => r.sayimOk).length,
      recon.rows.filter((r) => r.kgk !== 'Kasa Gönderilmedi').length
    ];
    HALKALAR.forEach((h, i) => {
      const oran = Math.min(1, degerler[i] / toplam);
      const cevre = 2 * Math.PI * h.r;
      const el = document.getElementById('halka' + h.id);
      const ilk = !el.hasAttribute('stroke-dasharray');
      el.setAttribute('stroke-dasharray', `${cevre.toFixed(2)} ${cevre.toFixed(2)}`);
      const bitis = (cevre * (1 - oran)).toFixed(2);
      el.style.opacity = oran > 0 ? '' : '0';
      if (ilk) {
        el.setAttribute('stroke-dashoffset', cevre.toFixed(2));
        el.getBoundingClientRect();
      }
      el.style.strokeDashoffset = bitis;
      const satir = document.getElementById('halkaSatir' + h.id);
      satir.querySelector('b').textContent = degerler[i];
      satir.querySelector('small').textContent = ' / ' + toplam;
      satir.querySelector('em').textContent = '%' + Math.floor(oran * 100);
    });
  }

  const AKIS_GUN = 24;
  // MUHİM tablosuyla aynı kapsam: yalnızca kayıtlı, merkez dışı veznedarlar.
  // computeDailySeries() ise gizlenen Genel / Merkez kişilerinin satırlarını da toplar.
  function akisSerisi() {
    const cache = getLedgerCache();
    if (cache.akis) return cache.akis;
    const gun = new Map(cache.availableDates.map((d) => [d, 0]));
    const gorulen = new Set();
    state.cashiers.forEach((c) => {
      const anahtar = normCode(c.code) || normTr(c.name);
      if (isCenterDept(c.dept) || gorulen.has(anahtar)) return;
      gorulen.add(anahtar);
      const devirDate = c.devirDate || state.meta.devirDate || '2025-12-31';
      (cache.byCashierDay.get(anahtar) || new Map()).forEach((g, d) => {
        if (d > devirDate && g.nakit) gun.set(d, (gun.get(d) || 0) + g.nakit);
      });
    });
    cache.akis = Array.from(gun, ([date, nakit]) => ({ date, nakit })).sort((a, b) => a.date.localeCompare(b.date));
    return cache.akis;
  }
  function akisCiz(recon) {
    const seri = akisSerisi();
    let son = -1;
    for (let i = 0; i < seri.length; i++) if (seri[i].date <= recon.date) son = i;
    const gunler = seri.slice(Math.max(0, son - AKIS_GUN + 1), son + 1);
    const kutu = document.getElementById('akisCubuklar');
    const secili = seri[son] && seri[son].date === recon.date ? seri[son] : null;
    const onceki = secili ? seri[son - 1] : null;
    document.getElementById('akisDeger').textContent = fmtTL(secili ? secili.nakit : 0, 0);
    const fark = document.getElementById('akisFark');
    if (onceki && onceki.nakit > 0) {
      const y = ((secili.nakit - onceki.nakit) / onceki.nakit) * 100;
      fark.style.display = '';
      fark.textContent = `${y >= 0 ? '▲' : '▼'} %${Math.abs(y).toFixed(1).replace('.', ',')}`;
      fark.title = `Önceki iş günü (${fmtDateTr(onceki.date)}): ${fmtTL(onceki.nakit, 0)}`;
    } else {
      fark.style.display = 'none';
    }
    const enBuyuk = Math.max(1, ...gunler.map((g) => g.nakit));
    kutu.innerHTML = gunler.map((g, i) => `
      <button type="button" class="akis-cubuk ${g.date === recon.date ? 'secili' : ''}" data-gun="${g.date}" tabindex="${g.date === recon.date ? 0 : -1}"
        aria-label="${fmtDateTr(g.date)} nakit ${fmtTL(g.nakit, 0)}"><i style="height:${((Math.max(0, g.nakit) / enBuyuk) * 100).toFixed(1)}%;animation-delay:${(0.12 + i * 0.018).toFixed(3)}s"></i></button>`).join('');
    document.getElementById('akisIlk').textContent = gunler.length ? fmtDateTr(gunler[0].date) : '';
    document.getElementById('akisSon').textContent = gunler.length ? fmtDateTr(gunler[gunler.length - 1].date) : '';
    kutu.querySelectorAll('.akis-cubuk').forEach((b, i) => {
      const goster = () => ipucuGoster(b, fmtTL(gunler[i].nakit, 0), fmtDateLongTr(gunler[i].date));
      b.addEventListener('mouseenter', goster);
      b.addEventListener('focus', () => { if (b.matches(':focus-visible')) goster(); });
      b.addEventListener('mouseleave', ipucuGizle);
      b.addEventListener('blur', ipucuGizle);
      b.addEventListener('keydown', (e) => {
        const komsu = e.key === 'ArrowLeft' ? b.previousElementSibling : e.key === 'ArrowRight' ? b.nextElementSibling : null;
        if (komsu && !e.altKey) { e.preventDefault(); komsu.focus(); }
      });
      b.addEventListener('click', () => {
        ipucuGizle();
        document.getElementById('akisKart').classList.remove('ilk');
        state.meta.mutabakatDate = gunler[i].date;
        saveState();
        renderAll();
      });
    });
  }

  // ---------- Pano: yaylı hayalet kart + FLIP yerleşme ----------
  function kartTasi(code, hedefId, hayalet) {
    const pano = document.getElementById('kanbanBoard');
    const kartBul = (c) => Array.from(pano.querySelectorAll('.k-card')).find((k) => k.getAttribute('data-card-code') === c);
    const eskiYer = new Map();
    pano.querySelectorAll('.k-card').forEach((k) => eskiYer.set(k.getAttribute('data-card-code'), k.getBoundingClientRect()));
    const kaydirma = new Map();
    pano.querySelectorAll('.kanban-lane').forEach((l) => kaydirma.set(l.getAttribute('data-lane'), l.scrollTop));

    const anahtar = panoAnahtar(code);
    const onceki = state.kanbanStage[anahtar];
    if (hedefId) state.kanbanStage[anahtar] = hedefId;
    else delete state.kanbanStage[anahtar];
    saveState();
    renderAll();

    pano.querySelectorAll('.kanban-lane').forEach((l) => { l.scrollTop = kaydirma.get(l.getAttribute('data-lane')) || 0; });
    const yeni = kartBul(code);
    if (yeni) {
      const serit = yeni.closest('.kanban-lane');
      const s = serit.getBoundingClientRect(), k = yeni.getBoundingClientRect();
      if (k.bottom > s.bottom - 10) serit.scrollTop += k.bottom - s.bottom + 14;
      else if (k.top < s.top + 50) serit.scrollTop -= s.top + 60 - k.top;
    }
    if (hayalet && yeni) hayaletiYerlestir(hayalet, yeni);
    else if (hayalet) hayalet.remove();
    if (!azHareket.matches) {
      pano.querySelectorAll('.k-card').forEach((k) => {
        const e = eskiYer.get(k.getAttribute('data-card-code'));
        if (!e || (hayalet && k === yeni)) return;
        const y = k.getBoundingClientRect();
        const dx = e.left - y.left, dy = e.top - y.top;
        if (Math.abs(dx) + Math.abs(dy) < 1) return;
        k.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }], { duration: 380, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' });
      });
    }
    return { onceki, yeni };
  }

  function kartTasiVeBildir(code, hedefId, hayalet) {
    const { onceki, yeni } = kartTasi(code, hedefId, hayalet);
    const c = state.cashiers.find((x) => normCode(x.code) === normCode(code));
    const serit = KANBAN_LANES.find((l) => l.id === hedefId);
    logAudit('Pano kartı taşındı', `${c ? c.name : code} (${fmtDateTr(state.meta.mutabakatDate)}) → ${serit ? serit.title : hedefId}`);
    showToast(`${c ? c.name : code} → ${serit ? serit.title : hedefId}`, 'Geri Al', () => kartTasi(code, onceki || null));
    return yeni;
  }

  function hayaletiYerlestir(hayalet, kart) {
    const bitir = () => { hayalet.remove(); kart.style.visibility = ''; };
    if (azHareket.matches) { bitir(); return; }
    kart.style.visibility = 'hidden';
    const r = kart.getBoundingClientRect();
    hayalet.animate(
      [{ transform: hayalet.style.transform }, { transform: `translate3d(${r.left}px, ${r.top}px, 0) rotate(0deg) scale(1)` }],
      { duration: 300, easing: 'cubic-bezier(0.34, 1.3, 0.64, 1)', fill: 'forwards' }
    ).finished.then(bitir, bitir);
  }

  function bindKanbanPointerDnD() {
    const pano = document.getElementById('kanbanBoard');
    pano.querySelectorAll('[data-k-ileri]').forEach((b) => {
      b.addEventListener('click', () => {
        if (!requirePerm('edit', 'Pano Kartı Taşıma')) return;
        const yeni = kartTasiVeBildir(b.closest('.k-card').getAttribute('data-card-code'), b.getAttribute('data-k-ileri'));
        const d = yeni && yeni.querySelector('[data-k-ileri]');
        if (d) d.focus({ preventScroll: true });
      });
    });
    pano.querySelectorAll('.k-card').forEach((card) => {
      card.addEventListener('pointerdown', (ev) => {
        if (!can('edit')) return;
        if (ev.button !== 0 || ev.target.closest('[data-k-ileri]')) return;
        const code = card.getAttribute('data-card-code');
        const kaynak = card.getAttribute('data-lane-id');
        const rect = card.getBoundingClientRect();
        const x0 = ev.clientX, y0 = ev.clientY;
        let hayalet = null, kare = 0, ustunde = null;
        let hx = rect.left, hy = rect.top, x = hx, y = hy, aci = 0, olcek = 1;

        const vurgula = (l) => {
          if (l === ustunde) return;
          if (ustunde) ustunde.classList.remove('lane-hot');
          ustunde = l;
          if (l) l.classList.add('lane-hot');
        };
        const ciz = () => {
          const dx = hx - x;
          const sert = azHareket.matches ? 1 : 0.34;
          x += dx * sert;
          y += (hy - y) * sert;
          if (!azHareket.matches) {
            aci += (Math.max(-9, Math.min(9, dx * 0.16)) - 2 - aci) * 0.2;
            olcek += (1.04 - olcek) * 0.24;
          }
          hayalet.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) rotate(${aci.toFixed(2)}deg) scale(${olcek.toFixed(3)})`;
          kare = requestAnimationFrame(ciz);
        };
        const tasi = (e) => {
          if (e.pointerId !== ev.pointerId) return;
          const dx = e.clientX - x0, dy = e.clientY - y0;
          if (!hayalet) {
            if (Math.hypot(dx, dy) < 6) return;
            hayalet = card.cloneNode(true);
            hayalet.classList.add('k-card-ghost');
            hayalet.style.width = rect.width + 'px';
            document.body.appendChild(hayalet);
            document.body.classList.add('surukleniyor');
            card.classList.add('dragging-source');
            kare = requestAnimationFrame(ciz);
          }
          hx = rect.left + dx;
          hy = rect.top + dy;
          const alt = document.elementFromPoint(e.clientX, e.clientY);
          vurgula(alt ? alt.closest('.kanban-lane') : null);
        };
        const temizle = () => {
          window.removeEventListener('pointermove', tasi);
          window.removeEventListener('pointerup', birak);
          window.removeEventListener('pointercancel', iptal);
          window.removeEventListener('keydown', esc_);
          cancelAnimationFrame(kare);
          document.body.classList.remove('surukleniyor');
          card.classList.remove('dragging-source');
        };
        const birak = (e) => {
          if (e.pointerId !== ev.pointerId) return;
          temizle();
          if (!hayalet) { openCashierReport(code); return; }
          const hedef = ustunde ? ustunde.getAttribute('data-lane') : null;
          vurgula(null);
          if (hedef && hedef !== kaynak) kartTasiVeBildir(code, hedef, hayalet);
          else hayaletiYerlestir(hayalet, card);
        };
        // Dokunmatikte kaydırma başlayınca ya da Esc ile kart yerine döner
        const iptal = () => {
          temizle();
          vurgula(null);
          if (hayalet) hayaletiYerlestir(hayalet, card);
        };
        const esc_ = (e) => { if (e.key === 'Escape' && hayalet) iptal(); };

        window.addEventListener('pointermove', tasi);
        window.addEventListener('pointerup', birak);
        window.addEventListener('pointercancel', iptal);
        window.addEventListener('keydown', esc_);
      });
    });
  }

