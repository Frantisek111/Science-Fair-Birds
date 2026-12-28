'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { analyse, summarise, peakHours, csv, snapshot, interval, filenameRecord } = require('../docs/analysis.js');

test('unordered clips, repeated minutes and runs spanning hours count once at the start', () => {
  const report = analyse('2027-02-01 09:00:15 08:59 09:02 09:03 09:00:59\n2027-02-01 09:02');
  assert.equal(report.minutes, 4);
  assert.equal(report.visits, 2);
  assert.deepEqual(report.peaks, [8, 9]);
  assert.equal(report.rows.length, 1);
  assert.equal(report.rows[0][9], 1);
});

test('midnight continuity, leap day and missing dates', () => {
  const report = analyse('2028-03-01 00:00 00:01\n2028-02-29 23:59\n2028-03-03 00:00');
  assert.equal(report.visits, 2);
  assert.deepEqual(report.dates, ['2028-02-29', '2028-03-01', '2028-03-03']);
  assert.equal(report.rows[1][0], 0);
  assert.equal(report.rows[2][0], 1);
  assert.equal(interval(23), '23:00–00:00');
});

test('each confirmed quiet day counts once in the denominator', () => {
  const report = analyse('date,time\r\n2026-03-01,07:22\r\n2026-03-02,0\r\n2026-03-02,0');
  assert.equal(report.means[7], 0.5);
  assert.equal(report.active[7], 1);
  assert.deepEqual(report.peaks, [7]);
  assert.deepEqual(analyse('2026-01-01 0').peaks, []);
  assert.equal(summarise({ version: 1, days: [] }).means[6], null);
});

test('a high mean can come from one busy day, and a daily tie counts once per hour', () => {
  const report = analyse([
    '2027-02-01 07:10 07:12 07:14 07:16',
    '2027-02-02 09:00',
    '2027-02-03 09:05 11:10',
    '2027-02-04 0'
  ].join('\n'));
  assert.deepEqual(report.peaks, [7]);
  assert.equal(report.means[7], 1);
  assert.equal(report.dailyLeads[7], 1);
  assert.equal(report.sharedLeads[7], 0);
  assert.equal(report.dailyLeads[9], 2);
  assert.equal(report.sharedLeads[9], 1);
  assert.equal(report.dailyLeads[11], 1);
  assert.equal(report.sharedLeads[11], 1);
  assert.equal(report.dailyLeads[0], 0);
  const data = JSON.parse(snapshot(report));
  assert.deepEqual(Object.keys(data), ['version', 'days']);
  const published = summarise(data);
  assert.deepEqual(published.dailyLeads, report.dailyLeads);
  assert.deepEqual(published.sharedLeads, report.sharedLeads);
});

test('all positive hours may share first place, but a quiet day has no leader', () => {
  const day = value => Array(24).fill(value);
  const report = summarise({ version: 1, days: [day(1), day(0)] });
  assert.equal(report.peaks.length, 24);
  assert.deepEqual(report.dailyLeads, day(1));
  assert.deepEqual(report.sharedLeads, day(1));
  const quiet = summarise({ version: 1, days: [day(0)] });
  assert.deepEqual(quiet.dailyLeads, day(0));
  assert.deepEqual(quiet.sharedLeads, day(0));
});

test('hour ranking also works for an audience poll without turning votes into visit records', () => {
  const votes = Array(24).fill(0);
  assert.deepEqual(peakHours(votes), []);
  votes[23] = votes[0] = 45;
  assert.deepEqual(peakHours(votes), [0, 23]);
  votes[23]++;
  assert.deepEqual(peakHours(votes), [23]);
  assert.throws(() => summarise({ version: 1, days: [votes] }), /snapshot/);
});

test('valid local timestamps stay in the camera hour', () => {
  const report = analyse('timestamp\n2026-03-03T07:15:48\n2026-03-03;7:26\n2026-03-03\t23:59');
  assert.equal(report.visits, 3);
  assert.equal(report.totals[7], 2);
  assert.deepEqual(report.peaks, [7]);
});

test('bad input fails as a whole, with the original line number', () => {
  for (const [row, reason] of [
    ['2027-02-29 12:00', 'date'], ['2027-04-31 12:00', 'date'],
    ['2027-03-01 24:00', 'time'], ['2027-03-01 07:60', 'time'],
    ['2027-03-01 07:20:60', 'time'], ['2027-03-01T07:00Z', 'time'],
    ['2027-03-01 0', 'conflict'], ['2027-03-01', 'format'],
    ['=SUM(A1)', 'format'], ['2027-03-01 07:00+02:00', 'time']
  ]) {
    assert.throws(() => analyse('2027-03-01 07:14\n' + row), { message: reason, line: 2 });
  }
  assert.throws(() => analyse('timestamp\n'), /empty/);
  assert.throws(() => analyse('2027-03-01 0\n2027-03-01 11:10'), /conflict/);
  assert.throws(() => analyse('x'.repeat(2000001)), /size/);
});

test('public counts exclude dates, filenames and timestamps and reconstruct the table', () => {
  const report = analyse('2025-11-04 10:34 16:03 16:06\n2025-11-05 0');
  const publicFile = snapshot(report);
  const table = csv(report);
  for (const text of [publicFile, table]) assert.doesNotMatch(text, /2025|10:34|16:03|16:06/);
  assert.deepEqual(summarise(JSON.parse(publicFile)).totals, report.totals);
  assert.match(table, /16:00,2,2,1.000,1/);
  assert.match(table, /Day,00:00,01:00/);
});

test('rejects invalid public totals', () => {
  for (const value of [-1, 0.1, 31, '2', undefined]) {
    assert.throws(() => summarise({ version: 1, days: [Array(24).fill(value)] }), /snapshot/);
  }
  for (const value of [null, {}, {version: 2, days: []}, {version: 1, days: [[0]]}]) {
    assert.throws(() => summarise(value), /snapshot/);
  }
});

test('only an unambiguous supported filename suggests an editable time', () => {
  assert.equal(filenameRecord('MyBird_20270207_143204.mp4'), '2027-02-07 14:32:04');
  assert.equal(filenameRecord('2027-02-07 14-32-04.JPG'), '2027-02-07 14:32:04');
  for (const name of ['IMG_0134.jpg', '20270101_252020.mp4', '20270332_060001.jpg', '2027-01-01T01:00:00Z.mp4']) {
    assert.equal(filenameRecord(name), null);
  }
});
