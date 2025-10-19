#!/usr/bin/env python3
"""CLI interface for ProspectSearchAgent"""

import sys
import argparse
from pathlib import Path

from src.prospect_agent import ProspectSearchAgent


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="ProspectSearchAgent - AI-powered B2B Prospect Finder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py config/sample_icp.yaml
  python main.py config/sample_icp.json --output results/prospects.json
  
Make sure to set your APOLLO_API_KEY environment variable before running.
        """
    )
    
    parser.add_argument(
        "icp_config",
        type=str,
        help="Path to ICP configuration file (.yaml, .yml, or .json)"
    )
    
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="output/prospects.json",
        help="Output path for results (default: output/prospects.json)"
    )
    
    parser.add_argument(
        "--api-key",
        type=str,
        help="Apollo API key (optional, uses APOLLO_API_KEY env var if not provided)"
    )
    
    args = parser.parse_args()
    
    if not Path(args.icp_config).exists():
        print(f"Error: ICP configuration file not found: {args.icp_config}")
        sys.exit(1)
    
    try:
        agent = ProspectSearchAgent(apollo_api_key=args.api_key)
        prospects = agent.search(args.icp_config, args.output)
        
        print(f"\n✅ Success! Found {len(prospects)} prospects")
        print(f"📄 Results saved to: {args.output}")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\nMake sure to set your APOLLO_API_KEY environment variable:")
        print("  export APOLLO_API_KEY='your_api_key_here'")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
