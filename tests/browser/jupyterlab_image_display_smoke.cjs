const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const url = process.env.JUPYTERLAB_URL || 'http://127.0.0.1:18888';
  if (!/^http:\/\/127\.0\.0\.1:18888$/.test(url)) throw new Error('only the disposable localhost JupyterLab is allowed');
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });
  const pageErrors = [];
  page.on('pageerror', e => pageErrors.push(String(e)));
  try {
    await page.goto(`${url}/lab/tree/chart_mime_smoke.ipynb`, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForSelector('.jp-Notebook', { timeout: 30000 });
    const cells = page.locator('.jp-Notebook-cell');
    const count = await cells.count();
    if (count < 4) throw new Error(`expected markdown + 3 code cells, got ${count}`);
    await cells.nth(1).click();
    for (let i = 1; i < 4; i++) {
      await page.keyboard.press('Shift+Enter');
      await page.waitForTimeout(1800);
    }
    await page.waitForFunction(() => document.querySelectorAll('.jp-OutputArea-output img').length >= 3, { timeout: 60000 });
    const result = await page.locator('.jp-OutputArea-output img').evaluateAll(imgs => imgs.map(img => ({
      complete: img.complete, width: img.naturalWidth, height: img.naturalHeight,
      src: img.getAttribute('src')?.slice(0, 24)
    })));
    if (result.some(x => !x.complete || x.width < 1 || x.height < 1)) throw new Error(`broken image element: ${JSON.stringify(result)}`);
    if (pageErrors.length) throw new Error(`browser errors: ${pageErrors.join('; ')}`);
    fs.mkdirSync('reports/v06/screenshots', { recursive: true });
    await page.screenshot({ path: 'reports/v06/screenshots/official-mime-jupyterlab.png', fullPage: true });
    console.log(JSON.stringify({ status: 'PASS', rendered_pngs: result.length, images: result }, null, 2));
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exit(1); });
