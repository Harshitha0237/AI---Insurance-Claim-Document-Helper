class InsuranceService:
    KNOWLEDGE_BASE = {
        "cashless_claim": {
            "title": "Cashless Claim",
            "icon": "fa-credit-card",
            "summary": "Direct payment settling between the insurer and hospital without upfront cash from the policyholder.",
            "description": "With cashless claim services, you can undergo medical treatment at any network hospital without paying the hospital bill directly (except for non-medical expenses and co-pays). The hospital coordinates directly with the Third Party Administrator (TPA) or insurer to clear the dues. Pre-authorization is required at least 48 hours prior to planned hospitalizations or within 24 hours of emergency admissions."
        },
        "reimbursement_claim": {
            "title": "Reimbursement Claim",
            "icon": "fa-hand-holding-usd",
            "summary": "Paying treatment costs upfront and claiming a reimbursement from the insurer afterwards.",
            "description": "If you undergo treatment at a non-network hospital, you must settle the hospital bills directly upon discharge. Following this, you submit original hospital bills, pharmacy receipts, the discharge summary, diagnostic reports, and filled claim forms to your insurance provider for reimbursement. Claims must typically be filed within 15 to 30 days post-discharge."
        },
        "waiting_period": {
            "title": "Waiting Period",
            "icon": "fa-clock",
            "summary": "The time duration you must wait before specific medical treatments or diseases are covered.",
            "description": "Health policies include different waiting periods: 1) Initial 30-day waiting period where no claims are approved except for accidental emergencies; 2) Specific disease waiting periods (typically 1-2 years for ailments like hernia, cataracts, joint replacement); 3) Pre-Existing Disease (PED) waiting periods (usually 2-4 years of continuous coverage)."
        },
        "co_payment": {
            "title": "Co-payment",
            "icon": "fa-percentage",
            "summary": "A fixed percentage of the claim amount that the policyholder must pay out of pocket.",
            "description": "Co-payment is a cost-sharing requirement where the insured agrees to pay a specific percentage of the total medical bill. For example, with a 10% co-payment clause, if the approved claim is $10,000, you pay $1,000, and the insurer pays $9,000. It is common in senior citizen plans or low-premium policies."
        },
        "deductible": {
            "title": "Deductible",
            "icon": "fa-coins",
            "summary": "A fixed amount the insured pays before the insurance company pays any expenses.",
            "description": "A deductible is the specified annual or per-claim threshold. The insurance provider will only start paying once your cumulative medical bills exceed this deductible amount. For instance, if your deductible is $2,000 and your claim is $5,000, you pay $2,000, and the insurer covers the remaining $3,000."
        },
        "network_hospital": {
            "title": "Network Hospital",
            "icon": "fa-hospital",
            "summary": "Hospitals that have direct tie-ups with the insurance provider for cashless billing.",
            "description": "Network hospitals have pre-negotiated tariff rates with the insurer. Opting for a network hospital guarantees cashless claim processing and prevents unexpected bill inflation. Insurers maintain lists of network hospitals on their website or app."
        },
        "claim_settlement_ratio": {
            "title": "Claim Settlement Ratio (CSR)",
            "icon": "fa-chart-pie",
            "summary": "Percentage of total claims received that are approved and settled by the insurer.",
            "description": "CSR indicates the reliability of the insurance provider. A CSR above 95% is considered excellent. It is calculated annually by dividing the number of settled claims by the total claims received."
        },
        "policy_coverage": {
            "title": "Policy Coverage",
            "icon": "fa-shield-alt",
            "summary": "The range of medical conditions, procedures, and costs covered under the policy.",
            "description": "Coverage outlines what expenses are included in the plan, such as room rent limits, pre and post-hospitalization costs (typically 30/60 or 60/90 days), daycare procedures, ICU charges, organ donor expenses, and ambulance fees."
        },
        "pre_existing_disease": {
            "title": "Pre-existing Disease (PED)",
            "icon": "fa-heartbeat",
            "summary": "A medical condition or ailment diagnosed before purchasing the health insurance policy.",
            "description": "Diseases like diabetes, hypertension, asthma, or thyroid conditions that existed prior to taking the policy are categorized as Pre-Existing Diseases. Insurers cover them only after the completion of the policy's PED waiting period (usually 2 to 4 years of continuous renewals)."
        },
        "no_claim_bonus": {
            "title": "No Claim Bonus (NCB)",
            "icon": "fa-gift",
            "summary": "A reward given to policyholders for not filing any claim in a policy year.",
            "description": "NCB is usually offered as a cumulative bonus where the sum insured is increased by a certain percentage (e.g., 10% to 50%) at no extra premium, or as a discount on the renewal premium. The maximum bonus cap is typically 50% to 100% of the base sum insured."
        },
        "grace_period": {
            "title": "Grace Period",
            "icon": "fa-calendar-alt",
            "summary": "An extension of time allowed to pay the renewal premium without policy lapse.",
            "description": "If you miss your premium payment due date, insurers provide a grace period of 15 to 30 days to clear the payment. While the policy benefits and continuity are preserved during this timeframe, you cannot claim insurance for any hospitalization occurring during the grace period before payment is settled."
        },
        "renewal": {
            "title": "Policy Renewal",
            "icon": "fa-sync-alt",
            "summary": "The yearly payment to keep the health policy active and maintain continuous benefits.",
            "description": "Health insurance policies must be renewed annually. Lifelong renewability is mandated by regulators, meaning insurers cannot refuse renewal based on your age or claim history, provided you renew on time and pay the required premiums."
        }
    }

    @classmethod
    def get_term_details(cls, term_key):
        """Fetches detailed dictionary about an insurance term."""
        return cls.KNOWLEDGE_BASE.get(term_key)

    @classmethod
    def get_all_terms(cls):
        """Returns all knowledge base terms."""
        return list(cls.KNOWLEDGE_BASE.values())

    @staticmethod
    def compare_policies(policy_a, policy_b):
        """
        Performs a side-by-side comparison of two policies.
        Expects dictionaries containing key attributes: sum_insured, room_rent, co_pay, waiting_period, ncb.
        """
        comparison = {
            "Sum Insured": (policy_a.get("sum_insured", "N/A"), policy_b.get("sum_insured", "N/A")),
            "Room Rent Limit": (policy_a.get("room_rent", "No Limit"), policy_b.get("room_rent", "No Limit")),
            "Co-payment Clause": (policy_a.get("co_pay", "No Co-pay"), policy_b.get("co_pay", "No Co-pay")),
            "PED Waiting Period": (policy_a.get("waiting_period", "3 Years"), policy_b.get("waiting_period", "3 Years")),
            "No Claim Bonus (NCB)": (policy_a.get("ncb", "10% per year"), policy_b.get("ncb", "10% per year")),
            "Restoration Benefit": (policy_a.get("restoration", "Not Available"), policy_b.get("restoration", "Not Available")),
            "Annual Premium Estimate": (policy_a.get("premium", "N/A"), policy_b.get("premium", "N/A"))
        }
        return comparison
