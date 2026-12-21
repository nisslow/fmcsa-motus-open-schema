// Zero-dependency Node.js 20+ Standby REST check for MOTUS Carrier Guard.

const STANDBY_BASE_URL = 'https://lavlev-labs--motus-carrier-guard.apify.actor';

async function main() {
  const token = (process.env.APIFY_API_TOKEN || '').trim();
  if (!token) {
    throw new Error('Set APIFY_API_TOKEN environment variable before running.');
  }

  const identifier = process.argv[2] || '1355905';
  const url = `${STANDBY_BASE_URL}/v1/check?q=${encodeURIComponent(identifier)}`;

  const resp = await fetch(url, {
    method: 'GET',
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: 'application/json'
    },
    signal: AbortSignal.timeout(30_000)
  });

  const text = await resp.text();
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status}: ${text}`);
  }

  const data = JSON.parse(text);
  console.log(JSON.stringify(data, null, 2));
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exitCode = 1;
});
