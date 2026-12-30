// The five case studies, in the order the home page tells them. Every other old project address redirects home.
export const CASES = {
  agents: 'how-i-build-with-ai',
  support: 'ai-email-support-agent',
  dalelo: 'dalelo',
  lab: 'smart-lab',
  jobs: 'job-market-data',
} as const;
export const CASE_STUDIES: string[] = Object.values(CASES);

export const ROLE = 'Full-Stack AI Product Engineer';
export const TITLE = `Ahmad Bayrakdar, ${ROLE}`;
export const DESCRIPTION =
  'I put AI agents to work in real businesses: the agent, the software around it, and the point where it stops and asks a person. Based in Cairo, working worldwide.';

export const STARTS = [
  { name: 'Watch the chore', text: 'I sit with the person who does it now and write down every step, including the ones nobody mentions.' },
  { name: 'Do one real case', text: 'The smallest version that finishes a single true case, end to end, in your own tools.' },
  { name: 'Collect what goes wrong', text: 'Each mistake becomes a test, so the next version is measured against it.' },
  { name: 'Widen what it may do alone', text: 'A person approves at first. The limit moves only when the results say so.' },
];
