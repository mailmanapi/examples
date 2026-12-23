# MailmanAPI examples: send real US mail from code or an AI agent

MailmanAPI is a postal mail API. It prints and mails US letters, Certified Mail and postcards. Your key can
mail a letter in one call, up to a price you set. Or make a free draft with no account or key: you get a print preview, the
price and a link, and it is mailed once a person opens the link and pays. (Not related to GNU Mailman, the mailing-list software.)

It prints your letter, puts it in an envelope with postage and mails it by USPS, from $1.67 for one page, with no account
needed.

Worked examples by task (an invoice reminder, a letter your user pays for, a return receipt, webhooks, HTML, postcards):
[Node](https://github.com/mailmanapi/mailmanapi-js/blob/main/docs/examples.md) and
[Python](https://github.com/mailmanapi/mailmanapi-python/blob/main/docs/examples.md).

**Connect an AI agent (MCP):**

```sh
claude mcp add --transport http mailmanapi https://mailmanapi.com/mcp
```

**Or make your first call (no key):**

```sh
curl https://mailmanapi.com/v1/mail \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: first-letter-0001" \
  -d '{
    "product": "letter",
    "service": "certified_err",
    "to":   { "name": "R. Okafor", "line1": "700 Poplar St", "city": "Macon", "state": "GA", "zip": "31201" },
    "from": { "name": "Sam Rivera", "line1": "206 Washington St SW", "city": "Atlanta", "state": "GA", "zip": "30334" },
    "document": { "text": "Dear R. Okafor, ..." }
  }'
```

The response holds `approval_url` (open it to check the preview and price, then approve and pay) and `mail_url` (the
piece's timeline, tracking and return receipt). Use your own addresses: the ones above are public buildings that pass the
address check.

**Or mail it with nobody clicking.** Add funds to your [account](https://mailmanapi.com/account), create a live key, turn on
"Send without human approval" with a monthly cap, and add two fields to the same call:

```json
{ "send": true, "max_total_cents": 1500 }
```

If you retry with the same `Idempotency-Key`, it never mails twice. You can cancel for 30 minutes. A test key runs the same
call for free, and nothing is mailed.

## What's here

| Path | What it does |
| --- | --- |
| [`examples/curl/send-certified-letter.sh`](examples/curl/send-certified-letter.sh) | Quote, then draft a Certified letter |
| [`examples/python/send_letter.py`](examples/python/send_letter.py) | The same in Python, standard library only |
| [`examples/node/send-letter.mjs`](examples/node/send-letter.mjs) | The same in Node 18+, built-in `fetch` |
| [`examples/python/send_now.py`](examples/python/send_now.py) | Mail it in one call with your key, in Python |
| [`examples/node/send-now.mjs`](examples/node/send-now.mjs) | The same in Node |
| [`mcp/`](mcp/) | MCP config for Cursor, VS Code, Codex and Claude Desktop |
| [`AGENTS.md`](AGENTS.md) | Rules for a coding agent using the API |

The first three run with no setup:

```sh
sh examples/curl/send-certified-letter.sh
python3 examples/python/send_letter.py
node examples/node/send-letter.mjs
```

Each one prints the price and the approval link. Nothing is charged or mailed unless you open the link and pay. The two
`send` examples need `MAILMANAPI_KEY`.

## Services

| `product` / `service` | What it is |
| --- | --- |
| `letter` / `first_class` | USPS First-Class letter |
| `letter` / `certified` | Certified Mail, with tracking |
| `letter` / `certified_err` | Certified Mail with an electronic Return Receipt (the recipient's signature as a PDF) |
| `postcard` / `first_class` | A First-Class postcard: 4x6, 6x9 or 6x11 |

Live prices: `curl https://mailmanapi.com/v1/products`, or price a piece without a draft with `POST /v1/quotes`.

## MCP tools

The server at `https://mailmanapi.com/mcp` (Streamable HTTP, no sign-in) has `list_mail_types`, `quote_mail`,
`verify_address`, `send_mail` (makes a free draft and returns the approval link), `get_mail`, `list_mail` and
`cancel_mail`. The agent writes the letter; you check the page and price and approve.

## Docs

- Developer docs: https://mailmanapi.com/developers ([Markdown](https://mailmanapi.com/developers.md))
- OpenAPI 3.1: https://mailmanapi.com/openapi.json
- Connect an assistant: https://mailmanapi.com/assistants
- Prices: https://mailmanapi.com/rates

Questions: support@mailmanapi.com
