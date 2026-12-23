# Using MailmanAPI from a coding agent

- Base URL `https://mailmanapi.com`. JSON in and out, money in integer US cents. Schema: `/openapi.json`.
- Docs an agent can read: `https://mailmanapi.com/developers.md` and `https://mailmanapi.com/llms.txt`.
- A draft (`POST /v1/mail`) is free and needs no key. Always send an `Idempotency-Key` and reuse it on retries.
- Never treat a draft as sent. Show the person `approval_url`; they check the preview and price, then approve and pay.
- For a program that mails by itself: `"send": true` and `"max_total_cents"` in the same call, with a key whose owner turned on
  "Send without human approval". Use an `Idempotency-Key` that names the letter, such as `invoice-1042-past-due`. If it is
  refused, `error.draft.approval_url` is there for a person.
- Certified Mail needs a full `from` address (USPS returns undelivered Certified Mail to the sender).
- Errors carry `code`, `message`, `fix` and `field`. Act on `fix`; don't retry the same body unchanged.
- Check a recipient first with `POST /v1/addresses/verify` (`{"address": {...}}`) when you're unsure of it.
