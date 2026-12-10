// Teste un devis généré : affichage ordinateur + téléphone, chaque formule, moodboard, idées, envoi du formulaire (simulé).
// Usage : node tester_devis.js <chemin/index.html> <dossier-captures>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [file, out] = process.argv.slice(2);
  if (!file || !out) { console.error('Usage : node tester_devis.js <index.html> <dossier-captures>'); process.exit(2); }
  const url = 'file://' + path.resolve(file);
  const b = await chromium.launch(); const errs = []; let envoi = '';
  for (const [n, vp] of [['ordi', { width: 1280, height: 900 }], ['tel', { width: 390, height: 844 }]]) {
    const p = await b.newPage({ viewport: vp });
    p.on('pageerror', e => errs.push(`${n}: ${e.message}`));
    await p.route('**/formsubmit.co/**', r => { envoi = r.request().postData() || ''; r.fulfill({ status: 200, contentType: 'application/json', body: '{"success":"true"}' }); });
    await p.route('**/fonts.g*/**', r => r.abort());
    await p.goto(url); await p.waitForTimeout(600);
    await p.screenshot({ path: `${out}/${n}-haut.png` });
    const boutons = await p.$$('#switch button');
    const nb = Math.max(boutons.length, 1);
    for (let i = 1; i <= nb; i++) {
      if (boutons.length) { await p.click(`#switch button[data-o="${i}"]`); await p.waitForTimeout(300); }
      console.log(`${n} formule ${i} : ${await p.textContent('#qTitle')} · HT ${await p.textContent('#tHT')} · TTC ${await p.textContent('#tTTC')} · acompte ${await p.textContent('#bAcompte')}`);
    }
    for (const sel of ['#ideas', '#reglement']) {
      const el = await p.$(sel); if (el) { await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(900); await el.screenshot({ path: `${out}/${n}${sel.replace('#', '-')}.png` }); }
    }
    if (n === 'ordi') {
      const chips = await p.$$('.chip'); if (chips[0]) await chips[0].click();
      const picks = await p.$$('.idea .pick'); if (picks[0]) await picks[0].click();
      await p.fill('#fNom', 'Test Client'); await p.fill('#fCon', '0600000000'); await p.check('#fOk');
      await p.click('#fBtn'); await p.waitForTimeout(800);
      const ok = (await p.textContent('#formBody')).includes('Merci');
      console.log('formulaire : ' + (ok ? 'envoyé (simulé)' : 'ÉCHEC'));
      console.log('contenu du mail : ' + decodeURIComponent(envoi.replace(/\+/g, ' ')).replace(/&/g, ' | '));
      await p.screenshot({ path: `${out}/ordi-complet.png`, fullPage: true });
    }
  }
  console.log(errs.length ? 'ERREURS JS :\n' + errs.join('\n') : 'Aucune erreur JS');
  await b.close(); process.exit(errs.length ? 1 : 0);
})();
