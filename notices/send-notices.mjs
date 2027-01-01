// Make a Florida Notice to Owner for each job. Runs as it is: without MAILMANAPI_KEY it takes a free test key.
const API = "https://mailmanapi.com/v1";

async function call(path, body = {}, key, idempotencyKey) {
  const response = await fetch(API + path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(key && { Authorization: `Bearer ${key}` }),
      ...(idempotencyKey && { "Idempotency-Key": idempotencyKey }),
    },
    body: JSON.stringify(body),
  });
  return response.json();
}

const KEY = process.env.MAILMANAPI_KEY || (await call("/test-keys")).key;

// A sample job. Yours come from your records, each with its real first day: the legal deadline counts from it.
const jobs = [{
  number: "1042", customer: "Example Builders LLC",
  firstDay: new Date(Date.now() - 3 * 86_400_000).toISOString().slice(0, 10),
  site: "301 S Monroe St, Tallahassee, FL 32301",
  // Leave the owner out, and we look it up in the county's property records.
  ownerName: "Example Owner LLC", ownerAddress: "500 S Bronough St, Tallahassee, FL 32399",
}];

for (const job of jobs) {
  const notice = await call("/notices", {
    state: "FL",
    first_day: job.firstDay, // first delivery or first day of work, YYYY-MM-DD
    site: job.site,
    hired_by: "contractor", // who ordered from you
    hired_by_name: job.customer,
    owner_name: job.ownerName,
    owner_address: job.ownerAddress,
    work: "Lumber and building materials",
    company_name: "Example Supply Co",
    company_address: "300 S Adams St, Tallahassee, FL 32301",
    signer: "Maria Example",
    reference: job.number,
  }, KEY, `nto-${job.number}`);
  if (notice.error) console.log(job.number, notice.error.code, notice.error.message);
  else console.log(job.number, "order by", notice.order_by, "|", notice.total_cents, "cents |", notice.notice_url);
}
