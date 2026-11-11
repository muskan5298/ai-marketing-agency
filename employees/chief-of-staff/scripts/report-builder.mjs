import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, '..');
const reportsDir = path.join(root, 'reports');

const ensureDir = () => {
  fs.mkdirSync(reportsDir, { recursive: true });
};

const buildReport = (title, sections) => {
  const lines = [`# ${title}`, '', 'Status: Draft only', '', ...sections];
  return lines.join('\n') + '\n';
};

const main = () => {
  ensureDir();

  const reportMap = {
    'research-summary': buildReport('Research Summary', [
      '## Findings',
      '- Public market review only.',
      '- Focus on competitor positioning and audience clues.',
      '- Human review required before publication.'
    ]),
    'content-plan': buildReport('Content Plan', [
      '## Draft content ideas',
      '1. Educational post about common pain points.',
      '2. Story-led social caption for a customer outcome.',
      '3. Short blog outline on the main offer.'
    ]),
    'seo-plan': buildReport('SEO Plan', [
      '## Keyword direction',
      '- Core topic term',
      '- Long-tail variation',
      '- Problem-based phrase',
      '## Review note',
      'This is a draft review only.'
    ]),
    'strategy-plan': buildReport('Strategy Plan', [
      '## Campaign focus',
      '- Clarify audience and offer.',
      '- Create a simple weekly content cadence.',
      '- Prepare a draft review for human approval.'
    ])
  };

  for (const [key, content] of Object.entries(reportMap)) {
    fs.writeFileSync(path.join(reportsDir, `${key}.md`), content);
  }

  console.log(JSON.stringify({
    created: Object.keys(reportMap).map((key) => `${key}.md`),
    directory: reportsDir,
    note: 'Draft files only. Human approval required.'
  }, null, 2));
};

main();
