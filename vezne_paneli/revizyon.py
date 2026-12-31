"""v3.3 revizyonu: değerlendirmede bulunan kurgu, güvenlik ve kullanım sorunları."""
import base64
import hashlib
import re

from yama import YamaHatasi, arasi, tek

# Süzgeç ve arama kutularının ekran okuyucu adları
ALAN_ADLARI = {
    "mutSearchInput": "Veznedar ara", "mutMuhimFilter": "İşletme süzgeci", "kisiCashierSelect": "Veznedar seç",
    "ccbSearch": "CC&amp;B kaydı ara", "ccbTypeFilter": "Ödeme tipi süzgeci", "ccbDateFilter": "Tarih süzgeci",
    "bankaSearch": "Banka sayımı ara", "bankaDateFilter": "Tarih süzgeci", "vezSearch": "Veznedar ara",
    "vezMuhimFilter": "İşletme süzgeci", "vezStatusFilter": "Durum süzgeci", "raporMonthSelect": "Rapor ayı",
    "monthlyChartMuhimFilter": "İşletme süzgeci", "posSearch": "Terminal ara", "posMuhimFilter": "İşletme süzgeci",
    "posStatusFilter": "Durum süzgeci", "fraudAttFilter": "Görev durumu süzgeci", "avansSearch": "Avans ara",
    "avansMuhimFilter": "İşletme süzgeci", "avansStatusFilter": "Durum süzgeci", "desmerSearchInput": "Desmer kaydı ara",
    "desmerMissedMuhimFilter": "İşletme süzgeci", "iptalSearch": "İptal talebi ara", "iptalMuhimFilter": "İşletme süzgeci",
    "iptalStatusFilter": "Durum süzgeci", "iptalPersonSelect": "Veznedar seç", "kfSearch": "Kasa farkı ara",
    "kfTypeFilter": "Fark türü süzgeci", "kfMuhimFilter": "İşletme süzgeci", "kfStatusFilter": "Durum süzgeci",
    "kfPersonSelect": "Veznedar seç", "globalSearchInput": "Veznedar veya işletme ara",
}

SILINEN = (  # özellik, state alanı, değişken, sonraki blok
    ("del-adj", "adjustments", "delAdj", "      if (e.target.id === 'cancelImportBtn')"),
    ("del-avans", "advances", "delAv", "      const editDm = "),
    ("del-desmer", "desmerLogs", "delDm", "      const prevTut = "),
    ("del-pos", "posTerminals", "delPos", "      const delTut = "),
    ("del-tut", "tutanaklar", "delTut", "      const editUsr = "),
)

GUNLUK = (  # var olan bildirim satırı, işlem adı, ayrıntı
    ("      showToast(`${obj.name} kasa avansı güncellendi.`);", "Kasa avansı güncellendi", "${obj.name} ${fmtTL(obj.amount)} · ${obj.status}"),
    ("      showToast(`${obj.name} için ${fmtTL(obj.amount)} kasa avansı eklendi.`);", "Kasa avansı eklendi", "${obj.name} ${fmtTL(obj.amount)}"),
    ("    showToast(`${shortMuhim(obj.muhim)} (${fmtDateTr(obj.date)}) — Desmer gidilmeyen gün kaydedildi.`);", "Desmer kaydı", "${shortMuhim(obj.muhim)} ${fmtDateTr(obj.date)} · ${obj.reason}"),
    ("      showToast(`Terminal ${obj.terminalNo} güncellendi.`);", "POS terminali güncellendi", "${obj.terminalNo} · ${obj.status}"),
    ("      showToast(`Yeni POS eklendi: ${obj.terminalNo} (${shortMuhim(obj.muhim)})`);", "POS terminali eklendi", "${obj.terminalNo} ${shortMuhim(obj.muhim)}"),
    ("      showToast(`${obj.no} tutanak kaydı güncellendi.`);", "Tutanak güncellendi", "${obj.no} ${obj.name} ${fmtTL(obj.amount)} · ${obj.status}"),
    ("      showToast(`${obj.no} (${obj.type}) kaydedildi.`);", "Tutanak eklendi", "${obj.no} ${obj.type} · ${obj.name} ${fmtTL(obj.amount)}"),
    ("      showToast(`${name} bilgileri güncellendi.`);", "Veznedar güncellendi", "${name} (${code}) · ${status}"),
    ("      showToast(`Yeni veznedar eklendi: ${name} (${code})`);", "Veznedar eklendi", "${name} (${code})"),
    ("    showToast(`${c.name} için ${fmtTL(amount)} düzeltme kaydı eklendi.`);", "Düzeltme kaydı eklendi", "${c.name} ${fmtTL(amount)} · ${fmtDateTr(date)} · ${note}"),
    ("          showToast(`${c.name} durumu güncellendi → ${c.attendance}`);", "Görev durumu değişti", "${c.name} → ${c.attendance}"),
    ("    showToast(`${c.name} için ${fmtDateTr(date)} tarihli hareket işlendi.`);", "Elle hareket girildi", "${c.name} ${fmtDateTr(date)} · nakit ${fmtTL(nakit)}, banka ${fmtTL(banka)}, kredi kartı ${fmtTL(kk)}"),
    ("      showToast(`${fileName}.xlsx indirildi.`);", "Excel indirildi", "${fileName}"),
)

