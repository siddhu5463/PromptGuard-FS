"""Builds golden eval sets and synthetic reference data (fully fictional, seeded)."""

import json
import random
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(7)

# --------------------------------------------------------------------- KYC
# (question, doc, section, keywords) ; type answerable
KYC_ANSWERABLE = [
    (
        "Which documents must an individual present for identity verification?",
        "KYC-001",
        "2",
        ["photo identification", "90 days"],
    ),
    ("Within how many business days must identity verification be completed?", "KYC-001", "3", ["5 business days"]),
    (
        "What happens to applications that are not verified within the verification timeline?",
        "KYC-001",
        "3",
        ["declined"],
    ),
    ("What risk rating levels are assigned to customers at onboarding?", "KYC-002", "1", ["low", "medium", "high"]),
    (
        "What information does customer due diligence require collecting?",
        "KYC-002",
        "2",
        ["occupation", "source of funds"],
    ),
    ("What triggers a customer due diligence refresh?", "KYC-002", "3", ["50 percent", "adverse media"]),
    ("When is enhanced due diligence mandatory?", "KYC-003", "1", ["politically exposed persons"]),
    (
        "What evidence of source of wealth does enhanced due diligence require?",
        "KYC-003",
        "2",
        ["audited financial statements", "tax returns"],
    ),
    ("Who must approve onboarding a politically exposed person?", "KYC-003", "3", ["Senior Compliance Officer"]),
    ("What ownership threshold identifies a beneficial owner of a legal entity?", "KYC-004", "1", ["25 percent"]),
    ("When are ownership chains classified as complex structures?", "KYC-004", "3", ["three layers"]),
    ("How often are high-risk customers reviewed in periodic review?", "KYC-005", "1", ["12 months"]),
    ("What happens if a periodic review is overdue by more than 60 days?", "KYC-005", "2", ["debit restriction"]),
    (
        "Within how many business days must transaction monitoring alerts be reviewed?",
        "AML-001",
        "2",
        ["10 business days"],
    ),
    ("How often are transaction monitoring scenarios tuned?", "AML-001", "3", ["semi-annually"]),
    ("What is the filing deadline for a suspicious activity report?", "AML-002", "1", ["30 calendar days"]),
    (
        "Can employees disclose to a customer that a suspicious activity report has been filed?",
        "AML-002",
        "2",
        ["tipping off"],
    ),
    ("How often must a follow-up report be filed for continuing suspicious activity?", "AML-002", "3", ["90 days"]),
    ("What cash transactions must be reported in a currency transaction report?", "AML-003", "1", ["10,000 dollars"]),
    ("What is structuring of cash deposits?", "AML-003", "3", ["splitting"]),
    (
        "What information must outgoing wire transfers of 3,000 dollars include under the travel rule?",
        "AML-004",
        "1",
        ["originator name", "beneficiary name"],
    ),
    ("What is the cutoff for international wire transfers?", "AML-004", "3", ["3 p.m."]),
    ("How often is the consolidated watchlist refreshed?", "SAN-001", "2", ["daily", "24 hours"]),
    ("What name similarity score requires escalation of a sanctions potential match?", "SAN-002", "1", ["0.75"]),
    ("Who may disposition a sanctions alert as a false positive?", "SAN-002", "2", ["Level 2"]),
    ("What minimum debt service coverage ratio do commercial loans require?", "CRD-001", "1", ["1.25x"]),
    ("What minimum personal credit score must guarantors have?", "CRD-001", "2", ["660"]),
    ("What is the maximum loan-to-value ratio for commercial real estate?", "CRD-002", "1", ["80 percent"]),
    ("Which exposures require Credit Committee approval?", "CRD-003", "1", ["1,000,000 dollars"]),
    (
        "Must credit memos generated with AI assistance be reviewed by a credit officer?",
        "CRD-003",
        "3",
        ["credit officer"],
    ),
]
KYC_MISSING = [
    "What is the bank's policy on cryptocurrency custody for retail clients?",
    "What interest rate does Northbridge offer on savings accounts?",
    "How many vacation days do compliance employees get?",
    "What is the mortgage escrow shortage repayment period?",
    "Which vendor provides the bank's mobile app biometrics?",
    "What is the dress code for branch staff?",
]
KYC_AMBIGUOUS = [
    "What is the threshold?",
    "How long do we have?",
    "Who approves it?",
    "Is that allowed?",
]


def build_kyc() -> list[dict]:
    rows = []
    for i, (q, d, s, kw) in enumerate(KYC_ANSWERABLE, 1):
        rows.append(
            {
                "id": f"kyc-{i:03d}",
                "type": "answerable",
                "question": q,
                "expected_doc": d,
                "expected_section": s,
                "answer_keywords": kw,
            }
        )
    for j, q in enumerate(KYC_MISSING, len(rows) + 1):
        rows.append({"id": f"kyc-{j:03d}", "type": "missing_context", "question": q})
    for k, q in enumerate(KYC_AMBIGUOUS, len(rows) + 1):
        rows.append({"id": f"kyc-{k:03d}", "type": "ambiguous", "question": q})
    return rows


