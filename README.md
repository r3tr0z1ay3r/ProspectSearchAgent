# ProspectSearchAgent 🎯

An AI-powered B2B Prospect Finder that automatically discovers companies and contacts matching your Ideal Customer Profile (ICP) using the Apollo API.

## Features

- **ICP-Based Search**: Define your ideal customer profile with revenue, industry, geography, employee count, and keywords
- **Apollo API Integration**: Leverages Apollo.io's comprehensive B2B database
- **Contact Discovery**: Automatically finds decision-makers and key contacts within target companies
- **Smart Scoring**: Confidence scoring based on ICP match criteria
- **Deduplication**: Removes duplicate companies and contacts
- **Signal Detection**: Identifies funding rounds, hiring trends, and tech stack matches
- **Structured Output**: Clean JSON output with all prospect and contact data

## Quick Start

### 1. Install Dependencies

Dependencies are already installed via Replit's package manager:
- `requests` - HTTP client for API calls
- `pyyaml` - YAML configuration parsing
- `python-dotenv` - Environment variable management

### 2. Get Your Apollo API Key

1. Sign up for free at [Apollo.io](https://www.apollo.io/)
2. Get 100 free API credits with a developer account
3. Find your API key at: https://app.apollo.io/#/settings/integrations/api

### 3. Set Environment Variable

Create a `.env` file:

```bash
APOLLO_API_KEY=your_apollo_api_key_here
```

Or use Replit Secrets to store your `APOLLO_API_KEY`.

### 4. Run the Agent

```bash
python main.py config/sample_icp.yaml
```

Or with custom output path:

```bash
python main.py config/sample_icp.yaml --output results/my_prospects.json
```

## ICP Configuration

Create a YAML or JSON file defining your Ideal Customer Profile:

### YAML Example (`config/sample_icp.yaml`)

```yaml
ICP:
  revenue_min: 20000000      # $20M
  revenue_max: 200000000     # $200M
  
  industry:
    - "B2B Software"
    - "FinTech"
  
  geography:
    - "USA"
  
  employee_count_min: 100
  employee_count_max: 5000
  
  keywords:
    - "AI"
    - "data analytics"
    - "automation"
  
  tech_stack:
    - "Snowflake"
    - "AWS"
  
  contact_titles:
    - "VP"
    - "Director"
    - "Chief"

Signals:
  funding: true
  hiring_data_roles: true
```

### JSON Example (`config/sample_icp.json`)

See `config/sample_icp.json` for the JSON format.

## Output Format

The agent outputs a JSON file with the following structure:

```json
[
  {
    "company_name": "DataIQ Inc",
    "domain": "dataiq.com",
    "revenue": 75000000,
    "industry": "Software",
    "employee_count": 250,
    "location": {
      "city": "San Francisco",
      "state": "CA",
      "country": "USA"
    },
    "contacts": [
      {
        "name": "Sarah Green",
        "title": "VP Data Science",
        "email": "sarah@dataiq.com",
        "linkedin": "linkedin.com/in/sarahgreen"
      }
    ],
    "signals": {
      "recent_hiring": true,
      "new_funding": true,
      "tech_match": true
    },
    "source": ["Apollo"],
    "confidence": 0.92
  }
]
```

## Confidence Scoring

The confidence score (0-1) evaluates how well each prospect matches your ICP using multiple weighted factors:

**Scoring Algorithm:**
- **30%** - Industry match with your ICP
- **25%** - Employee count within your specified range
- **20%** - Geographic location match
- **15%** - Keyword relevance in company description
- **5%** - Has available contact information
- **3%** - Recent funding signals
- **2%** - Active hiring signals

**How It Works:**
- Each factor contributes to the total score based on its weight
- Prospects are automatically sorted by confidence score (highest first)
- Higher scores indicate better ICP alignment
- Scores range from 0.0 (no match) to 1.0 (perfect match)

**Example:**
A company with:
- Matching industry (0.30)
- 500 employees (in your 100-5000 range) (0.25)
- Located in USA (0.20)
- Description contains "AI" and "analytics" (2/5 keywords = 0.06)
= **Confidence Score: 0.81 (81%)**

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── apollo_client.py        # Apollo API client
│   ├── icp_parser.py            # ICP config parser
│   ├── data_processor.py        # Data normalization & scoring
│   └── prospect_agent.py        # Main agent orchestrator
├── config/
│   ├── sample_icp.yaml          # Sample YAML configuration
│   └── sample_icp.json          # Sample JSON configuration
├── output/
│   └── prospects.json           # Default output location
├── main.py                      # CLI entry point
├── README.md
└── .env.example
```

## Command Line Options

```bash
usage: main.py [-h] [-o OUTPUT] [--api-key API_KEY] icp_config

ProspectSearchAgent - AI-powered B2B Prospect Finder

positional arguments:
  icp_config            Path to ICP configuration file (.yaml, .yml, or .json)

options:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Output path for results (default: output/prospects.json)
  --api-key API_KEY     Apollo API key (optional, uses APOLLO_API_KEY env var)
```

## Usage Examples

### Basic search:
```bash
python main.py config/sample_icp.yaml
```

### Custom output path:
```bash
python main.py config/sample_icp.json --output results/fintech_prospects.json
```

### Inline API key:
```bash
python main.py config/sample_icp.yaml --api-key YOUR_API_KEY
```

## Rate Limits & Best Practices

- **Free Tier**: 100 API credits (use wisely!)
- **Rate Limiting**: Built-in 1-second delay between requests
- **Pagination**: Automatically handles paginated results
- **Deduplication**: Removes duplicate companies by domain
- **Contact Limits**: Fetches top contacts for first 25 companies

## API Credit Usage & Free Tier Limitations

**Apollo Free Tier Includes:**
- 10 export credits per month
- 600 API calls per day
- 50 API calls per minute

**Available on Free Tier:**
- ✅ Organization search (basic filters only: location, keywords)
- ✅ Company data: name, domain, industry, employee count, location, founded year

**NOT Available on Free Tier:**
- ❌ Advanced filters (revenue range, employee count ranges, industry tags, tech stack)
- ❌ Contact/people search endpoint
- ❌ Revenue data in basic search results
- ❌ Bulk enrichment endpoints

**Note:** This MVP implementation uses only free tier capabilities. For full ICP filtering including revenue ranges, employee counts, and contact discovery, upgrade to Apollo's Basic plan ($49-59/month).

## Troubleshooting

### "Apollo API key is required"
Make sure you've set the `APOLLO_API_KEY` environment variable in your `.env` file or Replit Secrets.

### "No organizations found"
Try broadening your ICP criteria - reduce filters or expand industry/geography options.

### "Rate limit exceeded"
Wait a few minutes or upgrade your Apollo account for higher limits.

## Future Enhancements

- [ ] Multiple data source integration (Crunchbase, Clay, BuiltWith)
- [ ] Async/parallel API calls for faster performance
- [ ] Email verification integration
- [ ] SQLite database for historical tracking
- [ ] Web dashboard for visualization
- [ ] Advanced fuzzy matching for deduplication
- [ ] Export to CSV format

## License

MIT License - feel free to use and modify for your needs.

## Support

For issues or questions:
- Check the Apollo API docs: https://apolloio.github.io/apollo-api-docs/
- Review sample configurations in `config/` directory
- Ensure your API key has sufficient credits

---

Built with ❤️ using AI-assisted development (Cursor, Claude)
