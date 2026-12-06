#!/usr/bin/env node
/* ============================================================
 * Ramping It Up Studio — MCP server (remote HTTP transport)
 * ============================================================
 * For REMOTE MCP clients that connect over a URL instead of spawning a
 * local process — Manus and similar hosted agents. Same tools, same
 * fal.ai/ElevenLabs billing as server.mjs (stdio), just reachable over the
 * network instead of run as a local subprocess. Zero npm dependencies:
 * plain Node 18+, built-in http module only.
 *
 * This must be deployed somewhere with a public URL (Render, Fly.io,
 * Railway, a VPS — see mcp/README.md) for a cloud agent like Manus to
 * reach it; running it on your own laptop only works if the laptop stays
 * on and reachable the whole time the agent might call it.
 *
 * REQUIRES MCP_AUTH_TOKEN to be set — without it the server refuses to
 * start. Anyone who has this URL and the token can run fal.ai/ElevenLabs
 * jobs billed to your account, so treat the token like a password: a long
 * random string, never committed to git, set only as a host env var.
 *
 * Setup:
 *   MCP_AUTH_TOKEN=<random-secret> FAL_KEY=<your-key> node mcp/http-server.mjs
 * ============================================================ */

import { createServer } from "node:http";
import { randomUUID, timingSafeEqual } from "node:crypto";
import { readFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { TOOLS, HANDLERS, LOCAL_ONLY_TOOLS, resolveVoiceId, elSpeak, mp3DurationSec } from "./lib.mjs";

const PORT = process.env.PORT || 8787;
const AUTH_TOKEN = process.env.MCP_AUTH_TOKEN || "";
/* Separate secret for the read-only door (see READ_ONLY section below).
 * Deliberately NOT the same value as MCP_AUTH_TOKEN: that token grants full
 * access to every paid generation tool; this one only ever unlocks the two
 * filesystem-read tools below. Keeping them different means either can be
 * rotated/revoked without touching the other. */
const URL_SECRET = process.env.MCP_URL_SECRET || "";
const MAX_BODY_BYTES = 1_000_000; // 1MB — generous for JSON-RPC tool calls, small enough to block abuse
const MAX_NARRATION_CHARS = 5000; // keeps the base64 response a sane size over HTTP
const PUBLIC_BASE_URL = process.env.PUBLIC_BASE_URL || "https://ramping-it-up-mcp.onrender.com";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const MANUSCRIPTS_ROOT = path.join(__dirname, "..", "docs", "manuscripts");

/* ============================================================
 * READ-ONLY DOOR — for ChatGPT (Plus/Pro Developer Mode only supports
 * read-only custom connectors; full write-capable MCP needs a Business/
 * Enterprise/Edu workspace). Everything below is deliberately incapable of
 * spending money or touching any paid tool: it only reads static files out
 * of docs/manuscripts/. It is reached at a *different* URL path
 * (/mcp/<MCP_URL_SECRET>) than the Manus bearer-token door (/mcp), and it
 * exposes only list_manuscripts and get_manuscript — never generate_image,
 * generate_video, etc. Even a tools/call for one of those paid tool names
 * on this path is refused (see handleReadOnlyRpc).
 * ============================================================ */
async function loadManifest() {
  const raw = await readFile(path.join(MANUSCRIPTS_ROOT, "manifest.json"), "utf8");
  return JSON.parse(raw);
}

const READ_ONLY_TOOLS = [
  {
    name: "list_manuscripts",
    description: "List every manuscript/handoff document available (books, workbooks, content-channel handoffs), " +
      "with a one-line status for each (what's drafted vs. what's still missing). Call this first to see what's " +
      "available before calling get_manuscript.",
    inputSchema: { type: "object", properties: {} },
  },
  {
    name: "get_manuscript",
    description: "Retrieve the full text of one manuscript/handoff document by its id (from list_manuscripts). " +
      "Returns the complete markdown text — drafted content, status, and gap lists.",
    inputSchema: {
      type: "object",
      properties: { id: { type: "string", description: "The document id, from list_manuscripts." } },
      required: ["id"],
    },
  },
];

async function readOnlyHandler(name, args) {
  const manifest = await loadManifest();
  if (name === "list_manuscripts") {
    return manifest.map(m => `${m.id} — ${m.title}\n  Status: ${m.status}\n  Last updated: ${m.updated}`).join("\n\n");
  }
  if (name === "get_manuscript") {
    const entry = manifest.find(m => m.id === (args || {}).id);
    if (!entry) return `No manuscript with id "${(args || {}).id}". Call list_manuscripts for valid ids.`;
    const filePath = path.join(MANUSCRIPTS_ROOT, entry.file);
    if (!filePath.startsWith(MANUSCRIPTS_ROOT + path.sep)) return "Invalid id.";
    const text = await readFile(filePath, "utf8");
    return `# ${entry.title}\nStatus: ${entry.status}\n\n${text}`;
  }
  throw new Error(`Unknown read-only tool: ${name}`);
}

function timingSafeStringEqual(a, b) {
  const bufA = Buffer.from(String(a));
  const bufB = Buffer.from(String(b));
  if (bufA.length !== bufB.length) {
    // still run a comparison of equal length to avoid a length-based timing leak
    timingSafeEqual(bufA, bufA);
    return false;
  }
  return timingSafeEqual(bufA, bufB);
}

async function handleReadOnlyRpc(req) {
  const { id, method, params } = req;
  if (method === "initialize") {
    return { jsonrpc: "2.0", id, result: {
      protocolVersion: params?.protocolVersion || "2025-03-26",
      capabilities: { tools: {} },
      serverInfo: { name: "ramping-it-up-studio-readonly", version: "1.0.0" },
    }};
  }
  if (method === "notifications/initialized") return null;
  if (method === "tools/list") return { jsonrpc: "2.0", id, result: { tools: READ_ONLY_TOOLS } };
  if (method === "tools/call") {
    const { name, arguments: args } = params;
    if (!READ_ONLY_TOOLS.some(t => t.name === name)) {
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `"${name}" is not available on the read-only connector. Only list_manuscripts and get_manuscript are exposed here.` }], isError: true } };
    }
    try {
      const text = await readOnlyHandler(name, args || {});
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text }] } };
    } catch (e) {
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: "Error: " + e.message }], isError: true } };
    }
  }
  if (id != null) return { jsonrpc: "2.0", id, error: { code: -32601, message: `Method not found: ${method}` } };
  return null;
}

