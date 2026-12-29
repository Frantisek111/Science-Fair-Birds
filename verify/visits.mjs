// Small, deterministic model of the study. All dates and clips here are invented.
// No DOM, I/O, network, camera, system clock or external dependency is involved.
import assert from 'node:assert/strict';
import study from '../docs/analysis.js';

const { analyse, summarise, csv, snapshot } = study;
const dates = ['2028-02-29', '2028-03-01', '2028-03-02'];
const minutes = [539, 540, 541, 542, 1439, 1440, 1441, 1442]; // 08:59 and 23:59, plus three minutes each
const states = 2 ** minutes.length;
const slots = Array.from({ length: 24 }, (_, i) => i);
const pad = n => String(n).padStart(2, '0');
const time = m => pad(Math.floor(m / 60) % 24) + ':' + pad(m % 60);
const sum = items => items.reduce((a, b) => a + b, 0);
const leaders = row => slots.filter(i => row[i] > 0 && row.every(n => n <= row[i]));

// A minute starts a visit exactly when its immediate predecessor is absent.
// Use membership in a fixed grid, independent of the application's ordered scan.
function world(mask) {
  const clips = minutes.filter((_, i) => mask & (1 << i));
  const starts = clips.filter(m => !clips.includes(m - 1));
  const log = [];
  const rows = dates.map((date, day) => {
    const present = clips.filter(m => Math.floor(m / 1440) === day);
    log.push(date + ' ' + (present.map(time).join(' ') || '0'));
    return slots.map(h => starts.filter(m => Math.floor(m / 60) === day * 24 + h).length);
  });
  return { mask, clips, rows, log: log.join('\n') };
}

function expectSummary(report, rows) {
  const columns = slots.map(h => rows.map(row => row[h]));
  const totals = columns.map(sum);
  const daily = rows.map(leaders);
  assert.deepEqual(report.rows, rows);
  assert.deepEqual(report.totals, totals);
  assert.equal(report.visits, sum(totals));
  assert.deepEqual(report.means, totals.map(n => rows.length ? n / rows.length : null));
  assert.deepEqual(report.active, columns.map(c => c.filter(n => n > 0).length));
  assert.deepEqual(report.peaks, leaders(totals));
  assert.deepEqual(report.dailyLeads, slots.map(h => daily.filter(a => a.includes(h)).length));
  assert.deepEqual(report.sharedLeads, slots.map(h => daily.filter(a => a.includes(h) && a.length > 1).length));
}

function rejectsInvalidInputs() {
  const date = dates[0];
  const check = (row, message) => {
    assert.throws(() => analyse(date + ' 09:00\n' + row), { message, line: 2 });
  };
  for (const bad of ['24:00', '-1:00', '09:60', '9.5:30', '12:00:60', '05:40Z']) check(date + ' ' + bad, 'time');
  for (const bad of ['2027-02-29', '2028-00-01', '2028-13-01', '2028-04-31']) check(bad + ' 09:00', 'date');
  check(date + ' 0', 'conflict');
  check(date, 'format');
  assert.throws(() => analyse(date + ' 0\n' + date + ' 09:00'), { message: 'conflict', line: 2 });
  for (const empty of ['', '  ', 'timestamp\n']) assert.throws(() => analyse(empty), { message: 'empty' });
  assert.throws(() => analyse((date + ' 0').padEnd(2000001)), { message: 'size' });
  const calendar = Array.from({ length: 367 }, (_, i) => new Date(Date.UTC(2028, 0, i + 1)).toISOString().slice(0, 10) + ' 0');
  assert.equal(analyse(calendar.slice(0, 366).join('\n')).rows.length, 366);
  assert.throws(() => analyse(calendar.join('\n')), { message: 'size', line: 367 });
  const day = n => Array(24).fill(n);
  for (const bad of [-1, 0.5, 31, '1', null, NaN, Infinity]) {
    assert.throws(() => summarise({ version: 1, days: [day(bad)] }), { message: 'snapshot' });
  }
  for (const bad of [null, { version: 2, days: [] }, ...[[[]], [Array(23).fill(0)], [Array(25).fill(0)],
    [Array(24)], Array(367).fill(day(0))].map(days => ({ version: 1, days }))]) {
    assert.throws(() => summarise(bad), { message: 'snapshot' });
  }
  expectSummary(summarise({ version: 1, days: [] }), []);
  expectSummary(summarise({ version: 1, days: [day(0), day(30)] }), [day(0), day(30)]);
}

