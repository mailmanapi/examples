// Price a Certified letter, then make a free draft with MailmanAPI. Node 18+ (built-in fetch), no packages.
// Nothing is mailed or charged until a person opens approval_url and pays. Replace the addresses and text.
const API = "https://mailmanapi.com";

async function call(path, body, headers = {}) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...headers },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  // Every error says how to fix the call.
  if (!res.ok) throw new Error(`${data.error.code}: ${data.error.message}\nFix: ${data.error.fix}`);
  return data;
}

const quote = await call("/v1/quotes", { product: "letter", service: "certified_err", pages: 1 });
console.log(`Price: $${(quote.total_cents / 100).toFixed(2)}`);

const draft = await call("/v1/mail", {
  product: "letter",
  service: "certified_err",
  to: { name: "R. Okafor", line1: "700 Poplar St", city: "Macon", state: "GA", zip: "31201" },
  from: { name: "Sam Rivera", line1: "206 Washington St SW", city: "Atlanta", state: "GA", zip: "30334" },
  document: { text: "Dear R. Okafor,\n\nThis letter is sent by Certified Mail.\n\nSam Rivera" },
}, { "Idempotency-Key": `example-${Date.now()}` }); // reuse the key on a retry so it never makes two drafts

console.log(`Draft ${draft.id}: $${(draft.total_cents / 100).toFixed(2)}`);
console.log("Approve and pay:", draft.approval_url);
console.log("Track it:", draft.mail_url);
