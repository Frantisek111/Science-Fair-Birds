'use strict';

const $ = id => document.getElementById(id);
const { analyse, summarise, peakHours, csv, snapshot, interval, filenameRecord, hour } = window.Daybreak;
const exhibit = window.exhibit;
let language = new URLSearchParams(location.search).get('lang') === 'cs' ? 'cs' : 'en';
const t = (en, cs) => language === 'cs' ? cs : en;
const copy = [...document.querySelectorAll('[data-cs]')].map(el => [el, el.textContent]);
const format = (n, digits = 0) => new Intl.NumberFormat(language, {
  maximumFractionDigits: digits, minimumFractionDigits: digits
}).format(n);
const meanLabel = n => format(n, n > 0 && n < 0.01 ? 3 : 2);
// Use the displayed average for agreement, including numbers rounded to 1.
const englishMeanVisits = label => Number(label) === 1 ? '1 visit' : label + ' visits';
function node(tag, value) {
  const item = document.createElement(tag);
  if (value !== undefined) item.textContent = value;
  return item;
}

const birds = [
  ['robin', 'European robin', 'Červenka obecná', 'Erithacus rubecula',
    'Look at the patch of orange. It runs from the face down to the chest.',
    'Všimni si oranžové skvrny. Táhne se od tváře až na hruď.'],
  ['blue-tit', 'Eurasian blue tit', 'Sýkora modřinka', 'Cyanistes caeruleus',
    'A dark stripe runs through the eye, just below the blue cap. Look for the bright yellow belly.',
    'Pod modrou čepičkou vede přes oko tmavý proužek. Všimni si zářivě žlutého bříška.'],
  ['woodpecker', 'Great spotted woodpecker', 'Strakapoud velký', 'Dendrocopos major',
    'Follow the rows of white spots down the black wing. Can you see the red patch under the tail?',
    'Na černém křídle si všimni řad bílých skvrn. Vidíš i červenou skvrnu pod ocasem?']
];
let birdIndex = 0;
function showBird(index) {
  birdIndex = (index + birds.length) % birds.length;
  const [file, en, cs, latin, clueEn, clueCs] = birds[birdIndex];
  $('bird').textContent = t(en, cs);
  $('latin').textContent = latin;
  $('feature').textContent = t(clueEn, clueCs);
  $('enlarge').setAttribute('aria-label', t('Enlarge AI illustration of a ' + en, 'Zvětšit ilustraci AI – ' + cs));
  $('current').textContent = String(birdIndex + 1);
  $('gallery').dataset.bird = birdIndex;
  $('portrait').alt = t('AI illustration of a ' + en, 'Ilustrace AI – ' + cs);
  const src = 'assets/' + file + '.webp';
  if ($('portrait').getAttribute('src') !== src) {
    $('portrait').src = src;
    $('portrait').hidden = $('enlarge').hidden = false;
  }
}
$('portrait').onerror = () => {
  $('portrait').hidden = $('enlarge').hidden = $('mark').hidden = true;
  markBird(false);
};
$('portrait').onload = () => { $('mark').hidden = false; };
function markBird(visible) {
  $('mark').setAttribute('aria-pressed', String(visible));
  $('gallery').classList.toggle('marked', visible);
}
$('mark').onclick = () => markBird($('mark').getAttribute('aria-pressed') !== 'true');
$('meet-tit').onclick = () => showBird(1);
$('enlarge').onclick = () => {
  const image = node('img');
  image.alt = $('portrait').alt;
  image.src = $('portrait').src;
  view(image.alt, image);
};
$('prev').onclick = () => showBird(birdIndex - 1);
$('next').onclick = () => showBird(birdIndex + 1);
document.querySelector('.pager').onkeydown = event => {
  if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
    event.preventDefault();
    showBird(birdIndex + (event.key === 'ArrowLeft' ? -1 : 1));
  }
};

