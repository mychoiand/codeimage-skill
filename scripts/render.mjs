// Capture HTML scenes as PNG. Called by codeimg.py (usable directly too).
// Usage: node render.mjs <jobs.json>
//   jobs.json = [{ "id", "html": "<absolute path>", "out": "<png path>", "width", "height", "scale": 2, "transparent": false }]
// Output: one JSON line per job {id, ok, out, ms, warn[], errors[], fonts[], overflow}
// Uses the system Chrome (no browser download). Set CODEIMG_CHROME_PATH for another executable.
import { chromium } from 'playwright-core';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const exe = process.env.CODEIMG_CHROME_PATH;
const tries = exe ? [{ executablePath: exe }] : [{ channel: 'chrome' }, { channel: 'chromium' }, {}];
let browser, last;
for (const t of tries) {
  try { browser = await chromium.launch({ headless: true, args: ['--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files', '--enable-unsafe-swiftshader'], ...t }); break; }
  catch (e) { last = e; }
}
if (!browser) { console.error('Could not launch a browser. Install Google Chrome or set CODEIMG_CHROME_PATH.\n' + last); process.exit(2); }

for (const j of jobs) {
  const t0 = Date.now();
  const errors = [];
  let ctx;
  try {
    ctx = await browser.newContext({ viewport: { width: j.width, height: j.height }, deviceScaleFactor: j.scale || 2 });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(String(e)));
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('requestfailed', (r) => errors.push('failed to load: ' + r.url()));
    await page.goto(pathToFileURL(j.html).href, { waitUntil: 'load' });
    let done = true;
    await page.waitForFunction(() => window.__CI_DONE === true, null, { timeout: 20000 }).catch(() => { done = false; });
    await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map((im) => im.decode().catch(() => null)));
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    });
    const info = await page.evaluate(() => {
      const de = document.documentElement;
      const fonts = [...new Set([...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family.replace(/"/g, '')))];
      return { warn: window.__CI_WARN || [], fonts,
               overflow: de.scrollWidth > innerWidth + 1 || de.scrollHeight > innerHeight + 1 };
    });
    if (!done) info.warn.unshift('CI.done() was not called within 20 s — captured as is');
    await page.screenshot({ path: j.out, clip: { x: 0, y: 0, width: j.width, height: j.height }, omitBackground: !!j.transparent });
    console.log(JSON.stringify({ id: j.id, ok: true, out: j.out, ms: Date.now() - t0, errors, ...info }));
  } catch (e) {
    console.log(JSON.stringify({ id: j.id, ok: false, out: j.out, ms: Date.now() - t0, errors: [...errors, String(e)], warn: [] }));
  } finally {
    if (ctx) await ctx.close();
  }
}
await browser.close();
