"""Apollo API Client for fetching company and contact data"""

import os
import time
import requests
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

load_dotenv()


class ApolloClient:
    """Client for interacting with Apollo.io API"""
    
    BASE_URL = "https://api.apollo.io/v1"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Apollo API client
        
        Args:
            api_key: Apollo API key (if not provided, reads from APOLLO_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("APOLLO_API_KEY")
        if not self.api_key:
            raise ValueError("Apollo API key is required. Set APOLLO_API_KEY environment variable.")
        
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
            "X-Api-Key": self.api_key
        })
        self.rate_limit_delay = 1
        self.last_request_time = 0
    
    def _make_request(self, endpoint: str, method: str = "POST", data: Optional[Dict] = None) -> Dict:
        """
        Make API request with rate limiting
        
        Args:
            endpoint: API endpoint path
            method: HTTP method
            data: Request payload
            
        Returns:
            API response as dictionary
        """
        time_since_last = time.time() - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        
        url = f"{self.BASE_URL}/{endpoint}"
        
        if data is None:
            data = {}
        
        response = None
        try:
            if method == "POST":
                response = self.session.post(url, json=data)
            else:
                response = self.session.get(url, params=data)
            
            self.last_request_time = time.time()
            response.raise_for_status()
            
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"Apollo API Error: {e}")
            if response is not None:
                print(f"Response: {response.text}")
            raise
        except Exception as e:
            print(f"Request failed: {e}")
            raise
    
    def search_organizations(self, icp_params: Dict) -> List[Dict]:
        """
        Search for organizations matching ICP criteria
        
        Args:
            icp_params: ICP parameters including revenue, industry, geography, etc.
            
        Returns:
            List of matching organizations
        """
        search_params = self._build_organization_filters(icp_params)
        
        all_organizations = []
        page = 1
        per_page = 25
        
        print(f"Searching organizations with filters: {search_params}")
        
        while True:
            search_params["page"] = page
            search_params["per_page"] = per_page
            
            try:
                response = self._make_request("organizations/search", data=search_params)
                
                organizations = response.get("organizations", [])
                if not organizations:
                    break
                
                all_organizations.extend(organizations)
                
                pagination = response.get("pagination", {})
                total_pages = pagination.get("total_pages", 1)
                
                print(f"Fetched page {page}/{total_pages} ({len(organizations)} organizations)")
                
                if page >= total_pages or len(all_organizations) >= 50:
                    break
                
                page += 1
            except Exception as e:
                print(f"Error fetching organizations page {page}: {e}")
                break
        
        print(f"Total organizations found: {len(all_organizations)}")
        return all_organizations
    
    def search_people(self, organization_ids: List[str], icp_params: Dict) -> tuple[List[Dict], bool]:
        """
        Search for contacts within specified organizations
        
        Args:
            organization_ids: List of organization IDs to search within
            icp_params: ICP parameters for filtering contacts
            
        Returns:
            Tuple of (list of matching contacts, is_api_restricted)
        """
        if not organization_ids:
            return [], False
        
        search_params = {
            "organization_ids": organization_ids[:25],
            "page": 1,
            "per_page": 10
        }
        
        titles = icp_params.get("contact_titles", [
            "VP", "Director", "Head", "Chief", "Manager"
        ])
        if titles:
            search_params["person_titles"] = titles
        
        print(f"Searching for contacts in {len(organization_ids)} organizations...")
        
        try:
            response = self._make_request("people/search", data=search_params)
            people = response.get("people", [])
            print(f"Found {len(people)} contacts")
            return people, False
        except requests.exceptions.HTTPError as e:
            if "403" in str(e) or "API_INACCESSIBLE" in str(e):
                print(f"⚠️  Contact search not available on free tier - skipping contact enrichment")
                return [], True
            print(f"Error fetching contacts: {e}")
            return [], False
        except Exception as e:
            print(f"Error fetching contacts: {e}")
            return [], False
    
    def enrich_organization(self, domain: str) -> Optional[Dict]:
        """
        Enrich organization data by domain
        
        Args:
            domain: Company domain
            
        Returns:
            Enriched organization data
        """
        try:
            response = self._make_request("organizations/enrich", data={"domain": domain})
            return response.get("organization")
        except Exception as e:
            print(f"Error enriching organization {domain}: {e}")
            return None
    
    def _build_organization_filters(self, icp_params: Dict) -> Dict:
        """
        Build Apollo API filters from ICP parameters
        Note: Free tier only supports basic filters - advanced filters require paid plan
        
        Args:
            icp_params: ICP configuration
            
        Returns:
            Apollo API filter dictionary
        """
        filters = {}
        
        if "geography" in icp_params and icp_params["geography"]:
            locations = icp_params["geography"]
            if isinstance(locations, list):
                filters["organization_locations"] = locations
            else:
                filters["organization_locations"] = [locations]
        
        if "keywords" in icp_params and icp_params["keywords"]:
            filters["q_organization_keyword_tags"] = icp_params["keywords"][:3]
        
        return filters
