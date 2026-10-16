import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.extractors import EmailDiscoveryEngine


async def run_email_discovery_tests():
    print("=" * 70)
    print("      LEADHUNTER AI - EMAIL DISCOVERY & PATTERN ENGINE TESTS")
    print("=" * 70)

    # 1. Test Stage 1: Verified Email Found Directly on Site
    print("\n[1/3] Testing Stage 1: Verified Email Extraction...")
    sample_html_direct = "<html><body>Contact us at support@austinhvac.com or call us!</body></html>"
    res_direct = EmailDiscoveryEngine.discover_and_generate_emails("https://austinhvac.com", sample_html_direct)

    print(f"  --> Primary Email    : {res_direct['primary_email']}")
    print(f"  --> Email Source     : {res_direct['email_source']}")
    print(f"  --> Email Confidence : {res_direct['email_confidence']}%")

    assert res_direct["primary_email"] == "support@austinhvac.com"
    assert res_direct["email_source"] == "FOUND"
    assert res_direct["email_confidence"] == 100.0

    # 2. Test Stage 3: Common Mailbox Fallback Email Generator (0 Emails Found)
    print("\n[2/3] Testing Stage 3: Common Domain Mailbox Generator...")
    sample_html_empty = "<html><body>No email listed here. Call (512) 555-0199</body></html>"
    res_gen = EmailDiscoveryEngine.discover_and_generate_emails("https://houstonroofing.com", sample_html_empty)

    print(f"  --> Primary Email    : {res_gen['primary_email']}")
    print(f"  --> Email Source     : {res_gen['email_source']}")
    print(f"  --> Email Confidence : {res_gen['email_confidence']}%")
    print(f"  --> Generated Array  : {res_gen['generated_emails'][:5]}")

    assert res_gen["email_source"] == "GENERATED"
    assert res_gen["email_confidence"] == 60.0
    assert "info@houstonroofing.com" in res_gen["generated_emails"]

    # 3. Test Stage 4: Person Name Pattern Generator
    print("\n[3/3] Testing Stage 4: Contact Person Name Email Generator...")
    sample_html_name = "<html><body>Founded by John Smith. Call us!</body></html>"
    res_name = EmailDiscoveryEngine.discover_and_generate_emails("https://miamiplumbing.com", sample_html_name)

    print(f"  --> Primary Email    : {res_name['primary_email']}")
    print(f"  --> Generated Array  : {res_name['generated_emails']}")

    assert any("john" in e for e in res_name["generated_emails"])

    print("\n" + "=" * 70)
    print("   ALL EMAIL DISCOVERY & PATTERN ENGINE TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(run_email_discovery_tests())
