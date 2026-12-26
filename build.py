#!/usr/bin/env python3
"""Build the standalone HTML file from catalog.json and index.template.html.

Requires only Python 3's standard library.
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
assert catalog["drugs"] and catalog["sources"]
ids = [x["id"] for x in catalog["drugs"]]
assert len(ids) == len(set(ids)), "Duplicate program id"
drugs_by_id = {d["id"]: d for d in catalog["drugs"]}
for drug in catalog["drugs"]:
    assert drug["refs"], f"Missing source links for {drug['name']}"
    assert drug["claims"], f"Missing factual claims for {drug['name']}"
    for claim in drug["claims"]:
        assert claim["refs"], f"Unsourced claim for {drug['name']}"
        for key in claim["refs"]:
            assert key in catalog["sources"], f"Unknown source {key}"
    for key in drug["refs"]:
        assert key in catalog["sources"], f"Unknown source {key}"
for source in catalog["sources"].values():
    assert source["url"].startswith("https://"), source
for update in catalog["updates"]:
    assert update["refs"], "Unsourced news update"
    therapy_id = update.get("therapyId")
    assert isinstance(therapy_id, str) and therapy_id in drugs_by_id, f"Invalid therapy link: {update['title']}"
    assert set(update["refs"]).issubset(drugs_by_id[therapy_id]["refs"]), f"News references must support its linked therapy: {update['title']}"
for update in catalog["updates"] + catalog.get("siteChanges", []):
    assert update["refs"] and all(k in catalog["sources"] for k in update["refs"])
for change in catalog.get("siteChanges", []):
    assert change["url"].startswith("https://")
    assert all(k in ids for k in change["therapyIds"])
json_text = json.dumps(catalog, ensure_ascii=False, separators=(",", ":"))
# Prevent closing the JSON script element via its data.
json_text = json_text.replace("</", "<\\/")
html = (HERE / "index.template.html").read_text(encoding="utf-8").replace("__CATALOG_JSON__", json_text)
(HERE / "index.html").write_text(html, encoding="utf-8")
print(f"Built index.html: {len(catalog['drugs'])} programs, {len(catalog['sources'])} source records")
