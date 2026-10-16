import asyncio
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.extractors.email_extractor import EmailExtractor
from app.extractors.contact_intelligence import ContactIntelligenceEngine
from app.extractors.email_discovery_engine import EmailDiscoveryEngine
from app.validators.url_filter import URLFilter
from app.services.export_service import ExportService
from app.models.lead import Lead


async def run_production_lead_hunter_tests():
    print("=" * 80)
    print("      LEADHUNTER AI - PRODUCTION MULTI-EMAIL & SEARCH QUALITY TEST SUITE")
    print("=" * 80)

    # ---------------------------------------------------------
    # TEST 1: Advanced Email Extraction & Cloudflare Deobfuscation
    # ---------------------------------------------------------
    print("\n[1/5] Testing Next-Gen EmailExtractor & Cloudflare XOR Decoding...")

    # A: Cloudflare data-cfemail XOR deobfuscation
    # "472e29212807223f262a372b226924282a" -> info@example.com
    # Let's test a custom domain email encoded with key 0x12:
    # "contact@austinhvac.com" XOR 0x12
    key = 0x12
    target_cf = "contact@austinhvac.com"
    cf_hex = f"{key:02x}" + "".join(f"{(ord(c) ^ key):02x}" for c in target_cf)

    html_cf = f'''
    <div>
        <a class="__cf_email__" href="/cdn-cgi/l/email-protection" data-cfemail="{cf_hex}">[email protected]</a>
    </div>
    '''
    cf_extracted = EmailExtractor.extract_emails(html_cf)
    print(f"  --> Decoded Cloudflare email : {cf_extracted}")
    assert "contact@austinhvac.com" in cf_extracted, "Failed to decode Cloudflare email protection!"

    # B: Complex mailto with multiple recipients and query params
    html_mailto = '''
    <a href="mailto:office@austinhvac.com,sales@austinhvac.com?subject=Estimate%20Request&body=Hi">Send Mail</a>
    '''
    mailto_extracted = EmailExtractor.extract_emails(html_mailto)
    print(f"  --> Mailto multi-recipient  : {mailto_extracted}")
    assert "office@austinhvac.com" in mailto_extracted
    assert "sales@austinhvac.com" in mailto_extracted

    # C: Anti-scraping obfuscated strings
    html_obf = '''
    <p>Get in touch at drsmith [at] austinhvac [dot] com or emergency(at)austinhvac.com</p>
    '''
    obf_extracted = EmailExtractor.extract_emails(html_obf)
    print(f"  --> Obfuscation decoded     : {obf_extracted}")
    assert "drsmith@austinhvac.com" in obf_extracted
    assert "emergency@austinhvac.com" in obf_extracted

    # D: Filter out junk assets and framework mocks
    html_junk = '''
    <img src="logo@2x.png" />
    <script src="bundle@1.0.js"></script>
    <p>info@example.com and user@yourcompany.com</p>
    '''
    junk_extracted = EmailExtractor.extract_emails(html_junk)
    print(f"  --> Junk filtered output    : {junk_extracted}")
    assert len(junk_extracted) == 0, f"Expected 0 junk emails, got {junk_extracted}"
    print("  [✓] EmailExtractor passed all 4 advanced scenarios!")

    # ---------------------------------------------------------
    # TEST 2: Multi-Page Contact Intelligence & Domain Priority Ranking
    # ---------------------------------------------------------
    print("\n[2/5] Testing Domain Priority Ranking & Department Categorization...")

    # Real-world scenario: Website contains its own office email AND an external agency email
    combined_pages = [
        # Homepage with third-party web developer email
        "<html><body>Website created by jrippy@drivestl.com. Contact info@miamismiledental.com</body></html>",
        # Contact page with clinic office and doctor email
        "<html><body>Office: office@miamismiledental.com | Doctor: drsmith@miamismiledental.com</body></html>"
    ]

    contact_res = ContactIntelligenceEngine.process_website_contact_intelligence(
        "https://miamismiledental.com",
        combined_html_contents=combined_pages
    )

    print(f"  --> Primary Email Chosen     : {contact_res['primary_email']}")
    print(f"  --> All Discovered Emails    : {contact_res['all_found_emails']}")
    print(f"  --> Secondary Emails         : {contact_res['secondary_emails']}")
    print(f"  --> Department Categorization: {contact_res['department_emails']}")

    # Doctor / Leadership on target domain MUST be ranked #1
    assert contact_res["primary_email"] == "drsmith@miamismiledental.com", (
        f"Expected drsmith@miamismiledental.com as #1, got {contact_res['primary_email']}"
    )
    # Target domain emails MUST precede external agency email
    assert contact_res["all_found_emails"].index("office@miamismiledental.com") < contact_res["all_found_emails"].index("jrippy@drivestl.com")
    assert len(contact_res["all_found_emails"]) == 4
    assert len(contact_res["secondary_emails"]) == 3
    assert "External & Partners" in contact_res["department_emails"]
    print("  [✓] Domain-prioritized ranking and multi-email tracking verified!")

    # ---------------------------------------------------------
    # TEST 3: Clean Name Extraction & Font Name Scrubbing
    # ---------------------------------------------------------
    print("\n[3/5] Testing Name Extraction (Font & UI Noise Scrubbing)...")

    noisy_html = '''
    <style>body { font-family: 'Helvetica Neue', 'Noto Sans', sans-serif; }</style>
    <div>
        <h1>Welcome to Miami Dental</h1>
        <p>By clicking accept you agree to our Cookies Consent and Privacy Policy.</p>
        <p>Practice led by Dr. Robert Vance and Marcus Brody.</p>
    </div>
    '''
    clean_names = ContactIntelligenceEngine.extract_clean_names(noisy_html)
    print(f"  --> Extracted Genuine Names  : {clean_names}")

    # Verify font and UI stopwords are not in names
    flattened_names = [f.lower() for f, l in clean_names] + [l.lower() for f, l in clean_names]
    assert "helvetica" not in flattened_names
    assert "noto" not in flattened_names
    assert "cookies" not in flattened_names
    assert ("Robert", "Vance") in clean_names or ("Marcus", "Brody") in clean_names
    print("  [✓] Font and UI noise completely scrubbed from pattern engine!")

    # ---------------------------------------------------------
    # TEST 4: Search Quality & URLFilter Aggregator Exclusion
    # ---------------------------------------------------------
    print("\n[4/5] Testing URLFilter Directory & Aggregator Rejection...")

    test_urls = [
        ("https://www.zocdoc.com/dentist/dr-smith", False, "Zocdoc directory"),
        ("https://www.healthgrades.com/dentist/dr-john-123", False, "Healthgrades directory"),
        ("https://www.yelp.com/biz/miami-dental", False, "Yelp directory"),
        ("https://www.yellowpages.com/miami-fl/dentists", False, "YellowPages directory"),
        ("https://miamismiledental.com", True, "Legitimate dental business"),
        ("https://austinhvacpro.com/contact-us", True, "Legitimate HVAC business"),
    ]

    for url, should_accept, desc in test_urls:
        eval_res = URLFilter.evaluate_url(url)
        status = "ACCEPTED" if eval_res["is_acceptable"] else f"REJECTED ({eval_res['reason']})"
        print(f"  --> [{desc}] {url} -> {status}")
        assert eval_res["is_acceptable"] == should_accept, f"URLFilter failed for {url}"

    print("  [✓] URLFilter accurately excludes aggregators while accepting business sites!")

    # ---------------------------------------------------------
    # TEST 5: Export Service Multi-Email Verification
    # ---------------------------------------------------------
    print("\n[5/5] Testing Export Service with Multi-Email Columns...")

    mock_lead = Lead(
        id=99,
        company_name="Austin Precision HVAC",
        website="https://austinhvacpro.com",
        primary_email="drsmith@austinhvacpro.com",
        email="drsmith@austinhvacpro.com",
        all_found_emails=["drsmith@austinhvacpro.com", "office@austinhvacpro.com", "sales@austinhvacpro.com"],
        generated_emails=[],
        email_source="FOUND",
        email_confidence=100.0,
        mx_record_exists=True,
        phone="(512) 555-0199",
        priority_level="High",
        lead_score=95.0,
    )

    csv_data = ExportService.export_to_csv([mock_lead])
    outreach_data = ExportService.export_to_outreach_csv([mock_lead])

    assert "drsmith@austinhvacpro.com" in csv_data
    assert "office@austinhvacpro.com, sales@austinhvacpro.com" in csv_data
    assert "Secondary Emails" in csv_data
    assert "Discovered Email Count" in csv_data

    assert "Secondary Email" in outreach_data
    assert "office@austinhvacpro.com" in outreach_data

    print("  --> CSV Header & Multi-Email Columns verified.")
    print("  [✓] ExportService properly delivers multiple emails to cold outreach platforms!")

    print("\n" + "=" * 80)
    print("       ALL 5 ADVANCED PRODUCTION LEAD HUNTER TEST SUITES PASSED! [100%]")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_production_lead_hunter_tests())
