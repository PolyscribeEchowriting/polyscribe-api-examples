# Polyscribe API examples

[Polyscribe](https://polyscribe.io) rewrites AI drafts so they sound like you wrote them. It learns your writing style from 3 to 5 samples, and it only rewrites the text you send, so your facts, figures and names stay as you wrote them.

This repository has small, copy-and-run examples for the Polyscribe rewriting API in cURL, Python and JavaScript.

- Full API reference: https://polyscribe.io/ai-rewriting-api
- Create an API key: https://polyscribe.io/account/api-keys
- Plans and credits: https://polyscribe.io/pricing

## Before you start

1. Create a Polyscribe account at https://polyscribe.io.
2. Open **API keys** in your account and create a key. It is shown once, so copy it straight away. Keys look like `ps_live_xxxxxxxx`.
3. Put the key in an environment variable:

```bash
export POLYSCRIBE_KEY="ps_live_YOUR_KEY"
```

The API is part of the paid plans. A free account can create a key, and calls answer `403` until the account subscribes.

## Quick start

```bash
curl https://api.polyscribe.io/v1/rewrite \
  -H "Authorization: Bearer $POLYSCRIBE_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Artificial intelligence has fundamentally transformed modern business operations.",
    "style": "casual"
  }'
```

Response:

```json
{
  "id": "rw_8241",
  "status": "ready",
  "text": "AI has completely changed how businesses work.",
  "style": "casual",
  "characters": 79,
  "credits_used": 1,
  "credits_remaining": 1247,
  "created_at": "2026-09-22T10:31:04.882Z"
}
```

## What is in this repository

| File | What it shows |
|---|---|
| [`curl/examples.sh`](curl/examples.sh) | Every endpoint as a cURL command |
| [`python/rewrite.py`](python/rewrite.py) | One rewrite, with error handling |
| [`python/long_job.py`](python/long_job.py) | Submit a long job and poll until it is ready |
| [`python/rewrite_file.py`](python/rewrite_file.py) | Rewrite a text file of any length by splitting it into chunks |
| [`javascript/rewrite.mjs`](javascript/rewrite.mjs) | One rewrite in Node.js 18 or later, no dependencies |
| [`javascript/long_job.mjs`](javascript/long_job.mjs) | Submit a long job and poll until it is ready |

## Endpoints

| Method and path | What it does |
|---|---|
| `POST /v1/rewrite` | Rewrite text and wait for the result. The one most integrations want. |
| `POST /v1/rewrites` | Submit a rewrite and get an id back straight away (answers `202`). |
| `GET /v1/rewrites/{id}` | Check a submitted rewrite. `status` is `processing`, `ready` or `failed`. |
| `GET /v1/styles` | List the writing styles your key can use. |
| `GET /v1/me` | Your plan and remaining credits. Free to call. |

Base URL: `https://api.polyscribe.io`

### Request body for a rewrite

| Parameter | Type | Description |
|---|---|---|
| `text` | string | The text to rewrite. Required, up to 10,000 characters. |
| `style` | string | A built-in style by name (`casual`, `engaging`, `witty` and others), or a style trained on your own writing by its id (for example `style_7`). Defaults to `casual`. |

Call `GET /v1/styles` to see the exact style ids available to your account.

## Credits and limits

- A rewrite costs 1 credit for every 500 characters of text you send, rounded up. A 1,200 character draft costs 3 credits.
- Credits are charged when you submit and returned in full if the rewrite fails.
- Up to 10,000 characters a request on every plan. Split anything longer (see `python/rewrite_file.py`).
- 60 requests a minute per key. Going over answers `429` with a `Retry-After` header.

## Errors

Every failure has the same shape:

```json
{
  "error": {
    "type": "payment_required",
    "code": "credits_short",
    "message": "This rewrite costs 3 credits and your balance is short."
  }
}
```

| Status | Type | When |
|---|---|---|
| 400 | `invalid_request` | No text, over 10,000 characters, or a style that does not exist |
| 401 | `authentication_error` | The key is missing, malformed, unknown or revoked |
| 402 | `payment_required` | Out of credits, the last payment failed, or the style needs a higher plan |
| 403 | `plan_required` | The account is on the free plan |
| 404 | `not_found` | No rewrite with that id, or no such endpoint |
| 409 | `conflict` | The writing style is still being built. Retry in a few minutes |
| 429 | `rate_limited` | Over 60 requests a minute. `Retry-After` says how long to wait |
| 502 | `engine_error` | The rewrite did not finish. Credits were returned |
| 504 | `timeout` | A sync rewrite ran past 60 seconds. The body carries its id, so collect it with `GET /v1/rewrites/{id}` instead of sending it again |

## Keep your key safe

Never commit a key to a repository or put it in front-end code. Read it from an environment variable, as these examples do. If a key leaks, revoke it on the API keys page and create another.

## Help

- API reference: https://polyscribe.io/ai-rewriting-api
- Email: support@polyscribe.io

## License

The example code in this repository is released under the MIT License. See [LICENSE](LICENSE).
