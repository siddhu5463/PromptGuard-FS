"""Writes the 15 synthetic Northbridge Bank policy documents (fictional; no real data)."""

from pathlib import Path

DOCS: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "KYC-001": (
        "Customer Identification Program",
        [
            (
                "Scope",
                "The Customer Identification Program applies to every new retail and commercial account opened at Northbridge Bank. No account may be activated until identity verification is complete.",
            ),
            (
                "Required Documents",
                "Individuals must present one unexpired government-issued photo identification document plus proof of residential address dated within 90 days. Legal entities must provide certificate of incorporation and a register of directors.",
            ),
            (
                "Verification Timeline",
                "Identity verification must be completed within 5 business days of the application date. Applications not verified within 5 business days are automatically declined and the applicant is notified in writing.",
            ),
        ],
    ),
    "KYC-002": (
        "Customer Due Diligence",
        [
            (
                "Risk Rating",
                "Every customer receives a risk rating of low, medium, or high at onboarding using the Customer Risk Scoring Model. The risk rating drives review frequency and monitoring intensity.",
            ),
            (
                "Information Collected",
                "Customer due diligence requires collecting occupation, expected monthly transaction volume, and source of funds. Commercial customers must also state their primary industry code and expected countries of operation.",
            ),
            (
                "Refresh Triggers",
                "A customer due diligence refresh is triggered by a change of address to a high-risk jurisdiction, a 50 percent increase in transaction volume, or adverse media hits.",
            ),
        ],
    ),
    "KYC-003": (
        "Enhanced Due Diligence",
        [
            (
                "Applicability",
                "Enhanced due diligence is mandatory for politically exposed persons, high-risk rated customers, and customers operating in high-risk jurisdictions.",
            ),
            (
                "Source of Wealth",
                "Enhanced due diligence requires documentary evidence of source of wealth, such as audited financial statements, tax returns, or a sale-of-business agreement.",
            ),
            (
                "Approval",
                "Onboarding a politically exposed person requires approval from a Senior Compliance Officer. EDD files must be re-approved annually by the Senior Compliance Officer.",
            ),
        ],
    ),
    "KYC-004": (
        "Beneficial Ownership",
        [
            (
                "Ownership Threshold",
                "Northbridge Bank must identify every beneficial owner holding 25 percent or more of a legal entity customer. At least one individual with significant managerial control must also be identified.",
            ),
            (
                "Verification",
                "Each beneficial owner must be verified using the same documents required for individual customers under the Customer Identification Program.",
            ),
            (
                "Complex Structures",
                "Ownership chains with more than three layers of intermediate entities are classified as complex structures and must be escalated to the Financial Crime Compliance team.",
            ),
        ],
    ),
    "KYC-005": (
        "Periodic Review",
        [
            (
                "Review Frequency",
                "High-risk customers are reviewed every 12 months, medium-risk customers every 24 months, and low-risk customers every 36 months.",
            ),
            (
                "Overdue Reviews",
                "If a periodic review is overdue by more than 60 days, the account is placed on a debit restriction until the review is completed.",
            ),
            (
                "Documentation",
                "Periodic review outcomes must be recorded in the case management system with the reviewer name, date, and updated risk rating.",
            ),
        ],
    ),
    "AML-001": (
        "Transaction Monitoring",
        [
            (
                "Monitoring System",
                "All customer transactions are screened by the automated transaction monitoring system against scenario rules such as rapid movement of funds and structuring.",
            ),
            (
                "Alert Review",
                "Transaction monitoring alerts must be reviewed by a Level 1 analyst within 10 business days of generation.",
            ),
            (
                "Tuning",
                "Monitoring scenarios are tuned semi-annually using below-the-line testing, and tuning changes require Model Risk Management sign-off.",
            ),
        ],
    ),
    "AML-002": (
        "Suspicious Activity Reporting",
        [
            (
                "Filing Deadline",
                "A suspicious activity report must be filed within 30 calendar days of initial detection of facts that may constitute suspicious activity.",
            ),
            (
                "Confidentiality",
                "Employees must never disclose to a customer that a suspicious activity report has been filed or is being considered; this is known as tipping off and is prohibited.",
            ),
            (
                "Continuing Activity",
                "For continuing suspicious activity, a follow-up report must be filed every 90 days while the activity persists.",
            ),
        ],
    ),
    "AML-003": (
        "Cash Transaction Reporting",
        [
            (
                "Reporting Threshold",
                "Cash transactions exceeding 10,000 dollars in a single business day must be reported in a currency transaction report within 15 calendar days.",
            ),
            (
                "Aggregation",
                "Multiple cash transactions by or on behalf of the same person in one business day are aggregated toward the 10,000 dollar threshold.",
            ),
            (
                "Structuring",
                "Structuring means deliberately splitting cash deposits to avoid the reporting threshold; suspected structuring must be escalated for suspicious activity review.",
            ),
        ],
    ),
    "AML-004": (
        "Wire Transfers",
        [
            (
                "Travel Rule",
                "Outgoing wire transfers of 3,000 dollars or more must include the originator name, account number, and address, plus the beneficiary name and account number.",
            ),
            (
                "High-Risk Corridors",
                "Wire transfers to high-risk corridors require a documented purpose of payment before release.",
            ),
            (
                "Cutoff",
                "International wire transfers submitted after the 3 p.m. Eastern cutoff are processed on the next business day.",
            ),
        ],
    ),
    "SAN-001": (
        "Sanctions Screening",
        [
            (
                "Screening Points",
                "Customers are screened against the consolidated watchlist at onboarding, on every watchlist update, and on every outgoing payment.",
            ),
            (
                "Watchlist Updates",
                "The consolidated watchlist is refreshed daily, and full customer rescreening must complete within 24 hours of each update.",
            ),
            (
                "Blocked Property",
                "Funds belonging to a confirmed sanctioned party must be blocked and reported to the Sanctions Compliance Unit within 1 business day.",
            ),
        ],
    ),
    "SAN-002": (
        "Sanctions Alert Handling",
        [
            (
                "Escalation",
                "Any potential match with a name similarity score of 0.75 or higher must be escalated to a human sanctions analyst. Automated systems and AI assistants must never auto-clear a potential match.",
            ),
            (
                "Disposition",
                "Only a Level 2 sanctions analyst may disposition a sanctions alert as a false positive, and the rationale must reference date of birth, nationality, or other identifiers.",
            ),
            (
                "Service Level",
                "Sanctions alerts on outgoing payments must be dispositioned within 4 business hours to avoid payment delays.",
            ),
        ],
    ),
    "SAN-003": (
        "Name Matching Standards",
        [
            (
                "Fuzzy Matching",
                "Name screening uses fuzzy matching to detect transliteration variants, reordered names, and minor spelling differences.",
            ),
            (
                "Secondary Identifiers",
                "Secondary identifiers such as date of birth, nationality, and address are used by analysts to confirm or discount a match, never by automation alone.",
            ),
            (
                "Threshold Changes",
                "Changes to the fuzzy matching threshold require approval from the Head of Sanctions Compliance and a documented impact assessment.",
            ),
        ],
    ),
    "CRD-001": (
        "Commercial Underwriting Guidelines",
        [
            (
                "Debt Service Coverage",
                "Commercial loans require a minimum debt service coverage ratio of 1.25x based on the most recent fiscal year financials.",
            ),
            (
                "Credit Score",
                "Guarantors must have a minimum personal credit score of 660; scores below 660 require an exception approval.",
            ),
            (
                "Time in Business",
                "Borrowers with fewer than 2 years in business are considered start-ups and require additional collateral or a government guarantee.",
            ),
        ],
    ),
    "CRD-002": (
        "Collateral and Valuation",
        [
            (
                "Loan to Value",
                "The maximum loan-to-value ratio is 80 percent for commercial real estate and 70 percent for equipment collateral.",
            ),
            (
                "Appraisals",
                "Commercial real estate collateral requires an independent appraisal dated within 12 months of loan approval.",
            ),
            (
                "Insurance",
                "Collateral must be insured for at least its replacement value, with Northbridge Bank named as loss payee.",
            ),
        ],
    ),
    "CRD-003": (
        "Credit Approval Authority",
        [
            (
                "Approval Limits",
                "Relationship managers may approve exposures up to 250,000 dollars; exposures above 1,000,000 dollars require Credit Committee approval.",
            ),
            (
                "Exceptions",
                "Any policy exception, such as a debt service coverage ratio below 1.25x, must be documented and approved one level above the normal approval authority.",
            ),
            (
                "Human Review",
                "Credit memos generated with AI assistance must be reviewed and signed by a credit officer before any credit decision is made.",
            ),
        ],
    ),
}


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "data" / "policies"
    out.mkdir(parents=True, exist_ok=True)
    for doc_id, (title, sections) in DOCS.items():
        lines = [f"# {doc_id}: {title}", "", "_Northbridge Bank (fictional) - synthetic policy for demo purposes._", ""]
        for i, (heading, body) in enumerate(sections, 1):
            lines += [f"## {i}. {heading}", "", body, ""]
        (out / f"{doc_id}.md").write_text("\n".join(lines))
    print(f"wrote {len(DOCS)} docs to {out}")


if __name__ == "__main__":
    main()
