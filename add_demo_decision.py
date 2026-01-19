#!/usr/bin/env python3
import requests
import json
from uuid import uuid4

API_URL = "http://localhost:8000"

try:
    # Create user with unique email
    email = f"producer_{uuid4().hex[:8]}@leomovie.in"
    user_response = requests.post(
        f"{API_URL}/api/users",
        json={"email": email, "name": "Leo Production Team", "avatar_url": ""}
    )
    user_id = user_response.json()["id"]
    print(f"✓ Created user: {user_id}\n")
    
    # Create decision
    decision_response = requests.post(
        f"{API_URL}/api/decisions?user_id={user_id}",
        json={
            "title": "Greenlight Leo 2 Production",
            "context": "Following Leo's box office success (₹200+ crores globally despite mixed reviews), decision to greenlight Leo 2 with ₹250 crore budget targeting 2025 release.",
            "chosen_option": {
                "description": "Greenlight Leo 2 with ₹250 crore budget",
                "pros": [
                    "Leo 1 generated ₹200+ crores globally",
                    "Vijay's proven box office magnetism",
                    "Action sequences praised by audience",
                    "Strong overseas collections (₹60+ crores)",
                    "Commercial success over critical reviews"
                ],
                "cons": [
                    "Mixed critical reviews for Leo 1",
                    "Increased budget carries higher financial risk",
                    "Director availability uncertain",
                    "Market saturation in action-thriller genre"
                ],
                "reasoning": "Extraordinary box office performance outweighs critical concerns. Vijay's star power and commercial track record justify the investment."
            },
            "rejected_options": [],
            "confidence": 0.87,
            "tags": ["Film Production", "Sequel", "Tamil Cinema", "Box Office Success"]
        }
    )
    
    result = decision_response.json()
    print(f"Status: {decision_response.status_code}")
    print(f"\n✅ SUCCESS! Leo 2 Decision Created!")
    print(f"Decision ID: {result.get('id')}")
    print(f"Title: {result.get('title')}")
    print(f"Confidence: {result.get('confidence')}")
    print(f"Status: {result.get('status')}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
