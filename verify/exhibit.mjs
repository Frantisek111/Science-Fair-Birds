// Check the public source itself. Fields the page ignores are still visible to visitors.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const header = '// Reviewed public counts only. See STUDY.md before publishing a replacement.';

// Read the documented data literal without running a script or losing duplicate keys.
// Values use JSON syntax. The surrounding assignment also permits bare field names.
function readExhibit(source) {
  let text = source.trim();
  if (text.split(/\r?\n/, 1)[0] === header) text = text.slice(header.length);
  const match = /^\s*window\.exhibit\s*=\s*(\{[\s\S]*\})\s*;?\s*$/.exec(text);
  if (!match) throw Error('Expected only the public exhibit assignment.');
  const fields = [];
  const json = match[1].replace(/"(?:\\.|[^"\\])*"|[a-zA-Z_$][\w$]*|[{}]/g, (token, at, body) => {
    if (token === '{') fields.push(new Set());
    else if (token === '}') fields.pop();
    else if (/^\s*:/.test(body.slice(at + token.length))) {
      const key = token.startsWith('"') ? JSON.parse(token) : token;
      const keys = fields.at(-1);
      if (!keys || keys.has(key)) throw Error('Duplicate or misplaced field.');
      keys.add(key);
      return JSON.stringify(key);
    }
    return token;
  });
  return JSON.parse(json);
}

function requireField(ok, reason) {
  if (!ok) throw Error(reason);
}

function exactKeys(value, names, where) {
  requireField(value && typeof value === 'object' && !Array.isArray(value) &&
    Object.keys(value).length === names.length && names.every(k => Object.hasOwn(value, k)),
    'Unexpected or missing field in ' + where + '.');
}

// Names and captions can reveal a raw date even when the numeric table is anonymous.
const date = /(?:^|\D)(?:\d{4}[-./_]?\d{1,2}[-./_]?\d{1,2}(?:\d{6})?|\d{1,2}[-./_]\d{1,2}[-./_]\d{4})(?!\d)/;
const clean = value => typeof value === 'string' && value.trim() && !date.test(value);
const local = (value, type) => clean(value) && /^assets\/[a-zA-Z0-9_-]+\.[a-z0-9]+$/.test(value) && type.test(value);

function check(source) {
  const page = readExhibit(source);
  exactKeys(page, ['snapshot', 'photos', 'film'], 'exhibit');
  exactKeys(page.snapshot, ['version', 'days'], 'snapshot');
  const { version, days } = page.snapshot;
  requireField(version === 1 && Array.isArray(days) && days.length <= 366, 'Expected version 1 and up to 366 days.');
  for (const row of days) {
    requireField(Array.isArray(row) && row.length === 24 &&
      row.every(n => Number.isInteger(n) && n >= 0 && n <= 30), 'Each day needs 24 integer counts from 0 to 30.');
  }

  requireField(Array.isArray(page.photos), 'Expected a photo list.');
  for (const photo of page.photos) {
    exactKeys(photo, ['src', 'en', 'cs'], 'photo');
    requireField(local(photo.src, /\.(?:png|jpe?g|webp)$/), 'Expected a local image in assets/.');
    for (const text of [photo.en, photo.cs]) {
      requireField(clean(text) && /\p{L}/u.test(text) && !/(?:https?:|\/\/|data:|file:)/i.test(text),
        'Expected English and Czech photo descriptions without dates or links.');
    }
  }
  if (page.film !== null) {
    exactKeys(page.film, ['src', 'en', 'cs'], 'film');
    requireField(local(page.film.src, /\.mp4$/), 'Expected a local MP4 in assets/.');
    requireField(local(page.film.en, /\.vtt$/) && local(page.film.cs, /\.vtt$/) && page.film.en !== page.film.cs,
      'Expected two local WebVTT tracks.');
  }
}

// All examples are invented. Never echo a rejected value into a public verification log.
function examples() {
  const day = Array(24).fill(0);
  const busy = day.with(23, 30);
  const photo = { src: 'assets/bird.webp', en: 'Blue tit on a twig', cs: 'Sýkora na větvi' };
  const film = { src: 'assets/flight.mp4', en: 'assets/en.vtt', cs: 'assets/cs.vtt' };
  const empty = { snapshot: { version: 1, days: [] }, photos: [], film: null };
  const sample = changes => 'window.exhibit = ' + JSON.stringify({ ...empty, ...changes }) + ';';
  const rows = days => ({ snapshot: { version: 1, days } });
  check(sample({}));
  check(sample({ ...rows([day, busy]), photos: [photo], film }));
  check(sample(rows(Array(366).fill(day))));
  const bad = [
    { owner: 'demo' }, { snapshot: { ...empty.snapshot, dates: ['2028-04-04'] } },
    { snapshot: { version: 2, days: [] } }, rows(null), rows(Array(367).fill(day)),
    rows([day.slice(1)]), rows([[...day, 0]]), rows([{ date: '2028-04-04', counts: day }]),
    ...[-1, 31, 0.5, '1', null, true].map(n => rows([day.with(7, n)])),
    { photos: {} }, { photos: [{ ...photo, owner: 'demo' }] },
    { photos: [{ ...photo, en: ' ' }] }, { photos: [{ ...photo, cs: 'Pták 2028-04-04' }] },
    ...['https://example.org/a.jpg', '//example.org/a.jpg', 'assets/../a.jpg', 'assets/20280404.jpg',
      'assets/a.jpg?q=1', 'assets/a.mp4'].map(src => ({ photos: [{ ...photo, src }] })),
    { film: { ...film, src: 'https://example.org/flight.mp4' } },
    { film: { ...film, src: 'assets/flight.webm' } },
    { film: { ...film, cs: 'assets/a.jpg' } }, { film: { ...film, en: '//example.org/en.vtt' } },
    { film: { ...film, cs: film.en } }, { film: { src: film.src, en: film.en } }, { film: { ...film, date: '2028-04-04' } }
  ];
  for (const item of bad) assert.throws(() => check(sample(item)));
  assert.throws(() => check(header + sample({})));
  assert.throws(() => check(sample({}) + ' window.exhibit.photos = [];'));
  assert.throws(() => check(sample({}).replace('"film":', 'film: null, "film":')));
}

try {
  check(readFileSync(new URL('../docs/observations.js', import.meta.url), 'utf8'));
  examples();
  console.log('pass  exhibit. SAMPLED public file, anonymous count rows and bilingual local media.');
} catch (error) {
  const reason = error.constructor === Error && !error.code ? error.message : 'Check the file syntax and sample cases.';
  console.error('FAIL  exhibit. ' + reason);
  process.exitCode = 1;
}
