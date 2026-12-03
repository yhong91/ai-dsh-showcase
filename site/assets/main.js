(() => {
  function readJson(id) {
    try {
      return JSON.parse(document.getElementById(id)?.textContent ?? 'null');
    } catch {
      return null;
    }
  }

  function initFilters() {
    const controls = document.querySelector('.filter__controls');
    const buttons = Array.from(controls.querySelectorAll('.filter__btn'));
    const search = document.getElementById('work-search');
    const count = document.getElementById('filter-count');
    const tiles = Array.from(document.querySelectorAll('#work-list > .tile'));
    const config = readJson('site-config');
    const works = readJson('works-data');
    let level = 'all';

    function applyFilters() {
      const query = search.value.trim().toLowerCase();
      let visible = 0;

      for (const tile of tiles) {
        if (tile.classList.contains('tile--call')) {
          tile.hidden = level !== 'all' || query !== '';
          continue;
        }

        const matchesLevel = level === 'all' || tile.dataset.level === level;
        const matchesQuery = !query || (tile.dataset.search ?? '').includes(query);
        tile.hidden = !matchesLevel || !matchesQuery;
        if (!tile.hidden) visible += 1;
      }

      const message = `${visible} 件在展`;
      if (count.textContent !== message) count.textContent = message;
    }

    const totals = { all: 0, undergrad: 0, grad: 0 };
    if (Array.isArray(works)) {
      totals.all = works.length;
      for (const work of works) {
        if (work.level === 'undergrad' || work.level === 'grad') totals[work.level] += 1;
      }
    }

    for (const button of buttons) {
      const filter = button.dataset.filter;
      const label = config?.levels?.[filter]?.label ?? button.textContent.trim();
      const total = Array.isArray(works) ? totals[filter] : Number(button.dataset.count);
      if (Number.isInteger(total)) button.setAttribute('aria-label', `${label}（${total} 件）`);
      button.addEventListener('click', () => {
        level = filter;
        for (const item of buttons) {
          item.setAttribute('aria-pressed', String(item === button));
        }
        applyFilters();
      });
    }

    search.addEventListener('input', applyFilters);
    window.addEventListener('pageshow', applyFilters);
    applyFilters();
    controls.hidden = false;
  }

  function initReveals(motion) {
    if (!motion.matches || !('IntersectionObserver' in window)) return;

    const items = document.querySelectorAll('[data-reveal], #work-list > .tile');
    const groups = new Map();
    function reveal(entries, observer) {
      const revealedInGroup = new Map();
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;

        const group = groups.get(target);
        const order = revealedInGroup.get(group) ?? 0;
        revealedInGroup.set(group, order + 1);
        target.style.setProperty('--reveal-order', Math.min(order, 3));
        target.classList.add('reveal-item');
        target.classList.remove('reveal-pending');
        observer.unobserve(target);
      }
    }

    const observer = new IntersectionObserver(reveal, { rootMargin: '0px 0px -10% 0px' });
    // The last line of the page may never reach the inset trigger area.
    const footerObserver = new IntersectionObserver(reveal);
    for (const item of items) {
      groups.set(item, item.closest('[data-reveal-group]'));
      item.classList.add('reveal-pending');
      (item.closest('footer') ? footerObserver : observer).observe(item);
    }

    motion.addEventListener('change', () => {
      if (motion.matches) return;
      observer.disconnect();
      footerObserver.disconnect();
      for (const item of items) item.classList.remove('reveal-pending');
    }, { once: true });
  }

  function initPinnedHero(motion) {
    const hero = document.querySelector('.hero');
    const stage = hero.querySelector('.hero__stage');
    const position = hero.querySelector('.hero__position');
    const programme = hero.querySelector('.programme');
    const photograph = hero.querySelector('.hero__drift');
    const mobile = window.matchMedia('(max-width: 660px)');
    let measurements;
    let previousProgress;
    let frame = 0;

    function paint() {
      frame = 0;
      if (!measurements) return;
      const { top, travel, x, y, scale } = measurements;
      const scroll = (window.scrollY - top) / travel;
      const progress = Math.min(1, Math.max(0, (scroll - 0.04) / 0.7));
      if (progress === previousProgress) return;
      previousProgress = progress;

      programme.style.transform = `translate(${x * progress}px, ${y * progress}px) scale(${1 + (scale - 1) * progress})`;
      photograph.style.transform = `translateY(${3.5 * progress}%) scale(${1 + 0.08 * progress})`;
    }

    function measure() {
      if (frame) window.cancelAnimationFrame(frame);
      frame = 0;
      hero.classList.toggle('is-pinned', motion.matches);
      if (!motion.matches) {
        measurements = undefined;
        programme.style.removeProperty('transform');
        photograph.style.removeProperty('transform');
        return;
      }

      // Read the untransformed layout only here, including when entering via an anchor.
      const heroBox = hero.getBoundingClientRect();
      const stageBox = stage.getBoundingClientRect();
      const cardBox = position.getBoundingClientRect();
      const margin = Number.parseFloat(getComputedStyle(stage).paddingBlockEnd);
      const ticketWidth = mobile.matches ? 120 : 260;
      measurements = {
        top: heroBox.top + window.scrollY,
        travel: Math.max(1, heroBox.height - stageBox.height),
        x: stageBox.left + margin - cardBox.left,
        y: stageBox.bottom - margin - cardBox.bottom,
        scale: Math.min(1, ticketWidth / cardBox.width),
      };
      previousProgress = undefined;
      paint();
    }

    window.addEventListener('scroll', () => {
      if (measurements && !frame) frame = window.requestAnimationFrame(paint);
    }, { passive: true });
    window.addEventListener('resize', measure);
    window.addEventListener('pageshow', measure);
    motion.addEventListener('change', measure);
    if ('ResizeObserver' in window) new ResizeObserver(measure).observe(position);
    measure();
  }

  const motion = window.matchMedia('(prefers-reduced-motion: no-preference)');
  initFilters();
  initReveals(motion);
  initPinnedHero(motion);
})();
