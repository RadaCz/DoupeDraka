const expectedNode = 'v24.24.0';
const expectedNpm = '11.21.3';
const userAgent = process.env.npm_config_user_agent ?? '';
const actualNpm = userAgent.match(/(?:^|\s)npm\/([^\s]+)/)?.[1] ?? 'not running under npm';

const mismatches = [];
if (process.version !== expectedNode) {
  mismatches.push(`Node ${expectedNode} is required; found ${process.version} at ${process.execPath}`);
}
if (actualNpm !== expectedNpm) {
  mismatches.push(`npm ${expectedNpm} is required; found ${actualNpm}`);
}

if (mismatches.length > 0) {
  console.error(`[project-runtime] ${mismatches.join('; ')}. Select the versions pinned in .nvmrc before running frontend scripts.`);
  process.exit(1);
}

console.info(`[project-runtime] Node=${process.version} npm=${actualNpm} executable=${process.execPath}`);
