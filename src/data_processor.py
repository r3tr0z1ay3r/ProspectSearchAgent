"""Data processing utilities for normalization, deduplication, and scoring"""

from typing import List, Dict, Set, Any


class DataProcessor:
    """Process and normalize prospect data from various sources"""
    
    GEOGRAPHY_MAPPINGS = {
        "usa": "united states",
        "u.s.": "united states",
        "u.s.a": "united states",
        "us": "united states",
        "uk": "united kingdom",
        "u.k.": "united kingdom",
        "uae": "united arab emirates",
        "u.a.e": "united arab emirates",
    }
    
    @staticmethod
    def normalize_geography(location: str) -> str:
        """
        Normalize geography string for matching
        
        Args:
            location: Raw location string
            
        Returns:
            Normalized location string
        """
        if not location:
            return ""
        
        normalized = location.lower().strip()
        
        return DataProcessor.GEOGRAPHY_MAPPINGS.get(normalized, normalized)
    
    @staticmethod
    def normalize_apollo_organization(org: Dict) -> Dict:
        """
        Normalize Apollo organization data to standard format
        
        Args:
            org: Raw Apollo organization data
            
        Returns:
            Normalized organization dictionary
        """
        website_url = org.get("website_url") or ""
        domain = ""
        if website_url:
            domain = website_url.replace("http://", "").replace("https://", "").split("/")[0]
        
        revenue = org.get("estimated_annual_revenue")
        if not revenue:
            revenue = org.get("annual_revenue")
        
        return {
            "company_name": org.get("name", ""),
            "domain": domain,
            "revenue": revenue,
            "industry": org.get("industry", ""),
            "employee_count": org.get("estimated_num_employees"),
            "location": {
                "city": org.get("city", ""),
                "state": org.get("state", ""),
                "country": org.get("country", "")
            },
            "founded_year": org.get("founded_year"),
            "description": org.get("short_description", ""),
            "linkedin_url": org.get("linkedin_url", ""),
            "phone": org.get("phone", ""),
            "raw_data": org
        }
    
    @staticmethod
    def normalize_apollo_contact(person: Dict) -> Dict:
        """
        Normalize Apollo contact data to standard format
        
        Args:
            person: Raw Apollo person data
            
        Returns:
            Normalized contact dictionary
        """
        return {
            "name": person.get("name", ""),
            "first_name": person.get("first_name", ""),
            "last_name": person.get("last_name", ""),
            "title": person.get("title", ""),
            "email": person.get("email", ""),
            "linkedin": person.get("linkedin_url", ""),
            "phone": person.get("phone_numbers", [{}])[0].get("sanitized_number", "") if person.get("phone_numbers") else ""
        }
    
    @staticmethod
    def extract_signals(org_data: Dict, icp_params: Dict) -> Dict:
        """
        Extract signals from organization data
        
        Args:
            org_data: Organization data
            icp_params: ICP parameters for signal detection
            
        Returns:
            Signals dictionary
        """
        signals = {}
        
        raw_data = org_data.get("raw_data", {})
        
        signals["recent_hiring"] = raw_data.get("currently_hiring", False) or raw_data.get("recent_hiring", False)
        
        funding_stage = raw_data.get("funding_stage") or raw_data.get("latest_funding_stage")
        signals["new_funding"] = funding_stage is not None and funding_stage != ""
        signals["funding_stage"] = funding_stage if funding_stage else None
        
        tech_stack = raw_data.get("technologies", [])
        if isinstance(tech_stack, str):
            tech_stack = [tech_stack]
        required_tech = icp_params.get("tech_stack", [])
        if required_tech and tech_stack:
            tech_matches = [tech for tech in tech_stack if any(req.lower() in str(tech).lower() for req in required_tech)]
            signals["tech_match"] = len(tech_matches) > 0
            signals["matched_technologies"] = tech_matches
        else:
            signals["tech_match"] = False
            signals["matched_technologies"] = []
        
        employee_count = org_data.get("employee_count")
        min_employees = icp_params.get("employee_count_min")
        max_employees = icp_params.get("employee_count_max", float('inf'))
        if employee_count and min_employees:
            signals["employee_count_match"] = min_employees <= employee_count <= max_employees
        else:
            signals["employee_count_match"] = None
        
        location = org_data.get("location", {})
        target_geos = icp_params.get("geography", [])
        country = DataProcessor.normalize_geography(location.get("country", ""))
        state = DataProcessor.normalize_geography(location.get("state", ""))
        
        if target_geos:
            normalized_targets = [DataProcessor.normalize_geography(geo) for geo in target_geos if geo]
            
            if not country and not state:
                signals["location_match"] = False
            else:
                signals["location_match"] = any(
                    (target and country and (target in country or country in target)) or
                    (target and state and (target in state or state in target))
                    for target in normalized_targets
                )
        else:
            signals["location_match"] = True
        
        description = org_data.get("description", "").lower()
        keywords = icp_params.get("keywords", [])
        if keywords and description:
            matched_keywords = [kw for kw in keywords if kw.lower() in description]
            signals["keyword_matches"] = matched_keywords
            signals["keyword_relevance"] = len(matched_keywords) / len(keywords) if keywords else 0
        else:
            signals["keyword_matches"] = []
            signals["keyword_relevance"] = 0
        
        return signals
    
    @staticmethod
    def deduplicate_by_domain(prospects: List[Dict]) -> List[Dict]:
        """
        Remove duplicate prospects based on company domain
        
        Args:
            prospects: List of prospect dictionaries
            
        Returns:
            Deduplicated list of prospects
        """
        seen_domains: Set[str] = set()
        unique_prospects = []
        
        for prospect in prospects:
            domain = prospect.get("domain", "").lower().strip()
            if domain and domain not in seen_domains:
                seen_domains.add(domain)
                unique_prospects.append(prospect)
        
        return unique_prospects
    
    @staticmethod
    def deduplicate_contacts(contacts: List[Dict]) -> List[Dict]:
        """
        Remove duplicate contacts based on email
        
        Args:
            contacts: List of contact dictionaries
            
        Returns:
            Deduplicated list of contacts
        """
        seen_emails: Set[str] = set()
        unique_contacts = []
        
        for contact in contacts:
            email = contact.get("email", "").lower().strip()
            if email and email not in seen_emails:
                seen_emails.add(email)
                unique_contacts.append(contact)
        
        return unique_contacts
    
    @staticmethod
    def calculate_confidence_score(prospect: Dict, icp_params: Dict) -> float:
        """
        Calculate confidence score based on ICP match
        Uses multiple weighted factors to assess prospect fit
        
        Args:
            prospect: Prospect data
            icp_params: ICP parameters
            
        Returns:
            Confidence score between 0 and 1
        """
        score = 0.0
        weights = {
            "industry_match": 0.30,
            "employee_count_match": 0.25,
            "location_match": 0.20,
            "keyword_relevance": 0.15,
            "has_contacts": 0.05,
            "funding_signal": 0.03,
            "hiring_signal": 0.02
        }
        
        target_industries = icp_params.get("industry", [])
        if target_industries:
            prospect_industry = prospect.get("industry", "").lower()
            if any(target.lower() in prospect_industry for target in target_industries):
                score += weights["industry_match"]
        else:
            score += weights["industry_match"]
        
        signals = prospect.get("signals", {})
        
        if signals.get("employee_count_match") == True:
            score += weights["employee_count_match"]
        elif signals.get("employee_count_match") is None:
            score += weights["employee_count_match"] * 0.5
        
        if signals.get("location_match"):
            score += weights["location_match"]
        
        keyword_relevance = signals.get("keyword_relevance", 0)
        score += weights["keyword_relevance"] * keyword_relevance
        
        if prospect.get("contacts") and len(prospect.get("contacts", [])) > 0:
            score += weights["has_contacts"]
        
        if signals.get("new_funding"):
            score += weights["funding_signal"]
        
        if signals.get("recent_hiring"):
            score += weights["hiring_signal"]
        
        return round(min(score, 1.0), 2)
    
    @staticmethod
    def merge_prospect_data(org_data: Dict, contacts: List[Dict], icp_params: Dict) -> Dict:
        """
        Merge organization and contact data into final prospect format
        
        Args:
            org_data: Normalized organization data
            contacts: List of normalized contacts
            icp_params: ICP parameters
            
        Returns:
            Complete prospect dictionary
        """
        signals = DataProcessor.extract_signals(org_data, icp_params)
        
        prospect = {
            "company_name": org_data.get("company_name"),
            "domain": org_data.get("domain"),
            "revenue": org_data.get("revenue"),
            "industry": org_data.get("industry"),
            "employee_count": org_data.get("employee_count"),
            "location": org_data.get("location"),
            "founded_year": org_data.get("founded_year"),
            "contacts": contacts,
            "signals": signals,
            "source": ["Apollo"],
            "confidence": 0.0
        }
        
        prospect["confidence"] = DataProcessor.calculate_confidence_score(prospect, icp_params)
        
        return prospect
