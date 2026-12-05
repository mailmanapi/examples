#!/bin/sh
# Price a one-page Certified letter, then make a free draft. Nothing is mailed or charged until a person opens
# approval_url and pays. Replace the addresses and text with your own.
set -eu
API=https://mailmanapi.com

echo "Quote:"
curl -s "$API/v1/quotes" -H "Content-Type: application/json" \
  -d '{"product": "letter", "service": "certified_err", "pages": 1}'
echo

echo "Draft:"
curl -s "$API/v1/mail" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: example-$(date +%s)" \
  -d '{
    "product": "letter",
    "service": "certified_err",
    "to":   { "name": "R. Okafor", "line1": "700 Poplar St", "city": "Macon", "state": "GA", "zip": "31201" },
    "from": { "name": "Sam Rivera", "line1": "206 Washington St SW", "city": "Atlanta", "state": "GA", "zip": "30334" },
    "document": { "text": "Dear R. Okafor,\n\nThis letter is sent by Certified Mail.\n\nSam Rivera" }
  }'
echo
