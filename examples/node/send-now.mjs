// Mail a Certified letter in one call, with nobody clicking. Node 18+ (built-in fetch), no packages.
// Needs MAILMANAPI_KEY. With a test key this runs for free and nothing is mailed. With a live key it mails a real letter
// and pays from your balance: add funds at https://mailmanapi.com/account, create a live key, and turn on "Send without
// human approval" with a monthly cap.
const invoice = "1042"; // yours: whatever this letter is about

const res = await fetch("https://mailmanapi.com/v1/mail", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    Authorization: `Bearer ${process.env.MAILMANAPI_KEY}`,
    // The same key always means the same letter, so running this twice never mails twice.
    "Idempotency-Key": `invoice-${invoice}-past-due`,
  },
  body: JSON.stringify({
    send: true, // mail it now; without this you get a free draft
    max_total_cents: 1500, // never pay more than this for it
    product: "letter",
    service: "certified_err",
    to: { name: "R. Okafor", line1: "700 Poplar St", city: "Macon", state: "GA", zip: "31201" },
    from: { name: "Sam Rivera", line1: "206 Washington St SW", city: "Atlanta", state: "GA", zip: "30334" },
    document: { text: "Dear R. Okafor,\n\nInvoice 1042 is 30 days past due.\n\nSam Rivera" },
    reference: `INV-${invoice}`,
  }),
});
const letter = await res.json();
if (!res.ok) {
  const { code, message, fix, draft } = letter.error;
  console.error(`Not mailed. ${code}: ${message} ${fix}`);
  if (draft) console.error("A person can still pay for it here:", draft.approval_url);
  process.exit(1);
}
console.log(`${letter.id} is ${letter.state}: $${(letter.total_cents / 100).toFixed(2)}. Cancel free until ${letter.cancel_until}.`);