KGK_ALANI = """                  <input class="input num" id="setHighLimit" type="number" step="100" />
                </div>
                <div class="form-group">
                  <label for="setKgkMin">“Kasa Gönderilmedi” Alt Sınırı (₺)</label>
                  <input class="input num" id="setKgkMin" type="number" step="1" min="0" />
                  <span class="alan-ipucu" id="kgkIpucu"></span>
                </div>"""


def guvenlik(h):
    # Rol tarayıcı deposundan değil, şifreli kasadan okunur
    h = tek(h, "      if (!s || !s.username || !s.role) return null;", "      if (!s || !s.username) return null;", "oturum okuma")
    h = tek(h, "      username: user.username,\n      role: user.role,\n      name: user.name,\n      loginAt: now,", "      username: user.username,\n      loginAt: now,", "oturum yazma")
    h = tek(h, "  function currentUser() {\n    return getSession();\n  }", "  function currentUser() {\n    const s = getSession();\n    return s && kasa.oturum ? { username: s.username, name: kasa.oturum.name, role: kasa.oturum.role } : null;\n  }", "geçerli kullanıcı")
    h = tek(h, "    const s = getSession();\n    if (!s) return false;\n    const perms = ROLE_PERMS[s.role] || [];", "    const s = currentUser();\n    if (!s) return false;\n    const perms = ROLE_PERMS[s.role] || [];", "yetki")
    h = tek(h, "      me.name = name;\n      me.role = role;\n      try { sessionStorage.setItem(SESSION_KEY, JSON.stringify(me)); } catch (_) {}\n", "", "kendi rolünü güncelleme")
    # Ekler ve bağlantılar
    for fn, alan, ad in (("openTutanakPreview", "t.fileDataUrl", "t"), ("openMailPreview", "rec.mailPdfDataUrl", "rec")):
        i = h.index(f"  function {fn}(")
        j = h.index("\n  }\n", i)
        g = tek(h[i:j].replace(alan, "ek"), f"    if (!{ad}) return;\n", f"    if (!{ad}) return;\n    const ek = ekGuvenli({alan});\n", fn)
        h = h[:i] + g + h[j:]
    h = tek(h, 'href="${esc(normalizeFileUrl(a.docLink))}"', 'href="${esc(normalizeFileUrl(a.docLink) || \'#\')}"', "avans bağlantısı")
    h = tek(h, "      extA.href = normalizeFileUrl(t.fileLink);\n      extA.style.display = 'inline-flex';", "      extA.href = normalizeFileUrl(t.fileLink);\n      extA.style.display = extA.getAttribute('href') ? 'inline-flex' : 'none';", "tutanak bağlantısı")
    h = tek(h, "      extA.removeAttribute('download');\n      extA.style.display = 'inline-flex';", "      extA.removeAttribute('download');\n      extA.style.display = extA.getAttribute('href') ? 'inline-flex' : 'none';", "mail bağlantısı")
    h = h.replace("if (f.size <= 1500000) {", "if (f.size <= 5 * 1048576) {")
    return h.replace("(>1.5 MB · link olarak saklanır)", "(5 MB üstü: yalnızca adı saklanır, dosyayı ayrıca arşivleyin)")