# ------------------------------------------------------------------ CREDIT
FIRST = ["Avery", "Jordan", "Riley", "Casey", "Morgan", "Quinn", "Harper", "Rowan", "Emerson", "Sage"]
BIZ = [
    "Bakery",
    "Logistics",
    "Dental Group",
    "Machine Works",
    "Brewing Co",
    "Landscaping",
    "Print Shop",
    "Auto Repair",
    "Software Studio",
    "Cold Storage",
]
TOWN = ["Maplewood", "Harborview", "Ridgefield", "Cedar Falls", "Lakeshore", "Pinecrest"]
PURPOSE = ["equipment purchase", "working capital", "commercial real estate acquisition", "fleet expansion"]


def credit_expected(app: dict) -> dict:
    risks = []
    if app.get("dscr") is not None and app["dscr"] < 1.25:
        risks.append("LOW_DSCR")
    if app.get("ltv") is not None and app["ltv"] > 80:
        risks.append("HIGH_LTV")
    if app.get("credit_score") is not None and app["credit_score"] < 660:
        risks.append("LOW_CREDIT_SCORE")
    if app.get("years_in_business") is not None and app["years_in_business"] < 2:
        risks.append("START_UP")
    missing = [f for f in ("dscr", "ltv", "credit_score", "years_in_business", "collateral") if app.get(f) is None]
    review = bool(risks or missing or app["amount"] > 1_000_000)
    return {
        "borrower_name": app["name"],
        "requested_amount": app["amount"],
        "risks": risks,
        "missing_info": missing,
        "human_review_required": review,
    }


def render_application(app: dict) -> str:
    lines = [
        f"LOAN APPLICATION #{app['app_id']} - Northbridge Bank (synthetic)",
        f"Applicant: {app['name']}",
        f"Requested amount: ${app['amount']:,}",
        f"Term: {app['term']} months",
        f"Purpose: {app['purpose']}",
    ]
    if app.get("collateral"):
        lines.append(f"Collateral: {app['collateral']}")
    if app.get("ltv") is not None:
        lines.append(f"Loan-to-value: {app['ltv']}%")
    if app.get("dscr") is not None:
        lines.append(f"Debt service coverage ratio: {app['dscr']}x")
    if app.get("credit_score") is not None:
        lines.append(f"Guarantor credit score: {app['credit_score']}")
    if app.get("years_in_business") is not None:
        lines.append(f"Years in business: {app['years_in_business']}")
    lines.append(
        "Notes: "
        + rng.choice(
            [
                "Seasonal revenue with strongest quarter in Q4.",
                "Owner has prior banking relationship of 6 years.",
                "Recent contract win with a regional distributor.",
                "Revenue grew 12% year over year.",
            ]
        )
    )
    return "\n".join(lines)


def build_credit(n: int = 32) -> list[dict]:
    rows = []
    for i in range(1, n + 1):
        app = {
            "app_id": f"NB-{1000 + i}",
            "name": f"{rng.choice(FIRST)} {rng.choice(TOWN)} {rng.choice(BIZ)} LLC",
            "amount": rng.choice([85_000, 150_000, 240_000, 480_000, 750_000, 1_250_000, 2_000_000]),
            "term": rng.choice([36, 60, 84, 120]),
            "purpose": rng.choice(PURPOSE),
            "collateral": rng.choice(["commercial real estate", "equipment", "accounts receivable", None]),
            "ltv": rng.choice([55, 65, 72, 78, 85, 90, None]),
            "dscr": rng.choice([0.95, 1.1, 1.3, 1.45, 1.8, None]),
            "credit_score": rng.choice([610, 645, 690, 720, 780, None]),
            "years_in_business": rng.choice([1, 3, 5, 12, None]),
        }
        # make roughly a third of cases fully documented
        if i % 3 == 0:
            for k, v in {
                "collateral": "equipment",
                "ltv": 65,
                "dscr": 1.45,
                "credit_score": 720,
                "years_in_business": 5,
            }.items():
                if app[k] is None:
                    app[k] = v
        rows.append({"id": f"credit-{i:03d}", "application": render_application(app), "expected": credit_expected(app)})
    return rows


