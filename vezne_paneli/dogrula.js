// v2.9 ile derlenen sürümü karşılaştırır ve yeni etkileşimleri dener.
// Kullanım: VEZNE_DOSYA_PAROLASI=... node vezne_paneli/dogrula.js <v2.9.html> <v3.3.html> [ekran_klasoru]
const { chromium } = require('playwright');
const path = require('path');
const [eski, yeni, ekran] = process.argv.slice(2);
const EKRANLAR = ['dashboard', 'mutabakat', 'kisi', 'raporlar', 'import', 'ccb', 'banka', 'suistimal', 'avans', 'desmer', 'iptal', 'kasafark', 'veznedarlar', 'pos', 'kullanicilar', 'ayarlar'];
const PAROLA = 'Deneme12345';
const DOSYA_PAROLASI = process.env.VEZNE_DOSYA_PAROLASI;
const fs = require('fs');
const os = require('os');
let gecen = 0;
const kalan = [];
const kontrol = (ad, ok, ek) => { ok ? gecen++ : kalan.push(ad + (ek !== undefined ? ' → ' + JSON.stringify(ek) : '')); };

async function sayfa(c, dosya) {
  const p = await c.newPage();
  p.setDefaultTimeout(8000);
  p.hatalar = [];
  p.istekler = [];
  p.on('pageerror', (e) => p.hatalar.push(e.message));
  p.on('dialog', (d) => d.accept().catch(() => {}));
  await p.route(/^https?:/, (r) => { p.istekler.push(r.request().url()); return r.abort(); });
  await p.goto('file://' + path.resolve(dosya));
  await p.waitForFunction(() => [...document.querySelectorAll('.auth-form')].some((f) => f.offsetHeight) || !document.body.classList.contains('auth-locked'));
  return p;
}
const acik = (p) => p.waitForSelector('body:not(.auth-locked)').catch(async () => {
  throw new Error('panel açılmadı: ' + JSON.stringify(await p.evaluate(() => ['authInfo', 'dosyaError', 'authError', 'setupError', 'dosyaBtn', 'authLoginBtn', 'setupSubmitBtn'].map((x) => (document.getElementById(x) || {}).textContent))) + ' ' + p.hatalar.join('; '));
});
async function dosyaKilidi(p, parola = DOSYA_PAROLASI) {
  await p.fill('#dosyaPass', parola);
  await p.click('#dosyaBtn');
}
async function kur(p) {
  if (await p.locator('#dosyaForm').count()) await dosyaKilidi(p);
  await p.fill('#setupName', 'Deneme Yönetici');
  await p.fill('#setupUser', 'deneme');
  await p.fill('#setupPass', PAROLA);
  await p.fill('#setupPass2', PAROLA);
  await p.click('#setupSubmitBtn');
  await acik(p);
}
async function giris(p, ad = 'deneme', sifre = PAROLA) {
  await p.fill('#authUser', ad);
  await p.fill('#authPass', sifre);
  await p.click('#authLoginBtn');
}
async function ac(b, dosya, ayar = {}) {
  const p = await sayfa(await b.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Europe/Istanbul', locale: 'tr-TR', ...ayar }), dosya);
  await kur(p);
  return p;
}
// Bekleyen kayıtlar yazılana kadar bekler, sonra yeniler
async function yenile(p) {
  await p.waitForTimeout(700);
  await p.reload();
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
    s.istekler = p.istekler;
    await p.context().close();
    return s;
  };
  const [a, y] = await Promise.all([oku(eski), oku(yeni)]);
  const temiz = (d) => JSON.stringify(d).replace(/\d\d\.\d\d\.\d{4},? \d\d:\d\d(:\d\d)?/g, 'T');
  Object.keys(a).filter((k) => k !== 'istekler' && k !== 'suistimal').forEach((k) => kontrol('veri aynı: ' + k, temiz(a[k]) === temiz(y[k])));
  const kisiler = (s) => (s.suistimal.join(' ').match(/\b\d{5,6}\b/g) || []).sort().join();
  kontrol('suistimal listesi aynı kişiler', kisiler(a) === kisiler(y) && kisiler(a).length > 100);
  kontrol('yeni sürüm hatasız', y.hatalar.length === 0, y.hatalar);
  kontrol('internete hiç bağlanmaz', y.istekler.length === 0, y.istekler);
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
  await yenile(p);
  await acik(p);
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
  await yenile(p);
  await acik(p);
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
  kontrol('süre dolunca çıkış', await olunca(p, () => document.body.classList.contains('auth-locked') && /zaman aşımı/.test(document.getElementById('authInfo').textContent)));
  kontrol('görünüm hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function kullaniciEkle(p, ad, sifre, rol) {
  await git(p, 'kullanicilar');
  await p.click('#topAddVeznedarBtn');
  await p.fill('#umName', ad + ' Kişi'); await p.fill('#umUser', ad); await p.fill('#umPass', sifre); await p.fill('#umPass2', sifre);
  await p.selectOption('#umRole', rol);
  await p.click('#userSaveBtn');
  await olunca(p, () => !document.getElementById('userModal').classList.contains('open'));
}
async function cik(p) {
  await p.click('#logoutBtn');
  await olunca(p, () => document.getElementById('authLoginForm').style.display === 'flex');
}
async function salOkunur(b) {
  const p = await ac(b, yeni);
  await kullaniciEkle(p, 'izleyen', 'Izleyen12345', 'izleyici');
  await cik(p);
  await giris(p, 'izleyen', 'Izleyen12345');
  await acik(p);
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
  // Tarayıcı deposuyla oynayarak yönetici olunamaz
  await p.evaluate(() => {
    const s = JSON.parse(sessionStorage.veznepro_session);
    s.role = 'admin';
    sessionStorage.veznepro_session = JSON.stringify(s);
    const u = JSON.parse(localStorage.veznepro_users_v1);
    u.users.forEach((x) => { x.role = 'admin'; x.status = 'Aktif'; });
    localStorage.veznepro_users_v1 = JSON.stringify(u);
  });
  await yenile(p);
  await acik(p);
  const yonetici = () => p.isVisible('.nav-item[data-view="kullanicilar"]');
  kontrol('rol tarayıcı deposundan yükseltilemez', !(await yonetici()) && await p.isVisible('#readOnlyBadge'));
  await cik(p);
  await giris(p, 'izleyen', 'Izleyen12345');
  await acik(p);
  kontrol('yeniden girişte de yükseltilemez', !(await yonetici()));
  kontrol('açıkta rol ve ad durmaz', await p.evaluate(() => JSON.parse(localStorage.veznepro_users_v1).users.every((u) => !u.name && !u.role)));
  kontrol('salt okunur hatasız', p.hatalar.length === 0, p.hatalar);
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
  await yenile(p);
  await acik(p);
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

const gecici = (ad) => path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'vezne-')), ad);
const ccbSayisi = (p) => p.evaluate(() => document.getElementById('badgeCcb').textContent);
async function ccbAktar(p, n, usul) {
  const s = ['İşlem No;Tarih;Durum;Kullanıcı Kodu;Kullanıcı;Tahsilat Kaynağı;Ödeme Tipi;Başlangıç Bakiyesi;Adet;Tutar;Beklenen Kapanış;Kapanış Bakiyesi;Onay Bekleyen'];
  for (let i = 0; i < n; i++) {
    const g = new Date(Date.UTC(2026, 0, 2 + Math.floor((i * 350) / n))).toISOString().slice(0, 10).split('-').reverse().join('.');
    s.push([1e6 + i, g, 'Dengelenmiş', '990001', 'Deneme Veznedar', 'Perpa Nakit', 'Nakit', 0, 1, 100, 0, 0, 0].join(';'));
  }
  const f = gecici('ccb.csv');
  fs.writeFileSync(f, '\uFEFF' + s.join('\r\n'));
  await git(p, 'import');
  await p.setInputFiles('#fileCcb', f);
  await p.waitForSelector('#commitImportBtn');
  await p.evaluate((u) => {
    const r = document.querySelector(`input[name="impPolicy"][value="${u}"]`);
    r.checked = true;
    r.dispatchEvent(new Event('change', { bubbles: true }));
    const a = document.querySelector('#importStageBody input[type="checkbox"]');
    if (a && !a.checked) a.click();
  }, usul);
  await p.click('#commitImportBtn');
}