/* Short-lived in-memory hosting for generated narration, so fal.ai's compose
 * tool (mix_audio) has a URL it can fetch — ElevenLabs returns raw bytes,
 * not a hosted URL. Entries are small (a few seconds of MP3) and only need
 * to survive the few seconds until fal.ai fetches them. */
const AUDIO_STORE = new Map();
const AUDIO_TTL_MS = 30 * 60 * 1000;
function storeAudio(buffer, contentType, durationSec) {
  const id = randomUUID();
  AUDIO_STORE.set(id, { buffer, contentType, durationSec, expires: Date.now() + AUDIO_TTL_MS });
  return id;
}
function getStoredAudio(id) {
  const entry = AUDIO_STORE.get(id);
  if (!entry) return null;
  if (Date.now() > entry.expires) { AUDIO_STORE.delete(id); return null; }
  return entry;
}

/* A narration_duration that doesn't match the real audio file caused two
 * confirmed real failures tonight (one with trailing silence, one with the
 * narration audibly looping/doubling because the declared duration was
 * roughly 2x the real file). Since narration generated by this server is
 * always a fixed-bitrate MP3 (see mp3DurationSec), its real duration is
 * known exactly at generation time — so for any narration_url that's one of
 * our own temporary /audio/ links, the measured duration is used
 * automatically, overriding whatever (possibly stale) value was passed.
 * Falls back to the caller-supplied value for any other narration_url. */
function autoDetectNarrationDuration(args) {
  if (!args?.narration_url) return args;
  const prefix = `${PUBLIC_BASE_URL}/audio/`;
  if (!args.narration_url.startsWith(prefix)) return args;
  const id = args.narration_url.slice(prefix.length).replace(/\.mp3$/, "");
  const entry = getStoredAudio(id);
  if (!entry || entry.durationSec == null) return args;
  return { ...args, narration_duration: entry.durationSec };
}

