import os
from dotenv import load_dotenv
from stages.apollo import get_lookalike_companies
from stages.prospeo import get_contacts
from stages.brevo import send_outreach_emails

def main():
    # Load API keys from .env
    load_dotenv()

    apollo_key = os.getenv("APOLLO_API_KEY")
    prospeo_key = os.getenv("PROSPEO_API_KEY")
    brevo_key = os.getenv("BREVO_API_KEY")
    sender_email = os.getenv("BREVO_SENDER_EMAIL")
    sender_name = os.getenv("BREVO_SENDER_NAME")

    # Validate keys
    if not all([apollo_key, prospeo_key, brevo_key, sender_email, sender_name]):
        print("[Error] Missing API keys. Please check your .env file.")
        return

    # Get seed domain from user
    print("=" * 50)
    print("   Automated Outreach Pipeline")
    print("=" * 50)
    seed_domain = input("\nEnter seed company domain (e.g. stripe.com): ").strip()

    if not seed_domain:
        print("[Error] No domain entered. Exiting.")
        return

    # Stage 1: Find lookalike companies
    domains = get_lookalike_companies(seed_domain, apollo_key)

    if not domains:
        print("\n[Error] No lookalike companies found. Try a different seed domain.")
        return

    # Stage 2+3: Find decision-makers and emails
    contacts = get_contacts(domains, prospeo_key)

    if not contacts:
        print("\n[Error] No contacts found. Exiting.")
        return

    # Safety checkpoint before sending emails
    print("\n" + "=" * 50)
    print("   SAFETY CHECKPOINT")
    print("=" * 50)
    print(f"\n  Seed domain   : {seed_domain}")
    print(f"  Companies found : {len(domains)}")
    print(f"  Contacts found  : {len(contacts)}")
    print("\n  Contacts to be emailed:")
    for c in contacts:
        print(f"    - {c['name']} | {c['position']} | {c['email']}")

    confirm = input("\nProceed with sending emails? (yes/no): ").strip().lower()

    if confirm != "yes":
        print("\nAborted. No emails were sent.")
        return

    # Stage 4: Send emails
    send_outreach_emails(contacts, brevo_key, sender_email, sender_name)

    print("\n" + "=" * 50)
    print("   Pipeline complete!")
    print("=" * 50)

if __name__ == "__main__":
    main()