// Use the same section links on the desktop toolbar and compact bottom bar.
const chapters = Array.from($('navigation').querySelectorAll('a'), link => ({
  link, section: document.getElementById(link.hash.slice(1))
}));
const mast = document.querySelector('.mast');
const readingLine = () => Math.min(180, window.innerHeight * 0.32);
let selectedChapter = '';
let pendingFrame = false;
function currentChapter() {
  pendingFrame = false;
  const line = readingLine();
  let current = chapters[0];
  for (const chapter of chapters) {
    if (chapter.section.getBoundingClientRect().top <= line) current = chapter;
  }
  mast.classList.toggle('scrolled', window.scrollY > 24);
  if (selectedChapter === current.section.id) return;
  selectedChapter = current.section.id;
  for (const { link } of chapters) {
    if (link === current.link) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
function scheduleChapter() {
  if (!pendingFrame) {
    pendingFrame = true;
    requestAnimationFrame(currentChapter);
  }
}
window.addEventListener('scroll', scheduleChapter, { passive: true });
window.addEventListener('resize', scheduleChapter);
if ('ResizeObserver' in window) {
  const sizeObserver = new ResizeObserver(scheduleChapter);
  for (const { section } of chapters) sizeObserver.observe(section);
}

// A prediction never enters the log or the public summary.
function clockFace() {
  const ns = 'http://www.w3.org/2000/svg';
  const ticks = $('ticks');
  for (let i = 0; i < 96; i++) {
    const mark = document.createElementNS(ns, 'line');
    const major = i % 4 === 0;
    for (const [key, value] of Object.entries({
      x1: 300, x2: 300, y1: 21, y2: major ? 40 : i % 2 === 0 ? 33 : 28,
      transform: 'rotate(' + i * 3.75 + ' 300 300)',
      'stroke-width': major ? 2.5 : 1.5, 'stroke-linecap': 'round', opacity: major ? 1 : 0.7
    })) mark.setAttribute(key, value);
    ticks.append(mark);
    if (i % 8 === 0) {
      const label = document.createElementNS(ns, 'text');
      const angle = i * Math.PI / 48;
      label.setAttribute('x', 300 + 241 * Math.sin(angle));
      label.setAttribute('y', 300 - 241 * Math.cos(angle));
      label.textContent = hour(i / 4).slice(0, 2);
      ticks.append(label);
    }
  }
}

// A symbolic day across the cover. No location, weather or camera time is used.
const skyPalette = [
  ['#111e39', '#44616e'], ['#152747', '#486476'], ['#202f54', '#536c86'],
  ['#323959', '#726b83'], ['#455376', '#d3937b'], ['#61677a', '#f4ab69'],
  ['#9a8d85', '#ffcc75'], ['#c5b4a1', '#ffe2a1'], ['#a4b9b1', '#ffe5ae'],
  ['#93b7ba', '#fce8b6'], ['#85b1b8', '#fce8b6'], ['#749fae', '#f9e5b3'],
  ['#719fae', '#fae8b9'], ['#78a7b3', '#f4e3ba'], ['#83a8b1', '#f5e3b4'],
  ['#9baca5', '#ffdea2'], ['#b2a497', '#ffd495'], ['#ad8171', '#ffba67'],
  ['#826070', '#fca761'], ['#565975', '#e28865'], ['#384565', '#aa7883'],
  ['#202e52', '#677593'], ['#152a48', '#586e7b'], ['#11213b', '#4a6672']
];
function illustrateHour(h) {
  const [high, low] = skyPalette[h];
  const lightStyle = $('home').style;
  lightStyle.setProperty('--zenith', high);
  lightStyle.setProperty('--horizon', low);
  const sunUp = h >= 6 && h <= 18;
  const phase = ((h + (sunUp ? 0 : 12)) % 24 - 12) * Math.PI / 12;
  const x = 200 + Math.sin(phase) * 142;
  const y = 206 - Math.cos(phase) * 140;
  const light = Math.max(0, Math.min(1, (8 - Math.abs(12 - h)) / 4));
  $(sunUp ? 'sun' : 'moon').setAttribute('transform', 'translate(' + x + ' ' + y + ')');
  $('moon').setAttribute('opacity', sunUp ? 0 : 1);
  $('sun').setAttribute('opacity', sunUp ? 1 : 0);
  $('stars').setAttribute('opacity', 1 - light);
  lightStyle.setProperty('--forest-light', 0.35 + light * 0.65);
}

function predictionTracks() {
  for (const id of ['student-track', 'visitor-track']) {
    $(id).replaceChildren(...Array.from({ length: 24 }, () => node('span')));
  }
  $('student-track').children[7].className = 'picked';
}
function compareHours(h) {
  const track = $('visitor-track');
  track.querySelector('.picked')?.classList.remove('picked');
  track.children[h].className = 'picked';
  const distance = Math.abs(h - 7);
  const en = distance + (distance === 1 ? ' hour' : ' hours');
  const cs = distance + (distance === 1 ? ' hodinu' : distance < 5 ? ' hodiny' : ' hodin');
  $('difference').textContent = h === 7 ? t('We picked the same hour.', 'Máme stejný tip.') :
    t('Your pick is ' + en + (h > 7 ? ' later.' : ' earlier.'),
      'Tvůj tip je o ' + cs + (h > 7 ? ' později.' : ' dříve.'));
}

function guess() {
  const h = Number($('guess').value);
  const time = interval(h);
  $('hand').setAttribute('transform', 'rotate(' + h * 15 + ' 300 300)');
  $('guess-value').value = time;
  $('dial-time').textContent = time;
  illustrateHour(h);
  compareHours(h);
  $('guess').setAttribute('aria-valuetext', time);
  const reading = $('dial-result');
  reading.hidden = !report?.rows.length;
  if (reading.hidden) {
    reading.textContent = '';
    $('comparison').textContent = '';
    $('compare-label').textContent = t('Compare predictions', 'Porovnat tipy');
    return;
  }
  $('compare-label').textContent = t('Compare with results', 'Porovnat s výsledky');
  const mean = meanLabel(report.means[h]);
  reading.textContent = t('Mean visits at this hour · ', 'Průměrný počet návštěv v této hodině · ') + mean;
  let finding = '';
  if (report.peaks.includes(h)) {
    finding = report.peaks.length === 1 ?
      t(' That was the busiest hour.', ' Byla to nejrušnější hodina.') :
      t(' That hour shared the lead.', ' Tato hodina patřila k nejrušnějším.');
  }
  $('comparison').textContent = t(
    'The hour on the dial (' + time + ') averaged ' + englishMeanVisits(mean) + ' per day.',
    'V hodině na ciferníku (' + time + ') byl průměrný počet návštěv za den ' + mean + '.'
  ) + finding;
}
function setHour(value) {
  const next = (value + 24) % 24;
  if (Number($('guess').value) === next) return;
  $('guess').value = next;
  guess();
}
const ring = $('ring');
let dialGesture = null;
function dialFromPointer(event) {
  const box = $('clock').getBoundingClientRect();
  const x = event.clientX - box.left - box.width / 2;
  const y = event.clientY - box.top - box.height / 2;
  // Holding a pointer over the centre has no meaningful direction.
  if (Math.hypot(x, y) < box.width / 5) return;
  setHour(Math.round(Math.atan2(x, -y) * 12 / Math.PI));
}
ring.onpointerdown = event => {
  if (!event.isPrimary || event.button !== 0 || dialGesture) return;
  // The compatibility mousedown would move focus back off the native range.
  event.preventDefault();
  ring.setPointerCapture(event.pointerId);
  dialGesture = { id: event.pointerId, initial: Number($('guess').value) };
  $('guess').focus({ preventScroll: true });
  dialFromPointer(event);
};
ring.onpointermove = event => {
  if (dialGesture?.id === event.pointerId && ring.hasPointerCapture(event.pointerId)) dialFromPointer(event);
};
ring.onpointercancel = event => {
  // Pinch zoom and other browser gestures can begin on a numbered hour.
  if (dialGesture?.id !== event.pointerId) return;
  setHour(dialGesture.initial);
  dialGesture = null;
};
ring.onpointerup = ring.onlostpointercapture = event => {
  if (dialGesture?.id === event.pointerId) dialGesture = null;
};
$('guess').oninput = guess;
$('guess').onkeydown = event => {
  const step = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[event.key];
  if (!step || event.altKey || event.ctrlKey || event.metaKey) return;
  event.preventDefault();
  setHour(Number($('guess').value) + step);
};
$('earlier').onclick = () => setHour(Number($('guess').value) - 1);
$('later').onclick = () => setHour(Number($('guess').value) + 1);
$('compare').onclick = () => {
  if (report?.rows.length) {
    $('inspect').value = $('guess').value;
    inspect();
  }
};

let report;
let local = false;
function dayPattern(data, h) {
  const days = data.rows.length;
  const leads = data.dailyLeads[h];
  const ties = data.sharedLeads[h];
  if (days === 1) return t(
    'One full day so far. I need more days to see if the pattern repeats.',
    'Zatím mám jeden celý den. K ověření, zda se průběh opakuje, potřebuji víc dnů.'
  );
  if (!leads) return t(
    'This hour didn’t lead on any of the ' + days + ' days.',
    'Ani jednou za ' + days + (days < 5 ? ' dny' : ' dnů') + ' nebyla tato hodina nejrušnější.'
  );
  const summary = t(
    'This hour led on ' + leads + ' of ' + days + ' days.',
    'Tato hodina byla na prvním místě ' + leads + '× za ' + days + (days < 5 ? ' dny.' : ' dnů.')
  );
  return summary + (ties ? t(
    ' That includes ' + ties + (ties === 1 ? ' tie.' : ' ties.'),
    ' Z toho se o první místo dělila ' + ties + '×.'
  ) : '');
}

function inspect() {
  if (!report?.rows.length) return;
  const h = Number($('inspect').value);
  const mean = meanLabel(report.means[h]);
  const count = format(report.totals[h]);
  const peak = report.peaks.includes(h) ? t('  ·  Peak hour', '  ·  Nejrušnější hodina') : '';
  $('inspect').setAttribute('aria-valuetext', interval(h));
  $('hour-readout').value = interval(h) + '  ·  ' +
    t('Mean ' + mean + '  ·  Total visits ' + count, 'Průměr ' + mean + '  ·  Návštěvy celkem ' + count) + peak;
  $('daily-pattern').textContent = dayPattern(report, h);
  Array.from($('bars').children).forEach((el, i) => el.classList.toggle('selected', h === i));
}
$('inspect').oninput = inspect;
function rowOf(values) {
  const row = node('tr');
  const label = node('th', values[0]);
  label.scope = 'row';
  row.append(label, ...values.slice(1).map(value => node('td', value)));
  return row;
}
function renderTables() {
  const max = Math.max(...report.means) || 1;
  $('scale').replaceChildren(...[meanLabel(max), meanLabel(max / 2), '0'].map(n => node('span', n)));
  $('hourly').replaceChildren();
  $('daily').replaceChildren();
  $('bars').replaceChildren();
  report.totals.forEach((value, i) => {
    const slot = node('div');
    const bar = node('i');
    bar.style.height = (100 * report.means[i] / max) + '%';
    slot.append(bar);
    slot.onclick = () => {
      $('inspect').value = i;
      inspect();
    };
    const row = rowOf([interval(i), format(value), meanLabel(report.means[i]), format(report.active[i])]);
    if (report.peaks.includes(i)) {
      slot.className = 'high';
      row.className = 'high';
    }
    $('bars').append(slot);
    $('hourly').append(row);
  });
  report.rows.forEach((values, i) => {
    const hours = peakHours(values).map(hour);
    const busiest = hours.length === 24 ? t('All hours', 'Všechny hodiny') : hours.join(', ') || '—';
    $('daily').append(rowOf([i + 1, format(values.reduce((a, b) => a + b, 0)), busiest]));
  });
  inspect();
}
function renderResults() {
  guess();
  const days = report?.rows.length || 0;
  $('study-coverage').textContent = days ? t(
    'I have records for ' + days + (days === 1 ? ' full day.' : ' full days.'),
    'Mám záznamy za ' + days + (days === 1 ? ' celý den.' : days < 5 ? ' celé dny.' : ' celých dnů.')
  ) : t('I’ll count visits for 14 days.', 'Návštěvy budu počítat 14 dní.');
  const hasData = Boolean(report?.rows.length);
  const pending = local && !report;
  $('recalculate').hidden = !pending;
  $('empty').hidden = pending;
  $('export').disabled = !hasData;
  $('summary').disabled = !hasData || !local;
  $('results').hidden = !hasData;
  $('planning').hidden = hasData;
  $('activity').setAttribute('aria-labelledby', hasData ? 'peak' : 'activity-title');
  if (!hasData) {
    if (!report && !local) $('empty').textContent = t('The published counts could not be read. You can still add a local log.', 'Zveřejněná data nelze přečíst. Můžeš vložit místní záznamy.');
    return;
  }
  const { visits, peaks, means, rows } = report;
  $('total').textContent = format(visits);
  $('days').textContent = format(rows.length);
  $('scope').textContent = local ? t('Private results in this tab', 'Soukromé výsledky v této kartě') :
    t('Published observations', 'Zveřejněná pozorování');
  $('reset').hidden = !local;
  $('summary').hidden = !local;
  const peak = peaks[0];
  const mean = peaks.length ? meanLabel(means[peak]) : '';
  if (!visits) {
    $('peak').textContent = t('No recorded visits', 'Žádné zaznamenané návštěvy');
    $('finding').textContent = t('All observed hours were quiet. There is no busiest hour.', 'Ve všech sledovaných hodinách byl klid. Žádná hodina nebyla nejrušnější.');
  } else {
    const tied = peaks.length > 1;
    const label = peaks.length === 24 ? t('All hours', 'Všechny hodiny') : peaks.map(interval).join(', ');
    $('peak').textContent = tied ? t('A tie for first', 'Shoda na prvním místě') : label;
    const result = t('The highest average was ' + englishMeanVisits(mean) + ' in an hour.', 'Nejvyšší průměrný počet návštěv za hodinu byl ' + mean + '.');
    $('finding').textContent = (tied ? label + '. ' : '') + result + ' ' + (peak === 7 && !tied ?
      t('That matches my 07:00 prediction.', 'To odpovídá mému tipu na 07:00.') :
      peaks.includes(7) ? t('My 07:00 prediction shared the lead.', 'Můj tip na 07:00 je mezi nejrušnějšími hodinami.') :
        t('I had predicted 07:00.', 'Můj původní tip byl 07:00.'));
  }
  $('provisional').textContent = (rows.length < 14 ? t('Early results. ', 'Průběžné výsledky. ') : '') +
    t('Each hour uses the same ' + rows.length + '-day sample. These counts describe visits. A returning bird may account for several of them.',
      'Počet úplných dnů pro každou hodinu je ' + rows.length + '. Jeden pták se může vrátit a přispět k více návštěvám.');
  renderTables();
}
function loadPublished() {
  local = false;
  try { report = summarise(exhibit?.snapshot); }
  catch { report = null; }
  $('inspect').value = report?.peaks[0] ?? 7;
  renderResults();
}

// Both practice views use the real rule, isolated from the visitor's report.
function practiceCount(include) {
  const times = include ? '08:59 09:00 09:01 09:02' : '08:59 09:00 09:02';
  return analyse('2000-01-01 ' + times);
}
function countExample(include) {
  const { visits, minutes } = practiceCount(include);
  $('fill-gap').setAttribute('aria-checked', String(include));
  $('example-strip').classList.toggle('joined', include);
  $('clip-total').textContent = t(
    minutes + ' clips, ' + visits + (visits === 1 ? ' visit' : ' visits'),
    minutes + ' záznamy, ' + visits + (visits === 1 ? ' návštěva' : ' návštěvy')
  );
  $('count-reason').textContent = include ?
    t('With the extra clip at 09:01, all four minutes connect. That makes one visit starting at 08:59, even though the hour changes.',
      'Se záznamem v 09:01 na sebe všechny čtyři minuty navazují. Je to jediná návštěva od 08:59, i když se mezitím změnila hodina.') :
    t('The 08:59 and 09:00 clips belong together. With a gap at 09:01, the 09:02 clip starts a second visit. The same bird might have come back.',
      'Záznamy v 08:59 a 09:00 patří k sobě. V 09:01 je mezera, takže záznamem v 09:02 začíná druhá návštěva. Jeden pták se může vrátit.');
}
const gapFilled = () => $('fill-gap').getAttribute('aria-checked') === 'true';
$('fill-gap').onclick = () => countExample(!gapFilled());

function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const link = node('a');
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
$('export').onclick = () => download('daybreak-tables.csv', csv(report), 'text/csv;charset=utf-8');
$('summary').onclick = () => download('daybreak-summary.json', snapshot(report), 'application/json');
let logRevision = 0;
function clearPrivateData() {
  if (!window.confirm(t(
    'Clear this tab’s log, results and media previews? Save your log first if you need it. Downloaded files are unchanged.',
    'Smazat deník, výsledky a náhledy v této kartě? Pokud deník potřebuješ, nejdřív ho ulož. Stažené soubory zůstanou beze změny.'
  ))) return;
  logRevision++;
  $('records').reset();
  clearErrors();
  $('feedback').textContent = '';
  $('log').close();
  releasePreviews();
  gallery();
  discardReport();
  loadPublished();
  $('open-log').focus();
}
function discardReport() {
  report = null;
  $('inspect').value = 7;
  for (const id of ['dial-result', 'peak', 'finding', 'scope', 'total', 'days', 'provisional', 'scale', 'bars', 'hourly', 'daily']) {
    $(id).replaceChildren();
  }
  $('hour-readout').value = '';
  $('daily-pattern').textContent = '';
  $('inspect').removeAttribute('aria-valuetext');
  $('table-panel').open = $('days-panel').open = false;
}
$('reset').onclick = $('clear-log').onclick = clearPrivateData;
$('open-log').onclick = () => $('log').showModal();
$('log').addEventListener('close', () => {
  // A centred editor button can leave the log notice under the dock and Clock current.
  // Put the section back in view once, then let normal scrolling track the reader.
  if (document.activeElement === $('open-log') && $('activity').getBoundingClientRect().top > readingLine()) {
    $('activity').scrollIntoView({ block: 'start', behavior: 'instant' });
  }
});
document.querySelectorAll('.dismiss').forEach(button => {
  button.onclick = () => button.closest('dialog').close();
});

const entries = $('entries');
const messages = {
  format: ['Use YYYY-MM-DD followed by times or 0.', 'Zadej RRRR-MM-DD a časy nebo 0.'],
  date: ['Check the calendar date.', 'Zkontroluj datum.'],
  time: ['Use local 24-hour times such as 07:25 or 07:25:10.', 'Zadej místní čas ve formátu 07:25 nebo 07:25:10.'],
  conflict: ['A day with visits cannot also be marked 0.', 'Den s návštěvou nemůže mít také označení 0.'],
  empty: ['Add at least one full day.', 'Přidej alespoň jeden celý den.'],
  size: ['Use a log up to 2 MB and 366 days.', 'Použij deník do 2 MB a 366 dnů.'],
  file: ['Choose a readable TXT or CSV file.', 'Vyber čitelný soubor TXT nebo CSV.'],
  check: ['Confirm that all days were complete.', 'Potvrď, že všechny dny byly úplné.']
};
function clearErrors() {
  $('problem').textContent = $('coverage-problem').textContent = '';
  entries.removeAttribute('aria-invalid');
  $('complete').removeAttribute('aria-invalid');
}
$('complete').onchange = () => $('complete').checked ? clearErrors() : changed();
function changed() {
  clearErrors();
  $('feedback').textContent = '';
  $('complete').checked = false;
  // Keep the draft and its exit warning. No previous calculation describes this edit.
  if (local && report) {
    discardReport();
    renderResults();
  }
}
entries.oninput = changed;
window.addEventListener('beforeunload', event => {
  // Requesting a download gives no confirmation that the browser saved a file.
  if (local || entries.value.trim()) {
    event.preventDefault();
    event.returnValue = true;
  }
});
function fail(error) {
  const { line, message } = error;
  clearErrors();
  const field = message === 'check' ? $('complete') : entries;
  const problem = message === 'check' ? $('coverage-problem') : $('problem');
  problem.textContent = (line ? t('Line ', 'Řádek ') + line + '. ' : '') +
    t(...(messages[message] || messages.format));
  field.setAttribute('aria-invalid', 'true');
  field.focus({ preventScroll: true });
  if (line) {
    const rows = entries.value.split('\n');
    const start = rows.slice(0, line - 1).reduce((sum, row) => sum + row.length + 1, 0);
    entries.setSelectionRange(start, start + rows[line - 1].length);
  }
  problem.scrollIntoView({ block: 'center', behavior: 'instant' });
}
function appendLog(text) {
  const next = [entries.value.trim(), text.trim()].filter(Boolean).join('\n');
  if (next.length > entries.maxLength) throw Error('size');
  entries.value = next;
  changed();
}
$('load-text').onclick = () => $('text-file').click();
$('text-file').onchange = async event => {
  const file = event.target.files[0];
  event.target.value = '';
  if (!file) return;
  if (file.size > 2000000) return fail(Error('size'));
  if (!/\.(csv|txt)$/i.test(file.name)) return fail(Error('file'));
  const revision = logRevision;
  try {
    const input = (await file.text()).trim().replace(/^(date[,;\t]time|timestamp)\r?\n/i, '');
    if (revision !== logRevision) return;
    if (!input) throw Error('empty');
    appendLog(input);
    $('feedback').textContent = t('File added. Review the times before calculating.', 'Soubor byl přidán. Před výpočtem zkontroluj časy.');
  } catch (error) { fail(messages[error.message] ? error : Error('file')); }
};
$('load-clips').onclick = () => $('clip-files').click();
$('clip-files').onchange = event => {
  const files = Array.from(event.target.files);
  event.target.value = '';
  const found = files.map(file => filenameRecord(file.name)).filter(Boolean).sort();
  const skipped = files.length - found.length;
  try {
    if (found.length) appendLog(found.join('\n'));
    $('feedback').textContent = t(
      'Suggested times ' + found.length + '. Skipped files ' + skipped + '. Check the times in Moments and enter missing ones by hand.',
      'Navržené časy ' + found.length + '. Přeskočené soubory ' + skipped + '. Zkontroluj časy v aplikaci Moment a doplň chybějící údaje.'
    );
  } catch (error) { fail(error); }
};
$('records').onsubmit = event => {
  event.preventDefault();
  try {
    const next = analyse(entries.value);
    if (!$('complete').checked) return fail(Error('check'));
    report = next;
    local = true;
    clearErrors();
    $('inspect').value = next.peaks[0] ?? 7;
    renderResults();
    $('log').close();
    $('peak').focus({ preventScroll: true });
    $('activity').scrollIntoView();
  } catch (error) { fail(error); }
};
$('save-log').onclick = () => {
  if (!entries.value.trim()) return fail(Error('empty'));
  download('daybreak-private.txt', entries.value, 'text/plain;charset=utf-8');
  $('feedback').textContent = t(
    'Check your downloads for daybreak-private.txt. Until you clear this log, your browser may warn you before you leave.',
    'Ve stažených souborech najdi daybreak-private.txt. Dokud deník nesmažeš, může tě prohlížeč při odchodu upozornit.'
  );
  $('feedback').scrollIntoView({ block: 'nearest', behavior: 'instant' });
};

// Media stays separate from counts, even when a file contains a readable timestamp.
let previews = [];
let skippedMedia = 0;
const mediaType = /^(image\/(jpeg|webp|png)|video\/(mp4|webm))$/;
const approved = path => typeof path === 'string' && /^assets\/[a-zA-Z0-9_-]+\.(?:png|webp|jpe?g|mp4|vtt)$/.test(path);
function releasePreviews() {
  for (const file of previews) URL.revokeObjectURL(file.src);
  previews = [];
  skippedMedia = 0;
}
function videoPlayer(src) {
  const video = node('video');
  video.src = src;
  video.controls = true;
  video.preload = 'metadata';
  video.playsInline = true;
  video.muted = true;
  return video;
}
function view(title, media) {
  $('viewer-title').textContent = title;
  $('view').replaceChildren(media);
  $('viewer').showModal();
}
$('viewer').onclose = () => $('view').replaceChildren();
function gallery() {
  const publicPhotos = (exhibit?.photos || []).filter(p => approved(p.src) && p.en && p.cs);
  const items = [...publicPhotos, ...previews];
  const status = $('gallery-status');
  $('forget').hidden = !previews.length && !skippedMedia;
  $('frames').replaceChildren();
  if (previews.length) {
    status.textContent = t('Only you can see your local previews here.', 'Místní náhledy vidíš jen ty.');
  } else if (publicPhotos.length) {
    status.textContent = t('Selected observations from my Birdfy feeder.', 'Vybraná pozorování z mého krmítka Birdfy.');
  } else {
    status.textContent = t('I haven’t added a feeder photo yet.', 'Zatím tu nejsou snímky z krmítka.');
  }
  if (skippedMedia) status.textContent += t(
    ' Skipped ' + skippedMedia + '. Choose up to 12 JPG, PNG, WebP, MP4 or WebM files.',
    ' Přeskočeno ' + skippedMedia + '. Vyber až 12 souborů JPG, PNG, WebP, MP4 nebo WebM.'
  );
  for (const item of items) {
    const figure = node('figure');
    const label = t(item.en, item.cs);
    const media = item.video ? videoPlayer(item.src) : node('img');
    media.onerror = () => {
      figure.replaceChildren(node('p', t('This file cannot be shown in this browser.', 'Tento soubor nelze v prohlížeči zobrazit.')));
    };
    if (item.video) {
      media.setAttribute('aria-label', label);
      figure.append(media);
    } else {
      media.alt = label;
      media.loading = 'lazy';
      media.width = 800;
      media.height = 500;
      media.src = item.src;
      const button = node('button');
      button.type = 'button';
      button.append(media);
      button.onclick = () => view(label, media.cloneNode());
      figure.append(button);
    }
    figure.append(node('figcaption', label));
    $('frames').append(figure);
  }
}
$('choose').onclick = () => $('media').click();
$('media').onchange = event => {
  const files = Array.from(event.target.files);
  event.target.value = '';
  if (!files.length) return;
  releasePreviews();
  for (const file of files) {
    if (previews.length >= 12 || !mediaType.test(file.type)) {
      skippedMedia++;
      continue;
    }
    const number = previews.length + 1;
    previews.push({ src: URL.createObjectURL(file), video: file.type.startsWith('video/'),
      en: 'Private preview ' + number, cs: 'Soukromý náhled ' + number });
  }
  gallery();
};
$('forget').onclick = () => {
  releasePreviews();
  gallery();
  $('choose').focus();
};
const film = exhibit?.film;
if (film && [film.src, film.en, film.cs].every(approved)) {
  $('play').hidden = false;
  $('play').onclick = () => {
    const player = videoPlayer(film.src);
    player.muted = false;
    for (const lang of ['en', 'cs']) {
      const track = node('track');
      track.kind = 'captions';
      track.label = lang === 'en' ? 'English' : 'Čeština';
      track.srclang = lang;
      track.src = film[lang];
      track.default = language === lang;
      player.append(track);
    }
    view(t('Daybreak trailer', 'Upoutávka Daybreak'), player);
    player.play().catch(() => { /* The native play control remains available. */ });
  };
}

function translate() {
  document.documentElement.lang = language;
  document.title = t('Birds by the hour · Daybreak', 'Ptáci hodinu po hodině · Daybreak');
  for (const [el, en] of copy) el.textContent = t(en, el.dataset.cs);
  for (const lang of ['en', 'cs']) $(lang).setAttribute('aria-pressed', String(lang === language));
  $('navigation').setAttribute('aria-label', t('Main', 'Hlavní navigace'));
  document.querySelector('.language').setAttribute('aria-label', t('Language', 'Jazyk'));
  $('earlier').setAttribute('aria-label', t('Previous hour', 'Předchozí hodina'));
  $('later').setAttribute('aria-label', t('Next hour', 'Další hodina'));
  $('prev').setAttribute('aria-label', t('Previous illustration', 'Předchozí ilustrace'));
  $('next').setAttribute('aria-label', t('Next illustration', 'Další ilustrace'));
  $('inspect').setAttribute('aria-label', t('Inspect an hour', 'Vybrat hodinu'));
  document.querySelectorAll('.dismiss').forEach(button => button.setAttribute('aria-label', t('Close', 'Zavřít')));
  clearErrors();
  $('feedback').textContent = '';
  showBird(birdIndex);
  countExample(gapFilled());
  renderResults();
  gallery();
}
for (const lang of ['en', 'cs']) {
  $(lang).onclick = () => {
    language = lang;
    const url = new URL(location.href);
    url.searchParams.set('lang', lang);
    if (url.protocol !== 'file:') history.replaceState(null, '', url);
    translate();
  };
}

let folded = [];
let restoreGap = false;
$('print').onclick = () => window.print();
window.addEventListener('beforeprint', () => {
  restoreGap = gapFilled();
  if (restoreGap) countExample(false);
  folded = [...document.querySelectorAll('main details:not([open])')];
  for (const item of folded) item.open = true;
});
window.addEventListener('afterprint', () => {
  for (const item of folded) item.open = false;
  if (restoreGap) countExample(true);
});

clockFace();
predictionTracks();
loadPublished();
translate();
document.documentElement.classList.add('js');
scheduleChapter();