/* fal.ai jobs (especially video generation and finalize_video's compose
 * step) routinely run 1-3+ minutes. Holding one HTTP request open that long
 * gets cut off by hosting-platform connection limits even though the job
 * keeps running and completes fine on fal's end — confirmed in practice
 * (two 144s/152s jobs completed successfully but their responses never made
 * it back). So these tools don't block the request: tools/call starts the
 * job and returns a job_id immediately; check_job_status polls it. */
const SLOW_TOOLS = new Set(["generate_image", "animate_image", "generate_video", "lip_sync", "generate_music", "upscale_video", "mix_audio", "finalize_video", "merge_videos"]);
const JOB_STORE = new Map(); // job_id -> { status: "running"|"done"|"error", tool, startedAt, result?, error? }
const JOB_TTL_MS = 30 * 60 * 1000;

function startJob(name, args) {
  const jobId = randomUUID();
  JOB_STORE.set(jobId, { status: "running", tool: name, startedAt: Date.now() });
  const finalArgs = (name === "finalize_video" || name === "mix_audio") ? autoDetectNarrationDuration(args) : args;
  REMOTE_HANDLERS[name](finalArgs)
    .then(text => JOB_STORE.set(jobId, { status: "done", tool: name, startedAt: JOB_STORE.get(jobId).startedAt, result: text }))
    .catch(e => JOB_STORE.set(jobId, { status: "error", tool: name, startedAt: JOB_STORE.get(jobId).startedAt, error: e.message }));
  return jobId;
}
function getJob(jobId) {
  const job = JOB_STORE.get(jobId);
  if (!job) return null;
  if (Date.now() - job.startedAt > JOB_TTL_MS) { JOB_STORE.delete(jobId); return null; }
  return job;
}

const CHECK_JOB_STATUS_TOOL = {
  name: "check_job_status",
  description: "Check on a job started by generate_image, animate_image, generate_video, lip_sync, generate_music, upscale_video, " +
    "mix_audio, or finalize_video — those tools return a job_id immediately instead of waiting (fal.ai jobs can take 1-3+ minutes, " +
    "longer than a single request should stay open). Call this every ~15-20 seconds with that job_id until status is \"done\" or " +
    "\"error\" — do not call any of those generation tools again while waiting, and do not treat a \"running\" status as a failure.",
  inputSchema: {
    type: "object",
    properties: { job_id: { type: "string", description: "The job_id returned when the original tool call started." } },
    required: ["job_id"],
  },
};

if (!AUTH_TOKEN) {
  console.error("MCP_AUTH_TOKEN is not set. Refusing to start an unauthenticated server reachable over the network.");
  console.error("Set it to a long random string and pass the same value to your MCP client's auth/header config.");
  process.exit(1);
}

const REMOTE_TOOLS = [...TOOLS.filter(t => !LOCAL_ONLY_TOOLS.has(t.name)), CHECK_JOB_STATUS_TOOL];

/* generate_narration needs a different implementation remotely: the shared
 * handler in lib.mjs saves to local disk and returns a path, which means
 * nothing on a cloud server. This version returns the audio itself, base64-
 * encoded, directly in the tool result. */
const REMOTE_HANDLERS = {
  ...HANDLERS,
  async generate_narration(a) {
    if (a.text.length > MAX_NARRATION_CHARS) throw new Error(`Text is ${a.text.length} chars — keep narration under ${MAX_NARRATION_CHARS} chars per call over the remote transport.`);
    const voice = await resolveVoiceId(a.voice);
    const buffer = await elSpeak(voice.voice_id, a.text, a.model || "eleven_multilingual_v2");
    const durationSec = mp3DurationSec(buffer);
    const dataUri = `data:audio/mpeg;base64,${buffer.toString("base64")}`;
    const id = storeAudio(buffer, "audio/mpeg", durationSec);
    const tempUrl = `${PUBLIC_BASE_URL}/audio/${id}.mp3`;
    return `Narration generated with voice "${voice.name}" (${buffer.length} bytes, ${durationSec.toFixed(3)}s):\n${dataUri}\n\n` +
      `Temporary URL (pass this as narration_url to mix_audio/finalize_video — expires in 30 min): ${tempUrl}\n` +
      `Its duration (${durationSec.toFixed(3)}s) is measured automatically and used for this URL regardless of what narration_duration is passed — no need to measure it separately.`;
  },
};

