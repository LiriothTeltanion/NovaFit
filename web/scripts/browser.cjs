// Verify the staged subpath with a new browser profile. No network services or personal stores.
const { chromium } = require('playwright');
const { createServer } = require('node:http');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const axe = require('axe-core');
const i18n = require('../src/generated/i18n.json').messages;

const root = path.resolve(__dirname, '../../_site');
const types = {
  '.png': 'image/png',
  '.html': 'text/html',
  '.webp': 'image/webp',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.webmanifest': 'application/manifest+json',
  '.json': 'application/json',
  '.svg': 'image/svg+xml',
};

async function main() {
  const server = createServer((request, response) => {
    const pathname = new URL(request.url, 'http://localhost').pathname;
    try {
      if (!pathname.startsWith('/NovaFit/')) throw Error('Invalid path');
      let file = path.resolve(root, pathname.slice('/NovaFit/'.length));
      if (file !== root && !file.startsWith(root + path.sep)) throw Error('Invalid path');
      if (fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      response.setHeader('Content-Type', (types[path.extname(file)] || 'text/plain') + ';charset=utf-8');
      response.end(fs.readFileSync(file));
    } catch {
      response.writeHead(404);
      response.end('Not found');
    }
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  let browser;
  try {
    browser = await chromium.launch({ executablePath: chromium.executablePath(), headless: true });
    await run(browser, 'http://127.0.0.1:' + server.address().port + '/NovaFit/');
  } finally {
    await browser?.close();
    server.close();
  }
}

// Screenshots are opt-in. They are captured only in demo mode before the journal journey.
async function capture(page, name) {
  if (!process.argv.includes('--capture')) return;
  assert.equal(new URL(page.url()).searchParams.get('demo'), '1');
  await page.evaluate(() => document.fonts.ready);
  await page.mouse.move(0, 0);
  await page.evaluate(
    () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
  );
  await page.screenshot({ path: path.join(__dirname, '../docs', name + '.png'), animations: 'disabled' });
}

const issues = [];
const pages = ['dashboard', 'trends', 'motivation', 'records', 'training', 'coach', 'profiles', 'settings'];
async function verifyLayout(page, key) {
  const size = await page.evaluate(() => [document.documentElement.scrollWidth, innerWidth]);
  if (size[0] > size[1] + 1) {
    const nodes = await page.evaluate(() =>
      Array.from(document.querySelectorAll('*'))
        .filter(
          (n) =>
            n.getBoundingClientRect().right > window.innerWidth + 2 && !n.closest('.table-wrap,.sidebar ul'),
        )
        .slice(0, 8)
        .map((n) => n.tagName + '.' + n.className),
    );
    issues.push([key, size, nodes]);
  }
}
async function checkAxe(page, key) {
  // Isolated browser QA with a local accessibility checker; no third-party network.
  await page.evaluate(axe.source);
  const result = await page.evaluate(async () =>
    (
      await axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] },
      })
    ).violations.map((v) => [v.id, v.nodes.slice(0, 3).map((n) => [n.target, n.failureSummary])]),
  );
  if (result.length) issues.push([key, result]);
}
async function run(browser, url) {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    reducedMotion: 'reduce',
    locale: 'es',
    timezoneId: 'Asia/Jerusalem',
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  page.on('pageerror', (err) => issues.push(['pageerror', err.message]));
  page.on('console', (msg) => {
    if (msg.type() === 'error') issues.push(['console', msg.text().slice(0, 140)]);
  });
  context.on('request', (request) => {
    if (request.method() !== 'GET' || (!request.url().startsWith(url) && !request.url().startsWith('blob:')))
      issues.push(['request', request.url()]);
  });
  await page.goto(url);
  await page.locator('#trail-days button').first().waitFor();

  await page.setViewportSize({ width: 390, height: 844 });

  for (const lang of ['he', 'en', 'es']) {
    await page.locator('[data-lang=' + lang + ']').click();
    assert.ok(
      (await page.locator('[data-journal=demo]').getAttribute('href')).includes('demo=1&lang=' + lang),
    );
    assert.ok((await page.locator('[data-journal=open]').getAttribute('href')).endsWith('app/?lang=' + lang));
    await verifyLayout(page, 'landing ' + lang);
  }
  await page.locator('[data-journal=demo]').click();
  await page.locator('#dashboard-title').waitFor();
  await page.waitForFunction(() => navigator.serviceWorker.controller?.scriptURL.endsWith('/app/sw.js'));
  const offline = await page.evaluate(async () => {
    const cacheNames = await caches.keys();
    const journal = cacheNames.find((key) => key.startsWith('novafit-web-'));
    const files = await (await caches.open(journal)).keys();
    return { cacheNames, files: files.map((request) => request.url) };
  });
  assert.ok(offline.cacheNames.some((key) => key.startsWith('novafit-showcase-')));
  assert.ok(offline.files.every((file) => file.startsWith(url + 'app/') && !file.includes('?')));
  assert.ok(offline.files.some((file) => file.endsWith('.js')));
  assert.ok(offline.files.some((file) => file.endsWith('.css')));
  assert.deepEqual(
    await page.evaluate(async () =>
      (await indexedDB.databases()).filter((d) => d.name.startsWith('novafit-web')),
    ),
    [],
  );
  await context.setOffline(true);
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.locator('#dashboard-title').waitFor();
  assert.ok(await page.evaluate(() => document.documentElement.lang === 'es'));
  console.log('first offline reload passed');
  await context.setOffline(false);
  const setSize = (width) => page.setViewportSize({ width, height: width > 1100 ? 900 : 844 });
  async function go(id) {
    await page.locator('a[href="#/' + id + '"]').click();
    await page.locator('a[aria-current=page][href="#/' + id + '"]').waitFor();
    await page.locator('main h1').waitFor();
  }
  for (const lang of ['es', 'en', 'he']) {
    const theme = lang === 'he' ? 'solar' : 'aurora';
    await page.locator('.selectors select').first().selectOption(lang);
    await page.locator('.selectors select').last().selectOption(theme);
    await page.waitForFunction((lang) => document.documentElement.lang === lang, lang);
    assert.equal(await page.locator('html').getAttribute('dir'), lang === 'he' ? 'rtl' : 'ltr');
    for (const id of pages.slice(0, 6)) {
      await go(id);
      for (const width of [320, 390, 768, 1440]) {
        await setSize(width);
        await verifyLayout(page, [lang, id, width]);
        if (width === 390 && id === 'dashboard' && lang === 'en')
          await capture(page, 'dashboard-' + lang + '-mobile');
        if (
          width === 1440 &&
          (id === 'dashboard' || (id === 'training' && lang === 'he') || (id === 'trends' && lang === 'es'))
        )
          await capture(page, id + '-' + lang);
      }
      await checkAxe(page, lang + ' ' + id);
    }
  }
  await page.goto(url + 'app/?lang=en#/records');
  await page.locator('#records-title').waitFor();
  const rec = i18n.en;
  await page.getByLabel(rec.steps, { exact: true }).fill('8899');
  await page.getByLabel(rec.water, { exact: true }).fill('2');
  await page.getByLabel(rec.note, { exact: true }).fill('fictional journal fixture');
  await page.getByRole('button', { name: rec.save_record }).click();
  await page.getByText('fictional journal fixture').waitFor();
  await page.locator('.journal-switch a').click();
  await page.locator('#dashboard-title').waitFor();
  await go('records');
  assert.equal(await page.getByText('fictional journal fixture').count(), 0);
  await page.locator('.journal-switch a').click();
  await page.locator('#dashboard-title').waitFor();
  await go('records');
  await page.getByText('fictional journal fixture').waitFor();
  console.log('real synthetic journal isolated from demo');
  await go('training');
  await page.getByLabel('Minutes', { exact: true }).fill('999');
  await page.getByRole('button', { name: 'Save session' }).click();
  await page.getByRole('alert').waitFor();
  await page.getByLabel('Minutes', { exact: true }).fill('28');
  await page.getByRole('button', { name: 'Save session' }).click();
  await page.getByRole('status').waitFor();
  await go('settings');
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: rec.export_json }).click(),
  ]);
  const json = JSON.parse(await fs.promises.readFile(await download.path(), 'utf8'));
  assert.equal(json.health_data.length, 1);
  assert.equal(json.health_data[0].steps, 8899);
  assert.equal(json.training_sessions.length, 1);
  assert.equal(json.training_sessions[0].duration_min, 28);
  await page
    .getByLabel(rec.import_json)
    .setInputFiles({
      name: 'fixture.json',
      mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify(json)),
    });
  await page.getByText(/Existing or duplicate records kept: 2/).waitFor();
  console.log('records + training, JSON round trip and duplicate protection passed');
  await page.locator('.selectors select').nth(1).selectOption('he');
  await context.setOffline(true);
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.locator('#settings-title').waitFor();
  assert.equal(await page.locator('html').getAttribute('dir'), 'rtl');
  await go('records');
  await page.getByText('fictional journal fixture').waitFor();
  await context.setOffline(false);
  console.log('journal and Hebrew prefs after offline reload passed');
  for (const lang of ['es', 'he', 'en']) {
    await page.locator('.selectors select').nth(1).selectOption(lang);
    for (const id of pages) {
      await go(id);
      for (const width of [320, 390, 768, 1440]) {
        await setSize(width);
        await verifyLayout(page, ['journal', lang, id, width]);
      }
      if (['profiles', 'settings'].includes(id)) await checkAxe(page, 'journal ' + id);
    }
  }
  await context.close();
  assert.deepEqual(issues, [], 'Unexpected requests, browser errors, overflow or accessibility violations');
  console.log('Demo and journal: all three languages, four widths and desktop axe checks passed.');
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
