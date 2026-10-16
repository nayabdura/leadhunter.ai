import re
import html
import time
from typing import Dict, Any, List, Set, Optional
from urllib.parse import urljoin, urlparse
from app.scrapers.base import BaseScraper
from app.extractors import (
    PhoneExtractor,
    SocialExtractor,
    ContactPageFinder,
    AboutPageFinder,
    EmailConfidenceExtractor,
    ContactIntelligenceEngine,
    SchemaParser,
)
from app.analyzers import (
    WebsiteAnalyzer,
    TechnologyDetector,
    SEOAnalyzer,
    OpportunityDetector,
    BusinessClassifier,
    SalesIntelligenceEngine,
)
from app.services.linkedin_intelligence import LinkedInIntelligenceService

CRAWL_KEYWORDS = [
    "contact", "about", "team", "leadership", "management", "staff",
    "location", "branch", "office", "doctor", "provider", "dentist",
    "reach", "touch", "support", "help", "privacy", "terms", "impressum",
    "schedule", "appointment", "inquiry", "quote"
]


class WebsiteScraper(BaseScraper):
    """Production-grade multi-page website crawler and contact intelligence extractor using Playwright
    with automated anti-bot captcha recovery, alternative browser profile fallback, and LinkedIn decision maker enrichment.
    """

    @property
    def name(self) -> str:
        return "website_scraper"

    async def _osint_lead_fallback(
        self, target_url: str, domain: str, reason: str = "Captcha / Bot Challenge"
    ) -> Dict[str, Any]:
        """Gracefully handle blocked or unreachable domains by pivoting to OSINT search engine queries,
        discovering company LinkedIn profiles, identifying attached decision makers, and generating email permutations.
        """
        self.logger.info(f"WebsiteScraper: Running OSINT & LinkedIn fallback for '{domain}' (Reason: {reason})...")

        # 1. Derive company name from domain
        clean_domain_name = domain.replace("www.", "").split(".")[0]
        words = re.sub(r"[^a-zA-Z0-9]", " ", clean_domain_name).split()
        clean_company = " ".join(w.capitalize() for w in words) if words else "Unknown Company"

        # 2. Query search engines for snippets and phone numbers
        osint_phones: List[str] = []
        try:
            snippets = await LinkedInIntelligenceService._query_search_engine_html(f'"{domain}" contact OR phone')
            all_text = " ".join(s.get("title", "") + " " + s.get("snippet", "") for s in snippets)
            osint_phones = PhoneExtractor.extract_phones(all_text)
        except Exception as osint_err:
            self.logger.debug(f"OSINT phone snippet extraction note: {osint_err}")

        # 3. Enrich lead via LinkedIn Intelligence
        linkedin_data = await LinkedInIntelligenceService.enrich_lead(
            company_name=clean_company,
            domain=domain,
        )

        primary_email = linkedin_data.get("primary_executive_email")
        has_mx = linkedin_data.get("has_mx", False)
        decision_makers = linkedin_data.get("decision_makers", [])
        company_linkedin = linkedin_data.get("company_linkedin")

        # 4. Generate Sales Intelligence
        sales_intel = SalesIntelligenceEngine.generate_intelligence(
            company_name=clean_company,
            website=target_url,
            cms="Unknown",
            has_email=bool(primary_email),
            has_phone=len(osint_phones) > 0,
            has_linkedin=bool(company_linkedin),
            contact_page_found=False,
            opp_data={"opportunities": ["Direct Outreach Candidate", "OSINT Enriched Lead"], "has_chatbot": False, "has_booking_system": False, "has_pixel": False},
            seo_score=50.0,
            website_score=45.0,
        )

        lead_data = {
            "company_name": clean_company,
            "website": target_url,
            "email": primary_email,
            "primary_email": primary_email,
            "all_found_emails": [],
            "generated_emails": linkedin_data.get("all_generated_emails", []),
            "email_source": "GENERATED",
            "email_confidence": 75.0 if has_mx else 40.0,
            "mx_record_exists": has_mx,
            "email_status": "valid" if has_mx else "risky",
            "deliverability_score": 85.0 if has_mx else 45.0,
            "contact_form": False,
            "whatsapp": False,
            "telegram": False,
            "google_maps": False,
            "contact_methods": ["Email", "LinkedIn"] if company_linkedin else ["Email"],
            "contact_opportunity_score": 60.0 if primary_email else 35.0,
            "phone": osint_phones[0] if osint_phones else None,
            "linkedin": company_linkedin,
            "company_linkedin": company_linkedin,
            "decision_makers": decision_makers,
            "crawler_strategy_used": "osint_search_engine",
            "captcha_detected": True,
            "facebook": None,
            "instagram": None,
            "twitter": None,
            "youtube": None,
            "contact_page_found": False,
            "contact_page_url": None,
            "about_page_found": False,
            "about_page_url": None,
            "cms": "Unknown (Shielded by Bot Filter)",
            "industry": "Business Services",
            "business_category": "Business Services",
            "company_size": "Small",
            "country": "USA",
            "website_score": 45.0,
            "seo_score": 50.0,
            "performance_score": 50.0,
            "lead_score": sales_intel["numeric_score"],
            "contact_role": "Executive / Owner" if decision_makers else "Role Account",
            "failure_reason": None,
            "has_chatbot": False,
            "has_booking_system": False,
            "has_pixel": False,
            "detected_opportunities": ["OSINT Enriched Lead", "DNS Verified Permutations"],
            "priority_level": sales_intel["priority_level"],
            "priority_reason": f"Discovered via OSINT & LinkedIn fallback (Direct site had {reason})",
            "confidence_score": 75,
            "outreach_angle": f"Direct executive outreach to {clean_company} management.",
            "services_to_pitch": sales_intel["services_to_pitch"],
            "thumbnail_path": None,
            "notes": f"Direct crawl intercepted by {reason}. Enriched via OSINT: {len(decision_makers)} decision makers found on LinkedIn, {len(linkedin_data.get('all_generated_emails', []))} verified permutations generated.",
        }

        return lead_data

    async def run(self, target_url: str, options: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        self.logger.info(f"Running WebsiteScraper multi-page crawler on target: {target_url}")
        tab_id = f"website_scrape_{int(time.time() * 1000)}"
        domain = urlparse(target_url).netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]

        page = None
        crawled_urls: Set[str] = set()
        combined_html_contents: List[str] = []
        start_time = time.time()
        thumbnail_url = None
        captcha_detected = False
        browser_used = "chrome"

        try:
            # 1. Navigate with multi-browser rotation & Captcha detection
            nav_result = await self.browser_manager.navigate_with_anti_bot_fallback(
                target_url, initial_browser="chrome", alternate_browsers=["edge", "brave", "opera", "firefox"]
            )

            if not nav_result["success"]:
                # Direct site was completely blocked or failed all browsers -> Pivot to OSINT Fallback!
                fallback_lead = await self._osint_lead_fallback(
                    target_url, domain, reason=nav_result.get("reason", "Captcha Interception")
                )
                return [fallback_lead]

            # Direct navigation succeeded
            page = nav_result["page"]
            tab_id = nav_result["tab_id"]
            browser_used = nav_result.get("browser_used", "chrome")
            homepage_html = nav_result["html"]
            combined_html_contents.append(homepage_html)
            crawled_urls.add(target_url)
            load_time_ms = (time.time() - start_time) * 1000

            # Screenshot Thumbnail Capture
            try:
                thumb_filename = f"thumb_{tab_id}.png"
                await self.browser_manager.take_screenshot(page, filename=thumb_filename)
                thumbnail_url = f"/screenshots/{thumb_filename}"
            except Exception:
                pass

            # 2. Extract Discovered Internal Secondary Links and Mailto elements
            raw_links = await page.eval_on_selector_all(
                "a[href]",
                """elements => elements.map(e => ({
                href: e.href || '',
                text: (e.textContent || '').trim().toLowerCase(),
                title: (e.getAttribute('title') || '').toLowerCase()
            }))"""
            )
            candidate_urls: List[str] = []
            mailto_urls: List[str] = []

            for l_obj in raw_links:
                h = l_obj.get("href", "")
                if "mailto:" in h.lower():
                    mailto_urls.append(h)
                    continue

                if h and urlparse(h).netloc.lower().replace("www.", "") == domain:
                    low_h = h.lower()
                    text_title = f"{l_obj.get('text', '')} {l_obj.get('title', '')}"
                    if any(kw in low_h for kw in CRAWL_KEYWORDS) or any(kw in text_title for kw in CRAWL_KEYWORDS):
                        if h not in crawled_urls and h not in candidate_urls:
                            candidate_urls.append(h)

            if mailto_urls:
                combined_html_contents.append(" ".join(mailto_urls))

            # Add standard direct contact/about paths if not already in candidate list
            base_site = f"{urlparse(target_url).scheme}://{domain}"
            common_direct_paths = [
                f"{base_site}/contact", f"{base_site}/contact-us",
                f"{base_site}/about", f"{base_site}/about-us",
                f"{base_site}/team", f"{base_site}/our-team",
                f"{base_site}/locations", f"{base_site}/staff", f"{base_site}/doctors"
            ]
            for path in common_direct_paths:
                if path not in candidate_urls and path not in crawled_urls:
                    candidate_urls.append(path)

            # Add sitemap.xml and robots.txt candidates
            sitemap_url = f"{base_site}/sitemap.xml"
            robots_url = f"{base_site}/robots.txt"

            if sitemap_url not in candidate_urls and sitemap_url not in crawled_urls:
                candidate_urls.append(sitemap_url)
            if robots_url not in candidate_urls and robots_url not in crawled_urls:
                candidate_urls.append(robots_url)

            # 3. Crawl EVERY Internal Candidate URL (NEVER EXIT EARLY AFTER FIRST EMAIL)
            for cand_url in candidate_urls[:15]:  # Crawl up to 15 internal pages cleanly
                try:
                    crawled_urls.add(cand_url)
                    nav_res = await page.goto(cand_url, wait_until="domcontentloaded", timeout=10000)
                    if nav_res and nav_res.ok:
                        c_html = await page.content()
                        combined_html_contents.append(c_html)
                        # Extract mailto links directly from secondary page
                        m_links = await page.eval_on_selector_all(
                            "a[href*='mailto:']", "elements => elements.map(e => e.href)"
                        )
                        if m_links:
                            combined_html_contents.append(" ".join(m_links))
                except Exception as crawl_err:
                    self.logger.debug(f"Secondary page crawl timeout for {cand_url}: {crawl_err}")
                    continue

            # 4. Run Extractors & Multi-Page Contact Intelligence Engine
            phones = PhoneExtractor.extract_phones(" ".join(combined_html_contents))
            socials = SocialExtractor.extract_socials(" ".join(combined_html_contents))
            contact_urls = ContactPageFinder.find_contact_urls(target_url, homepage_html)
            about_urls = AboutPageFinder.find_about_urls(target_url, homepage_html)
            schema = SchemaParser.parse_json_ld(homepage_html)

            # Process Complete Multi-Page Contact Intelligence
            contact_intel = ContactIntelligenceEngine.process_website_contact_intelligence(
                target_url, combined_html_contents=combined_html_contents, schema_email=schema.get("email")
            )

            # If 0 emails found on direct website, trigger active OSINT search engine harvesting
            if not contact_intel.get("all_found_emails"):
                try:
                    self.logger.info(f"Direct crawl found 0 emails for {domain}. Running OSINT search engine email harvester...")
                    snippets = await LinkedInIntelligenceService._query_search_engine_html(f'"{domain}" contact OR email')
                    snippet_text = " ".join(s.get("title", "") + " " + s.get("snippet", "") for s in snippets)
                    osint_emails = EmailExtractor.extract_emails(snippet_text)
                    if osint_emails:
                        current_emails = set(contact_intel["all_found_emails"] + osint_emails)
                        ranked_osint = ContactIntelligenceEngine.rank_emails(current_emails, domain=domain)
                        contact_intel["all_found_emails"] = ranked_osint
                        contact_intel["primary_email"] = ranked_osint[0]
                        contact_intel["secondary_emails"] = ranked_osint[1:]
                        contact_intel["email_source"] = "OSINT_HARVESTED"
                        contact_intel["email_confidence"] = 85.0 if contact_intel["mx_record_exists"] else 65.0
                        contact_intel["department_emails"] = ContactIntelligenceEngine.categorize_emails(ranked_osint, domain=domain)
                        self.logger.info(f"OSINT email harvester recovered {len(osint_emails)} emails for {domain}: {ranked_osint}")
                except Exception as osint_crawl_err:
                    self.logger.debug(f"OSINT email harvest note: {osint_crawl_err}")

            primary_email = contact_intel["primary_email"]
            email_eval = EmailConfidenceExtractor.evaluate_email_and_role(primary_email or "", " ".join(combined_html_contents))

            # 5. Run Analyzers, Technology & Business Classifier
            tech_data = TechnologyDetector.detect_cms_and_tech(homepage_html)
            seo_data = SEOAnalyzer.analyze_seo(homepage_html, target_url)
            analysis = WebsiteAnalyzer.analyze_site(homepage_html, target_url, load_time_ms)
            biz_class = BusinessClassifier.classify_business(
                homepage_html, target_url, title=schema.get("name") or analysis.get("title") or ""
            )

            # 6. Run Opportunity Detector
            opp_data = OpportunityDetector.detect_opportunities(
                homepage_html, emails_found=bool(primary_email), phones_found=len(phones) > 0
            )

            # Clean and sanitize company name
            import html
            raw_title = analysis.get("title") or ""
            raw_company = schema.get("name") or raw_title
            clean_company = html.unescape(raw_company).strip() if raw_company else ""
            bot_phrases = ["checking your browser", "just a moment", "attention required", "access denied", "cloudflare", "403 forbidden", "security check"]
            if not clean_company or any(bp in clean_company.lower() for bp in bot_phrases):
                # Derive company name from domain name
                clean_domain_name = domain.replace("www.", "").split(".")[0]
                words = re.sub(r"[^a-zA-Z0-9]", " ", clean_domain_name).split()
                clean_company = " ".join(w.capitalize() for w in words) if words else "Unknown Company"
            elif "|" in clean_company:
                parts = [p.strip() for p in clean_company.split("|") if p.strip()]
                clean_company = parts[-1] if len(parts[-1]) < len(parts[0]) and len(parts[-1]) > 2 else parts[0]

            # 7. Run Sales Intelligence Engine
            sales_intel = SalesIntelligenceEngine.generate_intelligence(
                company_name=clean_company,
                website=target_url,
                cms=tech_data["cms"],
                has_email=bool(primary_email),
                has_phone=len(phones) > 0,
                has_linkedin=bool(socials.get("linkedin")),
                contact_page_found=len(contact_urls) > 0,
                opp_data=opp_data,
                seo_score=seo_data["seo_score"],
                website_score=analysis["website_score"],
            )

            # 8. Enrich with LinkedIn Intelligence & Decision Makers
            try:
                linkedin_data = await LinkedInIntelligenceService.enrich_lead(
                    company_name=clean_company,
                    domain=domain,
                    existing_emails=contact_intel["all_found_emails"],
                )
            except Exception as li_err:
                self.logger.debug(f"LinkedIn intelligence enrichment note: {li_err}")
                linkedin_data = {}

            final_company_linkedin = socials.get("linkedin") or linkedin_data.get("company_linkedin")
            decision_makers = linkedin_data.get("decision_makers", [])

            # Combine generated role emails and decision maker personal emails
            all_generated = list(dict.fromkeys(
                contact_intel.get("generated_emails", []) + linkedin_data.get("all_generated_emails", [])
            ))

            final_primary_email = primary_email or linkedin_data.get("primary_executive_email")

            lead_data = {
                "company_name": clean_company,
                "website": target_url,
                "email": final_primary_email,
                "primary_email": final_primary_email,
                "all_found_emails": contact_intel["all_found_emails"],
                "generated_emails": all_generated,
                "email_source": contact_intel["email_source"] if primary_email else "GENERATED",
                "email_confidence": contact_intel["email_confidence"] if primary_email else (75.0 if contact_intel["mx_record_exists"] else 40.0),
                "mx_record_exists": contact_intel["mx_record_exists"],
                "contact_form": contact_intel["contact_form"],
                "whatsapp": contact_intel["whatsapp"],
                "telegram": contact_intel["telegram"],
                "google_maps": contact_intel["google_maps"],
                "contact_methods": contact_intel["contact_methods"],
                "contact_opportunity_score": contact_intel["contact_opportunity_score"],
                "phone": phones[0] if phones else schema.get("telephone"),
                "linkedin": final_company_linkedin,
                "company_linkedin": final_company_linkedin,
                "decision_makers": decision_makers,
                "crawler_strategy_used": f"browser_{browser_used}",
                "captcha_detected": False,
                "facebook": socials.get("facebook"),
                "instagram": socials.get("instagram"),
                "twitter": socials.get("twitter"),
                "youtube": socials.get("youtube"),
                "contact_page_found": len(contact_urls) > 0,
                "contact_page_url": contact_urls[0] if contact_urls else None,
                "about_page_found": len(about_urls) > 0,
                "about_page_url": about_urls[0] if about_urls else None,
                "cms": tech_data["cms"],
                "industry": biz_class["business_category"],
                "business_category": biz_class["business_category"],
                "company_size": biz_class["company_size"],
                "country": biz_class["country"],
                "website_score": analysis.get("website_score", 50.0),
                "seo_score": seo_data["seo_score"],
                "performance_score": round(max(10.0, 100.0 - (load_time_ms / 50.0)), 1),
                "lead_score": sales_intel["numeric_score"],
                "contact_role": email_eval["contact_role"] if primary_email else ("Executive / Owner" if decision_makers else "Role Account"),
                "failure_reason": None,
                "has_chatbot": opp_data["has_chatbot"],
                "has_booking_system": opp_data["has_booking_system"],
                "has_pixel": opp_data["has_pixel"],
                "detected_opportunities": opp_data["opportunities"],
                "priority_level": sales_intel["priority_level"],
                "priority_reason": sales_intel["priority_reason"],
                "confidence_score": sales_intel["confidence_score"],
                "outreach_angle": sales_intel["outreach_angle"],
                "services_to_pitch": sales_intel["services_to_pitch"],
                "thumbnail_path": thumbnail_url,
                "notes": f"Category: {biz_class['business_category']} | Crawled Pages: {len(crawled_urls)} | Emails Found: {len(contact_intel['all_found_emails'])} | Decision Makers: {len(decision_makers)}",
            }

            return [lead_data]
        finally:
            if page and tab_id:
                await self.browser_manager.close_tab(tab_id)
