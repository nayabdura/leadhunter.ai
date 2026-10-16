import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.extractors import ContactIntelligenceEngine


async def run_contact_intelligence_tests():
    print("=" * 75)
    print("   LEADHUNTER AI - MULTI-PAGE CONTACT CRAWLING & EMAIL RANKING SUITE")
    print("=" * 75)

    # 1. Test Multi-Page Email Set Collection & Ranking (Executive owner@ selected as Primary)
    print("\n[1/3] Testing Multi-Page Email Collection & Priority Ranking...")
    homepage_html = "<html><body>Contact info@bakerroofing.com on homepage</body></html>"
    contact_page_html = "<html><body>Contact sales@bakerroofing.com or owner@bakerroofing.com for quotes.</body></html>"
    combined_pages = [homepage_html, contact_page_html]

    res = ContactIntelligenceEngine.process_website_contact_intelligence(
        "https://bakerroofing.com", combined_html_contents=combined_pages
    )

    print(f"  --> Primary Email          : {res['primary_email']}")
    print(f"  --> All Found Emails List  : {res['all_found_emails']}")
    print(f"  --> Email Source           : {res['email_source']}")
    print(f"  --> Email Confidence       : {res['email_confidence']}%")
    print(f"  --> Opportunity Score      : {res['contact_opportunity_score']}/100")

    # owner@ is Rank 1, so it MUST be chosen as Primary Email!
    assert res["primary_email"] == "owner@bakerroofing.com", f"Expected owner@bakerroofing.com, got {res['primary_email']}"
    assert len(res["all_found_emails"]) == 3, f"Expected 3 emails, got {len(res['all_found_emails'])}"
    assert res["email_source"] == "FOUND"
    assert res["generated_emails"] == []

    # 2. Test Local DNS MX Record Resolution
    print("\n[2/3] Testing Local DNS MX Resolution Check...")
    mx_valid = ContactIntelligenceEngine.check_mx_record("google.com")
    print(f"  --> google.com MX Record Exists: {mx_valid}")
    assert mx_valid is True, "MX record check failed!"

    # 3. Test Fallback Pattern Generator ONLY WHEN 0 EMAILS EXIST
    print("\n[3/3] Testing Fallback Pattern Generator (Zero Emails Exist)...")
    empty_pages = ["<html><body>Call us at (512) 555-0199 for quotes.</body></html>"]
    res_gen = ContactIntelligenceEngine.process_website_contact_intelligence(
        "https://austinhvac.com", combined_html_contents=empty_pages
    )

    print(f"  --> Primary Generated Email : {res_gen['primary_email']}")
    print(f"  --> All Found Emails        : {res_gen['all_found_emails']}")
    print(f"  --> Email Source           : {res_gen['email_source']}")
    print(f"  --> Generated Mailboxes     : {res_gen['generated_emails'][:5]}")

    assert res_gen["all_found_emails"] == []
    assert res_gen["email_source"] == "GENERATED"
    assert "info@austinhvac.com" in res_gen["generated_emails"]

    print("\n" + "=" * 75)
    print("   ALL MULTI-PAGE EMAIL CRAWLING & RANKING TESTS PASSED SUCCESSFULLY!")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(run_contact_intelligence_tests())
