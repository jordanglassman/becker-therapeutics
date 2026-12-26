#!/usr/bin/env python3
"""Build the standalone HTML file from catalog.json and index.template.html.

Requires only Python 3's standard library.
"""
from pathlib import Path
import json
import re
from datetime import date

HERE = Path(__file__).resolve().parent
catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
assert catalog["drugs"] and catalog["sources"]
ids = [x["id"] for x in catalog["drugs"]]
assert len(ids) == len(set(ids)), "Duplicate program id"
drugs_by_id = {d["id"]: d for d in catalog["drugs"]}
evidence_types = {"function", "clinical", "biomarker", "safety", "preclinical", "unreported"}
outcome_statuses = {"signal", "negative", "mixed", "uncertain", "no-result", "safety-only", "preclinical"}
news_types = {"trial-progress", "trial-design", "corporate", "regulatory", "clinical-results", "development-plan", "research-publication", "safety-update"}
for drug in catalog["drugs"]:
    assert drug["momentum"] in {"active", "awaiting", "prospective", "historical", "discontinued", "setback", "unconfirmed", "completed"}, f"Invalid momentum: {drug['name']}"
    assert drug["refs"], f"Missing source links for {drug['name']}"
    assert drug["claims"], f"Missing factual claims for {drug['name']}"
    assessments = drug["evidenceAssessment"]
    assert isinstance(assessments, list) and assessments, f"Missing evidence assessment: {drug['name']}"
    for item in assessments:
        assert item["types"] and set(item["types"]).issubset(evidence_types), "Invalid evidence type"
        assert len(set(item["types"])) == len(item["types"]), "Duplicate evidence type"
        assert item["status"] in outcome_statuses, "Invalid evidence outcome"
        assert all(isinstance(item[k], str) and item[k].strip() for k in ("population", "design", "finding", "limits")), "Missing evidence assessment fields"
        assert item["refs"] and set(item["refs"]).issubset(drug["refs"]), "Assessment refs must support the linked drug"
        if "unreported" in item["types"]:
            assert item["types"] == ["unreported"] and item["status"] == "no-result", "Unreported outcomes cannot be classified as measured results"
        if "preclinical" in item["types"]:
            assert item["types"] == ["preclinical"] and item["status"] == "preclinical", "Preclinical evidence is not a human result"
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
    assert update["newsType"] in news_types, "Invalid news type"
    assert isinstance(update["interpretation"], str) and update["interpretation"].strip(), "Missing independent interpretation"
    assert update["whyBecker"].strip() and update["unknown"].strip(), "Missing Becker news context"
    therapy_id = update.get("therapyId")
    assert isinstance(therapy_id, str) and therapy_id in drugs_by_id, f"Invalid therapy link: {update['title']}"
    assert set(update["refs"]).issubset(drugs_by_id[therapy_id]["refs"]), f"News references must support its linked therapy: {update['title']}"
for update in catalog["updates"] + catalog.get("siteChanges", []):
    assert update["refs"] and all(k in catalog["sources"] for k in update["refs"])
for change in catalog.get("siteChanges", []):
    assert change["url"].startswith("https://")
    assert all(k in ids for k in change["therapyIds"])
focus = catalog["patientFocus"]
date.fromisoformat(focus["reviewedOn"])
assert len(focus["watch"]) <= 6 and len({x["therapyId"] for x in focus["watch"]}) == len(focus["watch"]), "Invalid watch list"
for group in ("watch", "milestones", "trials"):
    for item in focus[group]:
        assert item["therapyId"] in drugs_by_id, "Invalid patient-focus therapy"
        assert item["refs"] and set(item["refs"]).issubset(drugs_by_id[item["therapyId"]]["refs"]), "Invalid patient-focus sources"
        required = {"watch": ("why", "next"), "milestones": ("title", "windowLabel", "text"), "trials": ("name", "status", "eligibility", "locations")}[group]
        assert all(isinstance(item[k], str) and item[k].strip() for k in required), "Missing patient-focus details"
for milestone in focus["milestones"]:
    assert milestone["kind"] in {"estimate", "plan"}
    if milestone["deadline"] is not None:
        date.fromisoformat(milestone["deadline"])
for trial in focus["trials"]:
    assert trial["category"] in {"becker-recruiting", "becker-planned", "related-dmd"}
    date.fromisoformat(trial["checkedOn"])
    if trial["category"] != "becker-planned" or trial.get("trialId"):
        assert re.fullmatch(r"NCT[0-9]{8}", trial["trialId"]), "Invalid trial ID"
json_text = json.dumps(catalog, ensure_ascii=False, separators=(",", ":"))
# Prevent closing the JSON script element via its data.
json_text = json_text.replace("</", "<\\/")
html = (HERE / "index.template.html").read_text(encoding="utf-8").replace("__CATALOG_JSON__", json_text)
(HERE / "index.html").write_text(html, encoding="utf-8")
print(f"Built index.html: {len(catalog['drugs'])} programs, {len(catalog['sources'])} source records")
