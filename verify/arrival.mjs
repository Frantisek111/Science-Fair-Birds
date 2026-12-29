// Sample an entire landing in the offline exhibit, including the no-motion route.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const source = new URL('../docs/index.html', import.meta.url);
const errors = [];
let browser;
let phase = 'launch';
const frame = page => page.evaluate(() => new Promise(resolve =>
  requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
const rect = (page, selector) => page.locator(selector).boundingBox();
const step = (page, n) => page.waitForSelector('#visit[data-step="' + n + '"]');

async function fresh(touch, reduced = touch) {
  const page = await browser.newPage({
    viewport: reduced ? { width: 320, height: 568 } : touch ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    isMobile: touch, hasTouch: touch, colorScheme: touch ? 'dark' : 'light',
    reducedMotion: reduced ? 'reduce' : 'no-preference'
  });
  page.setDefaultTimeout(5000);
  page.on('pageerror', e => errors.push(e.name));
  page.on('request', request => {
    if (/^https?:/.test(request.url())) errors.push('Unexpected network request');
    if (reduced && /wing-\d\.webp/.test(request.url())) errors.push('Reduced motion loaded an atlas');
  });
  await page.context().setOffline(true);
  await page.goto(source.href + (reduced ? '?lang=cs' : ''));
  await step(page, 1);
  await page.evaluate(() => document.fonts.ready);
  await frame(page);
  assert.equal(await page.getAttribute('#navigation [aria-current]', 'href'), '#visit');
  const controls = await page.locator('#navigation a,#visit-forward').evaluateAll(nodes =>
    nodes.map(node => {
      const r = node.getBoundingClientRect();
      return r.width >= 44 && r.height >= 44 && r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight;
    }));
  assert.deepEqual(controls, Array(7).fill(true), 'Six chapter links and the first action fit');
  const centre = box => box.x + box.width / 2;
  const bar = await rect(page, '.visit-controls');
  const action = await rect(page, '#visit-forward');
  const progress = await rect(page, '.visit-position');
  assert.ok(Math.abs(centre(action) - centre(bar)) < 2, 'The first action is centred');
  assert.ok(touch
    ? Math.abs(centre(progress) - centre(bar)) < 2 && progress.y >= action.y + action.height
    : progress.x > action.x + action.width, 'Progress sits below the action on phones and to its right on desktop');
  assert.doesNotMatch(await page.textContent('body'), /Example|AI illustration|Ilustrace AI|Ukázka|Příklad/i,
    'No redundant labels on the visit, clock, field guide or presentation');
  assert.equal(await page.inputValue('#entries'), '', 'Landing does not seed the private log');
  assert.equal(await page.isHidden('#results'), true, 'Landing does not publish an observation');
  return page;
}

async function to(page, amount) {
  await page.evaluate(fraction => {
    const visit = document.getElementById('visit');
    const range = visit.offsetHeight - visit.querySelector('.visit-window').offsetHeight;
    window.scrollTo({ top: visit.offsetTop + range * fraction, behavior: 'instant' });
  }, amount);
  await frame(page);
}

async function centred(page, moving, target, label) {
  const a = await rect(page, moving);
  const b = await rect(page, target);
  assert.ok(a && b && a.width >= 40 && a.height >= 16, label + ' has a readable size');
  assert.ok(Math.abs((a.x + a.width / 2) - (b.x + b.width / 2)) < 2, label + ' horizontal centre');
  assert.ok(Math.abs((a.y + a.height / 2) - (b.y + b.height / 2)) < 2, label + ' vertical centre');
}

async function recorded(page) {
  await step(page, 5);
  assert.equal(await page.isVisible('.visit-log[data-counted][aria-hidden=false]'), true);
  assert.deepEqual(await page.locator('.visit-log tbody tr').evaluateAll(rows =>
    rows.map(row => Array.from(row.cells, cell => cell.textContent.trim()))), [
    ['07:00–08:00', '–', '0'],
    ['08:00–09:00', '08:59', '1'],
    ['09:00–10:00', '–', '0']
  ], 'The one visit belongs to the hour when the clip started');
  await centred(page, '.visit-stamp', '.visit-entry td:first-of-type', 'Time in table');
  assert.equal(await page.locator('.visit-entry td:last-child span').evaluate(el => getComputedStyle(el).opacity), '1');
}

async function keepPhone(page) {
  await frame(page);
  assert.equal(await page.getAttribute('#visit', 'data-step'), '4', 'Keep the phone when the display changes');
  assert.ok(Math.abs((await rect(page, '.visit-window')).y) < 1, 'Keep the current view in the viewport');
  await centred(page, '.visit-stamp', '.visit-slot-time', 'Time after a display change');
}

async function scrollVisit() {
  const page = await fresh(false);
  assert.equal(await page.locator('#visit[data-scroll]').count(), 1);
  const product = await rect(page, '.visit-bamboo');
  assert.ok(Math.abs(product.x + product.width / 2 - 720) < 2, 'The feeder is centred');
  assert.equal(await page.locator('.visit-bird').evaluate(el => getComputedStyle(el).opacity), '0');
  await to(page, .115);
  await page.waitForSelector('.visit-bird canvas:not([hidden])');
  const wings = await rect(page, '.visit-bird');
  await to(page, .28);
  await step(page, 2);
  const landing = await rect(page, '.visit-bird');
  const rail = await rect(page, '.visit-bamboo');
  assert.ok(wings.x > landing.x + 60 && wings.y < landing.y, 'The bird approaches from above and right');
  assert.ok(Math.abs(landing.x + landing.width * .45 - (rail.x + rail.width * .652)) < 2, 'Foot position');
  assert.ok(Math.abs(landing.y + landing.height * .66 - (rail.y + rail.height * .885)) < 2, 'Dowel contact');
  await to(page, .32);
  assert.ok(await page.locator('.visit-lens').evaluate(el => Number(el.style.opacity) > .9), 'Light inside lens');
  await to(page, .46);
  await step(page, 3);
  assert.equal(await page.textContent('.visit-stamp'), '08:59');
  assert.ok(await page.isVisible('.visit-picture'), 'Captured frame visible');
  const capture = await rect(page, '.visit-picture');
  assert.ok(capture.width > 600 && capture.height > 330, 'Large camera still');
  await to(page, .57);
  assert.equal(await page.locator('.visit-alert').evaluate(el => getComputedStyle(el).opacity), '0', 'Keep text clear of the moving picture');
  await to(page, .675);
  await step(page, 4);
  assert.equal(await page.locator('.visit-alert').evaluate(el => getComputedStyle(el).opacity), '1');
  await centred(page, '.visit-picture', '.visit-slot', 'Same picture on phone');
  await centred(page, '.visit-stamp', '.visit-slot-time', 'Time on phone');
  assert.equal(await page.getAttribute('.visit-log', 'aria-hidden'), 'true');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.waitForSelector('#visit:not([data-scroll])');
  await keepPhone(page);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.waitForSelector('#visit[data-scroll]');
  await keepPhone(page);
  await page.setViewportSize({ width: 844, height: 390 });
  await keepPhone(page);
  await page.setViewportSize({ width: 1440, height: 900 });
  await keepPhone(page);
  await to(page, .8);
  const marker = await rect(page, '.visit-stamp');
  const target = await rect(page, '.visit-entry td:first-of-type');
  assert.ok(marker.x >= target.x && marker.y >= target.y && marker.y + marker.height <= target.y + target.height,
    'The time clears the wrong hour as the rows appear');
  await to(page, .925);
  await recorded(page);
  assert.equal(await page.textContent('.visit-slot-time'), '08:59', 'Original time stays on the phone');
  assert.equal(await page.locator('.visit-slot-time').evaluate(el => getComputedStyle(el).opacity), '1');
  await to(page, .675);
  assert.equal(await page.locator('.visit-log[data-counted]').count(), 0, 'Rewinding unmarks the visit');
  await to(page, .925);
  await recorded(page);
  assert.equal(await page.inputValue('#entries'), '');
  assert.equal(await page.isHidden('#results'), true);
  assert.equal(await page.inputValue('#guess'), '12');
  await page.click('#navigation a[href="#home"]');
  await frame(page);
  const clock = await rect(page, '#home');
  assert.ok(Math.abs(clock.y) < 2, 'The Clock link bypasses the opening immediately');
  for (const reducedMotion of ['reduce', 'no-preference']) {
    await page.emulateMedia({ reducedMotion });
    await frame(page);
    const after = await rect(page, '#home');
    assert.ok(Math.abs(clock.y - after.y) < 2, 'Switching motion in the journal should leave the clock in place');
  }
  await page.click('#navigation a[href="#visit"]');
  await frame(page);
  assert.ok(Math.abs((await rect(page, '#visit')).y) < 2, 'Feeder restarts immediately');
  await page.context().close();
}

async function rotateClock() {
  const page = await fresh(true, false);
  await to(page, .925);
  await recorded(page);
  await page.tap('#visit-forward');
  await page.waitForSelector('#guess:focus');
  for (const route of ['Pick an hour', 'Direct link']) {
    if (route === 'Direct link') await page.goto(source.href + '?lang=en#home');
    await page.waitForSelector('#navigation a[href="#home"][aria-current]');
    for (const viewport of [{ width: 844, height: 390 }, { width: 390, height: 844 }]) {
      await page.setViewportSize(viewport);
      await frame(page);
      assert.ok(Math.abs((await rect(page, '#home')).y) < 2, route + ' stays at the clock after rotation');
      assert.equal(await page.getAttribute('#navigation [aria-current]', 'href'), '#home');
    }
  }
  await page.context().close();
}

async function shortLandscape() {
  const page = await fresh(true);
  await page.setViewportSize({ width: 480, height: 320 });
  await frame(page);
  const mast = await rect(page, '.mast');
  const dock = await rect(page, '#navigation');
  for (const subject of ['.visit-bamboo', '.visit-bamboo', '.visit-picture', '.visit-phone', '.visit-log']) {
    for (const node of [subject, '#visit-forward']) {
      const area = await rect(page, node);
      assert.ok(area.y >= mast.y + mast.height - 1 && area.y + area.height <= dock.y + 1,
        node + ' fits between the header and the dock before a tap');
    }
    if (subject !== '.visit-log') await page.tap('#visit-forward');
  }
  await recorded(page);
  await page.tap('#visit-forward');
  await page.waitForSelector('#guess:focus');
  await frame(page);
  await page.keyboard.press('ArrowRight');
  assert.equal(await page.inputValue('#guess'), '13');
  for (const selector of ['#guess', '#guess-value', '#earlier', '#later', '#compare', '#meet-tit']) {
    const area = await rect(page, selector);
    assert.ok(area.y >= mast.y + mast.height - 1 && area.y + area.height <= dock.y + 1 &&
      area.x >= 0 && area.x + area.width <= 480, selector + ' fits after Pick an hour without scrolling');
  }
  const dial = await rect(page, '#clock');
  const link = await rect(page, '#meet-tit');
  assert.ok(link.y >= dial.y + dial.height, 'Caption stays below the interactive rim');
  await page.touchscreen.tap(dial.x + dial.width / 2, dial.y + dial.height * 586 / 600);
  assert.equal(await page.inputValue('#guess'), '12', 'Tapping noon selects the hour');
  assert.equal(new URL(page.url()).hash, '#home', 'Noon does not open the gallery');
  await page.context().close();
}

async function stillVisit() {
  const page = await fresh(true);
  assert.equal(await page.locator('#visit[data-scroll]').count(), 0, 'No long scroll for reduced motion');
  assert.equal(await page.textContent('.visit-log caption'), 'Přehled návštěv');
  assert.equal(await page.getAttribute('#visit-back', 'aria-label'), 'Předchozí krok');
  await page.focus('#visit-forward');
  await page.keyboard.press('Enter');
  await step(page, 2);
  assert.equal(await page.isVisible('.visit-bird img'), true, 'Stationary landing available');
  assert.equal(await page.locator('.visit-bird').evaluate(el => getComputedStyle(el).opacity), '1');
  await page.keyboard.press('Space');
  await step(page, 3);
  await page.tap('#visit-forward');
  await step(page, 4);
  await centred(page, '.visit-picture', '.visit-slot', 'Mobile picture');
  await page.tap('#visit-forward');
  await recorded(page);
  assert.equal(await page.evaluate(() => scrollY), 0, 'Still steps do not move the page');
  await page.tap('#en');
  await frame(page);
  assert.equal(await page.textContent('.visit-log caption'), 'Visits by hour');
  assert.equal(await page.getAttribute('#visit-back', 'aria-label'), 'Previous step');
  await page.tap('#visit-forward');
  await page.waitForSelector('#guess:focus');
  await frame(page);
  assert.equal(await page.getAttribute('#navigation [aria-current]', 'href'), '#home');

  const log = '2027-02-01 11:10 12:20';
  await page.click('#open-log');
  await page.fill('#entries', log);
  await page.check('#complete');
  await page.click('#records button[type=submit]');
  assert.equal(await page.textContent('#total'), '2');
  const before = await page.textContent('#hourly');
  await page.tap('#navigation a[href="#visit"]');
  await step(page, 1);
  for (let i = 2; i <= 5; i++) {
    await page.tap('#visit-forward');
    await step(page, i);
  }
  await recorded(page);
  await page.tap('#visit-back');
  await step(page, 4);
  assert.equal(await page.inputValue('#entries'), log);
  assert.equal(await page.textContent('#total'), '2');
  assert.equal(await page.textContent('#hourly'), before, 'Example cannot change the measured table');
  assert.deepEqual(await page.evaluate(() => window.exhibit.snapshot.days), [], 'Public rows stay empty');
  await page.emulateMedia({ media: 'print' });
  assert.equal(await page.isHidden('#visit'), true, 'Keep the illustration out of the evidence printout');
  await page.context().close();
}

try {
  browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  phase = 'flight';
  await scrollVisit();
  phase = 'still steps';
  await stillVisit();
  phase = 'clock rotation';
  await rotateClock();
  phase = 'short landscape';
  await shortLandscape();
  assert.deepEqual(errors, [], 'Browser errors, network access or unwanted motion');
  console.log('pass  arrival. SAMPLED offline flight, still steps, bilingual switch and separate study.');
} catch (error) {
  const detail = error.message.split('\n')[0];
  const safe = /file:|[a-z]:[\\/]|\/Users\/|\/home\//i.test(detail) ? error.name : detail;
  console.error('FAIL  arrival ' + phase + '. ' + safe);
  process.exitCode = 1;
} finally {
  await browser?.close();
}
