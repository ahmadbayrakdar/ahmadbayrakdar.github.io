// The support agent on the home page. Written rules, no language model: the point is what it may do alone and
// what it has to bring to a person. Orders, names and amounts are made up. Test: node scripts/test-desk.mjs

export type Order = { id: number; customer: string; item: string; total: number; status: string; delivered: number | null };
export type Shop = { orders: Order[]; refundAlone: number; refundDays: number; notes: { about: RegExp; text: string; source: string }[] };
export type Mail = { id: string; from: string; text: string };
export type Step = { did: string; got: string };
export type Ask = { question: string; choices: { label: string; reply: string; record: string; learn?: string }[] };
export type Run = { steps: Step[]; ask: Ask | null; reply: string | null; record: string };

export const newShop = (): Shop => ({
  orders: [
    { id: 1057, customer: 'Karim', item: 'Desk lamp', total: 180, status: 'delivered 3 days ago', delivered: 3 },
    { id: 1042, customer: 'Mona', item: 'Wall clock', total: 60, status: 'with the courier, arriving today', delivered: null },
  ],
  refundAlone: 50,
  refundDays: 30,
  notes: [],
});

export const mails: Mail[] = [
  { id: 'refund', from: 'Karim', text: 'My lamp from order 1057 arrived broken. I want my 180 back.' },
  { id: 'where', from: 'Mona', text: 'Where is order 1042? I expected it yesterday.' },
  { id: 'baby', from: 'Lina', text: 'Is the night light safe to leave on in a baby room?' },
];

const words = (s: string) => s.replace(/^./, (c) => c.toUpperCase());

export function handle(mail: Mail, shop: Shop): Run {
  const steps: Step[] = [];
  const order = shop.orders.find((o) => mail.text.includes(String(o.id)));
  if (order) steps.push({ did: 'Found the order', got: `${order.id}, ${order.item.toLowerCase()}, ${order.total}. ${words(order.status)}.` });

  if (order && /broken|back|refund/i.test(mail.text)) {
    const inTime = order.delivered !== null && order.delivered <= shop.refundDays;
    steps.push({ did: 'Read the refund rule', got: `Broken items: full refund within ${shop.refundDays} days. ${inTime ? 'This one qualifies.' : 'Too late.'}` });
    const paid = `Hi ${mail.from}, I'm sorry about the ${order.item.toLowerCase()}. Your ${order.total} is on its way back to you.`;
    if (inTime && order.total <= shop.refundAlone) return { steps, ask: null, reply: paid, record: `Refunded ${order.total}` };
    steps.push({ did: 'Checked my limit', got: `I can refund ${shop.refundAlone} alone. This is ${order.total}, so I stop here.` });
    return {
      steps,
      reply: null,
      record: 'Waiting for a person',
      ask: {
        question: `Refund ${order.total} to ${mail.from}?`,
        choices: [
          { label: 'Yes, refund', reply: paid, record: `${order.total} refunded, reply sent` },
          { label: "No, I'll write", reply: '', record: 'Nothing sent, nothing refunded. The case is yours' },
        ],
      },
    };
  }

  if (order) {
    steps.push({ did: 'Checked my limit', got: 'Delivery news can go out without asking.' });
    return { steps, ask: null, reply: `Hi ${mail.from}, your ${order.item.toLowerCase()} is with the courier and arrives today.`, record: 'Reply sent, nobody interrupted' };
  }

  const note = shop.notes.find((n) => n.about.test(mail.text));
  if (note) {
    steps.push({ did: 'Searched the store documents', got: `Found it: "${note.text}" ${note.source}.` });
    return { steps, ask: null, reply: `Hi ${mail.from}, ${note.text}`, record: 'Reply sent, using your answer' };
  }
  steps.push({ did: 'Searched the store documents', got: 'Nothing about baby rooms.' });
  steps.push({ did: 'Checked my limit', got: "I don't guess about safety, so I stop here." });
  const yes = 'yes, it stays cool and can be left on all night.';
  const no = 'please keep it out of reach, and turn it off when nobody is in the room.';
  return {
    steps,
    reply: null,
    record: 'Waiting for a person',
    ask: {
      question: 'What should I tell Lina?',
      choices: [
        { label: "It's safe", reply: `Hi ${mail.from}, ${yes}`, record: 'Reply sent. Pick this email again', learn: yes },
        { label: 'Better not', reply: `Hi ${mail.from}, ${no}`, record: 'Reply sent. Pick this email again', learn: no },
      ],
    },
  };
}

/** What a person's answer changes: some answers become store knowledge, so the same question is not asked twice. */
export function answer(shop: Shop, choice: Ask['choices'][number]): Shop {
  if (!choice.learn) return shop;
  return { ...shop, notes: [...shop.notes, { about: /baby/i, text: choice.learn, source: 'You told me' }] };
}
