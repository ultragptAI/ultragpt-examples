// Shared configuration for the Node.js examples. Settings come from the
// environment so that no key or model ID is ever written into source code.

const DEFAULT_BASE_URL = 'https://api.ultragpt.pro/v1';

export function requireEnv(name) {
  const value = (process.env[name] ?? '').trim();
  if (!value) {
    console.error(`Set ${name} first (see .env.example and README.md).`);
    process.exit(1);
  }
  return value;
}

/** Base URL for OpenAI-compatible clients (includes /v1). */
export function openaiBaseURL() {
  return (process.env.ULTRAGPT_BASE_URL || DEFAULT_BASE_URL).replace(/\/+$/, '');
}

/** Base URL for the Anthropic SDK, which appends /v1/messages itself. */
export function anthropicBaseURL() {
  return openaiBaseURL().replace(/\/v1$/, '');
}
