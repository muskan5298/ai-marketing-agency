import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, '..');
const taskLogPath = path.join(root, 'task-log.json');

const read = () => {
  try {
    return JSON.parse(fs.readFileSync(taskLogPath, 'utf8'));
  } catch {
    return { generatedAt: new Date().toISOString(), tasks: [] };
  }
};

const write = (data) => {
  fs.writeFileSync(taskLogPath, JSON.stringify(data, null, 2) + '\n');
};

const usage = `Usage:\n  node task-manager.mjs add "Task name"\n  node task-manager.mjs update "Task name" complete\n  node task-manager.mjs list\n`;

const main = () => {
  const [action, name, status] = process.argv.slice(2);

  if (!action) {
    console.log(usage);
    process.exit(0);
  }

  const data = read();

  if (action === 'list') {
    console.log(JSON.stringify(data.tasks, null, 2));
    return;
  }

  if (action === 'add') {
    if (!name) {
      console.log('Task name is required.');
      process.exit(1);
    }

    data.tasks.push({
      id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
      name,
      status: 'active',
      createdAt: new Date().toISOString()
    });
    write(data);
    console.log(`Added task: ${name}`);
    return;
  }

  if (action === 'update') {
    if (!name || !status) {
      console.log('Task name and status are required.');
      process.exit(1);
    }

    const task = data.tasks.find((entry) => entry.name === name);
    if (!task) {
      console.log(`Task not found: ${name}`);
      process.exit(1);
    }

    task.status = status;
    task.updatedAt = new Date().toISOString();
    write(data);
    console.log(`Updated task ${name} to ${status}`);
    return;
  }

  console.log(usage);
  process.exit(1);
};


// Repository self-test hook used by .github/scripts/selftests.mjs.
if (process.argv[2] === '--selftest') {
  const data = read();
  if (!data || !Array.isArray(data.tasks)) {
    throw new Error('task-log.json must contain a tasks array.');
  }
  console.log('task-manager: selftest PASS');
  process.exit(0);
}

main();
