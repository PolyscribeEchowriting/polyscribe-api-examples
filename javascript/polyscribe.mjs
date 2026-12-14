// A small helper for the Polyscribe rewriting API. Node.js 18 or later, no dependencies.
const BASE = "https://api.polyscribe.io/v1";

function headers() {
  const key = process.env.POLYSCRIBE_KEY;
  if (!key) {
    console.error('Set your key first: export POLYSCRIBE_KEY="ps_live_YOUR_KEY"');
    process.exit(1);
  }
  return { Authorization: `Bearer ${key}`, "Content-Type": "application/json" };
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function check(res) {
  const body = await res.json().catch(() => ({}));
  if (res.ok) return body;
  const e = body.error ?? {};
  const err = new Error(`${res.status} ${e.type ?? "error"} (${e.code ?? ""}): ${e.message ?? res.statusText}`);
  Object.assign(err, { status: res.status, type: e.type, code: e.code });
  throw err;
}

export async function getRewrite(id) {
  return check(await fetch(`${BASE}/rewrites/${id}`, { headers: headers() }));
}

// Poll a rewrite until it is ready or failed.
export async function waitFor(id, everyMs = 2000, limitMs = 600000) {
  const deadline = Date.now() + limitMs;
  while (Date.now() < deadline) {
    const job = await getRewrite(id);
    if (job.status === "ready") return job;
    if (job.status === "failed") throw new Error(`Rewrite ${id} failed: ${JSON.stringify(job.error ?? "")}`);
    await sleep(everyMs);
  }
  throw new Error(`Rewrite ${id} was still processing after ${limitMs / 1000} seconds.`);
}

// Rewrite text and wait for the result. Handles the 429 and 504 cases.
export async function rewrite(text, style = "casual") {
  for (;;) {
    const res = await fetch(`${BASE}/rewrite`, { method: "POST", headers: headers(), body: JSON.stringify({ text, style }) });
    if (res.status === 429) { // Over 60 requests a minute: wait as told, then retry.
      await sleep(Number(res.headers.get("Retry-After") ?? 5) * 1000);
      continue;
    }
    if (res.status === 504) { // Still running: collect it by id. Do not send it again.
      const body = await res.clone().json().catch(() => ({}));
      const id = body.id ?? body.error?.id;
      if (id) return waitFor(id);
    }
    return check(res);
  }
}

// Submit a rewrite without waiting. Returns the job with its id.
export async function submit(text, style = "casual") {
  return check(await fetch(`${BASE}/rewrites`, { method: "POST", headers: headers(), body: JSON.stringify({ text, style }) }));
}

export async function styles() {
  return (await check(await fetch(`${BASE}/styles`, { headers: headers() }))).styles;
}

export async function me() {
  return check(await fetch(`${BASE}/me`, { headers: headers() }));
}
