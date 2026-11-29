// HTML 장면을 PNG 로 찍는다. codeimg.py 가 부른다(직접 써도 된다).
// 사용법: node render.mjs <jobs.json>
//   jobs.json = [{ "id", "html": "<절대 경로>", "out": "<png 경로>", "width", "height", "scale": 2, "transparent": false }]
// 결과: 작업마다 한 줄 JSON {id, ok, out, ms, warn[], errors[], fonts[], overflow}
// 시스템 Chrome 을 쓴다(브라우저 내려받기 없음). CODEIMG_CHROME_PATH 로 다른 실행 파일을 지정할 수 있다.
import { chromium } from 'playwright-core';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const exe = process.env.CODEIMG_CHROME_PATH;
const tries = exe ? [{ executablePath: exe }] : [{ channel: 'chrome' }, { channel: 'chromium' }, {}];
let browser, last;
for (const t of tries) {
  try { browser = await chromium.launch({ headless: true, args: ['--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files'], ...t }); break; }
  catch (e) { last = e; }
}
if (!browser) { console.error('브라우저를 띄우지 못했다. Google Chrome 을 설치하거나 CODEIMG_CHROME_PATH 를 지정하라.\n' + last); process.exit(2); }

for (const j of jobs) {
  const t0 = Date.now();
  const errors = [];
  let ctx;
  try {
    ctx = await browser.newContext({ viewport: { width: j.width, height: j.height }, deviceScaleFactor: j.scale || 2 });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(String(e)));
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('requestfailed', (r) => errors.push('불러오기 실패: ' + r.url()));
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
    if (!done) info.warn.unshift('CI.done() 이 20초 안에 불리지 않아 그 상태로 찍었다');
    await page.screenshot({ path: j.out, clip: { x: 0, y: 0, width: j.width, height: j.height }, omitBackground: !!j.transparent });
    console.log(JSON.stringify({ id: j.id, ok: true, out: j.out, ms: Date.now() - t0, errors, ...info }));
  } catch (e) {
    console.log(JSON.stringify({ id: j.id, ok: false, out: j.out, ms: Date.now() - t0, errors: [...errors, String(e)], warn: [] }));
  } finally {
    if (ctx) await ctx.close();
  }
}
await browser.close();
