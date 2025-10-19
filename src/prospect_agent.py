"""Main ProspectSearchAgent orchestrator"""

import json
from typing import Dict, List, Optional
from pathlib import Path

from src.apollo_client import ApolloClient
from src.icp_parser import ICPParser
from src.data_processor import DataProcessor


class ProspectSearchAgent:
    """Autonomous agent for discovering B2B prospects matching ICP criteria"""
    
    def __init__(self, apollo_api_key: Optional[str] = None):
        """
        Initialize ProspectSearchAgent
        
        Args:
            apollo_api_key: Apollo API key (optional, reads from env if not provided)
        """
        self.apollo_client = ApolloClient(apollo_api_key)
        self.data_processor = DataProcessor()
    
    def search(self, icp_config_path: str, output_path: Optional[str] = None) -> List[Dict]:
        """
        Search for prospects matching ICP criteria
        
        Args:
            icp_config_path: Path to ICP configuration file
            output_path: Optional path to save results (default: output/prospects.json)
            
        Returns:
            List of matching prospects with contacts
        """
        print("=" * 80)
        print("ProspectSearchAgent - AI-powered B2B Prospect Finder")
        print("=" * 80)
        print("\n⚠️  NOTE: Apollo free tier has limited filter support.")
        print("   Advanced filters (revenue, employee count, industry tags, tech stack)")
        print("   require a paid plan. Search will use basic location and keyword filters.")
        print("   Free tier includes: 10 export credits/month, 600 API calls/day\n")
        
        print(f"[1/5] Parsing ICP configuration from: {icp_config_path}")
        icp_params = ICPParser.parse(icp_config_path)
        print(f"✓ ICP loaded successfully")
        print(f"  - Geography: {icp_params.get('geography')}")
        keywords = icp_params.get('keywords', [])
        print(f"  - Keywords: {keywords[:3] if keywords else []}")
        if icp_params.get('revenue_min'):
            print(f"  - Revenue range: ${icp_params.get('revenue_min'):,} - ${icp_params.get('revenue_max'):,} (⚠️ requires paid plan)")
        if icp_params.get('employee_count_min'):
            print(f"  - Employee count: {icp_params.get('employee_count_min')}+ (⚠️ requires paid plan)")
        if icp_params.get('industry'):
            print(f"  - Industries: {icp_params.get('industry')} (⚠️ requires paid plan)")
        
        print(f"\n[2/5] Searching organizations via Apollo API...")
        organizations = self.apollo_client.search_organizations(icp_params)
        print(f"✓ Found {len(organizations)} matching organizations")
        
        print(f"\n[3/5] Processing organizations and enriching data...")
        prospects = []
        contact_api_restricted = False
        
        for idx, org in enumerate(organizations[:25], 1):
            org_id = org.get("id")
            org_name = org.get("name", "Unknown")
            
            print(f"  [{idx}/{min(len(organizations), 25)}] Processing: {org_name}")
            
            normalized_org = self.data_processor.normalize_apollo_organization(org)
            
            contacts = []
            if org_id and not contact_api_restricted:
                people, is_restricted = self.apollo_client.search_people([org_id], icp_params)
                if is_restricted:
                    contact_api_restricted = True
                contacts = [
                    self.data_processor.normalize_apollo_contact(person)
                    for person in people
                ]
                contacts = self.data_processor.deduplicate_contacts(contacts)
            
            prospect = self.data_processor.merge_prospect_data(
                normalized_org,
                contacts,
                icp_params
            )
            
            prospects.append(prospect)
        
        print(f"✓ Collected {len(prospects)} prospects with {sum(len(p.get('contacts', [])) for p in prospects)} total contacts")
        
        print(f"\n[4/5] Deduplicating and scoring prospects...")
        prospects = self.data_processor.deduplicate_by_domain(prospects)
        
        prospects.sort(key=lambda x: x.get("confidence", 0), reverse=True)
        
        print(f"✓ {len(prospects)} unique prospects after deduplication")
        if prospects:
            avg_confidence = sum(p.get("confidence", 0) for p in prospects) / len(prospects)
            print(f"✓ Average confidence score: {avg_confidence:.2f}")
        
        print(f"\n[5/5] Saving results...")
        if output_path is None:
            output_path = "output/prospects.json"
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(prospects, f, indent=2)
        
        print(f"✓ Results saved to: {output_path}")
        
        print("\n" + "=" * 80)
        print(f"SEARCH COMPLETE: {len(prospects)} prospects found")
        print("=" * 80)
        
        self._print_summary(prospects)
        
        return prospects
    
    def _print_summary(self, prospects: List[Dict]) -> None:
        """Print summary of top prospects with confidence breakdown"""
        print("\n📊 TOP PROSPECTS (Sorted by Confidence Score):")
        print("-" * 80)
        
        for i, prospect in enumerate(prospects[:10], 1):
            confidence = prospect.get('confidence', 0)
            confidence_bar = "█" * int(confidence * 20) + "░" * (20 - int(confidence * 20))
            
            print(f"\n{i}. {prospect.get('company_name')} ({prospect.get('domain')})")
            print(f"   🎯 Confidence: {confidence:.0%} [{confidence_bar}]")
            print(f"   📍 Location: {prospect.get('location', {}).get('city')}, {prospect.get('location', {}).get('state')}, {prospect.get('location', {}).get('country')}")
            print(f"   🏢 Industry: {prospect.get('industry')}")
            print(f"   👥 Employees: {prospect.get('employee_count'):,}" if prospect.get('employee_count') else "   👥 Employees: N/A")
            
            signals = prospect.get('signals', {})
            match_reasons = []
            
            if signals.get('location_match'):
                match_reasons.append("✓ Location match")
            if signals.get('employee_count_match'):
                match_reasons.append("✓ Employee count in range")
            if signals.get('keyword_matches'):
                keywords = ', '.join(signals.get('keyword_matches', [])[:3])
                match_reasons.append(f"✓ Keywords: {keywords}")
            if signals.get('new_funding'):
                match_reasons.append(f"💰 Funding: {signals.get('funding_stage', 'Yes')}")
            if signals.get('recent_hiring'):
                match_reasons.append("📈 Currently hiring")
            if prospect.get('contacts') and len(prospect.get('contacts', [])) > 0:
                match_reasons.append(f"👤 {len(prospect.get('contacts', []))} contacts available")
            
            if match_reasons:
                print(f"   Match Factors: {' | '.join(match_reasons)}")
            
            if prospect.get('contacts'):
                contact = prospect['contacts'][0]
                print(f"   Key Contact: {contact.get('name')} - {contact.get('title')}")
                if contact.get('email'):
                    print(f"   ✉️  Email: {contact.get('email')}")
