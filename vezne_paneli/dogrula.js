// v2.9 ile derlenen sürümü karşılaştırır ve yeni etkileşimleri dener.
// Kullanım: node vezne_paneli/dogrula.js <v2.9.html> <v3.1.html> [ekran_klasoru]
const { chromium } = require('playwright');
const path = require('path');
const [eski, yeni, ekran] = process.argv.slice(2);
const EKRANLAR = ['dashboard', 'mutabakat', 'kisi', 'raporlar', 'import', 'ccb', 'banka', 'suistimal', 'avans', 'desmer', 'iptal', 'kasafark', 'veznedarlar', 'pos', 'kullanicilar', 'ayarlar'];
const PAROLA = 'Deneme12345';
let gecen = 0;
const kalan = [];
const kontrol = (ad, ok, ek) => { ok ? gecen++ : kalan.push(ad + (ek !== undefined ? ' → ' + JSON.stringify(ek) : '')); };

async function ac(b, dosya, ayar = {}) {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 }, ...ayar });
  const p = await c.newPage();
  p.setDefaultTimeout(8000);
  p.hatalar = [];
  p.on('pageerror', (e) => p.hatalar.push(e.message));
  await p.route(/^https?:/, (r) => r.abort());
  await p.goto('file://' + path.resolve(dosya));
  await p.fill('#setupName', 'Deneme Yönetici');
  await p.fill('#setupUser', 'deneme');
  await p.fill('#setupPass', PAROLA);
  await p.fill('#setupPass2', PAROLA);
  await p.click('#setupSubmitBtn');
  await p.waitForSelector('body:not(.auth-locked)');
  return p;
}
// Koşul sağlanana kadar bekler; sağlanmazsa false döner (sabit süre beklemek yerine)
const olunca = (p, f, a) => p.waitForFunction(f, a, { timeout: 4000 }).then(() => true, () => false);
const git = (p, v) => p.evaluate((x) => document.querySelector(`.nav-item[data-view="${x}"]`).click(), v);
const bekle = (p, ms) => p.waitForTimeout(ms);
const seritler = (p) => p.evaluate(() => Object.fromEntries([...document.querySelectorAll('.k-card:not(.k-card-ghost)')].map((k) => [k.dataset.cardCode, k.dataset.laneId])));

async function veriEsitligi(b) {
  const oku = async (dosya) => {
    const p = await ac(b, dosya);
    const s = {};
    for (const v of EKRANLAR) {
      await git(p, v);
      s[v] = await p.evaluate((x) => [...document.querySelectorAll(`#view-${x} tbody, #view-${x} .kpi-value, #view-${x} .audit-mini-body, #view-${x} .list-stack, #view-${x} .table-meta-bar`)].map((e) => e.textContent.replace(/\s+/g, ' ').trim()), v);
    }
    await p.click('.nav-item[data-view="raporlar"]');
    for (const t of ['pivot', 'chart']) {
      await p.click(`[data-rapor-tab="${t}"]`);
      s['rapor-' + t] = await p.evaluate(() => [...document.querySelectorAll('#view-raporlar tbody')].map((e) => e.textContent.replace(/\s+/g, ' ')));
    }
    s.rozet = await p.evaluate(() => [...document.querySelectorAll('.nav-badge')].map((e) => e.textContent));
    s.ozet = await p.evaluate(() => ['goalStatKasa', 'goalStatFark', 'goalStatPeriod', 'liveKgkCount', 'liveHealthBadge'].map((i) => document.getElementById(i).textContent.trim()));
    s.hatalar = p.hatalar;
    await p.context().close();
    return s;
  };
  const [a, y] = await Promise.all([oku(eski), oku(yeni)]);
  const temiz = (d) => JSON.stringify(d).replace(/\d\d\.\d\d\.\d{4},? \d\d:\d\d(:\d\d)?/g, 'T');
  Object.keys(a).forEach((k) => kontrol('veri aynı: ' + k, temiz(a[k]) === temiz(y[k])));
  kontrol('yeni sürüm hatasız', y.hatalar.length === 0, y.hatalar);
}

