# Design: carbon copies

One idea runs through the site, the coloured copies of an order form:

| Colour | Meaning |
|---|---|
| White | the business and its customers (emails, client work) |
| Yellow `#fadb3c` | what an agent did (steps, log, lookups) |
| Pink `#ff9ec1` | a person decides (approval, flagged hours, contact form) |
| Violet `#2a1f8f` | the carbon: ground, ink and buttons |

Do not use a colour against its meaning. No shadows, no rounded cards, no capital-letter labels, no long dashes.
Dashed edges are tear lines between copies. One typeface: Atkinson Hyperlegible Next.

## Parts
- `src/desk/agent.ts`: the sample support agent. Written rules, no model. Test: `node scripts/test-desk.mjs`.
- `src/desk/render.ts` draws the copies, on the server and in the browser.
- `src/components/AgentLog.astro`: 19 days of real runs from `src/data/agent-log.json`, made by
  `scripts/build-agent-log.py`. It holds counts per hour and no job names. If the dates change, change the text too.
- `src/data/home.ts`: the five case studies and their order. Every other old project address redirects home.
- Project texts and the profile come from the API (edited in `/admin/`); `src/data/snapshot.json` is the fallback.

## What may be claimed
Only what a log, a repository or a company can confirm. Say that AI coding agents write most of the code. Name licensed
platforms and other people's design work. No security details of any client, no client names without permission.
