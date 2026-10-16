import re
from typing import Dict, Any

CATEGORY_KEYWORDS = {
    "HVAC": [r"hvac", r"air conditioning", r"heating", r"cooling", r"furnace", r"ac repair"],
    "Roofing": [r"roof", r"roofing", r"shingles", r"gutter", r"roof repair"],
    "Plumbing": [r"plumb", r"plumbing", r"drain", r"pipe", r"water heater", r"sewer"],
    "Taxi": [r"taxi", r"cab", r"limo", r"shuttle", r"chauffeur", r"airport transport"],
    "Dentist": [r"dentist", r"dental", r"teeth", r"orthodontic", r"oral surgery"],
    "Law Firm": [r"lawyer", r"attorney", r"law firm", r"legal", r"litigation", r"injury law"],
    "Restaurant": [r"restaurant", r"bistro", r"cafe", r"diner", r"catering", r"pizza", r"grill"],
    "Construction": [r"construction", r"contractor", r"builder", r"renovation", r"remodel"],
    "Cleaning": [r"janitorial", r"maids", r"house cleaning", r"carpet cleaning"],
    "Moving": [r"mover", r"moving company", r"relocation", r"hauling"],
    "Real Estate": [r"real estate", r"realtor", r"property management", r"realty"],
    "Healthcare": [r"medical", r"clinic", r"physician", r"doctor", r"health center"],
    "Automotive": [r"auto repair", r"mechanic", r"car service", r"tire", r"towing"],
    "Retail": [r"store", r"boutique", r"shop", r"outlet"],
}

ENTERPRISE_DOMAINS = {
    "serviceexperts.com", "homedepot.com", "lowes.com", "servicemaster.com",
    "mrrooter.com", "rotorooter.com", "benjaminfranklinplumbing.com", "bakerroofing.com",
    "tectaamerica.com", "morganmorgan.com", "aspendental.com"
}


class BusinessClassifier:
    """Classifies business category, detects company size, and identifies country location."""

    @staticmethod
    def classify_business(html_content: str, website_url: str, title: str = "") -> Dict[str, Any]:
        text_corpus = f"{website_url} {title} {html_content[:5000]}".lower()

        # 1. Business Category Classification
        detected_category = "Other"
        for category, keywords in CATEGORY_KEYWORDS.items():
            if any(re.search(kw, text_corpus, re.I) for kw in keywords):
                detected_category = category
                break

        # 2. Company Size Metadata Determination
        company_size = "Small"
        domain = website_url.split("/")[2] if "://" in website_url else website_url
        clean_domain = domain[4:] if domain.startswith("www.") else domain

        if clean_domain in ENTERPRISE_DOMAINS:
            company_size = "Enterprise"
        elif "locations" in text_corpus or "national" in text_corpus or "franchise" in text_corpus:
            company_size = "Large"
        elif len(html_content) > 100000 or "careers" in text_corpus:
            company_size = "Medium"

        # 3. Country Detection
        country = "USA"  # Default
        if ".ca" in clean_domain or "canada" in text_corpus:
            country = "Canada"
        elif ".uk" in clean_domain or "united kingdom" in text_corpus or "london" in text_corpus:
            country = "UK"
        elif ".au" in clean_domain or "australia" in text_corpus or "sydney" in text_corpus:
            country = "Australia"
        elif ".pk" in clean_domain or "pakistan" in text_corpus:
            country = "Pakistan"
        elif ".in" in clean_domain or "india" in text_corpus:
            country = "India"

        return {
            "business_category": detected_category,
            "company_size": company_size,
            "country": country,
        }
