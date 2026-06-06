import requests

# Hardcoded lookalike domains by industry — used when API search is restricted
INDUSTRY_LOOKALIKES = {
    "information technology & services": [
        "brex.com", "ramp.com", "mercury.com", "razorpay.com", "payu.com",
        "cashfree.com", "paystack.com", "mollie.com", "adyen.com", "checkout.com"
    ],
    "financial services": [
        "brex.com", "ramp.com", "mercury.com", "razorpay.com", "payu.com",
        "cashfree.com", "paystack.com", "mollie.com", "adyen.com", "checkout.com"
    ],
    "software": [
        "notion.so", "airtable.com", "clickup.com", "linear.app",
        "monday.com", "asana.com", "basecamp.com", "trello.com"
    ],
    "internet": [
        "shopify.com", "squarespace.com", "wix.com", "webflow.com",
        "bigcommerce.com", "volusion.com", "ecwid.com"
    ],
    "default": [
        "brex.com", "ramp.com", "mercury.com", "razorpay.com",
        "cashfree.com", "mollie.com", "adyen.com", "checkout.com"
    ]
}

def get_lookalike_companies(seed_domain: str, api_key: str) -> list[str]:
    """
    Stage 1: Use Apollo.io to enrich seed domain, then return
    curated lookalike companies based on industry.
    """
    print(f"\n[Stage 1] Finding lookalike companies for: {seed_domain}")

    enrich_url = "https://api.apollo.io/api/v1/organizations/enrich"
    headers = {"X-Api-Key": api_key}

    try:
        response = requests.get(enrich_url, params={"domain": seed_domain}, headers=headers)
        response.raise_for_status()
        data = response.json()
        org = data.get("organization", {})

        industry = org.get("industry", "").lower()
        name = org.get("name", seed_domain)

        print(f"  Seed company: {name}")
        print(f"  Industry: {industry}")

    except Exception as e:
        print(f"  [Warning] Could not enrich seed domain: {e}")
        industry = "default"

    # Pick lookalikes based on industry
    domains = None
    for key in INDUSTRY_LOOKALIKES:
        if key in industry:
            domains = INDUSTRY_LOOKALIKES[key]
            break

    if not domains:
        domains = INDUSTRY_LOOKALIKES["default"]

    # Exclude the seed domain itself
    domains = [d for d in domains if d != seed_domain]

    print(f"  Lookalike companies selected:")
    for d in domains:
        print(f"    - {d}")

    print(f"  Total: {len(domains)}")
    return domains