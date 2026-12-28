/* One method for the exhibit and its tests. Never convert camera wall times to browser time. */
(function () {
  'use strict';

  const HOURS = 24;
  const emptyDay = () => Array(HOURS).fill(0);
  const two = n => String(n).padStart(2, '0');
  const hour = h => two(h % HOURS) + ':00';
  const interval = h => hour(h) + '–' + hour(h + 1);

  class LogError extends Error {
    constructor(code, line) {
      super(code);
      this.line = line;
    }
  }

  // UTC arithmetic only numbers the calendar days, including leap days.
  function ordinal(date, line) {
    const value = new Date(date + 'T00:00:00Z');
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(value.getTime()) ||
        value.toISOString().slice(0, 10) !== date) {
      throw new LogError('date', line);
    }
    return value.getTime() / 86400000;
  }

  function analyse(log) {
    if (!log.trim()) throw new LogError('empty');
    if (log.length > 2000000) throw new LogError('size');
    const days = new Map();
    const lines = log.trimEnd().split(/\r?\n/);
    let minutes = 0;
    for (const [index, raw] of lines.entries()) {
      const row = raw.trim();
      if (!row || (index === 0 && /^(?:date[,;\t]time|timestamp)$/i.test(row))) continue;
      const line = index + 1;
      const match = /^(\d{4}-\d{2}-\d{2})(?:T|[\s,;]+)(.*)$/.exec(row);
      if (!match) throw new LogError('format', line);
      const [, date, values] = match;
      const number = ordinal(date, line);
      const day = days.get(number) || { date, times: new Set(), quiet: false };
      if (values === '0') {
        if (day.times.size) throw new LogError('conflict', line);
        day.quiet = true;
      } else {
        if (day.quiet) throw new LogError('conflict', line);
        for (const time of values.split(/[\s,;]+/)) {
          const parts = /^([01]?\d|2[0-3]):([0-5]\d)(?::[0-5]\d)?$/.exec(time);
          if (!parts) throw new LogError('time', line);
          day.times.add(Number(parts[1]) * 60 + Number(parts[2]));
        }
      }
      days.set(number, day);
      if (days.size > 366) throw new LogError('size', line);
    }
    if (!days.size) throw new LogError('empty');

    const dates = [];
    const rows = [];
    let last = -Infinity;
    for (const [number, day] of [...days].sort(([a], [b]) => a - b)) {
      dates.push(day.date);
      const counts = emptyDay();
      minutes += day.times.size;
      for (const minute of [...day.times].sort((a, b) => a - b)) {
        const absolute = number * 1440 + minute;
        // Count only starts. A run can continue across an hour or midnight.
        if (absolute - last >= 2) counts[Math.floor(minute / 60)]++;
        last = absolute;
      }
      rows.push(counts);
    }
    return { ...summarise({ version: 1, days: rows }), dates, minutes };
  }

  // A quiet day stays in the denominator, but has no busiest hour.
  function peakHours(counts) {
    const high = Math.max(...counts);
    return high ? counts.flatMap((n, i) => n === high ? [i] : []) : [];
  }

  function summarise(snapshot) {
    const rows = snapshot?.days;
    // At most 30 distinct starts fit in an hour with a blank minute between visits.
    if (snapshot?.version !== 1 || !Array.isArray(rows) || rows.length > 366 ||
        Array.from(rows).some(row => !Array.isArray(row) || row.length !== HOURS ||
          Array.from(row).some(n => !Number.isInteger(n) || n < 0 || n > 30))) {
      throw new LogError('snapshot');
    }
    const totals = emptyDay();
    const active = emptyDay();
    const dailyLeads = emptyDay();
    const sharedLeads = emptyDay();
    for (const row of rows) {
      const top = peakHours(row);
      for (const i of top) {
        dailyLeads[i]++;
        if (top.length > 1) sharedLeads[i]++;
      }
      row.forEach((n, i) => {
        totals[i] += n;
        if (n > 0) active[i]++;
      });
    }
    const visits = totals.reduce((sum, n) => sum + n, 0);
    const peaks = peakHours(totals);
    const means = totals.map(n => rows.length ? n / rows.length : null);
    return { rows, totals, active, means, visits, peaks, dailyLeads, sharedLeads };
  }

  // Strict filename recognition only. File modification times often describe a download.
  function filenameRecord(filename) {
    const stamp = /(?:^|[^0-9])(\d{4})-?(\d{2})-?(\d{2})[T_ -](\d{2})[-:]?(\d{2})[-:]?(\d{2})(?=\.[a-z0-9]+$)/i.exec(filename);
    if (!stamp) return null;
    const [, y, m, d, hh, mm, ss] = stamp;
    const record = y + '-' + m + '-' + d + ' ' + hh + ':' + mm + ':' + ss;
    try {
      analyse(record);
      return record;
    } catch {
      return null;
    }
  }

  function csv(report) {
    const rows = [
      ['Hour start', 'Visits', 'Full days', 'Mean visits per day in hour', 'Days with visits'],
      ...report.totals.map((n, i) => [hour(i), n, report.rows.length, report.means[i]?.toFixed(3) ?? '', report.active[i]]),
      [],
      ['Day', ...report.totals.map((_, h) => hour(h)), 'Visits'],
      ...report.rows.map((row, i) => [i + 1, ...row, row.reduce((sum, n) => sum + n, 0)])
    ];
    return rows.map(row => row.join(',')).join('\r\n') + '\r\n';
  }

  function snapshot(report) {
    return JSON.stringify({ version: 1, days: report.rows });
  }

  const api = { analyse, summarise, peakHours, filenameRecord, hour, interval, csv, snapshot };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else window.Daybreak = api;
})();
