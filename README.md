# MailmanAPI examples: send Certified Mail and letters from code or an AI agent

Let an AI agent or your own code mail a physical letter: no signup, no account, no API key. How an agent does it, with a whole
example:
https://mailmanapi.com/guides/ai-agent-send-letter-no-account

The agent writes a [prefilled URL](#mail-one-letter-by-hand) with the letter and both addresses in it, or calls the API or MCP
server and gets a payment link back. A person checks the pages and pays by card at checkout, and
[MailmanAPI](https://mailmanapi.com) prints the letter and mails it by USPS. One page is $1.49 by First-Class, $9.80 by
Certified Mail, $13.16 with the signed return receipt as a PDF or $16.04 with the paper green card, postage included.

An agent that can only open web pages uses the prefilled URL and needs no POST request. The whole job as an agent skill, in
plain text: https://raw.githubusercontent.com/mailmanapi/postal-mail-mcp/main/skills/send-postal-mail/SKILL.md

## Test a letter now, without an account

Each script runs as it is, with nothing to install. It gets a free test key, sends
one letter, moves it to mailed and prints the address of the PDF we'd print. Nothing is printed or charged.

```sh
curl -sO https://raw.githubusercontent.com/mailmanapi/examples/main/examples/python/test_letter.py && python3 test_letter.py
curl -sO https://raw.githubusercontent.com/mailmanapi/examples/main/examples/node/test-letter.mjs && node test-letter.mjs
```

**Start from a working project.** Each one mails your letters by itself, and sends a test letter with one command:
[Python](https://github.com/mailmanapi/python-mail-letters), [Next.js](https://github.com/mailmanapi/nextjs-mail-letters),
[Cloudflare Workers](https://github.com/mailmanapi/cloudflare-workers-mail-letters).

**Code already written for Lob's API?** [It runs here after two changes](https://mailmanapi.com/guides/lob-code-without-lob-account),
the address and the key.

Building it into something? MailmanAPI is also a postal mail API. Your key can mail a letter in one call, up to a price you
set. Or make a free draft with no account or key: you get a print preview, the price and a link, and it is mailed once a
person opens the link and pays. See [Examples in code](#examples-in-code). (Not related to GNU Mailman, the mailing-list
software.)

## Mail one letter by hand

To mail one letter, nothing has to be connected
or installed, and no account is needed: ChatGPT, Claude or any other assistant can write a link that opens the order form
with the letter and both addresses filled in. The person opens it, checks the pages and the price, and pays by card.

```text
https://mailmanapi.com/send?ref=ai-link#to_name=R.%20Okafor&to_line1=700%20Poplar%20St&to_city=Macon&to_state=GA&to_zip=31201&from_name=Sam%20Rivera&from_line1=206%20Washington%20St%20SW&from_city=Atlanta&from_state=GA&from_zip=30334&letter=Dear%20R.%20Okafor%2C%0A%0AI%20moved%20out%20of%2012%20Elm%20Court%20on%20November%2030.%20Please%20return%20my%20%241%2C450%20deposit%20within%2014%20days.%0A%0ASincerely%2C%0ASam%20Rivera
```

The form asks how to send it. If the person already said so, add `service=first_class`, `service=certified` or
`service=certified_err` (Certified Mail with the return receipt) to the part after the `#`. Percent-encode every value.
Nothing is mailed or charged before the person pays. The form fills in when a person opens the link in a browser. An
assistant that opens it sees an empty form, because only a browser reads the part after the `#`.

One page by Certified Mail is $9.80, $13.16 with the return receipt as a PDF or $16.04 with the paper green card. First-Class costs much less, and the form
shows the exact price before anyone pays. The person can cancel for 30 minutes after paying.

## Examples in code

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
| [`examples/python/test_letter.py`](examples/python/test_letter.py), [`examples/node/test-letter.mjs`](examples/node/test-letter.mjs) | Test a letter from key to mailed, no account |
| [`examples/python/send_letter.py`](examples/python/send_letter.py) | The same in Python, standard library only |
| [`examples/node/send-letter.mjs`](examples/node/send-letter.mjs) | The same in Node 18+, built-in `fetch` |
| [`examples/python/send_now.py`](examples/python/send_now.py) | Mail it in one call with your key, in Python |
| [`examples/node/send-now.mjs`](examples/node/send-now.mjs) | The same in Node |
| [`notices/`](notices/) | Notice to Owner (Florida) and preliminary notice (California) for each job, in Python and Node |
| [`crm/`](crm/) | A printed letter when a deal is won, from HubSpot or any CRM, in Python and Node |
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
| `letter` / `certified_green_card` | Certified Mail with the paper green card, which USPS mails back signed |
| `letter` / `certified_restricted` | Restricted Delivery: only the person named may sign, with the green card |
| `postcard` / `first_class` | A First-Class postcard: 4x6, 6x9 or 6x11 |

Live prices: `curl https://mailmanapi.com/v1/products`, or price a piece without a draft with `POST /v1/quotes`.

## MCP tools

The server at `https://mailmanapi.com/mcp` (Streamable HTTP, no sign-in) has `list_mail_types`, `quote_mail`,
`verify_address`, `send_mail` (makes a free draft and returns the approval link), `draft_letters` (one letter for each
row of a list, or one finished PDF for everyone on it, and one link for all of them), `bundle_approvals` (one link to pay for several drafts), `get_mail`, `cancel_mail`, and with your key `list_mail`, `get_balance` and `approve_mail`. The agent writes the letter; you check the page and price and approve.

## Docs

- Developer docs: https://mailmanapi.com/developers ([Markdown](https://mailmanapi.com/developers.md))
- OpenAPI 3.1: https://mailmanapi.com/openapi.json
- Connect an assistant: https://mailmanapi.com/assistants
- Prices: https://mailmanapi.com/rates

Questions: support@mailmanapi.com
