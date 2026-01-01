import yaml
from pathlib import Path
import re
from datetime import datetime, timedelta

class RulesEngine:
    def __init__(self, config_path):
        self.config_path = Path(config_path)
        self.rules = self._load_rules()

    def _load_rules(self):
        if not self.config_path.exists():
            return {"rules": []}
        with open(self.config_path, 'r') as f:
            data = yaml.safe_load(f) or {"rules": []}
            # Sort rules by priority (lower number = higher priority)
            rules = data.get('rules', [])
            rules.sort(key=lambda x: x.get('priority', 100))
            return {"rules": rules}

    def classify(self, file_metadata):
        """
        Evaluate file metadata against rules and return classification.
        """
        path_str = file_metadata['path']
        atime = file_metadata['atime']
        now = datetime.now()

        for rule in self.rules.get('rules', []):
            match = True
            
            # Path matching
            if 'path_starts_with' in rule:
                prefix = str(Path(rule['path_starts_with']).expanduser())
                if not path_str.startswith(prefix):
                    match = False
            
            if 'path_regex' in rule and match:
                if not re.search(rule['path_regex'], path_str):
                    match = False
            
            # Time matching (days since last access)
            if 'min_age_days' in rule and match:
                min_age = timedelta(days=rule['min_age_days'])
                if (now - atime) < min_age:
                    match = False

            if match:
                return {
                    "category": rule.get('category', 'Unknown'),
                    "risk": rule.get('risk', 'REVIEW'),
                    "action": rule.get('action', 'REVIEW'),
                    "rule_name": rule.get('name', 'Unnamed Rule'),
                    "application_hint": rule.get('application_hint', 'Unknown / Shared'),
                    "priority": rule.get('priority', 100)
                }

        return {
            "category": "Unclassified",
            "risk": "REVIEW",
            "action": "KEEP",
            "rule_name": "Default",
            "application_hint": "Unknown / Shared",
            "priority": 1000
        }
