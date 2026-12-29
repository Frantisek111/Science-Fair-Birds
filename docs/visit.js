/* A reversible illustration. It never reads or writes a visitor's study or camera. */
(() => {
  'use strict';
  const visit = document.getElementById('visit');
  const get = name => visit.querySelector('.visit-' + name);
  const scene = get('window');
  const stage = get('stage');
  const grove = get('grove');
  const feeder = get('feeder');
  const lens = get('lens');
  const bird = get('bird');
  const shadow = get('shadow');
  const picture = get('picture');
  const finder = get('viewfinder');
  const phone = get('phone');
  const screenSlot = get('slot');
  const startSlot = get('slot-time');
  const log = get('log');
  const stamp = get('stamp');
  const track = get('track');
  const index = document.getElementById('visit-index');
  const back = document.getElementById('visit-back');
  const next = document.getElementById('visit-forward');
  const lines = [...get('copy').children];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const stops = [0, .28, .46, .675, .925];
  const between = (x, a, b) => Math.min(1, Math.max(0, (x - a) / (b - a)));
  const ease = (x, a, b) => {
    const t = between(x, a, b);
    return t * t * (3 - 2 * t);
  };
  const mix = (a, b, t) => a + (b - a) * t;
  const shift = (x, y) => 'translate3d(' + x + 'px,' + y + 'px,0)';
  const painted = (node, amount) => {
    node.style.visibility = amount > 0 ? 'visible' : 'hidden';
    node.style.opacity = amount;
  };
  const words = (en, cs) => document.documentElement.lang === 'cs' ? cs : en;

  // One invented clip, evaluated once. Going backwards only changes what is visible.
  const clip = stamp.dateTime;
  startSlot.textContent = clip;
  const example = window.Daybreak.analyse('2000-01-01 ' + clip);
  const hour = example.peaks[0];
  const body = log.querySelector('tbody');
  const check = phone.querySelector('.visit-confirm svg');
  let cell;
  for (let h = hour - 1; h <= hour + 1; h++) {
    const row = body.insertRow();
    const label = document.createElement('th');
    label.scope = 'row';
    label.textContent = window.Daybreak.interval(h);
    row.append(label);
    const start = row.insertCell();
    const count = row.insertCell();
    count.textContent = example.totals[h];
    if (h === hour) {
      row.className = 'visit-entry';
      const value = document.createElement('span');
      value.className = 'visit-access';
      value.textContent = clip;
      start.append(value);
      cell = start;
      const mark = check.cloneNode(true);
      mark.setAttribute('aria-hidden', 'true');
      const tally = document.createElement('span');
      tally.append(mark, count.textContent);
      count.replaceChildren(tally);
    } else start.textContent = '–';
  }

  let pending = false;
  let active = -1;
  let progress = 0;
  let scrolling = false;
  let sizes;
  function schedule() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(paint);
    }
  }

  // The 64 Blender frames end with a five-frame hold. Only one 512px tile is drawn.
  const canvas = bird.querySelector('canvas');
  const still = bird.querySelector('img');
  const ctx = canvas.getContext('2d');
  const sheets = [];
  let drawn = -1;
  function loadFlight() {
    if (sheets.length || !ctx || !scrolling || navigator.connection?.saveData) return;
    for (let i = 0; i < 4; i++) {
      const image = new Image();
      image.decoding = 'async';
      image.onload = schedule;
      image.src = 'assets/wing-' + i + '.webp';
      sheets.push(image);
    }
  }
  function releaseFlight() {
    if (!sheets.length) return;
    sheets.length = 0;
    drawn = -1;
    ctx.clearRect(0, 0, 512, 512);
  }
  function fly(p) {
    const { width, size } = sizes;
    const frame = between(p, .008, .28) * 63;
    const n = Math.round(frame);
    const remaining = 1 - Math.min(1, frame / 42);
    const x = (.52 * width + .16 * size) * remaining ** 1.65;
    const y = -size * (.53 * remaining ** 1.3 + .033 * Math.sin(Math.PI * remaining * 2));
    if (frame > 0 && frame < 63) loadFlight();
    const sheet = sheets[Math.floor(n / 16)];
    const ready = n < 63 && sheet?.complete && sheet.naturalWidth === 2048 && sheet.naturalHeight === 2048;
    if (ready && n !== drawn) {
      ctx.clearRect(0, 0, 512, 512);
      ctx.drawImage(sheet, (n % 4) * 512, (Math.floor(n / 4) % 4) * 512, 512, 512, 0, 0, 512, 512);
      drawn = n;
    }
    canvas.hidden = !ready;
    still.hidden = !!ready;
    bird.style.opacity = ready ? ease(frame, 0, 5) : ease(frame, 41, 46);
    bird.style.transform = shift(x, y) + ' scale(' + (1 - .2 * remaining) + ')';
    shadow.style.opacity = ease(frame, 33, 42);
  }

  // Read geometry together, and only after a layout change. Both devices are
  // translated without scaling, so their slots have stable local coordinates.
  function slot(child, parent) {
    const rect = child.getBoundingClientRect();
    const origin = parent.getBoundingClientRect();
    return {
      x: rect.x - origin.x + rect.width / 2,
      y: rect.y - origin.y + rect.height / 2,
      width: rect.width,
      height: rect.height
    };
  }
  // A browser can re-anchor a hash target before it fires resize. Remember
  // the offset in the viewport where it was read, never in the new one.
  function rememberOffset() {
    if (sizes?.vw === innerWidth && sizes.vh === innerHeight) sizes.offset = scrollY - sizes.origin;
  }
  function measure() {
    const width = stage.clientWidth;
    const height = stage.clientHeight;
    if (!width || !height) return;
    const prior = sizes;
    const before = visit.getBoundingClientRect();
    const origin = before.top + scrollY;
    const gap = Math.min(104, .065 * width);
    const pw = phone.offsetWidth;
    const tw = log.offsetWidth;
    const pair = pw + gap + tw + 48 <= width;
    sizes = {
      width, height, size: feeder.offsetWidth, gap, pair,
      origin, vw: innerWidth, vh: innerHeight,
      frameWidth: picture.offsetWidth, frameHeight: picture.offsetHeight,
      pw, tw, ph: phone.offsetHeight, th: log.offsetHeight,
      sw: stamp.offsetWidth, sh: stamp.offsetHeight,
      screen: slot(screenSlot, phone), start: slot(startSlot, phone), entry: slot(cell, log)
    };
    const previous = scrolling;
    scrolling = !reduced.matches && scene.clientHeight <= innerHeight + 1 &&
      height >= 175 && width >= 216 && CSS.supports('height', '1svh');
    visit.toggleAttribute('data-scroll', scrolling);
    sizes.full = visit.offsetHeight;
    sizes.range = sizes.full - scene.offsetHeight;
    if (!scrolling) {
      releaseFlight();
      progress = stops[Math.max(active, 0)];
    }
    if (previous !== scrolling && active >= 0) setStep(active);
    if (active >= 0 && prior && prior.full !== sizes.full) {
      const pinned = prior.offset <= prior.range + 1;
      const atClock = Math.abs(prior.offset - prior.full) < 2;
      if (pinned || atClock || previous !== scrolling) {
        const below = atClock ? 0 : -before.bottom;
        const top = origin + (pinned ? progress * sizes.range : sizes.full + below);
        window.scrollTo({ top, behavior: 'instant' });
      }
    }
    rememberOffset();
    schedule();
  }

  function setStep(step) {
    active = step;
    visit.dataset.step = step + 1;
    lines.forEach((line, i) => line.setAttribute('aria-hidden', String(i !== step)));
    index.textContent = step + 1;
    back.setAttribute('aria-disabled', String(step === 0));
    if (step === 0 && document.activeElement === back) next.focus({ preventScroll: true });
    back.setAttribute('aria-label', words('Previous step', 'Předchozí krok'));
    const actions = [
      scrolling ? words('Scroll to follow a visit', 'Posuň stránku dolů') : words('See the landing', 'Ukázat přílet'),
      words('See the picture', 'Ukázat snímek'),
      words('Check my phone', 'Podívat se na telefon'),
      words('Count the visit', 'Započítat návštěvu'),
      words('Pick an hour', 'Tipnout hodinu')
    ];
    next.firstElementChild.textContent = actions[step];
  }

  function capture(p) {
    const { width, height, size, pair, gap, frameWidth, frameHeight, pw, ph, tw, th, sw, sh, screen, start, entry } = sizes;
    const appear = ease(p, .325, .437);
    const deliver = ease(p, .495, .65);
    const arrange = ease(p, .69, .79);
    const transfer = ease(p, .727, .799);
    const cx = width / 2;
    const cy = height / 2;

    const phoneX = (width - pw) / 2 - (pair ? arrange * (tw + gap) / 2 : 0);
    const phoneY = (height - ph) / 2 - (pair ? 0 : arrange * height * .1);
    const tableX = (width - tw) / 2 + (pair ? (pw + gap) / 2 + (1 - arrange) * 55 : 0);
    const tableY = (height - th) / 2 + (pair ? 0 : (1 - arrange) * height * .1);
    const device = pair ? 1 : 1 - ease(p, .701, .759);
    // The picture can be paused at any size. Reveal lettering only after it clears.
    phone.style.setProperty('--review', ease(p, .639, .663));
    painted(phone, ease(p, .493, .59) * device);
    phone.style.transform = shift(phoneX, phoneY);
    check.style.opacity = ease(p, .647, .675);
    startSlot.style.opacity = ease(p, .739, .768);
    painted(log, ease(p, .75, .81));
    // Keep every hour hidden until the travelling time has crossed that column.
    body.style.opacity = ease(p, .783, .811);
    log.style.transform = shift(tableX, tableY);
    log.toggleAttribute('data-counted', p >= .84);
    log.setAttribute('aria-hidden', String(p < .84));

    // Grow the exposure around the actual lens, then fit that exact
    // image to the alert slot. No second photo or independent clock appears.
    const fx = mix(mix(cx - size * .0024, cx, appear), phoneX + screen.x, deliver);
    const fy = mix(mix(cy + size * .2033, cy, appear), phoneY + screen.y, deliver);
    const zoom = mix(mix(size * .0585, frameWidth, appear), screen.width, deliver) / frameWidth;
    const w = frameWidth * zoom;
    const h = frameHeight * zoom;
    painted(picture, ease(p, .323, .36) * device);
    picture.style.transform = shift(fx - w / 2, fy - h / 2) + ' scale(' + zoom + ')';
    picture.style.borderRadius = mix(frameHeight / 2, mix(20, 10 / zoom, deliver), appear) + 'px';
    finder.style.opacity = 1 - ease(p, .496, .565);

    // Keep the text upright and big enough to read as the picture gets smaller.
    const sx = mix(mix(fx - w * .433 + sw / 2, phoneX + start.x, deliver), tableX + entry.x, transfer);
    const sy = mix(mix(fy + h * .38 - sh / 2, phoneY + start.y, deliver), tableY + entry.y, transfer);
    const fit = slot => Math.min(slot.width * .94 / sw, slot.height * .92 / sh, 1);
    const scale = mix(mix(1, fit(start), deliver), fit(entry), transfer);
    painted(stamp, ease(p, .385, .435));
    stamp.style.transform = shift(sx - sw * scale / 2, sy - sh * scale / 2) + ' scale(' + scale + ')';
  }

  function paint() {
    pending = false;
    if (!sizes) return;
    if (scrolling) {
      const bounds = visit.getBoundingClientRect();
      if (active >= 0 && (bounds.bottom <= 0 || bounds.top >= innerHeight)) {
        releaseFlight();
        return;
      }
      progress = between(-bounds.top, 0, bounds.height - scene.offsetHeight);
    }
    const p = progress;
    const step = p < .127 ? 0 : p < .345 ? 1 : p < .565 ? 2 : p < .84 ? 3 : 4;
    if (step !== active) setStep(step);
    track.style.setProperty('--read', .2 + .8 * between(p, 0, stops.at(-1)));
    const focus = ease(p, .277, .371);
    grove.style.transform = scrolling ? 'scale(' + (1 + .06 * ease(p, 0, .45)) + ')' : 'none';
    grove.style.opacity = 1 - .5 * ease(p, .297, .435);
    painted(feeder, 1 - ease(p, .33, .408));
    feeder.style.transform = 'scale(' + (1 + .095 * focus) + ')';
    lens.style.opacity = ease(p, .293, .321) * (1 - ease(p, .323, .36));
    if (p < .415) fly(p);
    else if (p > .56) releaseFlight();
    capture(p);
  }

  function go(step) {
    if (step < 0) return;
    if (step >= stops.length) {
      document.querySelector('#navigation a[href="#home"]').click();
      document.getElementById('guess').focus({ preventScroll: true });
      return;
    }
    if (scrolling) {
      if (step <= 1) loadFlight();
      const top = visit.getBoundingClientRect().top + scrollY;
      window.scrollTo({ top: top + stops[step] * (visit.offsetHeight - scene.offsetHeight), behavior: 'smooth' });
    } else {
      progress = stops[step];
      paint();
    }
  }

  next.addEventListener('click', () => go(active + 1));
  back.addEventListener('click', () => go(active - 1));
  for (const link of document.querySelectorAll('a[href="#visit"]')) {
    link.addEventListener('click', () => {
      if (!scrolling) go(0);
    });
  }
  window.addEventListener('scroll', () => {
    rememberOffset();
    if (scrolling) schedule();
  }, { passive: true });
  window.addEventListener('resize', measure);
  window.addEventListener('pageshow', measure);
  reduced.addEventListener('change', measure);
  new MutationObserver(() => {
    setStep(Math.max(active, 0));
    measure();
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  if ('ResizeObserver' in window) {
    const resize = new ResizeObserver(measure);
    resize.observe(stage);
    resize.observe(log);
  }
  document.fonts.ready.then(measure);
  measure();
  window.addEventListener('load', () => {
    if (scrolling && visit.getBoundingClientRect().top >= -innerHeight &&
        !document.getElementById('presentation').open) loadFlight();
  }, { once: true });
})();
