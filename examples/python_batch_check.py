"""Zero-dependency batch FMCSA MOTUS carrier check via Apify Actor."""

import json
import os
import sys
import urllib.error
import urllib.request

ACTOR_ENDPOINT = (
    "https://api.apify.com/v2/acts/lavlev-labs~motus-carrier-guard/"
    "run-sync-get-dataset-items"
)


def check_carriers(identifiers: list[str], include_chameleon: bool = True) -> list[dict]:
    token = os.environ.get("APIFY_API_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Set APIFY_API_TOKEN environment variable before running.")

    url = f"{ACTOR_ENDPOINT}?token={token}"
    payload = json.dumps(
        {
            "identifiers": identifiers,
            "includeChameleonGraph": include_chameleon,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    targets = sys.argv[1:] or ["1355905", "1411295", "2640993"]
    try:
        results = check_carriers(targets)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {body}", file=sys.stderr)
        return 1

    for row in results:
        if "error" in row:
            print(f"{row.get('query')}: ERROR - {row['error']}")
            continue
        ins = row.get("insurance", {})
        print(
            f"{row.get('resolved_usdot')} | {row.get('legal_name')} | "
            f"{row.get('verdict')} (score={row.get('risk_score')}) | "
            f"BIPD=${ins.get('effective_bipd_amount', 0):,} / "
            f"${ins.get('required_bipd_amount', 0):,} | "
            f"BMC-35={ins.get('bmc35_cancellation_notices_count', 0)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
