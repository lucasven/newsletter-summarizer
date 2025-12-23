"""Newsletter summarizer using OpenRouter's Gemini model."""

import json
from dataclasses import dataclass, field
from typing import Optional

import requests


@dataclass
class SummaryResult:
    """Result of a summarization request."""

    summary: str
    model: str
    tags: list[str] = field(default_factory=list)
    custom_prompt: Optional[str] = None


class OpenRouterSummarizer:
    """Summarizes text using OpenRouter's API with Gemini model."""

    OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

    DEFAULT_SYSTEM_PROMPT = """You are a newsletter summarizer. Return a JSON object with two fields:

1. "summary": A concise 1-2 paragraph summary focusing on:
   - Key announcements or news
   - Important updates or changes
   - Action items or deadlines
   - Notable links or resources mentioned
   Be direct, skip pleasantries. Use bullet points for multiple distinct topics.

2. "tags": 2-4 short lowercase tags describing the content (e.g., "tech", "ai", "weekly", "product-launch", "security", "tutorial")

Return ONLY valid JSON, no markdown code blocks or extra text. Example:
{"summary": "Your summary here...", "tags": ["tag1", "tag2"]}"""

    def __init__(self, api_key: str, model: str = "google/gemini-2.0-flash-001"):
        self.api_key = api_key
        self.model = model

    def summarize(
        self,
        content: str,
        subject: str = "",
        sender: str = "",
        max_tokens: int = 600,
        custom_prompt: Optional[str] = None,
    ) -> SummaryResult:
        """
        Summarize newsletter content.

        Args:
            content: The newsletter text content to summarize
            subject: Email subject for context
            sender: Email sender for context
            max_tokens: Maximum tokens in the response
            custom_prompt: Custom system prompt to use instead of default

        Returns:
            SummaryResult with summary text, tags, model used, and custom_prompt if any
        """
        system_prompt = custom_prompt if custom_prompt else self.DEFAULT_SYSTEM_PROMPT

        user_prompt = f"""Summarize this newsletter:

Subject: {subject}
From: {sender}

Content:
{content[:8000]}"""  # Limit content to avoid token limits

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/newsletter-summarizer",
            "X-Title": "Newsletter Summarizer",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": 0.3,
        }

        try:
            response = requests.post(
                self.OPENROUTER_API_URL, headers=headers, json=payload, timeout=60
            )
            response.raise_for_status()

            data = response.json()
            raw_response = data["choices"][0]["message"]["content"].strip()

            # Parse JSON response
            summary, tags = self._parse_response(raw_response)

            return SummaryResult(
                summary=summary,
                model=self.model,
                tags=tags,
                custom_prompt=custom_prompt,
            )

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"OpenRouter API request failed: {e}")
        except (KeyError, IndexError) as e:
            raise RuntimeError(f"Unexpected API response format: {e}")

    def _parse_response(self, raw_response: str) -> tuple[str, list[str]]:
        """Parse the JSON response, with fallback for non-JSON responses."""
        # Try to extract JSON from the response (in case there's extra text)
        json_str = raw_response

        # Handle markdown code blocks
        if "```json" in raw_response:
            start = raw_response.find("```json") + 7
            end = raw_response.find("```", start)
            if end > start:
                json_str = raw_response[start:end].strip()
        elif "```" in raw_response:
            start = raw_response.find("```") + 3
            end = raw_response.find("```", start)
            if end > start:
                json_str = raw_response[start:end].strip()

        try:
            parsed = json.loads(json_str)
            summary = parsed.get("summary", "").strip()
            tags = parsed.get("tags", [])

            # Ensure tags is a list of strings
            if isinstance(tags, list):
                tags = [str(t).lower().strip() for t in tags if t]
            else:
                tags = []

            # If summary is empty, fall back to raw response
            if not summary:
                return raw_response, []

            return summary, tags

        except json.JSONDecodeError:
            # Fallback: treat the whole response as the summary, no tags
            return raw_response, []
