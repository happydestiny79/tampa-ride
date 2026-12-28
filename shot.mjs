// Screenshot the live build at two sizes, after the scene has drawn.
// Fails if no canvas appears, so a blank page cannot pass as evidence.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const url = process.env.LIVE_URL;
if (!url) throw new Error('LIVE_URL not set');
mkdirSync('shots/ci', { recursive: true });

const views = [
  { name: 'desktop', viewport: { width: 1440, height: 900 }, dsf: 1, touch: false, mobile: false },
  { name: 'phone', viewport: { width: 390, height: 844 }, dsf: 2, touch: true, mobile: true },
];

const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
let failed = false;

for (const v of views) {
  const ctx = await browser.newContext({
    viewport: v.viewport,
    deviceScaleFactor: v.dsf,
    hasTouch: v.touch,
    isMobile: v.mobile,
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });

  await page.goto(url, { waitUntil: 'load' });

  // the scene must actually be there: a sized canvas, or an explicit ready flag
  try {
    await page.waitForFunction(
      () => window.__ready === true ||
        (() => { const c = document.querySelector('canvas'); return !!(c && c.width > 100 && c.height > 100); })(),
      null,
      { timeout: 45000 },
    );
  } catch {
    console.error(`FAIL: no drawn canvas within 45s at ${v.name}`);
    failed = true;
  }
  await page.waitForTimeout(2000);

  await page.screenshot({ path: `shots/ci/${v.name}.png`, fullPage: false });
  console.log(`${v.name}: ${v.viewport.width}x${v.viewport.height} -> shots/ci/${v.name}.png`);
  if (errors.length) console.error(`${v.name} console errors: ${errors.slice(0, 5).join(' | ')}`);
  await ctx.close();
}

await browser.close();
if (failed) process.exit(1);
