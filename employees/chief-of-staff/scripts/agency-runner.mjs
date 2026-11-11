import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, '..');
const statePath = path.join(root, 'agency-state.json');
const taskLogPath = path.join(root, 'task-log.json');
const reportsDir = path.join(root, 'reports');

const ensureFile = (filePath, defaultData) => {
  if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, JSON.stringify(defaultData, null, 2) + '\n');
  }
};

const ensureDir = (dirPath) => {
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
  }
};

const readJson = (filePath) => {
  try {
    return JSON.parse(fs.readFileSync(filePath, 'utf8'));
  } catch {
    return null;
  }
};

const writeJson = (filePath, data) => {
  fs.writeFileSync(filePath, JSON.stringify(data, null, 2) + '\n');
};

const createTask = (name, status) => ({
  id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
  name,
  status,
  createdAt: new Date().toISOString()
});

const main = () => {
  ensureDir(reportsDir);
  ensureFile(statePath, {
    agency: 'AI Marketing Agency',
    status: 'draft',
    employees: [],
    campaigns: [],
    reports: []
  });
  ensureFile(taskLogPath, { generatedAt: new Date().toISOString(), tasks: [] });

  const state = readJson(statePath) || {
    agency: 'AI Marketing Agency',
    status: 'draft',
    employees: [],
    campaigns: [],
    reports: []
  };

  const taskLog = readJson(taskLogPath) || { generatedAt: new Date().toISOString(), tasks: [] };

  const tasks = taskLog.tasks || [];
  const existingKickoff = tasks.some((task) => task.name === 'Campaign kickoff');
  const task = existingKickoff ? tasks.find((entry) => entry.name === 'Campaign kickoff') : createTask('Campaign kickoff', 'active');

  if (!existingKickoff) {
    tasks.push(task);
  }

  if (!state.employees || state.employees.length === 0) {
    state.employees = [
      { name: 'Chief of Staff', role: 'Task coordination and reporting', status: 'available' },
      { name: 'Market Research Agent', role: 'Public research summaries', status: 'available' },
      { name: 'Content Creator Agent', role: 'Social and blog drafts', status: 'available' },
      { name: 'SEO Agent', role: 'Keyword and content recommendations', status: 'available' },
      { name: 'Marketing Strategist Agent', role: 'Campaign strategy and scheduling', status: 'available' }
    ];
  }

  if (!state.campaigns || state.campaigns.length === 0) {
    state.campaigns = [{ name: 'Launch readiness draft', status: 'draft' }];
  }

  if (!state.reports || state.reports.length === 0) {
    state.reports = [
      { name: 'agency-brief.md', status: 'draft' },
      { name: 'research-summary.md', status: 'draft' },
      { name: 'content-plan.md', status: 'draft' },
      { name: 'seo-plan.md', status: 'draft' },
      { name: 'strategy-plan.md', status: 'draft' }
    ];
  }

  const reportNames = state.reports.map((report) => report.name);
  if (!reportNames.includes('agency-brief.md')) {
    state.reports.push({ name: 'agency-brief.md', status: 'draft' });
  }

  taskLog.tasks = tasks;
  state.status = 'draft';

  writeJson(statePath, state);
  writeJson(taskLogPath, taskLog);

  const brief = `# Agency Brief\n\nStatus: Draft only\n\n## Employees\n${state.employees.map((employee) => `- ${employee.name}: ${employee.role}`).join('\n')}\n\n## Active tasks\n${tasks.filter((entry) => entry.status === 'active').map((entry) => `- ${entry.name}`).join('\n') || '- None'}\n\n## Completed tasks\n${tasks.filter((entry) => entry.status === 'completed').map((entry) => `- ${entry.name}`).join('\n') || '- None'}\n\n## Campaigns\n${state.campaigns.map((campaign) => `- ${campaign.name}: ${campaign.status}`).join('\n')}\n\n## Reports\n${state.reports.map((report) => `- ${report.name}: ${report.status}`).join('\n')}\n\n## Approval gate\nHuman approval is required before any publishing or sending action.\n`;

  const briefPath = path.join(reportsDir, 'agency-brief.md');
  fs.writeFileSync(briefPath, brief);

  const summary = {
    message: 'Local agency task created and brief written.',
    task: task.name,
    status: task.status,
    output: briefPath
  };

  console.log(JSON.stringify(summary, null, 2));
};

main();