const properties = {
  state({ log, clips }) {
    const report = analyse(log);
    assert.deepEqual(report.dates, dates);
    assert.equal(report.minutes, clips.length);
    assert.equal(report.rows.length, dates.length);
    for (const row of report.rows) {
      assert.equal(row.length, 24);
      assert.ok(Array.from(row).every(n => Number.isInteger(n) && n >= 0 && n <= 30));
    }
  },

  transition({ mask }) {
    for (let bit = 0; bit < minutes.length; bit++) {
      // Toggle a single minute. This includes joining two runs, splitting them and changing the starting hour.
      const next = world(mask ^ (1 << bit));
      assert.deepEqual(analyse(next.log).rows, next.rows, 'transition to mask ' + next.mask);
    }
  },

  postcondition({ log, rows }) {
    expectSummary(analyse(log), rows);
  },

  invariant({ log }) {
    const original = analyse(log);
    const lines = log.split('\n');
    const shuffled = lines.map(line => {
      const [date, ...times] = line.split(' ');
      return [date, ...times.reverse()].join(' ');
    }).reverse();
    assert.deepEqual(analyse([...shuffled, ...lines].join('\n')), original);
    const withoutQuietDay = analyse(lines.slice(0, -1).join('\n'));
    for (const key of ['visits', 'totals', 'active', 'peaks', 'dailyLeads', 'sharedLeads']) {
      assert.deepEqual(withoutQuietDay[key], original[key]);
    }
    assert.deepEqual(original.means, withoutQuietDay.totals.map(n => n / 3));
    assert.deepEqual(withoutQuietDay.means, original.totals.map(n => n / 2));
  },

  liveness({ log, rows }) {
    // All operations are synchronous. Each finite input must reach a readable, complete report.
    const wire = JSON.parse(snapshot(analyse(log)));
    const restored = summarise(wire);
    assert.deepEqual(restored.rows, rows);
    assert.equal(restored.means.length, 24);
    assert.equal(restored.visits, sum(rows.map(sum)));
  },

  system({ log, rows }) {
    const local = analyse(log);
    const wire = JSON.parse(snapshot(local));
    assert.deepEqual(wire, { version: 1, days: rows });
    const published = summarise(wire);
    expectSummary(published, rows);
    const table = csv(local);
    assert.equal(csv(published), table);
    const lines = table.trimEnd().split('\r\n');
    assert.equal(lines.length, 27 + rows.length);
    for (const h of slots) {
      const col = rows.map(row => row[h]);
      assert.equal(lines[1 + h], [time(h * 60), sum(col), rows.length,
        (sum(col) / rows.length).toFixed(3), col.filter(Boolean).length].join(','));
    }
    rows.forEach((row, i) => assert.equal(lines[27 + i], [i + 1, ...row, sum(row)].join(',')));
  }
};

let current = 'initial state';
const names = ['precondition', ...Object.keys(properties)];
try {
  for (const name of process.argv.length > 2 ? process.argv.slice(2) : names) {
    if (!names.includes(name)) throw new Error('Choose a property from ' + names.join(', '));
    if (name === 'precondition') {
      current = 'precondition';
      rejectsInvalidInputs();
      console.log('pass  precondition. SAMPLED invalid logs, calendar and snapshot boundaries.');
      continue;
    }
    for (let i = 0; i < states; i++) {
      current = name + ' mask ' + i;
      properties[name](world(i));
    }
    const count = name === 'transition' ? states * minutes.length + ' minute toggles' : states + ' clip patterns';
    console.log('pass  ' + name + '. EXHAUSTIVE for ' + count + ' on the eight-minute model.');
  }
} catch (error) {
  // A mutation report can be shared without exposing user names or the local checkout path.
  console.error('FAIL  ' + current + '. ' + error.message);
  process.exitCode = 1;
}
