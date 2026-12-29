// Real browser checks for the connection between the clock, classroom and private log.
// Use an isolated, approved checkout with Playwright available. Nothing is installed here.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const source = new URL('../docs/index.html', import.meta.url);
const fixture = '2027-02-01 08:59 09:00 09:02\n2027-02-02 0';
const submit = '#records button[type=submit]';
const pages = [];
let browser;

async function start(touch = false) {
  const page = await browser.newPage({
    viewport: touch ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    hasTouch: touch, isMobile: touch, reducedMotion: 'reduce', acceptDownloads: true
  });
  const errors = [];
  page.setDefaultTimeout(5000);
  page.on('pageerror', e => errors.push(e.name));
  page.on('request', request => {
    if (/^https?:/.test(request.url())) errors.push('Unexpected network request');
  });
  await page.context().setOffline(true);
  await page.goto(source.href);
  await page.waitForSelector('#present');
  pages.push({ page, errors });
  return page;
}

async function enter(page, log = fixture, total = '2') {
  await page.click('#open-log');
  await page.fill('#entries', log);
  await page.check('#complete');
  await page.click(submit);
  assert.equal(await page.textContent('#total'), total);
}

async function contents(page, button) {
  const [file] = await Promise.all([page.waitForEvent('download'), page.click(button)]);
  const text = await readFile(await file.path(), 'utf8');
  await file.delete();
  return text;
}

// Exercise the page's decision without allowing navigation to discard the fixture.
const requestsWarning = page => page.evaluate(() => {
  const leaving = new Event('beforeunload', { cancelable: true });
  window.dispatchEvent(leaving);
  return leaving.defaultPrevented;
});

async function closeRound(page) {
  page.once('dialog', dialog => dialog.accept());
  await page.click('#end-show');
  await page.waitForFunction(() => document.activeElement.id === 'present');
}

