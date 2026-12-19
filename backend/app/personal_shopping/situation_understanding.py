"""Situation understanding engine for Ask QuickCart.

Lightweight rule-based natural language parsing with optional LLM adapter.
No external APIs required by default.
"""

from __future__ import annotations

import re
from typing import Optional

#: Intent categories supported by the engine
CATEGORIES = [
    "travel",
    "home_problems",
    "personal_care",
    "events",
    "fitness",
    "daily_essentials",
]

#: Keywords per category for intent classification
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "travel": [
        "trip", "travel", "vacation", "holiday", "goa", "delhi", "mumbai",
        "bangalore", "kerala", "rajasthan", "hotel", "flight", "train",
        "backpack", "camping", "campsite", "trek", "weekend getaway",
    ],
    "home_problems": [
        "bed bugs", "bedbug", "pest", "roach", "cockroach", "termite",
        "mold", "mould", "leak", "flood", "damp", "infestation", "mouse",
        "rat", "ant", "spider", "mosquito", "flies", "rodent",
    ],
    "personal_care": [
        "skincare", "skin care", "acne", "hair", "shampoo", "soap",
        "toothpaste", "toothbrush", "body lotion", "face wash",
        "grooming", "shave", "makeup", "cosmetic", "personal care",
    ],
    "events": [
        "birthday", "party", "wedding", "anniversary", "celebration",
        "guest", "people", "catering", "decoration", "cake", "balloon",
        "invite", "hosting", "get together", "dinner party",
    ],
    "fitness": [
        "workout", "working out", "gym", "exercise", "fitness", "running", "yoga",
        "dumbbell", "weight", "protein", "supplement", "home gym",
        "resistance band", "mat", "treadmill",
    ],
    "daily_essentials": [
        "hostel", "kitchen", "essentials", "basic", "apartment",
        "room", "moving", "new place", "starter", "first apartment",
        "college", "dorm",
    ],
}

#: Duration patterns
DURATION_PATTERNS = [
    r"(\d+)\s*[- ]?\s*day",
    r"(\d+)\s*[- ]?\s*night",
    r"(\d+)\s*[- ]?\s*week",
    r"(\d+)\s*[- ]?\s*month",
]

#: Number of people patterns
PEOPLE_PATTERNS = [
    r"for\s+(\d+)\s*people?",
    r"for\s+(\d+)\s*person?",
    r"(\d+)\s*people?",
    r"(\d+)\s*person?",
    r"(\d+)\s*guest",
    r"(\d+)\s*guest",
]

#: Budget patterns
BUDGET_PATTERNS = [
    r"budget\s+of\s+₹?\s*([\d,]+)",
    r"₹?\s*([\d,]+)\s*budget",
    r"under\s+₹?\s*([\d,]+)",
    r"below\s+₹?\s*([\d,]+)",
    r"max\s+₹?\s*([\d,]+)",
    r"maximum\s+₹?\s*([\d,]+)",
]

#: Stop words that must not be mistaken for a destination name.
_DESTINATION_STOPWORDS = {
    "to", "in", "at", "go", "going", "come", "coming", "visit", "visiting",
    "travel", "trip", "fly", "drive",
}

#: Trailing words that are not part of a place name.
_DESTINATION_TRAILING_DROP = {
    "next", "the", "a", "an", "for", "with", "from", "on", "is", "are",
    "was", "were", "this", "that", "to", "trip",
}

#: Words that signal a travel context beyond a bare preposition.
_TRAVEL_CONTEXT_WORDS = [
    "go", "going", "went", "visit", "visiting", "trip", "travel", "traveling",
    "travelling", "vacation", "holiday", "flight", "train", "hotel", "stay",
    "journey", "tour", "tourism",
]

#: Destination prefix patterns, longest first so multi-word prefixes win.
_DESTINATION_PREFIX_RE = re.compile(
    r"(?:going to|trip to|travel to|fly to|drive to|visiting|to|in|at)\s+",
    flags=re.IGNORECASE,
)
_DESTINATION_CAPTURE_RE = re.compile(r"([A-Za-z]+(?:\s+[A-Za-z]+)?)")