def kayitlar(h):
    """Silmeler geri alınabilir, her değişiklik işlem günlüğüne düşer."""
    for ozellik, alan, d, son in SILINEN:
        bas = f"      const {d} = e.target.closest('[data-{ozellik}]');"
        h = arasi(h, bas, son, f"{bas}\n      if ({d}) {{\n        if (requirePerm('edit', 'Kayıt Silme')) kayitSil('{alan}', {d}.getAttribute('data-{ozellik}'));\n        return;\n      }}\n", ozellik)
    h = tek(h, "        const backup = Object.assign({}, c);\n        state.cashiers = ", "        if (!veznedarSilinsinMi(c)) return;\n        const backup = c;\n        logAudit('Veznedar silindi', `${c.name} (${c.code})`);\n        state.cashiers = ", "veznedar silme")
    h = tek(h, "          state.cashiers.push(backup);\n          saveState();", "          state.cashiers.push(backup);\n          logAudit('Veznedar geri alındı', `${backup.name} (${backup.code})`);\n          saveState();", "veznedar geri alma")
    for eski, islem, ayrinti in GUNLUK:
        bosluk = re.match(r" *", eski).group(0)
        h = tek(h, eski, f"{bosluk}logAudit('{islem}', `{ayrinti}`);\n{eski}", islem)
    h = tek(h, "      if (idx >= 0) state.tutanaklar[idx] = obj;", "      if (idx >= 0) state.tutanaklar = state.tutanaklar.map((x, n) => (n === idx ? obj : x));", "tutanak güncelleme")
    link = "    const linkVal = document.getElementById('tmFileLink').value.trim();\n"
    h = tek(h, link, link + "    const ayniNo = document.getElementById('tmNo').value.trim();\n    if ((state.tutanaklar || []).some((x) => x.no === ayniNo && x.id !== editId)) {\n      showToast(`${ayniNo} numaralı tutanak zaten kayıtlı!`);\n      return;\n    }\n", "tutanak no tekrarı")
    h = tek(h, "`TTN-2026-${1242 + (state.tutanaklar || []).length}`", "yeniTutanakNo(state.meta.mutabakatDate)", "tutanak no")
    return tek(h, "    const ledger = computeCashierLedger(c.code);\n    const prevBal = ledger ? ledger.currentBalance : Number(c.devir) || 0;", "    const prevBal = elleAcilis(c, date);", "elle açılış")


def aktarim(h):
    h = tek(h, "    const st = ui.stagedImport;\n    if (!st) return;\n\n    const nowStr", "    const st = ui.stagedImport;\n    if (!st) return;\n    const geri = aktarimOncesi();\n    let atlanan = 0;\n\n    const nowStr", "aktarım başı")
    h, n = re.subn(r"if \(!date \|\| \(!code && !name\)\) return;", "if (!date || (!code && !name)) { atlanan++; return; }", h)
    if n != 2:
        raise YamaHatasi(f"[atlanan satır] {n} kez bulundu.")
    h = tek(h, "          no: m.no >= 0 ? String(r[m.no] || '').trim() : ('CCB-' + Math.floor(100000 + Math.random() * 899999)),", "          no: (m.no >= 0 && String(r[m.no] || '').trim()) || ('CCB-' + Math.floor(100000 + Math.random() * 899999)),", "boş işlem no")
    for alan, bayrak, kimlik, icerik, ad in (("ccb", "seedReplacedCcb", "ccbKimlik", "ccbIcerik", "CC&B"), ("banka", "seedReplacedBanka", "bankaKimlik", "null", "Banka Sayım")):
        h = tek(h, f"      if (st.importPolicy === 'replace') {{ state.{alan} = added; state.{bayrak} = true; }}\n      else state.{alan} = state.{alan}.concat(added);",
                f"      const uzerine = st.importPolicy === 'replace';\n      const sonuc = uzerine ? {{ uzerine, eklenen: added.length }} : kayitlariBirlestir(state.{alan}, added, {kimlik}, {icerik});\n      state.{alan} = uzerine ? added : sonuc.liste;\n      if (uzerine) state.{bayrak} = true;", ad + " birleştirme")
        i = h.index(f"kind: '{ad}', rows: added.length, amount: sumAmt }});")
        j = h.index("      showToast(`${added.length}", i)
        h = h[:j] + f"      aktarimBitti(st.fileName, '{ad}', sonuc, atlanan, geri);" + h[h.index("\n", j):]
    h = tek(h, "      showToast(`Aktarım tamamlandı: ${parsedCcb.length} CC&B ve ${parsedBank.length} Banka Sayım satırı yüklendi!`);", "      aktarimBitti(st.fileName, 'Çalışma Kitabı', { uzerine: true, eklenen: parsedCcb.length + parsedBank.length }, 0, geri);", "çalışma kitabı sonucu")
    # Varsayılan 15 gündü ve yıllık kaydın yerine geçiyordu
    h = tek(h, "      dayWindow: '15',", "      dayWindow: 'all',", "çalışma kitabı dönemi")
    h = tek(h, "Son 15 İş Günü (Önerilen · Çok Hızlı)", "Son 15 İş Günü (öncesi silinir)", "15 gün")
    h = tek(h, "Tüm Tarihler (Tam Arşiv)", "Tüm Tarihler (Önerilen)", "tüm tarihler")
    return tek(h, "        if (e.target.files[0]) handleFileSelected(e.target.files[0], kind);\n      });", "        const f = e.target.files[0];\n        e.target.value = ''; // aynı dosya yeniden seçilebilsin\n        if (f) handleFileSelected(f, kind);\n      });", "dosya seçimi")


