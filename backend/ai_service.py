import json
import logging
import httpx
from typing import Optional
from config import settings
from schemas import (
    AIExtractionResponse,
    OptionSchema,
    AssumptionCreate,
    WatcherConfigSchema,
    WatcherType,
)

logger = logging.getLogger(__name__)

GROK_API_URL = "https://api.x.ai/v1/chat/completions"
GROK_API_KEY = settings.GROK_API_KEY


def _get_mock_response(messages: list) -> str:
    """Return a mock response for testing when Grok API is unavailable."""
    user_message = next((m.get("content", "") for m in messages if m.get("role") == "user"), "")
    
    mock_responses = {
        "extract": {
            "title": "Infrastructure Migration Decision",
            "chosen_option": {
                "description": "Migrate to AWS Cloud",
                "pros": ["Scalability", "Pay-as-you-go pricing", "Reduced maintenance"],
                "cons": ["Vendor lock-in", "Learning curve"],
                "reasoning": "AWS provides better scalability and cost efficiency"
            },
            "rejected_options": [
                {
                    "description": "Keep on-premise servers",
                    "pros": ["Full control", "No vendor dependency"],
                    "cons": ["High infrastructure costs", "Maintenance burden"],
                    "reasoning": "Too expensive and resource-intensive"
                }
            ],
            "assumptions": [
                {
                    "statement": "AWS is cost-effective for our workload",
                    "conditions": {},
                    "valid_until": None,
                    "watchers": []
                }
            ],
            "confidence": 0.85,
            "reasoning": "Clear trade-offs analyzed between cloud and on-premise"
        },
        "recommend": {
            "recommendations": [
                {
                    "decision_title": "Database optimization",
                    "reason": "Similar cost-benefit analysis",
                    "similarity_score": 0.8
                }
            ]
        }
    }
    
    if "similar" in user_message.lower():
        return json.dumps(mock_responses["recommend"])
    else:
        return json.dumps(mock_responses["extract"])


async def _call_grok_api(messages: list, temperature: float = 0.3, json_mode: bool = False) -> str:
    """Call Grok API and return the response content."""
    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": "grok-3",  # Use grok-3 instead of grok-beta
        "messages": messages,
        "temperature": temperature,
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(GROK_API_URL, json=payload, headers=headers, timeout=30.0)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Grok API error: {str(e)}")
            logger.error(f"Response: {response.text if 'response' in locals() else 'No response'}")
            # Fallback to mock response for demo/testing
            logger.warning("Using mock response for testing purposes")
            return _get_mock_response(messages)


async def extract_decision_from_context(context: str, hint: Optional[str] = None) -> AIExtractionResponse:
    """
    Use Grok to extract decision elements from context text.
    Returns structured decision data.
    """
    try:
        system_prompt = """You are an expert at analyzing business conversations and decisions.
Extract the following from the given context:
1. Title: A brief, clear title for the decision
2. Chosen Option: What was actually decided
3. Rejected Options: What alternatives were considered but rejected
4. Assumptions: The underlying assumptions this decision depends on
5. Confidence: How confident (0-1) this decision seems
6. Reasoning: The logic behind the choice

Return ONLY valid JSON matching this structure:
{
    "title": "string",
    "chosen_option": {
        "description": "string",
        "pros": ["string"],
        "cons": ["string"],
        "reasoning": "string"
    },
    "rejected_options": [
        {
            "description": "string",
            "pros": ["string"],
            "cons": ["string"],
            "reasoning": "string"
        }
    ],
    "assumptions": [
        {
            "statement": "string",
            "conditions": {},
            "valid_until": null,
            "watchers": [
                {
                    "type": "METRIC|DATE|EVENT|MANUAL",
                    "threshold": null,
                    "metric_id": null,
                    "check_interval": null
                }
            ]
        }
    ],
    "confidence": 0.5,
    "reasoning": "string"
}"""

        user_message = f"""Analyze this conversation/context and extract the decision being made:

{context}
"""
        if hint:
            user_message += f"\nHint: {hint}"

        response_text = await _call_grok_api(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,
        )

        extracted_json = json.loads(response_text)
        
        # Validate and construct response
        result = AIExtractionResponse(
            title=extracted_json.get("title", "Untitled Decision"),
            chosen_option=OptionSchema(**extracted_json.get("chosen_option", {})),
            rejected_options=[
                OptionSchema(**opt) for opt in extracted_json.get("rejected_options", [])
            ],
            assumptions=[
                AssumptionCreate(**assumption) 
                for assumption in extracted_json.get("assumptions", [])
            ],
            confidence=float(extracted_json.get("confidence", 0.5)),
            reasoning=extracted_json.get("reasoning"),
        )
        
        return result

    except Exception as e:
        logger.error(f"Error extracting decision: {e}")
        raise


async def generate_decision_question_answer(decision_title: str, decision_context: str, question: str) -> str:
    """
    Answer questions about a specific decision using RAG-like approach.
    """
    try:
        response_text = await _call_grok_api(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that explains organizational decisions clearly and concisely.",
                },
                {
                    "role": "user",
                    "content": f"""Here's a decision that was made:

Title: {decision_title}
Context: {decision_context}

Question about this decision: {question}

Please answer the question based on the decision context provided.""",
                },
            ],
            temperature=0.7,
        )

        return response_text

    except Exception as e:
        logger.error(f"Error generating answer: {e}")
        raise


async def recommend_similar_decisions(decision_title: str, decision_context: str, available_decisions: list) -> list:
    """
    Recommend similar past decisions based on semantic similarity.
    This is a simplified version; in production, use vector embeddings.
    """
    try:
        decisions_text = "\n".join(
            [f"- {d['title']}: {d['context'][:100]}..." for d in available_decisions[:10]]
        )

        response_text = await _call_grok_api(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at finding similar business decisions.",
                },
                {
                    "role": "user",
                    "content": f"""Given this decision:
Title: {decision_title}
Context: {decision_context}

From these available decisions:
{decisions_text}

Which decisions are most similar and why? Return as JSON array of {{decision_title, reason, similarity_score}}""",
                },
            ],
            temperature=0.3,
        )

        try:
            result = json.loads(response_text)
            return result.get("recommendations", [])
        except:
            return []

    except Exception as e:
        logger.error(f"Error recommending decisions: {e}")
        return []
