import asyncio
from typing import List
from app.core.database import AsyncSessionLocal
from app.core.logger import scraper_logger, error_logger
from app.models.job import ScrapeJob, JobStatus
from app.models.lead import Lead
from app.services.browser_manager import browser_manager
from app.scrapers.website_scraper import WebsiteScraper
from app.validators import EmailValidator, WebsiteValidator, PhoneValidator, DuplicateChecker, URLFilter


class JobRunner:
    """Async background worker executing Website Scraper pipelines, validating data,

    deduplicating against SQLite, capturing failure reasons, and maintaining job state.
    """

    @staticmethod
    async def run_scrape_job(job_id: int, urls: List[str]) -> None:
        async with AsyncSessionLocal() as db:
            job = await db.get(ScrapeJob, job_id)
            if not job:
                error_logger.error(f"JobRunner: Job ID {job_id} not found.")
                return

            scraper_logger.info(f"JobRunner: Starting Job ID {job_id} ({job.name}) with {len(urls)} target(s)...")
            job.status = JobStatus.RUNNING
            await db.commit()

            total_saved = 0
            website_scraper = WebsiteScraper(browser_manager)

            for target_url in urls:
                try:
                    # 1. URL Filter Check
                    filter_eval = URLFilter.evaluate_url(target_url)
                    if not filter_eval["is_acceptable"]:
                        scraper_logger.warning(f"URLFilter rejected '{target_url}': {filter_eval['reason']}")
                        continue

                    # 2. Website Reachability Validation
                    web_val = WebsiteValidator.validate_website(target_url)
                    if not web_val["is_valid"]:
                        scraper_logger.warning(f"Skipping invalid URL '{target_url}': {web_val['reason']}")
                        continue

                    normalized_url = web_val["normalized_url"]
                    raw_leads = await website_scraper.run(normalized_url)

                    for raw in raw_leads:
                        email = raw.get("email")
                        phone = raw.get("phone")
                        website = raw.get("website") or normalized_url

                        # Email Validation & Deliverability Verification
                        validated_email = None
                        email_status = "unverified"
                        mx_exists = False
                        deliverability_score = 50.0
                        verification_details = None

                        cand_email = email or raw.get("primary_email")
                        if cand_email:
                            e_val = EmailValidator.validate_email(cand_email, check_mx=True)
                            if e_val["is_valid"]:
                                validated_email = e_val["email"]
                                email_status = e_val.get("status", "verified_deliverable")
                                mx_exists = e_val.get("mx_exists", True)
                                deliverability_score = e_val.get("deliverability_score", 90.0)
                                verification_details = {
                                    "mx_records": e_val.get("mx_records", []),
                                    "mail_provider": e_val.get("mail_provider"),
                                    "is_role_account": e_val.get("is_role_account", False),
                                    "reason": e_val.get("reason"),
                                }
                            else:
                                email_status = e_val.get("status", "invalid_syntax")
                                mx_exists = False
                                deliverability_score = e_val.get("deliverability_score", 0.0)
                                verification_details = {"reason": e_val.get("reason")}
                                if raw.get("email_source") == "GENERATED":
                                    validated_email = None
                                else:
                                    validated_email = e_val.get("email") or cand_email

                        # Phone Validation
                        validated_phone = None
                        if phone:
                            p_val = PhoneValidator.validate_phone(phone)
                            if p_val["is_valid"]:
                                validated_phone = p_val["formatted"]

                        # Database Deduplication Check
                        dup_check = await DuplicateChecker.is_duplicate(
                            db, email=validated_email, website=website, phone=validated_phone
                        )
                        if dup_check["is_duplicate"]:
                            existing_id = dup_check.get("existing_lead_id")
                            if existing_id:
                                existing_lead = await db.get(Lead, existing_id)
                                if existing_lead:
                                    existing_lead.job_id = job_id
                                    # Merge all discovered emails
                                    new_found = raw.get("all_found_emails") or []
                                    old_found = existing_lead.all_found_emails or []
                                    merged_found = list(dict.fromkeys(old_found + new_found))
                                    existing_lead.all_found_emails = merged_found

                                    if validated_email:
                                        # Upgrade to validated domain email if previous was missing or external
                                        existing_lead.email = validated_email
                                        existing_lead.primary_email = raw.get("primary_email") or validated_email
                                    existing_lead.email_status = email_status
                                    existing_lead.mx_record_exists = mx_exists
                                    existing_lead.deliverability_score = deliverability_score
                                    existing_lead.verification_details = verification_details
                                    existing_lead.decision_makers = raw.get("decision_makers", existing_lead.decision_makers)
                                    existing_lead.company_linkedin = raw.get("company_linkedin", existing_lead.company_linkedin)
                                    existing_lead.linkedin = raw.get("linkedin", existing_lead.linkedin)
                                    existing_lead.generated_emails = raw.get("generated_emails", existing_lead.generated_emails)
                                    existing_lead.crawler_strategy_used = raw.get("crawler_strategy_used", existing_lead.crawler_strategy_used)
                                    existing_lead.captcha_detected = raw.get("captcha_detected", existing_lead.captcha_detected)
                                    existing_lead.lead_score = raw.get("lead_score", existing_lead.lead_score)
                                    existing_lead.priority_level = raw.get("priority_level", existing_lead.priority_level)
                                    total_saved += 1
                                    scraper_logger.info(f"Refreshed existing lead ID {existing_id} for {website} (All Emails: {len(merged_found)})")
                            continue

                        lead = Lead(
                            job_id=job_id,
                            company_name=raw.get("company_name"),
                            website=website,
                            email=validated_email,
                            primary_email=raw.get("primary_email") or validated_email,
                            all_found_emails=raw.get("all_found_emails"),
                            generated_emails=raw.get("generated_emails"),
                            email_source=raw.get("email_source", "FOUND"),
                            email_confidence=raw.get("email_confidence", 80.0),
                            mx_record_exists=mx_exists,
                            email_status=email_status,
                            deliverability_score=deliverability_score,
                            verification_details=verification_details,
                            decision_makers=raw.get("decision_makers"),
                            company_linkedin=raw.get("company_linkedin"),
                            crawler_strategy_used=raw.get("crawler_strategy_used", "direct_browser"),
                            captcha_detected=raw.get("captcha_detected", False),
                            contact_form=raw.get("contact_form", False),
                            whatsapp=raw.get("whatsapp", False),
                            telegram=raw.get("telegram", False),
                            google_maps=raw.get("google_maps", False),
                            contact_methods=raw.get("contact_methods"),
                            contact_opportunity_score=raw.get("contact_opportunity_score", 50.0),
                            phone=validated_phone,
                            linkedin=raw.get("linkedin"),
                            facebook=raw.get("facebook"),
                            instagram=raw.get("instagram"),
                            twitter=raw.get("twitter"),
                            youtube=raw.get("youtube"),
                            city=raw.get("city"),
                            state=raw.get("state"),
                            country=raw.get("country", "USA"),
                            contact_page_found=raw.get("contact_page_found", False),
                            contact_page_url=raw.get("contact_page_url"),
                            about_page_found=raw.get("about_page_found", False),
                            about_page_url=raw.get("about_page_url"),
                            cms=raw.get("cms"),
                            industry=raw.get("industry", "General"),
                            business_category=raw.get("business_category", "Other"),
                            company_size=raw.get("company_size", "Small"),
                            website_score=raw.get("website_score", 50.0),
                            seo_score=raw.get("seo_score", 50.0),
                            performance_score=raw.get("performance_score", 50.0),
                            lead_score=raw.get("lead_score", 50.0),
                            contact_role=raw.get("contact_role", "Unknown"),
                            failure_reason=None,
                            has_chatbot=raw.get("has_chatbot", False),
                            has_booking_system=raw.get("has_booking_system", False),
                            has_pixel=raw.get("has_pixel", False),
                            detected_opportunities=raw.get("detected_opportunities"),
                            priority_level=raw.get("priority_level", "Medium"),
                            priority_reason=raw.get("priority_reason"),
                            confidence_score=raw.get("confidence_score", 85),
                            outreach_angle=raw.get("outreach_angle"),
                            services_to_pitch=raw.get("services_to_pitch"),
                            thumbnail_path=raw.get("thumbnail_path"),
                            notes=raw.get("notes"),
                        )
                        db.add(lead)
                        total_saved += 1

                    await db.commit()

                except Exception as site_err:
                    err_msg = str(site_err)
                    failure_reason = "Unknown Connection Error"
                    if "ERR_CONNECTION_TIMED_OUT" in err_msg or "Timeout" in err_msg:
                        failure_reason = "Timeout Failure"
                    elif "ERR_CERT" in err_msg or "SSL" in err_msg:
                        failure_reason = "SSL Certificate Error"
                    elif "403" in err_msg:
                        failure_reason = "403 Forbidden / Cloudflare Block"
                    elif "404" in err_msg:
                        failure_reason = "404 Not Found"
                    elif "ERR_NAME_NOT_RESOLVED" in err_msg:
                        failure_reason = "DNS Resolution Failed"

                    error_logger.warning(
                        f"Website Failure for '{target_url}': Reason: '{failure_reason}' | Details: '{err_msg}'. Continuing batch..."
                    )
                    continue

            # Update final job state
            job.status = JobStatus.COMPLETED
            job.total_leads = total_saved
            await db.commit()
            scraper_logger.info(f"JobRunner: Job ID {job_id} COMPLETED cleanly. Saved {total_saved} leads.")
