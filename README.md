# FMCSA MOTUS Open Schema & Compliance Client Examples

Open developer reference for the **13 official U.S. DOT / FMCSA MOTUS & Company Census Socrata datasets** (`data.transportation.gov`), plus ready-to-use Python, Node.js, n8n 2.x, and MCP client examples for real-time carrier vetting (BIPD liability insurance, cargo insurance, broker bonds, SAFER-equivalent census/MCS-150 fields, and chameleon or double-brokering risk signals).

> **Hosted API & MCP Server (maintained parsing, retries, and `_ALL`/`_DIFF` freshness checks):**
> - Apify Actor: [lavlev-labs/motus-carrier-guard](https://apify.com/lavlev-labs/motus-carrier-guard) (`from $2.80 / 1,000` carrier checks)
> - Live Example Task: [FMCSA Carrier Insurance & BMC-35 Checker](https://apify.com/lavlev-labs/motus-carrier-guard/examples/fmcsa-carrier-insurance-bmc-35-checker)
> - Remote Streamable HTTP MCP endpoint: `https://lavlev-labs--motus-carrier-guard.apify.actor/mcp`

---

## Official FMCSA MOTUS & Company Census Datasets (13 Tables)

Machine-readable catalog: [`datasets/motus-datasets.json`](./datasets/motus-datasets.json)

| Dataset | Socrata ID | Cadence | Primary Purpose |
| :--- | :--- | :--- | :--- |
| Company Census File | `az4n-8mr2` | Full | SAFER-equivalent fleet counts, `MCS-150` date, `safety_rating` (`U`/`C`/`S`), `hm_ind`, `prior_revoke_flag`, physical address |
| Motus Carrier (`_ALL`) | `inys-ebih` | Full | Operating authority rows (`MC`/`MX`/`FF`), `min_cov_amount`, `cargo_req`, `bond_req`, mail flags |
| Motus Carrier (`_DIFF`) | `nakq-58th` | Daily diff | Same-day operating authority changes |
| Motus Insur (`_ALL`) | `c5y8-a4uz` | Full | Active insurance filings (`BMC-91`/`91X`/`82`/`84`/`85`/`34`/`83`) & `BMC-35` notices |
| Motus Insur (`_DIFF`) | `x96h-evps` | Daily diff | Same-day insurance filings & replacement policies |
| Motus InsHist (`_ALL`) | `3uet-3z4i` | Full | Historical insurance filing archive |
| Motus InsHist (`_DIFF`) | `xe5s-wca7` | Daily diff | Same-day policy cancellations (closes the 2-hour `_ALL` lag) |
| Motus RevokeSuspend (`_ALL`) | `wb4f-neki` | Full | Operating authority involuntary/voluntary suspension & revocation orders |
| Motus RevokeSuspend (`_DIFF`) | `e67p-xyd5` | Daily diff | Same-day pending 30-day suspension notices |
| Motus AuthHist (`_ALL`) | `yu5v-wbh6` | Full | Authority grant, revocation, and reinstatement history |
| Motus AuthHist (`_DIFF`) | `dm5j-zc6c` | Daily diff | Same-day authority status transitions |
| Motus BOC-3 (`_ALL`) | `6snj-ed7q` | Full | Blanket/process agent designation filings |
| Motus BOC-3 (`_DIFF`) | `mhr5-hjyc` | Daily diff | Same-day BOC-3 additions/updates |

Base endpoint pattern: `https://data.transportation.gov/resource/<dataset_id>.json`

---

## 5 Common Engineering Traps in FMCSA MOTUS Data

1. **The `BMC-35` Cancellation Trap:** `Motus Insur` can list a `BMC-35` Notice of Cancellation row with a `$1,000,000` policy limit right next to (or after) a `BMC-91X` row. Naive parsers treat it as active liability coverage; you must filter out `BMC-35`-cancelled policies before stacking BIPD coverage.
2. **Primary + Excess Stacking & `BMC-82`:** Active BIPD limits combine `BMC-91`, `BMC-91X`, and `BMC-82` surety bonds (`ins_type_code: '3'`). You must verify continuous `underl_lim_amount` attachment points (no gaps) and avoid double-counting overlapping excess renewals.
3. **8-Digit MC Numbers & Multi-Authority Dockets:** Newer dockets exceed 6 digits (`MC51028921`) and appear in both compact (`MC571435`) and hyphenated (`MC-571435`) forms. A single docket can carry separate Motor Carrier, Broker, and Freight Forwarder rows.
4. **`_ALL` vs `_DIFF` Freshness Window:** Daily `_DIFF` datasets refresh on a separate schedule from `_ALL`. Always compare HTTP `Last-Modified` headers before applying `_DIFF` rows so a stale morning diff never overwrites a fresher `_ALL` snapshot.
5. **30-Day Suspension Countdown False Positives:** Roughly half of pending involuntary suspension orders already have a qualifying replacement policy or reinstatement on file. Distinguish `UNRESOLVED_30D_SUSPENSION_COUNTDOWN` (`DO_NOT_LOAD`) from `FALSE_POSITIVE_COVERED` notices.

---

## Quickstart Examples

- **Python batch check (zero dependencies):** [`examples/python_batch_check.py`](./examples/python_batch_check.py)
- **Node.js Standby REST check (zero dependencies):** [`examples/node_standby_check.mjs`](./examples/node_standby_check.mjs)
- **MCP client configuration:** [`examples/mcp_client_config.json`](./examples/mcp_client_config.json)
- **n8n daily watchlist template:** [`workflows/n8n-motus-daily-watchlist.json`](./workflows/n8n-motus-daily-watchlist.json)
- **MCP Registry manifest:** [`server.json`](./server.json)

### Connect via Streamable HTTP MCP

```json
{
  "mcpServers": {
    "motus-carrier-guard": {
      "type": "streamable-http",
      "url": "https://lavlev-labs--motus-carrier-guard.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_API_TOKEN"
      }
    }
  }
}
```

### Run via Python

```bash
export APIFY_API_TOKEN="apify_api_..."
python examples/python_batch_check.py
```

### Run via Node.js (20+)

```bash
export APIFY_API_TOKEN="apify_api_..."
node examples/node_standby_check.mjs 1355905
```

---

## Legal & Data Attribution

All referenced datasets are public-domain U.S. Department of Transportation / FMCSA Open Data (`17 U.S.C. § 105`). This repository contains only public schema metadata, workflow templates, and client integration examples, with no personal data (PII). Not affiliated with or endorsed by USDOT or FMCSA.

## License

MIT. See [`LICENSE`](./LICENSE).