const scenarios = {
  async state() {
    const page = await start();
    await page.click('#later');
    const chosen = await page.inputValue('#guess');
    assert.equal(chosen, '13');
    await page.click('#present');
    assert.equal(await page.inputValue('#vote-hour'), chosen);
    assert.equal(await page.textContent('#vote-count'), '0 votes');
    assert.equal(await page.locator('#daylight-ticks span').count(), 24);
    assert.equal(await page.locator('#show-position [aria-current=step]').getAttribute('aria-controls'), 'vote-scene');
    assert.equal(await page.isHidden('#undo-vote'), true);
  },

  async transition() {
    for (const touch of [false, true]) {
      const page = await start(touch);
      await page.click('#navigation a[href="#home"]');
      const box = await page.locator('#clock').boundingBox();
      const x = box.x + box.width * 0.93;
      const y = box.y + box.height / 2;
      if (touch) await page.touchscreen.tap(x, y);
      else await page.mouse.click(x, y);
      assert.equal(await page.inputValue('#guess'), '6', 'Select six on the dial');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'guess', 'Pointer leaves the range focused');
      await page.keyboard.press('ArrowRight');
      assert.equal(await page.inputValue('#guess'), '7', 'Right arrow after a pointer selection');
      await page.keyboard.press('Home');
      await page.keyboard.press('ArrowLeft');
      assert.equal(await page.inputValue('#guess'), '23');
      await page.keyboard.press('ArrowUp');
      assert.equal(await page.inputValue('#guess'), '0');
      if (touch) {
        const client = await page.context().newCDPSession(page);
        await client.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
        assert.equal(await page.inputValue('#guess'), '6');
        await client.send('Input.dispatchTouchEvent', { type: 'touchCancel', touchPoints: [] });
        assert.equal(await page.inputValue('#guess'), '0', 'A cancelled touch restores the preceding hour');
        await client.detach();
      }
    }

    // At this height the editor button can have focus below the chapter threshold.
    const journal = await start();
    await journal.setViewportSize({ width: 568, height: 320 });
    await journal.click('#cs');
    await enter(journal);
    await journal.evaluate(async () => {
      await document.fonts.ready;
      const top = document.getElementById('activity').getBoundingClientRect().top;
      window.scrollBy({ top: top - innerHeight * 0.4, behavior: 'instant' });
    });
    const activeLink = '#navigation [aria-current=location]';
    await journal.click('#open-log');
    await journal.fill('#entries', fixture.replace('09:02', '09:01 09:02'));
    await journal.keyboard.press('Escape');
    await journal.waitForSelector('#open-log:focus');
    const nextFrame = () => journal.evaluate(() => new Promise(resolve =>
      requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    await nextFrame();
    assert.equal(await journal.getAttribute(activeLink, 'href'), '#activity', 'Follow the editor focus after returning');
    const notice = await journal.locator('#recalculate').boundingBox();
    const dock = await journal.locator('#navigation').boundingBox();
    assert.ok(notice && dock && notice.y + notice.height <= dock.y, 'Read the whole draft notice before scrolling');
    await journal.keyboard.press('PageUp');
    await journal.waitForFunction(() => document.getElementById('activity').getBoundingClientRect().top > innerHeight / 2);
    await nextFrame();
    assert.equal(await journal.getAttribute(activeLink, 'href'), '#home', 'Track the reader again after scrolling');
  },

  async precondition() {
    const page = await start();
    await page.click('#open-log');
    for (const [log, field] of [['2027-02-01 24:00', 'problem'], ['2027-02-01 0\n2027-02-01 11:00', 'problem'],
      [fixture, 'coverage-problem']]) {
      await page.fill('#entries', log);
      await page.click(submit);
      assert.equal(await page.isVisible('#log'), true, 'Keep a rejected entry open');
      assert.equal(await page.inputValue('#entries'), log);
      assert.ok((await page.textContent('#' + field)).trim());
    }
    await page.check('#complete');
    await page.click(submit);
    assert.equal(await page.textContent('#total'), '2');
  },

  async postcondition() {
    const page = await start();
    await page.click('#present');
    for (const id of ['cast-vote', 'vote-later', 'cast-vote', 'undo-vote', 'cast-vote']) await page.click('#' + id);
    assert.equal(await page.textContent('#vote-count'), '2 votes');
    await page.click('#show-next');
    const gap = page.locator('.clip-sequence .blank b');
    assert.equal(await gap.evaluate(el => getComputedStyle(el).opacity), '0');
    await page.click('#answers button[value="1"]');
    assert.equal(await page.locator('#answers [aria-pressed=true]').getAttribute('value'), '1');
    assert.equal(await page.locator('#answers .solution').getAttribute('value'), '2');
    assert.equal(await gap.evaluate(el => getComputedStyle(el).opacity), '1', 'Reduced motion shows the missing clip immediately');
    await page.click('#answers button[value="2"]');
    assert.equal(await page.locator('#answers .solution').getAttribute('aria-pressed'), 'true');
    assert.match(await page.textContent('#explain-answer'), /09:01.*09:02/);
    await page.click('#show-next');
    assert.equal(await page.locator('#show-bars .high').count(), 2);
    assert.match(await page.textContent('#show-reading'), /1 vote/);
  },

  async invariant() {
    const page = await start();
    await enter(page);
    const before = await contents(page, '#summary');
    const original = await page.inputValue('#guess');
    await page.click('#fill-gap');
    assert.equal(await page.textContent('#clip-total'), '4 clips, 1 visit');
    await page.click('#present');
    await page.click('#vote-later');
    await page.click('#cast-vote');
    await page.click('[aria-controls=evidence-scene]');
    assert.equal(await page.isVisible('#reveal-local'), true);
    assert.equal(await page.isHidden('#show-plot'), true);
    await page.click('#reveal-local');
    assert.equal(await page.locator('#show-bars .high').count(), 2);
    await closeRound(page);
    assert.equal(await page.inputValue('#guess'), original, 'Voting does not move the original dial');
    assert.equal(await contents(page, '#summary'), before);
    assert.equal(await page.textContent('#clip-total'), '4 clips, 1 visit');
  },

  async liveness() {
    const page = await start();
    await enter(page, '2027-02-01 12:00', '1');
    assert.match(await page.textContent('#comparison'), /averaged 1 visit per day/);
    assert.match(await page.textContent('#finding'), /1 visit in an hour/);
    await page.click('#present');
    await page.click('#cast-vote');
    await page.click('[aria-controls=evidence-scene]');
    await page.click('#reveal-local');
    assert.match(await page.textContent('#evidence-main'), /1 visit per hour/);
    await closeRound(page);
    await page.click('#present');
    assert.equal(await page.textContent('#vote-count'), '0 votes', 'New round starts empty');
    await page.click('[aria-controls=evidence-scene]');
    assert.equal(await page.isVisible('#reveal-local'), true, 'Ask again before showing results');
    await page.click('#end-show');
    await page.waitForFunction(() => document.activeElement.id === 'present');
    assert.equal(await page.textContent('#total'), '1');
  },

  async system() {
    const first = await start();
    assert.equal(await requestsWarning(first), false);
    await enter(first);
    await first.click('#open-log');
    assert.equal(await requestsWarning(first), true);
    const saved = await contents(first, '#save-log');
    assert.equal(saved.replaceAll('\r\n', '\n'), fixture);
    assert.equal(await requestsWarning(first), true, 'Requesting a download must not silence the private log warning');
    const next = await start();
    await next.click('#open-log');
    assert.equal(await next.inputValue('#entries'), '');
    await next.setInputFiles('#text-file', { name: 'practice.txt', mimeType: 'text/plain', buffer: Buffer.from(saved) });
    await next.waitForFunction(() => document.querySelector('#entries').value.length > 0);
    const reopened = await next.inputValue('#entries');
    assert.equal(reopened, fixture);
    await next.check('#complete');
    await next.click(submit);
    assert.equal(await next.textContent('#total'), '2');

    // Dismiss a correction before calculating. No surface should offer the old two visits.
    const corrected = reopened.replace('09:02', '09:01 09:02');
    await next.click('#open-log');
    await next.fill('#entries', corrected);
    await next.keyboard.press('Escape');
    await next.waitForSelector('#log', { state: 'hidden' });
    assert.equal(await next.isVisible('#recalculate'), true, 'Identify the changed log');
    assert.equal(await next.isHidden('#results'), true);
    assert.equal(await next.isHidden('#dial-result'), true);
    assert.equal(await next.locator('#hourly tr, #daily tr').count(), 0);
    assert.equal(await next.isDisabled('#summary'), true);
    assert.equal(await next.isDisabled('#export'), true);
    assert.equal(await requestsWarning(next), true);
    await next.click('#present');
    await next.click('[aria-controls=evidence-scene]');
    assert.match(await next.textContent('#evidence-title'), /log has changed/i);
    assert.equal(await next.isHidden('#reveal-local'), true);
    assert.equal(await next.isHidden('#show-plot'), true);
    await next.click('#end-show');
    await next.waitForFunction(() => document.activeElement.id === 'present');
    await next.click('#open-log');
    assert.equal(await next.inputValue('#entries'), corrected);
    assert.equal(await next.isChecked('#complete'), false);
    await next.check('#complete');
    await next.click(submit);
    assert.equal(await next.textContent('#total'), '1');
    assert.equal(await next.isHidden('#recalculate'), true);
    const day = Array(24).fill(0);
    day[8] = 1;
    const expected = { version: 1, days: [day, Array(24).fill(0)] };
    assert.deepEqual(JSON.parse(await contents(next, '#summary')), expected, 'Anonymous export after editing');
    const csv = await contents(next, '#export');
    assert.match(csv, /08:00,1,2,0\.500,1/);
    assert.ok(!csv.includes('2027-02-01'));
    assert.equal(await next.isHidden('#play'), true);
    await next.setInputFiles('#media', {
      name: 'practice.webp', mimeType: 'image/webp',
      buffer: await readFile(new URL('assets/robin.webp', source))
    });
    await next.waitForSelector('#frames img[src^="blob:"]');
    assert.deepEqual(JSON.parse(await contents(next, '#summary')), expected);
    next.once('dialog', dialog => dialog.accept());
    await next.click('#reset');
    assert.equal(await requestsWarning(next), false, 'Deliberately clearing the log removes the warning');
    assert.equal(await next.locator('#frames [src^="blob:"]').count(), 0);
    assert.equal(await next.inputValue('#entries'), '');
    assert.equal(await first.inputValue('#entries'), fixture);
    assert.equal(await requestsWarning(first), true, 'A different tab cannot silence the original warning');
  }
};

let current = 'launch';
try {
  browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  for (const name of process.argv.length > 2 ? process.argv.slice(2) : Object.keys(scenarios)) {
    current = name;
    assert.ok(Object.hasOwn(scenarios, name), 'Unknown browser check');
    await scenarios[name]();
    for (const { page, errors } of pages.splice(0)) {
      assert.deepEqual(errors, [], 'Browser errors or network requests');
      await page.context().close();
    }
    console.log('pass  ' + name + '. SAMPLED offline browser journey.');
  }
} catch (error) {
  const detail = error.message.split('\n')[0];
  const safe = /file:|[a-z]:[\\/]|\/Users\/|\/home\//i.test(detail) ? error.name : detail;
  console.error('FAIL  ' + current + '. ' + safe);
  process.exitCode = 1;
} finally {
  await browser?.close();
}
