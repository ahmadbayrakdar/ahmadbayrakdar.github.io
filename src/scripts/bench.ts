// Live checks for the hero specimen. Nothing here is scripted to pass or fail:
// each check measures the element as it is on screen right now.

type Result = { ok: boolean; value: string };

function luminance(rgb: string): number {
  const [r = 0, g = 0, b = 0] = (rgb.match(/[\d.]+/g) ?? []).slice(0, 3).map((n) => {
    const c = Number(n) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x) as [number, number];
  return (hi + 0.05) / (lo + 0.05);
}

const WORDS = ['No', 'One', 'Two', 'Three', 'Four', 'Five'];

export function initBench(): void {
  const root = document.querySelector<HTMLElement>('[data-bench]');
  if (!root) return;
  const $ = <T extends HTMLElement>(s: string) => root.querySelector<T>(s)!;
  const spec = $('[data-specimen]');
  const title = $('[data-title]');
  const text = $('[data-text]');
  const label = $<HTMLLabelElement>('[data-label]');
  const input = $<HTMLInputElement>('#sp-email');
  const btn = $<HTMLButtonElement>('[data-btn]');
  const done = $('[data-done]');
  const verdict = $('[data-verdict]');
  const repair = $<HTMLButtonElement>('[data-repair]');
  const breakers = [...root.querySelectorAll<HTMLButtonElement>('[data-break]')];
  const goodTitle = title.textContent ?? '';

  let probing = false;
  let reacted = false;
  let timer = 0;
  const onClick = () => {
    reacted = true;
    if (probing) return;
    done.textContent = 'Visit booked. This is a demo, nothing was sent.';
    window.clearTimeout(timer);
    timer = window.setTimeout(() => (done.textContent = ''), 3500);
  };
  btn.addEventListener('click', onClick);

  const checks: Record<string, () => Result> = {
    fade: () => {
      const c = contrast(getComputedStyle(text).color, getComputedStyle(spec).backgroundColor);
      return { ok: c >= 4.5, value: `${c.toFixed(1)} to 1, needs 4.5` };
    },
    label: () => {
      const name = [...(input.labels ?? [])].map((l) => l.textContent?.trim()).join(' ') || input.getAttribute('aria-label') || '';
      return { ok: name !== '', value: name ? `"${name}"` : 'no name found' };
    },
    shrink: () => {
      const h = Math.round(btn.getBoundingClientRect().height);
      return { ok: h >= 44, value: `${h} px, needs 44` };
    },
    overflow: () => {
      const over = title.scrollWidth - title.clientWidth;
      return { ok: over <= 0, value: over > 0 ? `${over} px cut off` : 'fits' };
    },
    dead: () => {
      probing = true;
      reacted = false;
      btn.click();
      probing = false;
      return { ok: reacted, value: reacted ? 'responds to a click' : 'nothing happens' };
    },
  };

  const run = () => {
    let failed = 0;
    for (const [id, check] of Object.entries(checks)) {
      const row = $(`[data-check="${id}"]`);
      const r = check();
      row.dataset.ok = String(r.ok);
      row.querySelector('[data-val]')!.textContent = r.value;
      if (!r.ok) failed++;
    }
    root.dataset.state = failed ? 'fail' : 'pass';
    verdict.textContent = failed
      ? `Sent back to the agent. ${WORDS[failed]} ${failed === 1 ? 'check' : 'checks'} failed.`
      : 'All five checks pass. This can ship.';
    repair.hidden = failed === 0;
  };

  const set = (id: string, on: boolean) => {
    if (id === 'fade') spec.classList.toggle('is-faded', on);
    if (id === 'shrink') btn.classList.toggle('is-tiny', on);
    if (id === 'label') {
      if (on) label.remove();
      else input.before(label);
    }
    if (id === 'overflow') {
      title.classList.toggle('is-long', on);
      title.textContent = on ? 'Book a completely free no-obligation on-site visit today' : goodTitle;
    }
    if (id === 'dead') {
      if (on) btn.removeEventListener('click', onClick);
      else btn.addEventListener('click', onClick);
    }
  };

  breakers.forEach((b) =>
    b.addEventListener('click', () => {
      const on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', String(on));
      set(b.dataset.break!, on);
      run();
    }),
  );
  repair.addEventListener('click', () => {
    breakers.forEach((b) => {
      if (b.getAttribute('aria-pressed') === 'true') {
        b.setAttribute('aria-pressed', 'false');
        set(b.dataset.break!, false);
      }
    });
    run();
    breakers[0]?.focus();
  });

  run();
  document.fonts?.ready.then(run);
  window.addEventListener('resize', run);
}