// Önceki sürümlerde yenileyince silinen satırlar kalmalı
async function buyukAktarim(b, usul, n, beklenen, ayar) {
  const p = await sayfa(await b.newContext({ viewport: { width: 1440, height: 900 } }), yeni);
  if (ayar === 'yedekdepo') { await p.addInitScript(() => { IDBFactory.prototype.open = () => { throw new Error('kapalı'); }; }); await p.reload(); }
  await kur(p);
  await ccbAktar(p, n, usul);
  await olunca(p, (x) => document.getElementById('badgeCcb').textContent === x, beklenen);
  const once = await ccbSayisi(p);
  await p.waitForTimeout(1500);
  await p.reload();
  await acik(p);
  kontrol(`${n} satır "${usul}" ${ayar || ''} yenilemede kalır`, once === beklenen && (await ccbSayisi(p)) === beklenen, [once, await ccbSayisi(p)]);
  if (ayar === 'yedekdepo') kontrol('IndexedDB yokken localStorage kasası şifreli', await p.evaluate(() => { const s = localStorage.getItem('veznepro_kasa_durum') || ''; return s.length > 1000 && !/cashiers|Müdürlüğü/.test(s); }));
  kontrol(`aktarım hatasız ${usul} ${ayar || ''}`, p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function kasaTemel(b) {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await sayfa(c, yeni);
  kontrol('ilk açılışta dosya parolası istenir', await p.isVisible('#dosyaForm') && !(await p.isVisible('#authSetupForm')));
  if (ekran) { await bekle(p, 400); await p.screenshot({ path: path.join(ekran, 'dosya_parolasi.png') }); }
  await dosyaKilidi(p, 'yanlis-parola-123');
  kontrol('yanlış dosya parolası reddedilir', await olunca(p, () => /hatalı/.test(document.getElementById('dosyaError').textContent)) && await p.evaluate(() => !window.VEZNE_SEED));
  await kur(p);
  await p.waitForTimeout(600);
  // Tarayıcıda ne duruyor?
  const depo = await p.evaluate(async () => {
    const db = await new Promise((t) => { const i = indexedDB.open('veznepro', 1); i.onsuccess = () => t(i.result); });
    const oku = (k) => new Promise((t) => { const i = db.transaction('kasa').objectStore('kasa').get(k); i.onsuccess = () => t(i.result); });
    const d = await oku('durum'), s = await oku('satirlar');
    const metin = (u) => new TextDecoder('latin1').decode(u);
    return { ls: JSON.stringify({ ...localStorage }), acik: /cashiers|date|name/.test(metin(d.veri) + metin(s.veri)), boy: [d.veri.length, s.veri.length] };
  });
  const adlar = await p.evaluate(() => window.VEZNE_SEED.cashiers.map((x) => x.name));
  kontrol('tarayıcı kaydı şifreli', !depo.acik && depo.boy[1] > 10000, depo.boy);
  kontrol('localStorage personel adı ve şifre özeti taşımaz', !adlar.some((a) => depo.ls.includes(a)) && !/hash|salt/.test(depo.ls) && /anahtar/.test(depo.ls), depo.ls.slice(0, 900));
  const kaynak = fs.readFileSync(yeni, 'utf8').toLocaleLowerCase('tr');
  kontrol('HTML dosyası personel adı taşımaz', !adlar.some((a) => kaynak.includes(a.toLocaleLowerCase('tr'))));

  // Çıkış → yalnızca kullanıcı şifresi
  await p.click('#logoutBtn');
  await olunca(p, () => document.getElementById('authLoginForm').style.display === 'flex');
  kontrol('ikinci girişte dosya parolası sorulmaz', await p.isVisible('#authLoginForm') && !(await p.isVisible('#dosyaForm')));
  kontrol('çıkışta anahtar silinir', await p.evaluate(() => sessionStorage.getItem('veznepro_anahtar') === null && !window.VEZNE_SEED));
  await giris(p, 'deneme', 'Yanlis12345');
  kontrol('yanlış şifre reddedilir', await olunca(p, () => /hatalı/.test(document.getElementById('authError').textContent)));
  await giris(p);
  await acik(p);
  kontrol('şifreyle açılınca veri gelir', (await ccbSayisi(p)) === '18718');
  await git(p, 'kullanicilar');
  const gunluk = await p.textContent('#auditTableBody');
  kontrol('işlem günlüğü kasada birikir', /İlk kurulum/.test(gunluk) && /Hatalı giriş denemesi/.test(gunluk) && /Çıkış/.test(gunluk));

  // Yeni kullanıcı kendi şifresiyle açar; pasife alınan giremez
  await kullaniciEkle(p, 'ikinci', 'Ikinci12345', 'izleyici');
  await cik(p);
  await giris(p, 'ikinci', 'Ikinci12345');
  await acik(p);
  kontrol('eklenen kullanıcı dosya parolası olmadan girer', (await ccbSayisi(p)) === '18718' && await p.isVisible('#readOnlyBadge'));
  await cik(p);
  await giris(p);
  await acik(p);
  await git(p, 'kullanicilar');
  await p.locator('[data-edit-user="ikinci"]').click();
  await p.selectOption('#umStatus', 'Pasif');
  await p.click('#userSaveBtn');
  await olunca(p, () => !document.getElementById('userModal').classList.contains('open'));
  await cik(p);
  await giris(p, 'ikinci', 'Ikinci12345');
  kontrol('pasif kullanıcı giremez', await olunca(p, () => /pasif/.test(document.getElementById('authError').textContent)) && await p.evaluate(() => document.body.classList.contains('auth-locked')));
  kontrol('kasa temel hatasız', p.hatalar.length === 0, p.hatalar);
  await c.close();
}

// v2.9'da yapılan değişiklikler yeni sürüme taşınır, eski kayıt ancak onayla silinir
async function eskidenGecis(b) {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Europe/Istanbul', locale: 'tr-TR' });
  const p = await sayfa(c, eski);
  await kur(p);
  await p.click('#themeSwitch');
  await p.click('#themeSwitch');
  const kod = await p.evaluate(() => {
    const s = JSON.parse(localStorage.veznepro_state_v24);
    const k = s.cashiers[3].code;
    s.kanbanStage[k] = 'resolved';
    s.settings.tolerance = 0.75;
    s.extraCcb = [{ no: 'X1', date: '2026-12-23', status: 'Açık', code: k, name: s.cashiers[3].name, source: 'Perpa Nakit', type: 'NAKİT TAHSİLAT', bas: 0, adet: 1, tutar: 5, bekKap: 0, kap: 0, fark: 0, onayB: 0 }];
    localStorage.veznepro_state_v24 = JSON.stringify(s);
    sessionStorage.clear();
    return k;
  });
  await p.goto('file://' + path.resolve(yeni));
  await dosyaKilidi(p);
  await p.waitForSelector('#authLoginForm', { state: 'visible' });
  await giris(p);
  await acik(p);
  kontrol('eski kayıttaki satır ve ayar taşındı', (await ccbSayisi(p)) === '18719');
  kontrol('eski kayıt onaysız silinmez', await p.evaluate(() => localStorage.getItem('veznepro_state_v24') !== null) && await p.isVisible('#kasaUyari'));
  if (ekran) await p.screenshot({ path: path.join(ekran, 'gecis.png') });
  await p.click('#kasaUyari button');
  kontrol('onayla şifresiz kayıt ve özet silinir', await p.evaluate(() => localStorage.getItem('veznepro_state_v24') === null && !/hash/.test(localStorage.getItem('veznepro_users_v1'))) && !(await p.isVisible('#kasaUyari')));
  await yenile(p);
  await acik(p);
  await git(p, 'ayarlar');
  kontrol('taşınan ayar kalıcı', (await p.inputValue('#setTolerance')) === '0.75' && (await ccbSayisi(p)) === '18719');
  kontrol('geçiş hatasız', p.hatalar.length === 0, p.hatalar);
  await c.close();
}

async function kayitGuvenligi(b) {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await sayfa(c, yeni);
  await kur(p);
  await p.waitForTimeout(600);
  // İkinci sekme: sessizce ezmek yerine uyarır
  const q = await sayfa(c, yeni);
  await giris(q);
  await acik(q);
  const tolerans = async (s, v) => { await git(s, 'ayarlar'); await s.fill('#setTolerance', v); await s.click('#saveSettingsBtn'); };
  await tolerans(q, '1.5');
  await q.waitForTimeout(600);
  await tolerans(p, '2.5');
  kontrol('ikinci sekme çakışması uyarı verir', await olunca(p, () => /başka bir sekmede/.test(document.getElementById('kasaUyari').textContent)));
  if (ekran) await p.screenshot({ path: path.join(ekran, 'cakisma.png') });
  await q.reload();
  await acik(q);
  await git(q, 'ayarlar');
  kontrol('çakışmada diğer sekmenin kaydı ezilmez', (await q.inputValue('#setTolerance')) === '1.5', await q.inputValue('#setTolerance'));
  await p.click('#kasaUyari button:last-child');
  kontrol('istenirse bu sekme kaydedilir', await olunca(p, () => !document.getElementById('kasaUyari').textContent));
  await p.reload();
  await acik(p);
  await git(p, 'ayarlar');
  kontrol('çakışma çözümü kalıcı', (await p.inputValue('#setTolerance')) === '2.5', await p.inputValue('#setTolerance'));
  await q.close();

  // Disk dolu: sessiz kalmaz, düzelince kaydeder
  await p.evaluate(() => { window.__put = IDBObjectStore.prototype.put; IDBObjectStore.prototype.put = function () { throw new DOMException('dolu', 'QuotaExceededError'); }; });
  await tolerans(p, '3.5');
  kontrol('kaydedilemeyen değişiklik uyarı verir', await olunca(p, () => /kaydedilemedi.*alanı dolu/.test(document.getElementById('kasaUyari').textContent)));
  await p.evaluate(() => { IDBObjectStore.prototype.put = window.__put; });
  await p.click('#kasaUyari button:last-child');
  kontrol('yeniden deneme kaydeder', await olunca(p, () => !document.getElementById('kasaUyari').textContent));
  await p.reload();
  await acik(p);
  await git(p, 'ayarlar');
  kontrol('yeniden denenen değişiklik kalıcı', (await p.inputValue('#setTolerance')) === '3.5');

  // Yedek: şifreli, başka tarayıcıda dosya parolasıyla açılır
  const indir = async (s, dugme) => { const [d] = await Promise.all([s.waitForEvent('download'), s.click(dugme)]); const f = gecici(d.suggestedFilename()); await d.saveAs(f); return f; };
  const yedek = await indir(p, '#backupJsonBtn');
  const metin = fs.readFileSync(yedek, 'utf8');
  kontrol('yedek şifreli', JSON.parse(metin).bicim === 'veznepro-yedek' && !/cashiers|tolerance/.test(metin));
  const r = await ac(b, yeni);
  await git(r, 'ayarlar');
  await r.setInputFiles('#restoreJsonInput', yedek);
  await r.waitForSelector('#kasaModal.open');
  await r.fill('#kasaParola', DOSYA_PAROLASI);
  await r.click('#kasaModalTamam');
  await olunca(r, () => !document.getElementById('kasaModal').classList.contains('open'));
  await git(r, 'ayarlar');
  kontrol('yedek başka tarayıcıda açılır', (await r.inputValue('#setTolerance')) === '3.5');
  // Eski sürümün açık JSON yedeği de açılmalı
  const acikYedek = gecici('eski.json');
  const o = await ac(b, eski);
  await git(o, 'ayarlar');
  const [ed] = await Promise.all([o.waitForEvent('download'), o.click('#backupJsonBtn')]);
  await ed.saveAs(acikYedek);
  await o.context().close();
  await r.setInputFiles('#restoreJsonInput', acikYedek);
  await olunca(r, () => /geri yüklendi/.test(document.getElementById('toastText').textContent));
  await yenile(r);
  await acik(r);
  await git(r, 'ayarlar');
  kontrol('eski açık yedek de geri yüklenir', (await r.inputValue('#setTolerance')) === '0.5' && (await ccbSayisi(r)) === '18718');

  // Dosya parolası değişimi: yeni dosya yeni parolayla açılır, eskisiyle açılmaz
  await r.click('#dosyaParolaBtn');
  await r.fill('#kasaParola', DOSYA_PAROLASI); await r.fill('#kasaYeni1', 'kısa'); await r.fill('#kasaYeni2', 'kısa');
  await r.click('#kasaModalTamam');
  kontrol('kısa dosya parolası reddedilir', await olunca(r, () => /en az 12/.test(document.getElementById('kasaModalHata').textContent)));
  await r.fill('#kasaYeni1', 'Yepyeni-Şifre-2027'); await r.fill('#kasaYeni2', 'Yepyeni-Şifre-2027');
  const yeniDosya = await indir(r, '#kasaModalTamam');
  const s = await sayfa(await b.newContext({ viewport: { width: 1440, height: 900 } }), yeniDosya);
  await dosyaKilidi(s);
  kontrol('yeni dosya eski parolayla açılmaz', await olunca(s, () => /hatalı/.test(document.getElementById('dosyaError').textContent)));
  await dosyaKilidi(s, 'Yepyeni-Şifre-2027');
  await s.waitForSelector('#authSetupForm', { state: 'visible' });
  await s.fill('#setupName', 'Deneme Yönetici'); await s.fill('#setupUser', 'deneme'); await s.fill('#setupPass', PAROLA); await s.fill('#setupPass2', PAROLA);
  await s.click('#setupSubmitBtn');
  await acik(s);
  kontrol('yeni dosya yeni parolayla eksiksiz açılır', (await ccbSayisi(s)) === '18718' && s.hatalar.length === 0, s.hatalar);
  kontrol('kayıt güvenliği hatasız', p.hatalar.length === 0 && r.hatalar.length === 0, [p.hatalar, r.hatalar]);
  await Promise.all([c.close(), r.context().close(), s.context().close()]);
}

// Dosyadaki ilk veriye dönüş, veri bellekte değilken dosya parolası ister
async function sifirlama(b) {
  const p = await ac(b, yeni);
  await yenile(p);
  await acik(p);
  await ccbAktar(p, 50, 'merge');
  await olunca(p, () => document.getElementById('badgeCcb').textContent === '18768');
  await git(p, 'ayarlar');
  await p.click('#resetSeedBtn');
  await p.waitForSelector('#kasaModal.open');
  await p.fill('#kasaParola', DOSYA_PAROLASI);
  await p.click('#kasaModalTamam');
  kontrol('sıfırlama ilk veriye döner', await olunca(p, () => document.getElementById('badgeCcb').textContent === '18718'));
  kontrol('sıfırlama hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

// Gömülü kitaplıkla, internetsiz: dışa aktar, sonra her biçimi içe aktar
async function excel(b) {
  const p = await ac(b, yeni);
  const surum = await p.evaluate(() => window.XLSX && window.XLSX.version);
  kontrol('Excel kitaplığı dosyanın içinde', !!surum, surum);
  await git(p, 'kpi');
  const [d] = await Promise.all([p.waitForEvent('download'), p.click('#kpiExcelBtn')]);
  const f = gecici('kpi.xlsx');
  await d.saveAs(f);
  const oku = await p.evaluate((x) => { const w = window.XLSX.read(x, { type: 'base64' }); return [w.SheetNames.length, window.XLSX.utils.sheet_to_json(w.Sheets[w.SheetNames[0]], { header: 1 }).length]; }, fs.readFileSync(f).toString('base64'));
  kontrol('dışa aktarılan Excel okunur', oku[0] === 4 && oku[1] === 132, oku);
  let toplam = 18718;
  for (const bicim of ['xlsx', 'xls', 'xlsb', 'csv']) {
    const veri = await p.evaluate((x) => {
      const s = [['Odeme Gırısı Kontrolu No', 'Tarih', 'Durum', 'Kullanıcı Kodu', 'Kullanıcı Adı Soyadı', 'Kaynak', 'Ödeme Tipi', 'Başlangıç Bakiyesi', 'Adet', 'Tutar', 'Beklenen Kapanış', 'Kapanış Bakiyesi', 'Onay Bekleyen']];
      for (let i = 0; i < 7; i++) s.push([x + i, x === 'csv' ? '15.12.2026' : 46371, 'Dengelenmiş', '990002', 'Şükrü Çığ', 'Perpa Nakit', 'Nakit', 0, 1, 1234.5, 0, 0, 0]);
      const w = window.XLSX.utils.book_new();
      window.XLSX.utils.book_append_sheet(w, window.XLSX.utils.aoa_to_sheet(s), 'CCB');
      return x === 'csv' ? window.XLSX.utils.sheet_to_csv(w.Sheets.CCB, { FS: ';' }) : window.XLSX.write(w, { bookType: x, type: 'base64' });
    }, bicim);
    const g = gecici('deneme.' + bicim);
    fs.writeFileSync(g, bicim === 'csv' ? '\uFEFF' + veri : Buffer.from(veri, 'base64'));
    await git(p, 'import');
    await p.setInputFiles('#fileCcb', g);
    await p.waitForSelector('#commitImportBtn');
    await p.evaluate(() => { const a = document.querySelector('#importStageBody input[type="checkbox"]'); if (a && !a.checked) a.click(); });
    await p.click('#commitImportBtn');
    toplam += 7;
    kontrol(`internetsiz içe aktarma: ${bicim}`, await olunca(p, (n) => document.getElementById('badgeCcb').textContent === String(n), toplam) && await p.evaluate(() => /7 yeni satır/.test(document.getElementById('toastText').textContent)), await p.textContent('#toastText'));
  }
  await git(p, 'veznedarlar');
  await p.fill('#vezSearch', '990002');
  kontrol('Türkçe karakter bozulmaz', /Şükrü Çığ/.test(await p.textContent('#view-veznedarlar tbody')));
  kontrol('Excel hatasız ve internetsiz', p.hatalar.length === 0 && p.istekler.length === 0, [p.hatalar, p.istekler]);
  await p.context().close();
}

// v3.3 değerlendirmesinde bulunan her sorun için bir kontrol
const csvYaz = (satirlar) => {
  const f = gecici('ccb.csv');
  fs.writeFileSync(f, '\uFEFF' + ['İşlem No;Tarih;Durum;Kullanıcı Kodu;Kullanıcı;Tahsilat Kaynağı;Ödeme Tipi;Başlangıç Bakiyesi;Adet;Tutar;Beklenen Kapanış;Kapanış Bakiyesi;Onay Bekleyen', ...satirlar].join('\r\n'));
  return f;
};
async function dosyaAktar(p, f) {
  await git(p, 'import');
  await p.setInputFiles('#fileCcb', f);
  await p.waitForSelector('#commitImportBtn');
  await p.evaluate(() => { const a = document.querySelector('#importStageBody input[type="checkbox"]'); if (a && !a.checked) a.click(); });
  await p.click('#commitImportBtn');
  await olunca(p, () => !document.getElementById('commitImportBtn'));
  return p.textContent('#toastText');
}
const gunluk = async (p) => { await git(p, 'kullanicilar'); return p.textContent('#auditTableBody'); };
const tarihSec = (p, d) => p.evaluate((x) => { const s = document.getElementById('globalDateSelect'); s.value = x; s.dispatchEvent(new Event('change', { bubbles: true })); }, d);

async function kurguAktarim(b) {
  const p = await ac(b, yeni);
  const satir = (no, tarih, tutar) => `${no};${tarih};Dengelenmiş;990001;Deneme Veznedar;Perpa Nakit;Nakit;0;1;${tutar};0;0;0`;
  const f = csvYaz([satir('T1', '15.12.2026', 1000), satir('T2', '15.12.2026', 1000), satir('T3', '16.12.2026', 1000), ';;;;;;;;;500;;;']);
  const ilk = await dosyaAktar(p, f);
  kontrol('atlanan satır bildirilir', /3 yeni satır/.test(ilk) && /1 satır tarihsiz/.test(ilk) && (await ccbSayisi(p)) === '18721', ilk);
  const tekrar = await dosyaAktar(p, f);
  kontrol('aynı dosya ikinci kez toplamı şişirmez', (await ccbSayisi(p)) === '18721' && /3 satır zaten kayıtlı/.test(tekrar), tekrar);
  const degisen = await dosyaAktar(p, csvYaz([satir('T1', '15.12.2026', 1500), satir('T9', '05.01.2027', 1000000)]));
  kontrol('değişen satır güncellenir', (await ccbSayisi(p)) === '18722' && /1 yeni satır, 1 güncellenen/.test(degisen), degisen);
  // Yıl ayrımı
  await git(p, 'raporlar');
  await p.click('[data-rapor-tab="chart"]');
  const ocak = () => p.evaluate(() => [document.querySelector('#monthlyChartTableBody tr td').textContent, document.querySelector('#monthlyChartTableBody tr td:nth-child(2)').textContent]);
  const y = async (v) => { await p.evaluate((x) => { const s = document.querySelector('#raporPanelChart select[data-rapor-yil]'); s.value = x; s.dispatchEvent(new Event('change', { bubbles: true })); }, v); return ocak(); };
  const o26 = await y('2026'), o27 = await y('2027');
  kontrol('2027 verisi 2026 ayına karışmaz', o26[0] === 'Ocak 2026' && /28\.680\.153,94/.test(o26[1]) && o27[0] === 'Ocak 2027' && /1\.000\.000,00/.test(o27[1]), [o26, o27]);
  // Aktarımı geri alma
  await dosyaAktar(p, csvYaz([satir('T10', '06.01.2027', 5)]));
  await p.click('#toastUndoBtn');
  kontrol('aktarım geri alınır', (await ccbSayisi(p)) === '18722');
  const g = await gunluk(p);
  kontrol('aktarım günlüğe düşer', /Veri aktarımı/.test(g) && /Aktarım geri alındı/.test(g));
  kontrol('kurgu aktarım hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function kurguKayit(b) {
  const p = await ac(b, yeni);
  // "30.000" otuz bindir
  await git(p, 'mutabakat');
  await p.click('#topAddVeznedarBtn');
  const kod = await p.inputValue('#emCashier');
  await p.fill('#emNakit', '30.000');
  kontrol('yazılan tutar okunuşuyla gösterilir', (await p.textContent('#emNakitOku')) === '= ₺30.000,00', await p.textContent('#emNakitOku'));
  const okunus = {};
  for (const [v, b2] of [['1.234.567', '₺1.234.567,00'], ['1.234,56', '₺1.234,56'], ['1842.5', '₺1.842,50'], ['0.5', '₺0,50'], ['12,5', '₺12,50'], ['1,234.56', '₺1.234,56']]) { await p.fill('#emNakit', v); okunus[v] = [(await p.textContent('#emNakitOku')).slice(2), b2]; }
  kontrol('tutar biçimleri doğru okunur', Object.values(okunus).every(([x, y]) => x === y), okunus);
  // Hareketsiz bir geçmiş güne giriş, o günü ve öncesini bozmaz
  await p.selectOption('#emCashier', kod);
  await p.fill('#emDate', '2026-06-13');
  await p.fill('#emNakit', '30.000');
  await p.click('#entryForm button[type="submit"]');
  const durum = async (k) => p.evaluate((x) => { const r = [...document.querySelectorAll('#mutTableBody tr')].find((e) => e.dataset.openKisi === x); return r ? r.innerText.replace(/\s+/g, ' ') : ''; }, k);
  const d1 = await durum(kod);
  kontrol('geçmişe elle giriş sahte fark üretmez', /₺30\.000,00/.test(d1) && !/Devir Farkı|Kapanış Hatalı|Sayım Hatalı/.test(d1), d1);
  await git(p, 'mutabakat');
  await p.click('#topAddVeznedarBtn');
  await p.selectOption('#emCashier', kod);
  await p.fill('#emDate', '2026-06-13');
  await p.fill('#emNakit', '500');
  await p.click('#entryForm button[type="submit"]');
  const d2 = await durum(kod);
  kontrol('aynı güne ikinci giriş de uyumlu', /₺30\.500,00/.test(d2) && !/Devir Farkı|Kapanış Hatalı|Sayım Hatalı/.test(d2), d2);

  // Silme geri alınır, tutanak numarası tekrar etmez
  await git(p, 'kasafark');
  await tarihSec(p, '2026-12-23');
  const yeniNo = async () => { await p.click('#topAddVeznedarBtn'); const n = await p.inputValue('#tmNo'); await p.keyboard.press('Escape'); return n; };
  const n1 = await yeniNo();
  const satirSay = () => p.locator('#view-kasafark [data-del-tut]').count();
  const once = await satirSay();
  await p.locator('#view-kasafark [data-del-tut]').last().click();
  kontrol('silinince numara tekrar etmez', (await yeniNo()) === n1 && n1 === 'TTN-2026-1242', [n1, await yeniNo()]);
  await p.click('#toastUndoBtn');
  kontrol('silinen tutanak geri alınır', (await satirSay()) === once);
  for (const [v, sec] of [['avans', '[data-del-avans]'], ['pos', '[data-del-pos]'], ['desmer', '[data-del-desmer]']]) {
    await git(p, v);
    const n = await p.locator(`#view-${v} ${sec}`).count();
    await p.locator(`#view-${v} ${sec}`).first().click();
    const s = await p.locator(`#view-${v} ${sec}`).count();
    await p.click('#toastUndoBtn');
    kontrol('silme geri alınır: ' + v, s === n - 1 && (await p.locator(`#view-${v} ${sec}`).count()) === n, [n, s]);
  }
  const g = await gunluk(p);
  kontrol('kayıt değişiklikleri günlüğe düşer', ['Elle hareket girildi', 'Tutanak silindi', 'Tutanak geri alındı', 'Kasa avansı silindi', 'POS terminali silindi', 'Desmer kaydı silindi'].every((x) => g.includes(x)));
  // Uyarı alt sınırı
  await git(p, 'ayarlar');
  const kgk = async () => { await git(p, 'mutabakat'); await p.click('[data-mut-tab="all"]'); return +(await p.textContent('[data-mut-filter="kgk"] .cnt')); };
  const k0 = await kgk();
  await git(p, 'ayarlar');
  await p.fill('#setKgkMin', '100');
  await p.click('#saveSettingsBtn');
  const k1 = await kgk();
  kontrol('uyarı alt sınırı çalışır, varsayılan eskisiyle aynı', k0 === 72 && k1 === 10, [k0, k1]);
  kontrol('kurgu kayıt hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function kurguPano(b) {
  const p = await ac(b, yeni);
  await git(p, 'mutabakat');
  await p.click('[data-mut-tab="board"]');
  await tarihSec(p, '2026-12-21');
  const kart = (l) => p.evaluate((x) => { const k = [...document.querySelectorAll(`.k-card[data-lane-id="${x}"]`)]; return k.map((e) => e.dataset.cardCode); }, l);
  // 21'inde ve 22'sinde de farkı olan iki kişi bul
  const g21 = await kart('pending');
  await tarihSec(p, '2026-12-22');
  await p.locator('#panoTumuBtn').click();
  const g22 = await kart('pending');
  await tarihSec(p, '2026-12-21');
  const ortak = g21.filter((k) => g22.includes(k)).slice(0, 2);
  const ilerlet = async (k, n) => { for (let i = 0; i < n; i++) { await p.locator(`.k-card[data-card-code="${k}"] .k-ileri`).click(); await bekle(p, 60); } };
  await ilerlet(ortak[0], 1); // araştırılıyor
  await ilerlet(ortak[1], 3); // kapandı
  await tarihSec(p, '2026-12-22');
  const s = await seritler(p);
  kontrol('kapanmayan aşama ertesi güne taşınır', s[ortak[0]] === 'investigating', s[ortak[0]]);
  kontrol('kapanan kart ertesi günün farkını gizlemez', s[ortak[1]] === 'pending', s[ortak[1]]);
  const [tab, gorunen] = [+(await p.textContent('#tabCntBoard')), await p.locator('.k-card').count()];
  kontrol('panoda bütün kartlara ulaşılır', gorunen === tab, [tab, gorunen]);
  await p.click('#panoTumuBtn');
  kontrol('öncelikli görünüm kısa', (await p.locator('.k-card').count()) < 25);
  kontrol('kurgu pano hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

async function duzen(b) {
  const p = await ac(b, yeni);
  // Tek ekle düğmesi ve görünür işlem düğmeleri
  await p.setViewportSize({ width: 1366, height: 768 });
  const gizli = [];
  for (const [v, s] of [['mutabakat', '#mutTableBody td:nth-child(10) .status-pill'], ['avans', '[data-del-avans]'], ['desmer', '[data-edit-desmer]'], ['iptal', '[data-del-tut]'], ['kasafark', '[data-del-tut]'], ['veznedarlar', '[data-del-vez]'], ['pos', '[data-del-pos]']]) {
    await git(p, v);
    const g = await p.locator(`#view-${v} ${s}`).first().evaluate((e) => { const r = e.getBoundingClientRect(), k = e.closest('.table-scroll').getBoundingClientRect(); return r.right <= k.right + 1 && r.left >= k.left && r.width > 0; });
    const ekle = await p.evaluate((x) => [...document.querySelectorAll(`#view-${x} .btn, #topAddVeznedarBtn`)].filter((e) => e.offsetHeight && /Ekle$|^\+ Manuel|Manuel Kayıt/.test(e.textContent.trim()) && !/Mail/.test(e.textContent)).length, v);
    if (!g || ekle > 1) gizli.push([v, g, ekle]);
  }
  kontrol('1366 pikselde işlem düğmeleri görünür, tek "Ekle" var', gizli.length === 0, gizli);
  await p.context().close();
}

async function guvenlikVeKullanim(b) {
  const p = await ac(b, yeni);
  // Zararlı içerikli yedek: betik çalışmaz, bağlantı javascript: olamaz
  await git(p, 'ayarlar');
  const zararli = gecici('zararli.json');
  const o = await ac(b, eski);
  await git(o, 'ayarlar');
  const [d] = await Promise.all([o.waitForEvent('download'), o.click('#backupJsonBtn')]);
  await d.saveAs(zararli);
  await o.context().close();
  const y = JSON.parse(fs.readFileSync(zararli, 'utf8'));
  const kotu = '"><img src=x onerror="window.__kotu=1"><script>window.__kotu=2</scr' + 'ipt>';
  y.tutanaklar[0].fileDataUrl = 'data:image/png;base64,AAAA' + kotu;
  y.tutanaklar[1].fileLink = 'javascript:window.__kotu=3';
  y.tutanaklar[1].fileDataUrl = '';
  y.cashiers[0].name = kotu;
  y.advances[0].docLink = 'javascript:window.__kotu=4';
  y.advances[0].name = kotu;
  fs.writeFileSync(zararli, JSON.stringify(y));
  await p.setInputFiles('#restoreJsonInput', zararli);
  await olunca(p, () => /geri yüklendi/.test(document.getElementById('toastText').textContent));
  for (const v of [...EKRANLAR, 'kpi']) await git(p, v);
  const baglanti = [];
  await git(p, 'iptal');
  for (const i of [0, 1]) {
    await p.locator('#view-iptal [data-prev-tut]').nth(i * 2).click();
    baglanti.push(await p.evaluate(() => { const a = document.getElementById('tutOpenExtLink'); return a.style.display === 'none' ? '' : a.getAttribute('href'); }));
    await p.keyboard.press('Escape');
  }
  await git(p, 'avans');
  const j = await p.evaluate(() => [...document.querySelectorAll('a[href]')].filter((a) => /^\s*javascript:/i.test(a.getAttribute('href'))).length);
  await bekle(p, 200);
  kontrol('zararlı yedek betik çalıştıramaz', (await p.evaluate(() => window.__kotu)) === undefined && j === 0 && !baglanti.some((x) => /^javascript/i.test(x)), [baglanti, j]);
  // İçerik politikası: sonradan eklenen betik ve ağ isteği engellenir
  const csp = await p.evaluate(async () => {
    const s = document.createElement('script');
    s.textContent = 'window.__ek=1';
    document.head.appendChild(s);
    let ag = 'gitti';
    try { await fetch('https://example.com/'); } catch (_) { ag = 'engellendi'; }
    return [window.__ek, ag];
  });
  kontrol('sonradan eklenen betik ve ağ isteği engellenir', csp[0] === undefined && csp[1] === 'engellendi', csp);

  // Klavye: satır Enter ile açılır, pencere odağı içeride tutar ve geri verir
  await git(p, 'mutabakat');
  await p.click('[data-mut-tab="all"]');
  await p.focus('#topAddVeznedarBtn');
  await p.keyboard.press('Enter');
  await olunca(p, () => document.getElementById('entryModal').contains(document.activeElement));
  for (let i = 0; i < 25; i++) await p.keyboard.press('Tab');
  kontrol('odak pencerede kalır', await p.evaluate(() => document.getElementById('entryModal').contains(document.activeElement)));
  await p.keyboard.press('Escape');
  kontrol('odak açan düğmeye döner', await p.evaluate(() => document.activeElement.id === 'topAddVeznedarBtn'));
  await p.locator('#mutTableBody tr').nth(2).focus();
  await p.keyboard.press('Enter');
  kontrol('satır Enter ile açılır', (await p.evaluate(() => location.hash)) === '#kisi');
  kontrol('güvenlik ve kullanım hatasız', p.hatalar.length === 0, p.hatalar);
  await p.context().close();
}

(async () => {
  if (!DOSYA_PAROLASI) { console.log('VEZNE_DOSYA_PAROLASI gerekli'); process.exit(2); }
  const b = await chromium.launch();
  const isler = {
    veriEsitligi, genelBakis, kpi, pano, gorunumVeOturum, salOkunur, telefon, kasaTemel, eskidenGecis, kayitGuvenligi, sifirlama, excel,
    kurguAktarim, kurguKayit, kurguPano, guvenlikVeKullanim, duzen,
    uzerineYaz: (x) => buyukAktarim(x, 'replace', 6000, '6000'),
    ekle: (x) => buyukAktarim(x, 'merge', 30000, '48718'),
    yedekDepo: (x) => buyukAktarim(x, 'replace', 6000, '6000', 'yedekdepo')
  };
  const secili = process.env.TEST ? process.env.TEST.split(',') : Object.keys(isler);
  await Promise.all(Object.entries(isler).filter(([ad]) => secili.includes(ad)).map(([ad, f]) => f(b).catch((e) => kalan.push(`${ad} çöktü: ${e.message.split('\n').slice(0, 3).join(' ')}`))));
  await b.close();
  kalan.forEach((k) => console.log('✗', k));
  console.log(`${gecen} geçti, ${kalan.length} kaldı`);
  process.exit(kalan.length ? 1 : 0);
})();
