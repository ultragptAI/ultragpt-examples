// Streaming through the Anthropic-compatible endpoint with the Anthropic SDK.
// Run: node javascript/anthropic-stream.mjs   (sends one billed request)
import Anthropic from '@anthropic-ai/sdk';
import { anthropicBaseURL, requireEnv } from './config.mjs';

const client = new Anthropic({
  baseURL: anthropicBaseURL(),
  apiKey: requireEnv('ULTRAGPT_API_KEY'),
  timeout: 60_000,
  maxRetries: 2,
});

const stream = client.messages.stream({
  model: requireEnv('ULTRAGPT_MODEL'),
  max_tokens: 256,
  messages: [{ role: 'user', content: 'Write a short haiku about APIs.' }],
});

stream.on('text', (text) => process.stdout.write(text));
await stream.finalMessage();
process.stdout.write('\n');
