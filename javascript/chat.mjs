// Chat completion through the OpenAI-compatible endpoint (POST /v1/chat/completions).
// Run: node javascript/chat.mjs   (sends one billed request)
import OpenAI from 'openai';
import { openaiBaseURL, requireEnv } from './config.mjs';

const client = new OpenAI({
  baseURL: openaiBaseURL(),
  apiKey: requireEnv('ULTRAGPT_API_KEY'),
  timeout: 60_000,
  maxRetries: 2, // the SDK backs off on 429/5xx and honors retry-after
});

const response = await client.chat.completions.create({
  model: requireEnv('ULTRAGPT_MODEL'),
  messages: [{ role: 'user', content: 'Say hello in one sentence.' }],
});

console.log(response.choices[0]?.message?.content);
