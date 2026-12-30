import type { Ask, Mail, Run } from './agent';

export type Done = { choice: Ask['choices'][number]; time: string } | null;
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

/** The stack of copies: white from the customer, yellow from the agent, pink for the person, white back out. */
export function docket(mail: Mail, run: Run, done: Done): string {
  const n = run.steps.length;
  const reply = done ? done.choice.reply : run.reply;
  const record = done ? done.choice.record : run.record;
  const steps = run.steps.map((s, i) => `<li style="--i:${i}"><b>${esc(s.did)}</b><span>${esc(s.got)}</span></li>`).join('');
  let pink: string;
  if (run.ask && !done) {
    pink = `<p class="ask">${esc(run.ask.question)}</p><p class="picks">${run.ask.choices
      .map((c, i) => `<button type="button" class="btn ${i ? 'btn-line' : 'btn-ink'}" data-choice="${i}">${esc(c.label)}</button>`)
      .join('')}</p>`;
  } else if (done) {
    pink = `<p class="ask">${esc(run.ask!.question)}</p><p class="stamp">${esc(done.choice.label)}<small>you, ${esc(done.time)}</small></p>`;
  } else {
    pink = '<p class="quiet">Nothing for you to do.</p>';
  }
  const out = reply
    ? `<div class="sheet out" style="--i:${n + 1}"><p class="who">To ${esc(mail.from)}</p><p>${esc(reply)}</p></div>`
    : '';
  return `<div class="sheet in"><p class="who">${esc(mail.from)} writes</p><p>${esc(mail.text)}</p></div>
<div class="sheet agent"><p class="who">The agent</p><ol>${steps}</ol></div>
<div class="sheet person" style="--i:${n}"><p class="who">You</p>${pink}</div>${out}
<p class="record" tabindex="-1" style="--i:${n + 1}">${esc(record)}.</p>`;
}