function authorized(req) {
  const header = req.headers["authorization"] || "";
  const match = header.match(/^Bearer\s+(.+)$/i);
  return !!match && match[1] === AUTH_TOKEN;
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > MAX_BODY_BYTES) { reject(new Error("Request body too large.")); req.destroy(); return; }
      chunks.push(chunk);
    });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}

async function handleRpc(req) {
  const { id, method, params } = req;
  if (method === "initialize") {
    return { jsonrpc: "2.0", id, result: {
      protocolVersion: params?.protocolVersion || "2025-03-26",
      capabilities: { tools: {} },
      serverInfo: { name: "ramping-it-up-studio-remote", version: "1.1.0" },
    }};
  }
  if (method === "notifications/initialized") return null; // notification — no response
  if (method === "tools/list") return { jsonrpc: "2.0", id, result: { tools: REMOTE_TOOLS } };
  if (method === "tools/call") {
    const { name, arguments: args } = params;
    if (LOCAL_ONLY_TOOLS.has(name)) {
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `${name} writes to local disk and isn't available over the remote transport.` }], isError: true } };
    }
    if (name === "check_job_status") {
      const job = getJob((args || {}).job_id);
      if (!job) return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: "Unknown or expired job_id (jobs are kept for 30 minutes)." }], isError: true } };
      if (job.status === "running") {
        const elapsed = Math.round((Date.now() - job.startedAt) / 1000);
        return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `Still running "${job.tool}" (${elapsed}s so far). Check again in ~15-20 seconds.` }] } };
      }
      if (job.status === "error") return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: "Error: " + job.error }], isError: true } };
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: job.result }] } };
    }
    if (SLOW_TOOLS.has(name)) {
      if (!REMOTE_HANDLERS[name]) return { jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown tool: ${name}` } };
      const jobId = startJob(name, args || {});
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `Started "${name}" (fal.ai jobs can take 1-3+ minutes). job_id: ${jobId}\nCall check_job_status with this job_id every ~15-20 seconds until it reports done — don't call ${name} again while waiting.` }] } };
    }
    const handler = REMOTE_HANDLERS[name];
    if (!handler) return { jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown tool: ${name}` } };
    try {
      const text = await handler(args || {});
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text }] } };
    } catch (e) {
      return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: "Error: " + e.message }], isError: true } };
    }
  }
  if (id != null) return { jsonrpc: "2.0", id, error: { code: -32601, message: `Method not found: ${method}` } };
  return null;
}

const server = createServer(async (req, res) => {
  const cors = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
  };
  if (req.method === "OPTIONS") { res.writeHead(204, cors); res.end(); return; }

  if (req.method === "GET" && (req.url === "/" || req.url === "/health")) {
    res.writeHead(200, { ...cors, "Content-Type": "application/json" });
    res.end(JSON.stringify({ ok: true, server: "ramping-it-up-studio-remote", tools: REMOTE_TOOLS.map(t => t.name) }));
    return;
  }

  if (req.method === "GET" && req.url.startsWith("/audio/")) {
    const id = req.url.slice("/audio/".length).replace(/\.mp3$/, "");
    const entry = getStoredAudio(id);
    if (!entry) { res.writeHead(404, { ...cors, "Content-Type": "application/json" }); res.end(JSON.stringify({ error: "Not found or expired (narration URLs last 30 minutes)." })); return; }
    res.writeHead(200, { ...cors, "Content-Type": entry.contentType, "Content-Length": entry.buffer.length });
    res.end(entry.buffer);
    return;
  }

  if (req.method === "GET" && req.url.startsWith("/assets/")) {
    const rel = decodeURIComponent(req.url.slice("/assets/".length).split("?")[0]);
    const assetsRoot = path.join(__dirname, "assets");
    const filePath = path.join(assetsRoot, rel);
    if (rel.includes("..") || !filePath.startsWith(assetsRoot + path.sep)) {
      res.writeHead(400, { ...cors, "Content-Type": "application/json" });
      res.end(JSON.stringify({ error: "Invalid asset path." }));
      return;
    }
    if (!existsSync(filePath)) {
      res.writeHead(404, { ...cors, "Content-Type": "application/json" });
      res.end(JSON.stringify({ error: `${rel} has not been uploaded to the server.` }));
      return;
    }
    const buf = await readFile(filePath);
    const ext = path.extname(filePath).toLowerCase();
    const contentType = ext === ".mp4" ? "video/mp4" : ext === ".mp3" ? "audio/mpeg" : "application/octet-stream";
    res.writeHead(200, { ...cors, "Content-Type": contentType, "Content-Length": buf.length });
    res.end(buf);
    return;
  }

  /* Read-only door for ChatGPT: POST /mcp/<MCP_URL_SECRET>. Wrong secret (or
   * the feature not configured at all) falls through to the generic 404
   * below — this never reveals whether the path exists. */
  if (req.method === "POST" && req.url.startsWith("/mcp/")) {
    const provided = decodeURIComponent(req.url.slice("/mcp/".length).split("?")[0]);
    if (!URL_SECRET || !timingSafeStringEqual(provided, URL_SECRET)) {
      res.writeHead(404, { ...cors, "Content-Type": "application/json" });
      res.end(JSON.stringify({ error: "Not found." }));
      return;
    }
    const reqId = randomUUID().slice(0, 8);
    try {
      const bodyText = await readBody(req);
      let body;
      try { body = JSON.parse(bodyText); } catch { throw new Error("Invalid JSON body."); }
      const requests = Array.isArray(body) ? body : [body];
      console.log(`[${reqId}] (read-only) ${requests.map(r => r.method).join(", ")}`);
      const results = await Promise.all(requests.map(handleReadOnlyRpc));
      const responses = results.filter(Boolean);
      // A pure-notification request (e.g. notifications/initialized) yields no
      // responses at all — reply 202 with an empty body rather than `null`,
      // which some MCP clients (including ChatGPT) fail to parse as JSON.
      if (responses.length === 0) { res.writeHead(202, cors); res.end(); return; }
      res.writeHead(200, { ...cors, "Content-Type": "application/json" });
      res.end(JSON.stringify(Array.isArray(body) ? responses : responses[0]));
    } catch (e) {
      console.error(`[${reqId}] (read-only) error:`, e.message);
      res.writeHead(400, { ...cors, "Content-Type": "application/json" });
      res.end(JSON.stringify({ error: e.message }));
    }
    return;
  }

  if (req.url !== "/mcp" || req.method !== "POST") {
    res.writeHead(404, { ...cors, "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Not found. POST JSON-RPC to /mcp." }));
    return;
  }

  if (!authorized(req)) {
    res.writeHead(401, { ...cors, "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Unauthorized. Send Authorization: Bearer <MCP_AUTH_TOKEN>." }));
    return;
  }

  const reqId = randomUUID().slice(0, 8);
  try {
    const bodyText = await readBody(req);
    let body;
    try { body = JSON.parse(bodyText); } catch { throw new Error("Invalid JSON body."); }
    const requests = Array.isArray(body) ? body : [body];
    console.log(`[${reqId}] ${requests.map(r => r.method).join(", ")}`);
    const results = await Promise.all(requests.map(handleRpc));
    const responses = results.filter(Boolean);
    res.writeHead(200, { ...cors, "Content-Type": "application/json" });
    res.end(JSON.stringify(Array.isArray(body) ? responses : (responses[0] ?? {})));
  } catch (e) {
    console.error(`[${reqId}] error:`, e.message);
    res.writeHead(400, { ...cors, "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: e.message }));
  }
});

server.listen(PORT, () => {
  console.log(`Ramping It Up Studio MCP (remote) listening on :${PORT}`);
  console.log(`Tools exposed: ${REMOTE_TOOLS.map(t => t.name).join(", ")}`);
  console.log(`Auth required: Bearer token on every request to /mcp.`);
});
