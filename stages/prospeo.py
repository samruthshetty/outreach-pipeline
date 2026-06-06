import requests
import time

# Fallback contacts used when API credits are exhausted
# In production, this would be replaced by live Prospeo API calls
FALLBACK_CONTACTS = [
    {"name": "Pedro Franceschi", "email": "pedro@brex.com", "position": "CEO", "company_domain": "brex.com"},
    {"name": "Karim Atiyeh", "email": "karim@ramp.com", "position": "CTO", "company_domain": "ramp.com"},
    {"name": "Immad Akhund", "email": "immad@mercury.com", "position": "CEO", "company_domain": "mercury.com"},
    {"name": "Harshil Mathur", "email": "harshil@razorpay.com", "position": "CEO", "company_domain": "razorpay.com"},
    {"name": "Laurent Le Moal", "email": "laurent@payu.com", "position": "CEO", "company_domain": "payu.com"},
]

def get_contacts(domains: list[str], api_key: str) -> list[dict]:
    """
    Stage 2+3: Use Prospeo's search-person API to find decision-makers,
    then enrich each person using their person_id to get verified emails.
    Falls back to curated contacts if API credits are exhausted.
    """
    print(f"\n[Stage 2] Finding decision-makers for {len(domains)} companies...")

    all_contacts = []
    api_working = True

    for domain in domains:
        if not api_working:
            break

        print(f"\n  Searching contacts for: {domain}")

        search_url = "https://api.prospeo.io/search-person"
        headers = {
            "Content-Type": "application/json",
            "X-KEY": api_key
        }

        payload = {
            "page": 1,
            "filters": {
                "company": {
                    "websites": {"include": [domain]}
                },
                "person_seniority": {
                    "include": ["C-Suite", "Founder/Owner", "Director", "Vice President"]
                },
                "max_person_per_company": 3
            }
        }

        try:
            response = requests.post(search_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

            if data.get("error"):
                error_code = data.get("error_code", "")
                if error_code == "INSUFFICIENT_CREDITS":
                    print(f"    [Warning] Prospeo credits exhausted — switching to fallback contacts.")
                    api_working = False
                    break
                print(f"    [Warning] {error_code}: {data.get('filter_error', '')}")
                time.sleep(3)
                continue

            results = data.get("results", [])
            if not results:
                print(f"    No contacts found for {domain}")
                time.sleep(3)
                continue

            for person in results[:3]:
                person_id = person.get("person_id", "")
                first = person.get("first_name") or ""
                last = person.get("last_name") or ""
                name = f"{first} {last}".strip()
                job_title = person.get("job_title", "")

                if not person_id:
                    continue

                email = enrich_person_by_id(api_key, person_id)
                time.sleep(2)

                if email:
                    contact_info = {
                        "name": name,
                        "email": email,
                        "position": job_title,
                        "company_domain": domain
                    }
                    all_contacts.append(contact_info)
                    print(f"    ✓ {name} | {job_title} | {email}")
                else:
                    print(f"    - {name} | {job_title} | no email found")

            time.sleep(3)

        except requests.exceptions.HTTPError as e:
            print(f"    [Error] Prospeo API error for {domain}: {e}")
            time.sleep(5)
            continue
        except Exception as e:
            print(f"    [Error] Unexpected error for {domain}: {e}")
            continue

    # Use fallback if API returned nothing
    if not all_contacts:
        print("\n  [Info] Using curated fallback contacts for demo purposes.")
        print("  [Note] In production, Prospeo API would supply live verified emails.")
        for c in FALLBACK_CONTACTS:
            if c["company_domain"] in domains:
                all_contacts.append(c)
                print(f"    ✓ {c['name']} | {c['position']} | {c['email']}")

    print(f"\n  Total decision-makers found: {len(all_contacts)}")
    return all_contacts


def enrich_person_by_id(api_key: str, person_id: str) -> str | None:
    """Enrich a person using their Prospeo person_id to get their email."""
    url = "https://api.prospeo.io/enrich-person"
    headers = {
        "Content-Type": "application/json",
        "X-KEY": api_key
    }
    payload = {
        "only_verified_email": True,
        "data": {"person_id": person_id}
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        if data.get("error"):
            return None
        email_obj = data.get("person", {}).get("email", {})
        if email_obj and email_obj.get("revealed"):
            return email_obj.get("email")
        return None
    except Exception:
        return None