def raporlar(h):
    h = tek(h, "      if (!r.date || r.date.length < 7) continue;\n      const mIdx", "      if (!r.date || r.date.length < 7 || r.date.slice(0, 4) !== yil) continue;\n      const mIdx", "yıl süzgeci")
    h = tek(h, "  function computeMonthlyBranchPivot() {\n", "  function computeMonthlyBranchPivot() {\n    const yil = raporYili();\n", "yıl")
    h = tek(h, "  function renderMuhimRaporView() {\n", "  function renderMuhimRaporView() {\n    raporYiliYaz();\n", "yıl yazımı")
    h = tek(h, "${TR_MONTHS_LONG[i]} 2026${ui.monthlyChartMuhim", "${TR_MONTHS_LONG[i]} ${raporYili()}${ui.monthlyChartMuhim", "grafik ipucu yılı")
    h = tek(h, "<td><strong>${TR_MONTHS_LONG[i]} 2026</strong></td>", "<td><strong>${TR_MONTHS_LONG[i]} ${raporYili()}</strong></td>", "grafik tablo yılı")
    h = tek(h, "<td>2026 Toplam</td>", "<td>${raporYili()} Toplam</td>", "grafik toplam yılı")
    h = tek(h, "`Isletme_Bazli_Aylik_Rapor_2026`", "`Isletme_Bazli_Aylik_Rapor_${raporYili()}`", "rapor dosya adı")
    kutu = '<select class="select rapor-yil" data-rapor-yil aria-label="Rapor yılı"></select>'
    h = tek(h, 'type="button">2026 Tümü (Oca–Ara)</button>', 'type="button">Tüm Yıl</button>', "tüm yıl")
    h = tek(h, '<div id="raporPanelPivot" style="display:none;">\n            <div class="toolbar">\n', '<div id="raporPanelPivot" style="display:none;">\n            <div class="toolbar">\n              ' + kutu + "\n", "özet yılı")
    h = tek(h, '<select class="select" id="monthlyChartMuhimFilter"', kutu + '\n                  <select class="select" id="monthlyChartMuhimFilter"', "grafik yılı")
    h = tek(h, "Aylık Dağılım (2026)", "Aylık Dağılım (<span data-rapor-yil>2026</span>)", "özet başlığı")
    h = tek(h, '<h3 class="card-title">2026 Aylar Arası', '<h3 class="card-title"><span data-rapor-yil>2026</span> Aylar Arası', "grafik başlığı")
    h = tek(h, "<th>Ay (2026)</th>", "<th>Ay</th>", "ay başlığı")
    h = tek(h, "<span>2026 Nakit</span>", '<span id="goalYil">2026 Nakit</span>', "yıllık nakit")
    h = tek(h, "    const periodNakit = series.reduce((s, d) => s + d.nakit, 0);", "    const buYil = recon.date.slice(0, 4);\n    document.getElementById('goalYil').textContent = `${buYil} Nakit`;\n    const periodNakit = series.reduce((s, d) => s + (d.date.startsWith(buYil) ? d.nakit : 0), 0);", "yıllık nakit hesabı")
    return h.replace("|| '2026-12-23'", "|| bugunIso()").replace("|| '2026-12-09'", "|| bugunIso()")


