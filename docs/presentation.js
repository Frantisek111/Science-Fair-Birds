/* Four live scenes. Only the presenter's in-memory vote history can change here. */
(() => {
  'use strict';

  const show = $('presentation');
  const pages = Array.from($('show-position').children);
  const scenes = pages.map(button => $(button.getAttribute('aria-controls')));
  const votes = [];
  let current = 0;
  let privateSummaryVisible = false;

  function setLabels() {
    const titles = [
      t('Audience vote', 'Hlasování publika'), t('Count visits', 'Počítání návštěv'),
      t('Compare predictions', 'Porovnání tipů'), t('Evidence', 'Výsledky')
    ];
    pages.forEach((button, i) => button.setAttribute('aria-label',
      t('Scene ' + (i + 1) + ' of 4', 'Část ' + (i + 1) + ' ze 4') + ' · ' + titles[i]));
    $('show-position').setAttribute('aria-label', t('Presentation scenes', 'Části prezentace'));
    $('show-back').setAttribute('aria-label', t('Previous scene', 'Předchozí část'));
    $('end-show').setAttribute('aria-label', t('Close presentation', 'Zavřít prezentaci'));
    $('vote-hour').setAttribute('aria-label', t('Your predicted hour', 'Tvůj tip na hodinu'));
    $('vote-earlier').setAttribute('aria-label', $('earlier').getAttribute('aria-label'));
    $('vote-later').setAttribute('aria-label', $('later').getAttribute('aria-label'));
    $('undo-vote').setAttribute('aria-label', t('Undo last vote', 'Zpět o jeden hlas'));
    $('answers').setAttribute('aria-label', t('Choose the number of visits', 'Vyber počet návštěv'));
    $('show-hour').setAttribute('aria-label', $('inspect').getAttribute('aria-label'));
  }

  // This is a separate picker. Step through the cover palette without changing the cover.
  const picker = $('vote-hour');
  const ticks = $('daylight-ticks');
  skyPalette.forEach(([, colour], h) => {
    const tick = node('span');
    tick.style.setProperty('--hour-colour', colour);
    if (h % 6 === 0 || h === 23) tick.textContent = hour(h).slice(0, 2);
    ticks.append(tick);
  });

  function selectHour(h) {
    picker.value = (h + 24) % 24;
    const time = interval(Number(picker.value));
    picker.setAttribute('aria-valuetext', time);
    $('vote-time').value = time;
    ticks.querySelector('.chosen')?.classList.remove('chosen');
    ticks.children[picker.value].classList.add('chosen');
  }
  picker.oninput = () => selectHour(Number(picker.value));
  $('vote-earlier').onclick = () => selectHour(Number(picker.value) - 1);
  $('vote-later').onclick = () => selectHour(Number(picker.value) + 1);

  function voteLabel(n) {
    return format(n) + t(n === 1 ? ' vote' : ' votes', n === 1 ? ' hlas' : n >= 2 && n <= 4 ? ' hlasy' : ' hlasů');
  }
  function updateVotes() {
    $('vote-count').replaceChildren(node('span', voteLabel(votes.length)));
    $('undo-vote').hidden = !votes.length;
  }
  $('cast-vote').onclick = () => {
    votes.push(Number(picker.value));
    updateVotes();
  };
  $('undo-vote').onclick = () => {
    if (!votes.length) return;
    selectHour(votes.pop());
    updateVotes();
    if (!votes.length) $('cast-vote').focus();
  };

  // The answer comes from the same three practice timestamps as the journal.
  const answers = Array.from($('answers').children);
  function answerPuzzle(choice) {
    const correct = practiceCount(false).visits;
    for (const button of answers) {
      button.setAttribute('aria-pressed', String(button === choice));
      button.classList.toggle('solution', Boolean(choice) && Number(button.value) === correct);
    }
    $('puzzle-scene').classList.toggle('answered', Boolean(choice));
    const reply = choice && Number(choice.value) === correct ? t('Yes. ', 'Správně. ') : '';
    $('explain-answer').textContent = choice ? reply + t(
      correct + ' visits. After the 09:01 gap, visit two starts at 09:02. It may be the same bird.',
      correct + ' návštěvy. Po mezeře v 09:01 začíná druhá v 09:02. Pták se mohl vrátit.'
    ) : '';
  }
  for (const button of answers) button.onclick = () => answerPuzzle(button);

  // The two distributions share a scale layout, never a data source or unit.
  const inspectHour = $('show-hour');
  let plot = null;
  function showReading() {
    if (!plot) return;
    const h = Number(inspectHour.value);
    const count = plot.isVote ? voteLabel(plot.values[h]) : t('Mean ', 'Průměr ') + meanLabel(plot.values[h]);
    const top = plot.isVote ? t(' · Most votes', ' · Nejvíc hlasů') : t(' · Peak hour', ' · Nejrušnější hodina');
    const lead = plot.peaks.includes(h) ? top : '';
    let text = interval(h) + ' · ' + count + lead;
    if (!plot.isVote) text += '. ' + dayPattern(report, h);
    $('show-reading').value = text;
    inspectHour.setAttribute('aria-valuetext', text);
    Array.from($('show-bars').children).forEach((bar, i) => bar.classList.toggle('selected', h === i));
  }
  inspectHour.oninput = showReading;

  function drawPlot(values, peaks, isVote) {
    plot = { values, peaks, isVote };
    $('show-plot').hidden = false;
    $('show-metric').textContent = isVote ?
      t('Audience predictions', 'Tipy publika') + ' · ' + voteLabel(votes.length) :
      t('Mean visits per hour', 'Průměrný počet návštěv za hodinu');
    const max = Math.max(...values);
    $('show-scale').replaceChildren(node('span', isVote ? format(max) : meanLabel(max)), node('span', '0'));
    $('show-bars').replaceChildren(...values.map((value, i) => {
      const slot = node('div');
      if (peaks.includes(i)) slot.className = 'high';
      const bar = node('i');
      bar.style.height = (100 * value / max) + '%';
      slot.append(bar);
      slot.onclick = () => {
        inspectHour.value = i;
        showReading();
      };
      return slot;
    }));
    inspectHour.value = peaks[0];
    showReading();
  }

  function showPredictions() {
    $('return-to-vote').hidden = votes.length > 0;
    if (!votes.length) {
      $('vote-finding').textContent = t('No audience votes yet. Which hour would you pick?',
        'Zatím nikdo nehlasoval. Kterou hodinu byste vybrali vy?');
      return;
    }
    const counts = Array(24).fill(0);
    for (const h of votes) counts[h]++;
    const top = peakHours(counts);
    const time = interval(top[0]);
    $('vote-finding').textContent = top.length === 1 ?
      t('The audience favourite was ' + time + '.', 'Nejvíc hlasů získal čas ' + time + '.') :
      t('The vote was tied. ' + top.length + ' hours shared first place.',
        'O první místo se dělí ' + top.length + (top.length < 5 ? ' hodiny.' : ' hodin.'));
    drawPlot(counts, top, true);
  }

  function showEvidence() {
    const source = $('evidence-source');
    const title = $('evidence-title');
    const main = $('evidence-main');
    const note = $('evidence-note');
    const hidden = local && !privateSummaryVisible;
    $('reveal-local').hidden = !hidden || !report;
    if (local && !report) {
      source.textContent = t('Private study', 'Soukromá studie');
      title.textContent = t('The log has changed', 'Deník se změnil');
      main.textContent = t('Close the presentation and calculate visits again to show the new results.',
        'Ukonči prezentaci a znovu spočítej návštěvy. Pak uvidíš nové výsledky.');
      note.textContent = '';
      return;
    }
    if (hidden) {
      source.textContent = t('Private study', 'Soukromá studie');
      title.textContent = t('Show the group?', 'Ukázat výsledky?');
      main.textContent = t('Everyone looking at the screen will see the hourly results.',
        'Všichni u obrazovky uvidí výsledky po hodinách.');
      note.textContent = t('The log, dates and photos stay hidden.', 'Deník, data pozorování i fotky zůstanou skryté.');
      return;
    }
    if (!report?.rows.length) {
      source.textContent = t('My study plan', 'Plán pozorování');
      title.textContent = t('Can one morning fool us?', 'Může nás jedno ráno zmást?');
      main.textContent = t('One busy morning could lift the average. I’ll compare all 24 hours over 14 full days. Then I’ll check how often the busiest hour led.',
        'Jediné rušné ráno může zvýšit průměr. Porovnám všech 24 hodin za 14 celých dnů. Pak zjistím, jak často nejrušnější hodina vedla.');
      note.textContent = report ? t('I haven’t logged a full day yet.', 'Zatím nemám žádný celý den pozorování.') :
        t('The published counts could not be read.', 'Zveřejněné údaje nelze přečíst.');
      return;
    }

    const { rows, visits, peaks, means } = report;
    const days = rows.length;
    const early = days < 14;
    source.textContent = (early ? t('Early results', 'Průběžné výsledky') : t('Observations', 'Pozorování')) +
      (local ? t(' · This device', ' · Toto zařízení') : '');
    if (!visits) {
      title.textContent = t('No recorded visits', 'Žádné návštěvy');
      main.textContent = t('The camera recorded no visits during the complete days. There is no busiest hour.',
        'Za celé sledované dny kamera nezaznamenala žádnou návštěvu. Žádná hodina nebyla nejrušnější.');
      note.textContent = t('Complete days · ', 'Celé dny · ') + days;
      return;
    }
    const tied = peaks.length > 1;
    title.textContent = tied ? t('A tie for first', 'Shoda na prvním místě') :
      t('Busiest at ', 'Nejrušněji v ') + hour(peaks[0]);
    const mean = meanLabel(means[peaks[0]]);
    main.textContent = (tied ?
      t(peaks.length + ' hours shared the highest average.', 'Nejvyšší průměr mělo více hodin.') + ' ' : '') +
      t('The peak was ' + englishMeanVisits(mean) + ' per hour.', 'Nejvyšší průměrný počet návštěv za hodinu byl ' + mean + '.') +
      (peaks.includes(7) ? t(' My 07:00 prediction ' + (tied ? 'shared the lead.' : 'matched.'),
        ' Můj tip na 07:00 ' + (tied ? 'patří mezi vítězné hodiny.' : 'vyšel.')) :
        t(' I had expected 07:00.', ' Můj tip byl 07:00.'));
    const sample = t(
      format(visits) + (visits === 1 ? ' visit in ' : ' visits in ') + days + (days === 1 ? ' full day.' : ' full days.'),
      'Za ' + days + (days === 1 ? ' celý den' : days < 5 ? ' celé dny' : ' celých dnů') +
        ' mám ' + format(visits) + (visits === 1 ? ' návštěvu.' : visits < 5 ? ' návštěvy.' : ' návštěv.')
    );
    note.textContent = sample;
    if (votes.length) {
      const matched = votes.filter(h => peaks.includes(h)).length;
      note.textContent += ' ' + t(
        matched + ' of ' + voteLabel(votes.length) + ' matched a peak hour.',
        'Počet správných tipů v publiku je ' + matched + ' z ' + votes.length + '.'
      );
    }
    drawPlot(means, peaks, false);
  }

  function setArtwork() {
    const landscape = current === 2 || Boolean(plot);
    const portraits = [birds[0], birds[2], null, birds[1]];
    const [image, en, cs] = landscape ? ['woodland', 'Woodland', 'Les'] : portraits[current];
    const path = 'assets/' + image + '.webp';
    const picture = $('show-picture');
    if (picture.getAttribute('src') !== path) {
      picture.hidden = $('show-credit').hidden = true;
      picture.onload = () => { picture.hidden = $('show-credit').hidden = false; };
      picture.src = path;
    }
    $('show-credit').textContent = t(en + ' · AI illustration', cs + ' · Ilustrace AI');
    show.classList.toggle('landscape', landscape);
    show.classList.toggle('with-chart', Boolean(plot));
  }

  function goTo(index) {
    if (index < 0 || index >= scenes.length) return;
    current = index;
    scenes.forEach((section, i) => {
      section.hidden = i !== index;
      if (i === index) pages[i].setAttribute('aria-current', 'step');
      else pages[i].removeAttribute('aria-current');
    });
    plot = null;
    $('show-plot').hidden = true;
    if (index === 2) showPredictions();
    if (index === 3) showEvidence();
    setArtwork();
    $('show-back').disabled = index === 0;
    const last = index === scenes.length - 1;
    $('next-label').textContent = last ? t('Finish', 'Konec') : t('Next', 'Dál');
    $('show-next').querySelector('use').setAttribute('href', last ? '#done' : '#arrow');
    $('show-scroll').scrollTop = 0;
    scenes[index].querySelector('h2').focus({ preventScroll: true });
  }
  $('reveal-local').onclick = () => {
    privateSummaryVisible = true;
    goTo(3);
  };
  $('return-to-vote').onclick = () => goTo(0);
  pages.forEach((button, i) => button.onclick = () => goTo(i));
  $('show-back').onclick = () => goTo(current - 1);
  $('show-next').onclick = () => {
    if (current === scenes.length - 1) finish();
    else goTo(current + 1);
  };

  function finish() {
    if (votes.length && !window.confirm(t('End the presentation and clear the votes? Your study will stay unchanged.',
      'Ukončit prezentaci a smazat hlasy? Studie zůstane beze změny.'))) return;
    show.close();
  }
  $('end-show').onclick = finish;
  show.oncancel = event => {
    event.preventDefault();
    finish();
  };
  show.onkeydown = event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.target.matches('input')) return;
    const area = $('show-scroll');
    if (event.key === 'PageDown' && area.scrollTop + area.clientHeight < area.scrollHeight - 1) return;
    if (event.key === 'PageUp' && area.scrollTop > 1) return;
    const step = { ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[event.key];
    if (step) {
      event.preventDefault();
      if (!event.repeat) goTo(current + step);
    }
  };

  show.onclose = () => {
    votes.length = 0;
    privateSummaryVisible = false;
    plot = null;
    selectHour(Number($('guess').value));
    inspectHour.value = 7;
    updateVotes();
    for (const id of ['vote-finding', 'show-bars', 'show-scale', 'show-metric', 'evidence-source',
      'evidence-title', 'evidence-main', 'evidence-note']) $(id).replaceChildren();
    $('show-reading').value = '';
    inspectHour.removeAttribute('aria-valuetext');
    const url = new URL(location.href);
    if (url.protocol !== 'file:' && url.searchParams.has('present')) {
      url.searchParams.delete('present');
      history.replaceState(null, '', url);
    }
    $('present').focus({ preventScroll: true });
  };

  function start() {
    setLabels();
    selectHour(Number($('guess').value));
    updateVotes();
    answerPuzzle(null);
    show.showModal();
    goTo(0);
  }
  if (typeof show.showModal === 'function') {
    $('present').hidden = false;
    $('present').onclick = start;
    if (new URLSearchParams(location.search).get('present') === '1') start();
  }
})();