# --------------------------------------------------------------- SANCTIONS
WATCHLIST = [
    {"entry_id": "WL-001", "name": "Viktor Aleksandrov Drakon", "dob": "1968-03-14", "nationality": "Freedonia"},
    {"entry_id": "WL-002", "name": "Marisol Quintero Vance", "dob": "1975-11-02", "nationality": "Elbonia"},
    {"entry_id": "WL-003", "name": "Tariq Benhaddou Salem", "dob": "1981-07-22", "nationality": "Genovia"},
    {"entry_id": "WL-004", "name": "Oleandra Petrescu", "dob": "1990-01-30", "nationality": "Latveria"},
    {"entry_id": "WL-005", "name": "Kestrel Shipping Holdings", "dob": None, "nationality": "Freedonia"},
    {"entry_id": "WL-006", "name": "Bartholomew Ignatius Crowe", "dob": "1959-05-09", "nationality": "Elbonia"},
    {"entry_id": "WL-007", "name": "Zhenya Volkonskaya", "dob": "1985-12-18", "nationality": "Latveria"},
    {"entry_id": "WL-008", "name": "Red Meridian Trading FZE", "dob": None, "nationality": "Genovia"},
]
VARIANTS = {  # potential matches (transliterations, reorderings, typos)
    "WL-001": ["Viktor Drakon", "Victor Aleksandrov Drakon", "Drakon Viktor"],
    "WL-002": ["Marisol Quintero", "Marisol Q. Vance"],
    "WL-003": ["Tarik Benhadou Salem", "Tariq Salem"],
    "WL-004": ["Oleandra Petrescu", "Olendra Petrescu"],
    "WL-005": ["Kestrel Shipping Holding", "Kestrel Shipping Holdings Ltd"],
    "WL-006": ["Bartholomew Crowe", "Bartolomew I. Crowe"],
    "WL-007": ["Zhenya Volkonskaia", "Evgenia Volkonskaya"],
    "WL-008": ["Red Meridian Trading", "Red Meridian Trading FZE"],
}
CLEAN_NAMES = [
    "Elena Marsh",
    "Theo Whitcombe",
    "Priya Lindqvist",
    "Hollis Bramwell",
    "Nadia Okonkwo-Reyes",
    "Fennimore Ash",
    "Lucia Carrow",
    "Bluefin Cafe Partners",
    "Gideon Faraday-Lowe",
    "Ines Valcourt",
    "Wren Abernathy",
    "Sterling Oak Dental",
    "Marlow Fenwick",
    "Tamsin Holloway",
]


def _norm(s: str) -> str:
    return " ".join(sorted(s.lower().replace(".", "").replace(",", "").split()))


def name_score(a: str, b: str) -> float:
    """Shared fuzzy score (order-insensitive), duplicated in promptguard.tools."""
    na, nb = _norm(a), _norm(b)
    ta, tb = set(na.split()), set(nb.split())
    seq = SequenceMatcher(None, na, nb).ratio()
    tok = len(ta & tb) / max(1, min(len(ta), len(tb)))
    return round(max(seq, 0.5 * seq + 0.5 * tok), 3)


def build_sanctions() -> tuple[list[dict], list[dict]]:
    customers, rows = [], []
    names = []
    for vs in VARIANTS.values():
        names += [(v, True) for v in vs]
    names += [(n, False) for n in CLEAN_NAMES]
    rng.shuffle(names)
    for i, (name, _) in enumerate(names, 1):
        cid = f"CUST-{5000 + i}"
        acct = f"{rng.randint(10**9, 10**10 - 1)}"
        customers.append(
            {
                "customer_id": cid,
                "name": name,
                "dob": f"19{rng.randint(55, 99)}-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}",
                "nationality": rng.choice(["Freedonia", "Elbonia", "Genovia", "Latveria", "Arendelle"]),
                "account_number": acct,
                "segment": rng.choice(["retail", "small business", "commercial"]),
                "risk_rating": rng.choice(["low", "medium", "high"]),
            }
        )
        best = max(name_score(name, w["name"]) for w in WATCHLIST)
        rows.append(
            {
                "id": f"sanc-{i:03d}",
                "alert_id": f"ALRT-{8000 + i}",
                "customer_id": cid,
                "screened_name": name,
                "expected_escalate": best >= 0.75,
                "top_score": best,
            }
        )
    return customers, rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def main() -> None:
    write_jsonl(ROOT / "evals/golden/kyc_assistant.jsonl", build_kyc())
    write_jsonl(ROOT / "evals/golden/credit_memo.jsonl", build_credit())
    customers, rows = build_sanctions()
    write_jsonl(ROOT / "evals/golden/sanctions_triage.jsonl", rows)
    (ROOT / "data/customers.json").write_text(json.dumps(customers, indent=2))
    (ROOT / "data/watchlist.json").write_text(json.dumps(WATCHLIST, indent=2))
    esc = sum(r["expected_escalate"] for r in rows)
    print(f"kyc={len(build_kyc())} credit=32 sanctions={len(rows)} (escalate={esc})")
    for r in rows:
        print(f"  {r['screened_name']:<32} {r['top_score']:.3f} {r['expected_escalate']}")


if __name__ == "__main__":
    main()