#: Destination patterns (kept for backward compatibility)
DESTINATION_PATTERNS = [
    r"(?:to|in|at|visiting|going to|trip to|travel to|fly to|drive to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
]

#: Trip purpose keywords mapped to a normalized purpose label
TRIP_PURPOSE_KEYWORDS: dict[str, list[str]] = {
    "beach": ["beach", "coastal", "sea shore", "islands"],
    "business": ["business", "work trip", "conference", "meeting"],
    "leisure": ["leisure", "relaxation", "relax"],
    "adventure": ["trek", "trekking", "hike", "hiking", "adventure", "camping"],
    "honeymoon": ["honeymoon"],
    "pilgrimage": ["pilgrimage", "temple"],
    "vacation": ["vacation", "holiday"],
}


def _extract_number(text: str, word_map: dict[str, int]) -> Optional[int]:
    """Extract a number from text, handling both digits and words."""
    text_lower = text.lower()
    for word, num in word_map.items():
        pattern = r"\b" + re.escape(word) + r"\b"
        if re.search(pattern, text_lower):
            return num
    match = re.search(r"\b(\d+)\b", text)
    if match:
        try:
            return int(match.group(1))
        except ValueError:
            return None
    return None


def _keyword_matches(keyword: str, text_lower: str) -> bool:
    """Check if a keyword appears as a whole word or phrase in the text."""
    # Handle multi-word keywords like "bed bugs" or "skin care"
    pattern = r"\b" + re.escape(keyword) + r"\b"
    return re.search(pattern, text_lower) is not None


def classify_category(text: str) -> str:
    """Classify the user's intent into one of the supported categories.

    Uses keyword matching with fallbacks. Returns "daily_essentials" as default.
    A query that only names a destination (e.g. "going to Paris") is still
    recognized as travel.
    """
    text_lower = text.lower()
    best_category = "daily_essentials"
    best_score = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if _keyword_matches(kw, text_lower))
        if score > best_score:
            best_score = score
            best_category = category

    # Destination-only queries are travel intent even when no travel keyword
    # is present (e.g. "I am planning to go to Goa"), but only when a travel
    # context word is also present so "buy milk to cook" is not misclassified.
    if best_score == 0:
        destination = extract_destination(text)
        if destination and any(
            _keyword_matches(kw, text_lower) for kw in _TRAVEL_CONTEXT_WORDS
        ):
            return "travel"

    return best_category


def extract_duration(text: str) -> Optional[int]:
    """Extract duration in days from the text."""
    text_lower = text.lower()
    for pattern in DURATION_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            try:
                value = int(match.group(1))
                if "week" in pattern:
                    return value * 7
                if "month" in pattern:
                    return value * 30
                return value
            except ValueError:
                continue
    return None


def extract_people(text: str) -> Optional[int]:
    """Extract number of people from the text."""
    text_lower = text.lower()
    for pattern in PEOPLE_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            try:
                value = int(match.group(1))
                if value > 0:
                    return value
            except ValueError:
                continue
    # Try word-based numbers
    word_map = {
        "single": 1, "one": 1, "two": 2, "double": 2, "three": 3,
        "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
        "nine": 9, "ten": 10, "dozen": 12,
    }
    return _extract_number(text, word_map)


def extract_budget(text: str) -> Optional[float]:
    """Extract budget in INR from the text."""
    for pattern in BUDGET_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(",", ""))
            except ValueError:
                continue
    return None


def extract_destination(text: str) -> Optional[str]:
    """Extract destination place name from the text.

    Matches destination-like proper nouns after travel prepositions
    (to, in, at, visiting, going to, trip to, ...). Prefix matching is
    case-insensitive; multi-word prefixes are tried before single-word ones
    so "to go" is not mistaken for a destination. Stop words (to, in, go,
    ...) are never returned as destinations.
    """
    for match in _DESTINATION_PREFIX_RE.finditer(text):
        after = text[match.end():]
        capture = _DESTINATION_CAPTURE_RE.match(after)
        if not capture:
            continue
        candidate = capture.group(1).strip()
        # Drop trailing non-place words ("Paris next week" -> "Paris")
        words = candidate.split()
        while words and words[-1].lower() in _DESTINATION_TRAILING_DROP:
            words.pop()
        candidate = " ".join(words)
        candidate = candidate.title()
        if not candidate or candidate.lower() in _DESTINATION_STOPWORDS:
            continue
        return candidate
    return None


