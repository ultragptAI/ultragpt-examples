// Streaming chat completion through the OpenAI-compatible endpoint.
// Run: node javascript/stream.mjs   (sends one billed request)
import OpenAI from 'openai';
import { openaiBaseURL, requireEnv } from './config.mjs';

const client = new OpenAI({
  baseURL: openaiBaseURL(),
  apiKey: requireEnv('ULTRAGPT_API_KEY'),
  timeout: 60_000,
  maxRetries: 2,
});

const stream = await client.chat.completions.create({
  model: requireEnv('ULTRAGPT_MODEL'),
  messages: [{ role: 'user', content: 'Write a short haiku about APIs.' }],
  stream: true,
  stream_options: { include_usage: true },
});

let usage;
for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content ?? '');
  if (chunk.usage) usage = chunk.usage;
}
process.stdout.write('\n');
if (usage) console.log(`[tokens] prompt=${usage.prompt_tokens} completion=${usage.completion_tokens}`);
