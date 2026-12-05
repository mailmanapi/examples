# MailmanAPI examples: send real US mail from code or an AI agent

MailmanAPI is a postal mail API. It prints and mails US letters, Certified Mail and postcards. A draft is free and needs no
account or key: you get a print preview, the price and an approval link, and nothing is mailed until a person approves
and pays. (Not related to GNU Mailman, the mailing-list software.)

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

## What's here

| Path | What it does |
| --- | --- |
| [`examples/curl/send-certified-letter.sh`](examples/curl/send-certified-letter.sh) | Quote, then draft a Certified letter |
| [`examples/python/send_letter.py`](examples/python/send_letter.py) | The same in Python, standard library only |
| [`examples/node/send-letter.mjs`](examples/node/send-letter.mjs) | The same in Node 18+, built-in `fetch` |
| [`mcp/`](mcp/) | MCP config for Cursor, VS Code, Codex and Claude Desktop |
| [`AGENTS.md`](AGENTS.md) | Rules for a coding agent using the API |

Run any of them with no setup:

```sh
sh examples/curl/send-certified-letter.sh
python3 examples/python/send_letter.py
node examples/node/send-letter.mjs
```

Each one prints the price and the approval link. Nothing is charged or mailed unless you open the link and pay.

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
