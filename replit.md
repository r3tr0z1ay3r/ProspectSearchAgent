# ProspectSearchAgent - Replit Project

## Overview
AI-powered B2B Prospect Finder that discovers companies and contacts matching an Ideal Customer Profile (ICP) using the Apollo API.

## Tech Stack
- **Language**: Python 3.11
- **Main Libraries**: requests, pyyaml, python-dotenv
- **External API**: Apollo.io API (free tier with 100 credits)

## Project Structure
```
src/
  ├── apollo_client.py       # Apollo API integration with rate limiting
  ├── icp_parser.py          # YAML/JSON ICP configuration parser
  ├── data_processor.py      # Data normalization, deduplication, scoring
  └── prospect_agent.py      # Main orchestrator agent

config/
  ├── sample_icp.yaml        # Sample ICP configuration (YAML)
  └── sample_icp.json        # Sample ICP configuration (JSON)

main.py                      # CLI entry point
```

## Key Features
1. ICP-based prospect search with configurable parameters
2. Company and contact discovery via Apollo API
3. Advanced confidence scoring algorithm:
   - Industry match: 30%
   - Employee count in range: 25%
   - Location/geography match: 20%
   - Keyword relevance: 15%
   - Has contacts: 5%
   - Funding signals: 3%
   - Hiring signals: 2%
4. Geography normalization (USA→United States, UK→United Kingdom, etc.)
5. Deduplication by domain and email
6. Structured JSON output with enriched data and visual confidence display

## Environment Setup
Required environment variable:
- `APOLLO_API_KEY` - Get from https://app.apollo.io/#/settings/integrations/api

## Usage
```bash
python main.py config/sample_icp.yaml
python main.py config/sample_icp.json --output results/prospects.json
```

## Architecture Decisions
- **Single API Focus**: MVP uses Apollo API only (extensible for future multi-source integration)
- **Synchronous Calls**: Simple synchronous requests with rate limiting (async can be added later)
- **File-based Output**: JSON files for easy inspection (database can be added for persistence)
- **Modular Design**: Separate concerns (API client, parser, processor, agent) for maintainability

## Recent Changes
- 2025-10-19: Initial project setup with Apollo API integration
- 2025-10-19: Implemented ICP parser, data processor, and confidence scoring
- 2025-10-19: Created CLI interface and sample configurations
- 2025-10-19: Enhanced confidence scoring with 7 factors (industry, employee count, location, keywords, contacts, funding, hiring)
- 2025-10-19: Implemented geography normalization to handle abbreviations (USA→United States)
- 2025-10-19: Fixed edge cases in location matching to prevent empty geography false positives
- 2025-10-19: Added visual confidence bars and detailed match factors in output

## User Preferences
None specified yet.

## Known Limitations
- Free tier limited to 100 Apollo API credits
- Processes max 25 companies per search to conserve credits
- No async/parallel processing yet
- Single data source (Apollo only)

## Future Enhancements
- Add Crunchbase, Clay, BuiltWith integrations
- Implement async API calls with asyncio
- Add SQLite for historical prospect tracking
- Create web dashboard for visualization
- Email verification via Hunter.io