async function genelBakis(b) {
  const p = await ac(b, yeni);
  await bekle(p, 1300);
  const o = await p.evaluate(() => ({
    kart: document.getElementById('akisDeger').textContent,
    tablo: document.querySelector('.muhim-total-row td:nth-child(3)').textContent.trim(),
    cubuk: document.querySelectorAll('.akis-cubuk').length,
    mutabik: document.querySelector('#halkaSatirMutabik b').textContent,
    selam: document.getElementById('topbarHeading').textContent,
    tasma: document.documentElement.scrollWidth - innerWidth
  }));
  kontrol('günlük nakit kartı = MUHİM toplamı', o.kart === o.tablo, o);
  kontrol('24 çubuk', o.cubuk === 24, o.cubuk);
  kontrol('selam kullanıcı adıyla', / Deneme$/.test(o.selam), o.selam);
  kontrol('yatay taşma yok', o.tasma <= 0, o.tasma);
  // Her çubuk, gidilen günün tablosuyla uyuşmalı
  for (const i of [0, 7, 15]) {
    await p.locator('.akis-cubuk').nth(i).click();
    const e = await p.evaluate(() => [document.getElementById('akisDeger').textContent, document.querySelector('.muhim-total-row td:nth-child(3)').textContent.trim(), document.querySelector('.akis-cubuk.secili').dataset.gun === document.getElementById('globalDateSelect').value]);
    kontrol(`çubuk ${i} günü açar ve tutar`, e[0] === e[1] && e[2], e);
  }
  kontrol('genel bakış hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function pano(b) {
  const p = await ac(b, yeni);
  await git(p, 'mutabakat');
  await p.click('[data-mut-tab="board"]');
  await bekle(p, 500);
  const ilk = await seritler(p);
  const kart = p.locator('.k-card[data-lane-id="pending"]').first();
  const kod = await kart.getAttribute('data-card-code');
  const k = await kart.boundingBox();
  const h = await p.locator('.kanban-lane[data-lane="approval"]').boundingBox();
  const surukle = async (x, y) => {
    const kk = await p.locator(`.k-card[data-card-code="${kod}"]`).boundingBox();
    await p.mouse.move(kk.x + 40, kk.y + 40);
    await p.mouse.down();
    await p.mouse.move(kk.x + 90, kk.y + 70, { steps: 4 });
    await p.mouse.move(x, y, { steps: 10 });
    await bekle(p, 160);
  };
  await surukle(h.x + 100, h.y + 200);
  const s = await p.evaluate(() => ({ hayalet: document.querySelectorAll('.k-card-ghost').length, sicak: (document.querySelector('.lane-hot') || { dataset: {} }).dataset.lane, t: document.querySelector('.k-card-ghost').style.transform }));
  kontrol('hayalet kart ve hedef şerit', s.hayalet === 1 && s.sicak === 'approval' && /rotate\((?!0\.00deg)/.test(s.t), s);
  if (ekran) await p.screenshot({ path: path.join(ekran, 'pano_surukle.png') });
  await p.mouse.up();
  await olunca(p, () => !document.querySelector('.k-card-ghost'));
  kontrol('bırakınca taşındı', (await seritler(p))[kod] === 'approval');
  const sonra = await p.evaluate((c) => ({ h: document.querySelectorAll('.k-card-ghost').length, g: document.querySelector(`.k-card[data-card-code="${c}"]`).style.visibility, tur: document.getElementById('toastBar').dataset.tur, acik: document.getElementById('toastBar').classList.contains('show'), m: document.getElementById('toastText').textContent }), kod);
  kontrol('hayalet temizlendi, kart görünür', sonra.h === 0 && sonra.g === '', sonra);
  kontrol('ada açıldı (tamam)', sonra.acik && sonra.tur === 'tamam' && / → Onay Bekliyor$/.test(sonra.m), sonra);
  if (ekran) await p.screenshot({ path: path.join(ekran, 'pano_ada.png') });
  await p.click('#toastUndoBtn');
  await bekle(p, 500);
  kontrol('geri al ilk hâle döndürür', JSON.stringify(await seritler(p)) === JSON.stringify(ilk));
  await surukle(h.x + 100, h.y + 200);
  await p.keyboard.press('Escape');
  await p.mouse.up();
  await olunca(p, () => !document.querySelector('.k-card-ghost'));
  kontrol('Esc sürüklemeyi iptal eder', JSON.stringify(await seritler(p)) === JSON.stringify(ilk) && (await p.locator('.k-card-ghost').count()) === 0);
  await p.locator(`.k-card[data-card-code="${kod}"] .k-ileri`).click();
  await bekle(p, 450);
  kontrol('→ sonraki aşamaya taşır', (await seritler(p))[kod] === 'investigating');
  await p.reload();
  await git(p, 'mutabakat');
  await p.click('[data-mut-tab="board"]');
  kontrol('taşıma kalıcı', (await seritler(p))[kod] === 'investigating');
  await p.locator(`.k-card[data-card-code="${kod}"]`).click({ position: { x: 60, y: 60 } });
  kontrol('tıklama ekstreyi açar', (await p.evaluate(() => location.hash)) === '#kisi');
  kontrol('pano hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function gorunumVeOturum(b) {
  const p = await ac(b, yeni, { colorScheme: 'light' });
  await git(p, 'ayarlar');
  const sec = (ad, d) => p.evaluate(([a, v]) => document.querySelector(`input[name="${a}"][value="${v}"]`).click(), [ad, d]);
  const kok = () => p.evaluate(() => ({ tema: document.documentElement.dataset.theme, cam: document.documentElement.dataset.cam, opak: document.documentElement.dataset.opak, v: getComputedStyle(document.documentElement).getPropertyValue('--vurgu').trim(), ray: document.querySelector('.app-shell').classList.contains('ray'), gen: document.getElementById('sidebar').offsetWidth }));
  await sec('gorDuvar', 'cicek'); await sec('gorVurgu', 'pembe'); await sec('gorCam', 'seffaf'); await sec('gorTema', 'auto');
  await p.click('#rayBtn');
  await olunca(p, () => document.getElementById('sidebar').offsetWidth === 66);
  let k = await kok();
  kontrol('otomatik tema sistemi izler', k.tema === 'light', k);
  await p.emulateMedia({ colorScheme: 'dark' });
  kontrol('sistem koyuya geçince panel de geçer', await olunca(p, () => document.documentElement.dataset.theme === 'dark'));
  kontrol('vurgu, cam ve ray uygulandı', k.v === '#d31f66' && k.cam === 'seffaf' && k.ray && k.gen === 66, k);
  await p.hover('.nav-item[data-view="desmer"]');
  await bekle(p, 160);
  kontrol('rayda ipucu', (await p.evaluate(() => document.getElementById('ipucu').className + document.getElementById('ipucu').textContent)).includes('acikDesmer Gün Raporu'));
  if (ekran) await p.screenshot({ path: path.join(ekran, 'ray_cicek.png') });
  await p.reload();
  await p.waitForSelector('body:not(.auth-locked)');
  k = await kok();
  kontrol('görünüm yenilemede korunur', k.v === '#d31f66' && k.ray && k.tema === 'dark', k);
  await p.click('#themeSwitch');
  kontrol('anahtar otomatikten açığa çevirir', (await kok()).tema === 'light');
  await git(p, 'ayarlar');
  await p.click('#gorOpak');
  kontrol('saydamlık azaltılır', (await kok()).opak === '1');

  // Oturum adası: son 2 dakikada görünür, süre dolunca giriş ekranına döner
  const yas = (dk) => p.evaluate((d) => { const s = JSON.parse(sessionStorage.veznepro_session); s.lastActive = Date.now() - d * 60000; sessionStorage.veznepro_session = JSON.stringify(s); }, dk);
  await yas(28.5);
  await olunca(p, () => document.getElementById('oturumAda').classList.contains('acik'));
  if (ekran) await bekle(p, 500);
  const a = await p.evaluate(() => [document.getElementById('oturumAda').classList.contains('acik'), document.getElementById('oturumSayac').textContent]);
  kontrol('oturum adası 1:2x gösterir', a[0] && /^1:(2\d|30)$/.test(a[1]), a);
  if (ekran) await p.screenshot({ path: path.join(ekran, 'oturum.png') });
  await yas(5);
  kontrol('hareketle kapanır', await olunca(p, () => !document.getElementById('oturumAda').classList.contains('acik')));
  await yas(30.1);
  await p.waitForSelector('body.auth-locked', { timeout: 5000 });
  kontrol('süre dolunca çıkış', /zaman aşımı/.test(await p.textContent('#authInfo')));
  kontrol('görünüm hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function salOkunur(b) {
  const p = await ac(b, yeni);
  await p.evaluate(() => { const s = JSON.parse(sessionStorage.veznepro_session); s.role = 'izleyici'; sessionStorage.veznepro_session = JSON.stringify(s); });
  await p.reload();
  await git(p, 'mutabakat');
  await p.click('[data-mut-tab="board"]');
  const ilk = await seritler(p);
  kontrol('izleyicide → görünmez', !(await p.locator('.k-ileri').first().isVisible()));
  const k = await p.locator('.k-card').first().boundingBox();
  await p.mouse.move(k.x + 40, k.y + 40); await p.mouse.down(); await p.mouse.move(k.x + 420, k.y + 90, { steps: 6 }); await p.mouse.up();
  kontrol('izleyici sürükleyemez', JSON.stringify(await seritler(p)) === JSON.stringify(ilk));
  await git(p, 'ayarlar');
  await p.evaluate(() => document.querySelector('input[name="gorVurgu"][value="yesil"]').click());
  kontrol('izleyici görünümünü değiştirebilir', (await p.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--vurgu').trim())) === '#15803d');
  await p.context().close();
}

async function telefon(b) {
  const p = await ac(b, yeni, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  for (const v of [...EKRANLAR, 'kpi']) {
    await git(p, v);
    const t = await p.evaluate(() => { const c = document.querySelector('.content-scroll'); return Math.max(c.scrollWidth - c.clientWidth, document.documentElement.scrollWidth - innerWidth); });
    kontrol('telefonda taşma yok: ' + v, t <= 1, t);
  }
  await git(p, 'dashboard');
  await bekle(p, 900);
  if (ekran) {
    await p.screenshot({ path: path.join(ekran, 'telefon.png') });
    await p.click('#mobileMenuBtn'); await bekle(p, 350);
    await p.screenshot({ path: path.join(ekran, 'telefon_menu.png') });
  }
  kontrol('telefon hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function kpi(b) {
  const p = await ac(b, yeni);
  const sayi = (s) => Number(String(s).replace(/[^\d,-]/g, '').replace(',', '.')) || 0;
  await git(p, 'raporlar');
  await p.click('[data-rapor-tab="chart"]');
  const yil = await p.evaluate(() => [...document.querySelectorAll('#monthlyChartTableBody .row-grandtotal td')].map((x) => x.textContent));
  await git(p, 'kpi');
  const oku = () => p.evaluate(() => ({
    kare: [...document.querySelectorAll('.kpi-kare strong')].map((x) => x.textContent),
    ilk: [...document.querySelectorAll('#kpiIlk tr[data-open-kisi]')].map((r) => ({ kod: r.dataset.openKisi, puan: +r.querySelector('.kpi-puan b').textContent, dokum: r.querySelector('.kpi-puan').title, neden: r.querySelector('.kpi-neden').innerText })),
    kalan: document.querySelectorAll('#kpiKalan tr').length,
    kalanGizli: document.getElementById('kpiKalan').hidden,
    dugme: document.getElementById('kpiKalanBtn').textContent,
    sube: [...document.querySelectorAll('#kpiSube tr:not(.kpi-detay)')].map((r) => [...r.cells].map((c) => c.innerText.split('\n')[0]))
  }));
  const a = await oku();
  const top = a.sube[a.sube.length - 1], satirlar = a.sube.slice(0, -1);
  kontrol('KPI yıl toplamı = MUHİM Raporları', Math.abs(sayi(top[5]) - sayi(yil[1])) < 1 && Math.abs(sayi(top[6]) - sayi(yil[2])) < 1, [top[5], top[6], yil]);
  [[5, 'nakit'], [6, 'kredi kartı'], [7, 'iptal'], [8, 'noksan'], [9, 'fazla'], [10, 'suistimal']].forEach(([i, ad]) =>
    kontrol('işletme satırları toplama eşit: ' + ad, Math.abs(satirlar.reduce((s, r) => s + sayi(r[i]), 0) - sayi(top[i])) <= satirlar.length, [ad, top[i]]));
  kontrol('suistimal göstergesi menü rozetiyle aynı', a.kare[5] === (await p.textContent('#badgeSuistimal')), a.kare[5]);
  kontrol('ilk listede 10 kişi, puana göre sıralı', a.ilk.length === 10 && a.ilk.every((x, i) => !i || a.ilk[i - 1].puan >= x.puan), a.ilk.map((x) => x.puan));
  kontrol('puan = bileşen toplamı', a.ilk.every((x) => x.dokum.split('\n').reduce((s, r) => s + +r.match(/: (\d+)\//)[1], 0) === x.puan));
  kontrol('kalanlar kapalı başlar', a.kalanGizli && a.kalan === 0 && a.dugme === 'Kalan 121 personeli göster', a.dugme);
  await p.click('#kpiKalanBtn');
  const c = await oku();
  const hepsi = await p.evaluate(() => [...document.querySelectorAll('#kpiIlk tr, #kpiKalan tr')].map((r) => r.dataset.openKisi));
  kontrol('göster 131 kişiyi tekrarsız açar', !c.kalanGizli && c.kalan === 121 && new Set(hepsi).size === 131 && c.dugme === 'Kalan 121 personeli gizle', [c.kalan, c.dugme]);
  // Birbirini götüren kayıt sırası farkları ve eksik açılış devri puan getirmemeli
  const satir = (kod) => p.evaluate((k) => { const r = document.querySelector(`#view-kpi tr[data-open-kisi="${k}"]`); return { puan: +r.querySelector('.kpi-puan b').textContent, neden: r.querySelector('.kpi-neden').innerText }; }, kod);
  const devirNotu = (await p.textContent('#kpiVeriNotu')).match(/görünüyor\. (.+?) (-?₺[\d.]+)/);
  const devirKod = devirNotu && await p.evaluate((ad) => { const r = [...document.querySelectorAll('#view-kpi tr[data-open-kisi]')].find((x) => x.querySelector('.cell-user-name').textContent === ad); return r && r.dataset.openKisi; }, devirNotu[1]);
  const acilis = devirKod && await satir(devirKod);
  kontrol('eksik açılış devri kişiye yazılmaz', !!acilis && !acilis.neden.includes(devirNotu[2]), acilis);
  const noksanKod = await p.evaluate(() => { const r = [...document.querySelectorAll('#view-kpi tr[data-open-kisi]')].find((x) => /kurulum/.test(x.cells[7].textContent)); return r && r.dataset.openKisi; });
  const once = await satir(noksanKod);
  if (ekran) { await p.evaluate(() => { document.getElementById('kpiListeKutu').scrollTop = 500; }); await p.screenshot({ path: path.join(ekran, 'kpi_tumu.png') }); }
  await p.click('#kpiKalanBtn');
  kontrol('gizle tekrar kapatır', (await oku()).kalan === 0);

  // Kurulum tutanakları ancak onaylanınca puana girer
  await p.click('#kpiOrnekBtn');
  await p.click('#kpiKalanBtn');
  const sonra = await satir(noksanKod);
  kontrol('onaylanan tutanak puana girer', sonra.puan > once.puan && /1 noksan/.test(sonra.neden) && !/noksan/.test(once.neden), [once.puan, sonra.puan]);
  await p.click('#kpiKalanBtn');
  await p.click('#kpiOrnekBtn');

  // İşletme süzgeci ve hareket dökümü
  const sakin = satirlar.find((r) => !sayi(r[3]) && sayi(r[1]))[0], hareketli = satirlar[0][0];
  await p.selectOption('#kpiMuhim', sakin);
  const s = await oku();
  kontrol('işletme süzgeci', s.sube.length === 1 && s.sube[0][0] === sakin && s.ilk.length > 0, s.sube);
  const kisi = await p.evaluate(() => [...document.querySelectorAll('#kpiIlk tr')].find((r) => !/Son hareket/.test(r.textContent) && /₺/.test(r.cells[4].textContent)).dataset.openKisi);
  await p.selectOption('#kpiMuhim', '');
  await p.click(`[data-kpi-sube="${hareketli}"]`);
  kontrol('ayrılan ve giren dökümü', await p.evaluate((ad) => { const d = document.querySelector(`[data-kpi-sube="${ad}"]`).closest('tr').nextElementSibling; return !d.hidden && d.querySelectorAll('button').length > 0; }, hareketli));

  // Kesin ayrılış tarihi tahminin yerine geçer
  const ayrilan = async () => { const x = (await oku()).sube.find((r) => r[0] === sakin); return sayi(x[3]); };
  const ilkAyrilan = await ayrilan();
  const tarih = async (d) => {
    await git(p, 'veznedarlar');
    await p.fill('#vezSearch', kisi);
    await p.locator(`[data-edit-vez="${kisi}"]`).first().click();
    await p.fill('#vmCikis', d);
    await p.click('#veznedarForm button[type="submit"]');
    await git(p, 'kpi');
  };
  await tarih('2026-12-01');
  kontrol('girilen ayrılış tarihi sayılır', (await ayrilan()) === ilkAyrilan + 1, [ilkAyrilan, await ayrilan()]);
  await p.reload();
  await git(p, 'kpi');
  kontrol('ayrılış tarihi kalıcı', (await ayrilan()) === ilkAyrilan + 1);
  await tarih('');
  kontrol('tarih silinince tahmine döner', (await ayrilan()) === ilkAyrilan);
  await p.click('#datePrevBtn');
  kontrol('gün değişince dönem değişir', / – 22\.12\.2026$/.test(await p.textContent('#kpiDonem')), await p.textContent('#kpiDonem'));
  await p.locator('#kpiIlk tr').first().click();
  kontrol('satır ekstreyi açar', (await p.evaluate(() => location.hash)) === '#kisi');
  kontrol('KPI hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

(async () => {
  const b = await chromium.launch();
  const isler = { veriEsitligi, genelBakis, kpi, pano, gorunumVeOturum, salOkunur, telefon };
  await Promise.all(Object.entries(isler).map(([ad, f]) => f(b).catch((e) => kalan.push(`${ad} çöktü: ${e.message.split('\n').slice(0, 3).join(' ')}`))));
  await b.close();
  kalan.forEach((k) => console.log('✗', k));
  console.log(`${gecen} geçti, ${kalan.length} kaldı`);
  process.exit(kalan.length ? 1 : 0);
})();
