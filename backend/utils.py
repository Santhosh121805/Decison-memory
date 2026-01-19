"""
Utility functions for the Decision Memory system
"""

import json
from datetime import datetime
from uuid import UUID
from typing import Any, Dict, List


def serialize_json(obj: Any) -> str:
    """Serialize objects to JSON, handling UUIDs and dates"""
    class CustomEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, UUID):
                return str(obj)
            elif isinstance(obj, datetime):
                return obj.isoformat()
            return super().default(obj)

    return json.dumps(obj, cls=CustomEncoder)


def parse_watcher_config(watcher: Dict) -> Dict:
    """Validate and parse watcher configuration"""
    valid_types = ['METRIC', 'DATE', 'EVENT', 'MANUAL']

    if watcher.get('type') not in valid_types:
        raise ValueError(f"Invalid watcher type: {watcher.get('type')}")

    return watcher


def calculate_decision_health(decision: Any) -> Dict[str, Any]:
    """Calculate health score for a decision"""
    health = {
        "confidence": float(decision.confidence),
        "assumption_health": 0.0,
        "status": decision.status,
    }

    if decision.assumptions:
        valid = sum(1 for a in decision.assumptions if a.status == "VALID")
        total = len(decision.assumptions)
        health["assumption_health"] = valid / total if total > 0 else 1.0
    else:
        health["assumption_health"] = 1.0

    return health


def extract_keywords_from_context(context: str) -> List[str]:
    """Extract potential keywords for indexing"""
    # Simple keyword extraction (in production, use NLP)
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'was', 'are', 'were', 'be'
    }

    words = context.lower().split()
    keywords = [
        w.strip('.,!?;:')
        for w in words
        if len(w) > 3 and w.lower() not in stop_words
    ]

    return list(set(keywords))[:10]
