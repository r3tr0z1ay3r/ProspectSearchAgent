"""ICP Configuration Parser"""

import json
import yaml
from typing import Dict, Any
from pathlib import Path


class ICPParser:
    """Parse and validate ICP configuration from JSON or YAML files"""
    
    @staticmethod
    def parse(file_path: str) -> Dict[str, Any]:
        """
        Parse ICP configuration from file
        
        Args:
            file_path: Path to ICP configuration file (.json or .yaml/.yml)
            
        Returns:
            Parsed ICP configuration dictionary
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"ICP configuration file not found: {file_path}")
        
        with open(path, 'r') as f:
            if path.suffix.lower() in ['.yaml', '.yml']:
                config = yaml.safe_load(f)
            elif path.suffix.lower() == '.json':
                config = json.load(f)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}. Use .json, .yaml, or .yml")
        
        return ICPParser.validate(config)
    
    @staticmethod
    def validate(config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize ICP configuration
        
        Args:
            config: Raw ICP configuration
            
        Returns:
            Validated and normalized ICP configuration
        """
        if not isinstance(config, dict):
            raise ValueError("ICP configuration must be a dictionary")
        
        icp = config.get("ICP", {})
        signals = config.get("Signals", {})
        
        validated = {
            "revenue_min": icp.get("revenue_min"),
            "revenue_max": icp.get("revenue_max"),
            "industry": icp.get("industry", []),
            "geography": icp.get("geography", ["USA"]),
            "employee_count_min": icp.get("employee_count_min"),
            "employee_count_max": icp.get("employee_count_max"),
            "keywords": icp.get("keywords", []),
            "tech_stack": icp.get("tech_stack", []),
            "contact_titles": icp.get("contact_titles", []),
            "signals": {
                "funding": signals.get("funding", False),
                "hiring_data_roles": signals.get("hiring_data_roles", False),
                "tech_stack": signals.get("tech_stack", [])
            }
        }
        
        if isinstance(validated["industry"], str):
            validated["industry"] = [validated["industry"]]
        
        if isinstance(validated["geography"], str):
            validated["geography"] = [validated["geography"]]
        
        return validated
    
    @staticmethod
    def to_json(config: Dict[str, Any], output_path: str) -> None:
        """
        Save ICP configuration to JSON file
        
        Args:
            config: ICP configuration
            output_path: Output file path
        """
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
    
    @staticmethod
    def to_yaml(config: Dict[str, Any], output_path: str) -> None:
        """
        Save ICP configuration to YAML file
        
        Args:
            config: ICP configuration
            output_path: Output file path
        """
        with open(output_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