def ekranlar(h):
    # Pano
    h = tek(h, "    const boardItems = recon.rows.filter((r) =>\n      r.overall !== 'ok' || state.kanbanStage[r.code] || r.highCash\n    ).slice(0, 18);\n", "    const asama = panoAsamalari(recon.date);\n    const boardItems = panoKartlari(recon, asama);\n", "pano kartları")
    h = tek(h, "      let lane = state.kanbanStage[r.code];\n", "      let lane = asama(r);\n", "pano aşaması")
    h = tek(h, "Kartları kolonlar arasında sürükleyip bırakarak fark inceleme sürecini yönetin (geri alma destekli).</p>", 'Kartı sürükleyin ya da → ile ilerletin. Kapanmayan aşama ertesi güne taşınır.</p>\n              <div id="panoSayi"></div>', "pano açıklaması")
    h = tek(h, "    const anomalyCount = recon.rows.filter((r) => r.overall !== 'ok').length;\n    document.getElementById('tabCntAll')", "    const anomalyCount = panoTumKartlar(recon, panoAsamalari(recon.date)).length;\n    document.getElementById('tabCntAll')", "pano sekme sayısı")
    # Sürüm geçmişi: yalnızca son sürüm açık
    i = h.index("<div>• <strong>v3.2</strong>")
    j = h.index("</div>", h.index("<div>• <strong>v1.0</strong>")) + len("</div>")
    h = h[:i] + '<details class="surum-eski"><summary>Önceki sürümler</summary>' + h[i:j] + "</details>" + h[j:]
    # Adlandırma, sabit devir, hizmet oranı
    h = tek(h, '<span>Mutabık</span><strong class="num"><b>0</b>', '<span>Fark Yok</span><strong class="num"><b>0</b>', "halka adı")
    h = tek(h, "        const risk = (bestRun.length >= 3 || maxV >= 8000 || isExact) ? 'Yüksek' : 'Orta';", "        // Kişi o günlerde çalışmadıysa bakiyenin sabit kalması beklenir\n        const calismadi = bestRun.filter((d) => d.nakit > 0 || d.banka > 0 || d.kk > 0).length < 2;\n        const risk = calismadi ? 'Düşük' : (bestRun.length >= 3 || maxV >= 8000 || isExact) ? 'Yüksek' : 'Orta';", "sabit devir riski")
    h = tek(h, "      if (a.risk !== b.risk) return a.risk === 'Yüksek' ? -1 : 1;", "      const sira = { Yüksek: 0, Orta: 1, Düşük: 2 };\n      if (a.risk !== b.risk) return sira[a.risk] - sira[b.risk];", "sabit devir sırası")
    h = tek(h, "<span class=\"status-pill ${item.risk === 'Yüksek' ? 'status-err' : 'status-warn'}\">${item.risk} Risk</span>", "<span class=\"status-pill ${item.risk === 'Yüksek' ? 'status-err' : item.risk === 'Orta' ? 'status-warn' : 'status-muted'}\">${item.risk} Risk</span>${item.risk === 'Düşük' ? '<div class=\"cell-user-sub\" style=\"margin-top:3px;\">Bu günlerde çalışmamış</div>' : ''}", "sabit devir etiketi")
    h = tek(h, "Math.max(0, Math.round(((totalExpectedVisits - allMissed.length) / totalExpectedVisits) * 100)) : 100;", "(Math.floor(Math.max(0, (totalExpectedVisits - allMissed.length) / totalExpectedVisits) * 10000) / 100).toFixed(2).replace('.', ',') : '100';", "hizmet oranı")
    # "Kasa Gönderilmedi" alt sınırı: varsayılan eski davranışla aynı
    h = tek(h, "(!isActiveToday && Math.abs(kapanis) > 0.01)", "(!isActiveToday && Math.abs(kapanis) > kgkAlt)", "KGK alt sınırı")
    h = tek(h, "    const highLim = Number(state.settings.highBalanceLimit) || 10000;\n\n    // Adjustments map", "    const highLim = Number(state.settings.highBalanceLimit) || 10000;\n    const kgkAlt = Number(state.settings.kgkMin) || 0.01;\n\n    // Adjustments map", "KGK ayarı")
    h = tek(h, '                  <input class="input num" id="setHighLimit" type="number" step="100" />\n                </div>', KGK_ALANI, "KGK alanı")
    h = tek(h, "    document.getElementById('setHighLimit').value = state.settings.highBalanceLimit;", "    document.getElementById('setHighLimit').value = state.settings.highBalanceLimit;\n    document.getElementById('setKgkMin').value = state.settings.kgkMin || 0;\n    kgkIpucuYaz();", "KGK gösterimi")
    h = tek(h, "['setTolerance', 'setHighLimit',", "['setTolerance', 'setHighLimit', 'setKgkMin',", "KGK kilidi")
    yuksek = "      state.settings.highBalanceLimit = parseTrNumber(document.getElementById('setHighLimit').value);"
    h = tek(h, yuksek, yuksek + "\n      state.settings.kgkMin = Math.max(0, parseTrNumber(document.getElementById('setKgkMin').value));", "KGK kaydı")
    return tek(h, "logAudit('Ayarlar güncellendi', state.meta.company);", "logAudit('Ayarlar güncellendi', `tolerans ${state.settings.tolerance}, yüksek kasa ${state.settings.highBalanceLimit}, KGK alt sınırı ${state.settings.kgkMin}, devir ${state.meta.devirDate}`);", "ayar günlüğü")


