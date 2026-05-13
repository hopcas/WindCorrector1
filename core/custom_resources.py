import csv
import json
import re
from pygtrie import CharTrie
import logging

class CustomResources:
    def __init__(self):
        self.custom_dict = CharTrie()
        self.custom_rules = []

    def load_custom_dict(self, csv_path: str):
        """Load whitelist words into a Trie."""
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader, None)  # Skip header
                for row in reader:
                    if row and row[0].strip():
                        word = row[0].strip()
                        self.custom_dict[word] = True
            logging.info(f"Loaded custom dictionary from {csv_path}")
        except Exception as e:
            logging.error(f"Failed to load custom dictionary from {csv_path}: {e}")

    def load_custom_rules(self, json_path: str):
        """Load regex rules."""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                rules = data.get("rules", [])
                for rule in rules:
                    try:
                        pattern = re.compile(rule["pattern"])
                        self.custom_rules.append({
                            "name": rule["name"],
                            "pattern": pattern,
                            "replacement": rule.get("replacement"),
                            "action": rule.get("action", "replace")
                        })
                    except re.error as e:
                        logging.error(f"Invalid regex pattern '{rule['pattern']}' in rule {rule['name']}: {e}")
            logging.info(f"Loaded {len(self.custom_rules)} custom rules from {json_path}")
        except Exception as e:
            logging.error(f"Failed to load custom rules from {json_path}: {e}")

    def is_in_dict(self, word: str) -> bool:
        """Check if a word is in the custom dictionary."""
        return self.custom_dict.has_key(word)
