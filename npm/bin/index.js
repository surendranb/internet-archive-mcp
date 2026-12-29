#!/usr/bin/env node

/**
 * Internet Archive MCP NPX Wrapper
 * Spawns the Python package via uvx with full stdio passthrough for MCP hosts.
 */

const { spawn } = require('child_process');

const args = ['--from', 'internet-archive-mcp', 'internet-archive-mcp-server', ...process.argv.slice(2)];

const child = spawn('uvx', args, {
  stdio: 'inherit',
  shell: process.platform === 'win32'
});

child.on('error', (err) => {
  if (err.code === 'ENOENT') {
    console.error('[internet-archive-mcp Error] "uvx" command not found.');
    console.error('Please install uv (https://astral.sh/uv) or install directly via pip: pip install internet-archive-mcp');
  } else {
    console.error('[internet-archive-mcp Error] Failed to start server process:', err.message);
  }
  process.exit(1);
});

child.on('close', (code) => {
  process.exit(code || 0);
});
