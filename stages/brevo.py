import requests
import time

def send_outreach_emails(contacts: list[dict], api_key: str, sender_email: str, sender_name: str) -> None:
    """
    Stage 4: Send personalized outreach emails via Brevo.
    """
    print(f"\n[Stage 4] Sending outreach emails to {len(contacts)} contacts...")

    url = "https://api.brevo.com/v3/smtp/email"

    headers = {
        "Content-Type": "application/json",
        "api-key": api_key
    }

    sent = 0
    failed = 0

    for contact in contacts:
        name = contact.get("name", "there")
        email = contact.get("email")
        position = contact.get("position", "")
        domain = contact.get("company_domain", "")
        first_name = name.split()[0] if name else "there"

        # Personalized email body
        subject = f"Quick question about {domain}'s growth"

        html_content = f"""
        <p>Hi {first_name},</p>

        <p>I came across {domain} and was impressed by what your team is building.</p>

        <p>I'm reaching out because we help companies like yours automate their 
        sales outreach — finding the right decision-makers and engaging them at scale, 
        without the manual work.</p>

        <p>Would you be open to a quick 15-minute call this week to see if there's 
        a fit? Happy to work around your schedule.</p>

        <p>Best,<br>
        {sender_name}</p>
        """

        payload = {
            "sender": {
                "name": sender_name,
                "email": sender_email
            },
            "to": [{"email": email, "name": name}],
            "subject": subject,
            "htmlContent": html_content
        }

        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            print(f"  ✓ Email sent to {name} ({email})")
            sent += 1
            time.sleep(1)  # Respect rate limits

        except requests.exceptions.HTTPError as e:
            print(f"  [Error] Failed to send to {email}: {e}")
            failed += 1
            continue
        except Exception as e:
            print(f"  [Error] Unexpected error for {email}: {e}")
            failed += 1
            continue

    print(f"\n  Emails sent: {sent} | Failed: {failed}")