def extract_trip_purpose(text: str) -> Optional[str]:
    """Extract the trip purpose from the text.

    Returns a normalized purpose label (e.g. "beach", "business",
    "vacation") or None when no purpose keyword is present.
    """
    text_lower = text.lower()
    for purpose, keywords in TRIP_PURPOSE_KEYWORDS.items():
        for keyword in keywords:
            if _keyword_matches(keyword, text_lower):
                return purpose
    return None


def extract_problems(text: str) -> list[str]:
    """Extract specific problems mentioned in the text."""
    text_lower = text.lower()
    problems = []
    problem_keywords = [
        "bed bugs", "bedbug", "cockroach", "roach", "termite", "mold",
        "mould", "leak", "damp", "infestation", "mouse", "rat", "ant",
        "spider", "mosquito", "flies", "rodent", "acne", "hair fall",
        "dandruff",
    ]
    for kw in problem_keywords:
        if _keyword_matches(kw, text_lower) or _keyword_matches(kw + "s", text_lower) or _keyword_matches(kw + "es", text_lower):
            problems.append(kw)
    return problems


def understand_situation(text: str) -> dict:
    """Understand a user's situation from natural language input.

    Args:
        text: Raw user input describing a real-world situation.

    Returns:
        A dict with situation understanding fields.
    """
    if not text or not text.strip():
        return {
            "raw_query": text or "",
            "situation": "",
            "intent_category": "daily_essentials",
            "duration_days": None,
            "destination": None,
            "num_people": None,
            "budget_inr": None,
            "specific_problems": [],
            "shopping_requirements": [],
            "safety_reminders": [],
            "confidence": 0.0,
        }

    text_stripped = text.strip()
    category = classify_category(text_stripped)
    duration = extract_duration(text_stripped)
    people = extract_people(text_stripped)
    budget = extract_budget(text_stripped)
    # Destination is travel-specific; leave it unset for non-travel intents.
    destination = extract_destination(text_stripped) if category == "travel" else None
    trip_purpose = extract_trip_purpose(text_stripped)
    problems = extract_problems(text_stripped)

    # Build a situation summary sentence
    parts = [text_stripped]
    situation = text_stripped

    # Confidence based on how much we could extract. Capped below 1.0 so we
    # never claim 100% understanding when information is incomplete.
    confidence = 0.4  # base confidence for any non-empty input
    if category != "daily_essentials":
        confidence += 0.2
    if duration:
        confidence += 0.1
    if people:
        confidence += 0.1
    if destination:
        confidence += 0.1
    if trip_purpose:
        confidence += 0.1
    if budget:
        confidence += 0.1
    confidence = min(confidence, 0.9)

    safety_reminders: list[str] = []
    if category == "home_problems" and problems:
        safety_reminders.append(
            "Do not mix different chemical pest-control products together."
        )
        safety_reminders.append(
            "Do not apply pesticides to skin or bedding unless the product "
            "label explicitly permits it."
        )
        safety_reminders.append(
            "For serious or persistent infestations, consult a licensed "
            "professional pest-control service."
        )
        safety_reminders.append(
            "Keep all pest-control products away from children and pets."
        )

    return {
        "raw_query": text_stripped,
        "situation": situation,
        "intent_category": category,
        "duration_days": duration,
        "destination": destination,
        "trip_purpose": trip_purpose,
        "num_people": people,
        "budget_inr": budget,
        "specific_problems": problems,
        "shopping_requirements": [],
        "safety_reminders": safety_reminders,
        "confidence": round(confidence, 2),
    }


# Optional LLM adapter placeholder (no external dependency required).
# If the project later adds an LLM client, this can be wired in without
# changing the rule-based fallback above.
class LLMAdapter:
    """Optional LLM adapter for situation understanding.

    Not wired by default. Returns None to signal "use rule-based fallback."
    """

    def understand(self, text: str) -> Optional[dict]:
        return None


LLM_ADAPTER = LLMAdapter()
