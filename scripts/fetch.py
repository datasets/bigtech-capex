"""Download the four SEC XBRL company-concept files into archive/.
    python3 scripts/fetch.py        (standard library only)

https://data.sec.gov/api/xbrl/companyconcept/CIK<cik>/us-gaap/<concept>.json for Alphabet
(0001652044), Microsoft (0000789019) and Meta (0001326801), concept
PaymentsToAcquirePropertyPlantAndEquipment, and Amazon (0001018724), concept
PaymentsToAcquireProductiveAssets. SEC asks for a User-Agent naming the organisation and an email;
it refuses the house User-Agent, so this sends "DataHub Research hello@datahub.io" (approved
exception, Factory docs/dataset-flow.md). Requests are spaced out, well under SEC's 10 a second.
Writes archive/<company>.json and archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "DataHub Research hello@datahub.io"
URL = "https://data.sec.gov/api/xbrl/companyconcept/CIK{}/us-gaap/{}.json"
COMPANIES = [("alphabet", "0001652044", "PaymentsToAcquirePropertyPlantAndEquipment"),
             ("microsoft", "0000789019", "PaymentsToAcquirePropertyPlantAndEquipment"),
             ("meta", "0001326801", "PaymentsToAcquirePropertyPlantAndEquipment"),
             ("amazon", "0001018724", "PaymentsToAcquireProductiveAssets")]

files = []
for stem, cik, concept in COMPANIES:
    url = URL.format(cik, concept)
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)
    d = json.loads(body)
    if d.get("tag") != concept or "USD" not in d.get("units", {}):
        raise SystemExit(f"fetch: {url}: unexpected response")
    (ARCHIVE / f"{stem}.json").write_bytes(body)
    files.append({"name": f"{stem}.json", "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "entity": d.get("entityName")})
    time.sleep(1)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
print(", ".join(f"{f['entity']}" for f in files))
