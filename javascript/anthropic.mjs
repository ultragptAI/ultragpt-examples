// Message through the Anthropic-compatible endpoint (POST /v1/messages) using the
// official Anthropic SDK. Any chat model from the catalog can be used.
// Run: node javascript/anthropic.mjs   (sends one billed request)
import Anthropic from '@anthropic-ai/sdk';
import { anthropicBaseURL, requireEnv } from './config.mjs';

const client = new Anthropic({
  baseURL: anthropicBaseURL(), // https://api.ultragpt.pro — the SDK adds /v1/messages
  apiKey: requireEnv('ULTRAGPT_API_KEY'), // UltraGPT accepts x-api-key or Authorization: Bearer
  timeout: 60_000,
  maxRetries: 2,
});

const message = await client.messages.create({
  model: requireEnv('ULTRAGPT_MODEL'),
  max_tokens: 256,
  system: 'You are a concise assistant.',
  messages: [{ role: 'user', content: 'Say hello in one sentence.' }],
});

for (const block of message.content) {
  if (block.type === 'text') console.log(block.text);
}