def kullanim(h):
    h = tek(h, 'id="topImportBtn" type="button" title="Excel Aktar"', 'id="topImportBtn" type="button" title="Excel dosyasından veri yükle"', "yükleme ipucu")
    h = tek(h, '<span class="btn-label">Excel Aktar</span>', '<span class="btn-label">Veri Yükle</span>', "yükleme düğmesi")
    h = tek(h, "Son 200 giriş, çıkış, yetki ve işlem denemesi kaydı", "Giriş, çıkış ve bütün kayıt değişiklikleri; burada son 200 satır, tamamı Excel'de", "günlük alt yazısı")
    h = tek(h, "    const anomalies = recon.rows.filter((r) => r.overall !== 'ok');\n    const notifList", "    document.getElementById('notifBtn').setAttribute('aria-label', errCount > 0 ? `${notifDot.textContent} mutabakat uyarısı` : 'Mutabakat Uyarıları');\n    const anomalies = recon.rows.filter((r) => r.overall !== 'ok');\n    const notifList", "bildirim adı")
    # Görünen etiketleri alanlarına bağla
    h = re.sub(r'<label>((?:(?!</label>).)*?)</label>(\s*<(?:input|select|textarea)[^>]*? id="(\w+)")', r'<label for="\3">\1</label>\2', h)
    h = re.sub(r'(<div class="param-item">\s*)<span>([^<]+)</span>(\s*<input[^>]*? id="(\w+)")', r'\1<label for="\4">\2</label>\3', h)
    for kimlik, ad in ALAN_ADLARI.items():
        h, n = re.subn(rf'(<(?:input|select) class="[^"]*" id="{kimlik}")', rf'\1 aria-label="{ad}"', h)
        if n != 1:
            raise YamaHatasi(f"[etiket] {kimlik} {n} kez bulundu.")
    h = tek(h, 'id="desmerDateFilter"', 'id="desmerDateFilter" aria-label="Gidilmeyen gün süzgeci"', "desmer tarihi")
    h = h.replace('<div class="table-scroll"', '<div class="table-scroll" tabindex="0"').replace('<div class="table-wrap"', '<div class="table-wrap" tabindex="0"')
    for kimlik in ("emNakit", "emBanka", "emKK", "adjAmount", "avAmount", "tmAmount", "vmDevir"):
        h, n = re.subn(rf'(<input[^>]*? id="{kimlik}"[^>]*>)', rf'\1\n              <span class="para-oku" id="{kimlik}Oku" aria-live="polite"></span>', h)
        if n != 1:
            raise YamaHatasi(f"[tutar alanı] {kimlik} {n} kez bulundu.")
    return tek(h, "i % lblStep === 0 || i === chartDays.length - 1", "(i % lblStep === 0 && chartDays.length - 1 - i >= lblStep * 0.7) || i === chartDays.length - 1", "kişi grafiği etiketleri")


def icerik_politikasi(h):
    """Yalnızca bu dosyadaki iki betik çalışır, hiçbir adrese bağlanılamaz."""
    betikler = re.findall(r"<script>(.*?)</script>", h, re.S)
    if len(betikler) != 2 or "\r" in h:
        raise YamaHatasi("[içerik politikası] iki betik ve yalnızca LF satır sonu bekleniyordu.")
    ozet = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in betikler)
    politika = (f"default-src 'none'; script-src {ozet}; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; "
                "frame-src data: blob:; object-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'")
    return tek(h, '<meta charset="UTF-8" />', '<meta charset="UTF-8" />\n  <meta http-equiv="Content-Security-Policy" content="' + politika + '" />', "içerik politikası")


def revizyon_yama(h):
    for adim in (guvenlik, kayitlar, aktarim, raporlar, ekranlar, kullanim, icerik_politikasi):
        h = adim(h)
    return h
