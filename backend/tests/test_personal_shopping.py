"""Tests for the Ask QuickCart personal shopping assistant module.

Covers:
- Situation understanding: travel, home problems, personal care, events,
  fitness, daily essentials, missing info, empty query
- Need generation: requirement templates, duration/people scaling,
  pest-control safety rules
- Product matching: catalogue integration, unavailable products,
  low-confidence matches
- End-to-end: process_ask_quickcart for all example queries
"""

import sys
import os

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.personal_shopping.situation_understanding import (
    understand_situation,
    classify_category,
    extract_duration,
    extract_people,
    extract_budget,
    extract_destination,
    extract_problems,
)
from app.personal_shopping.need_generator import (
    generate_requirements,
    build_safety_notes,
    _scale_requirements,
)
from app.personal_shopping.recommendation import (
    process_ask_quickcart,
    match_requirement_to_products,
    build_recommendations,
)


# ---------------------------------------------------------------------------
# Situation understanding tests
# ---------------------------------------------------------------------------

def test_understand_empty_query():
    result = understand_situation("")
    assert result["raw_query"] == ""
    assert result["situation"] == ""
    assert result["confidence"] == 0.0
    assert result["shopping_requirements"] == []


def test_understand_travel_goa():
    result = understand_situation("I'm planning a 5-day trip to Goa. What should I buy?")
    assert result["intent_category"] == "travel"
    assert result["duration_days"] == 5
    assert result["destination"] == "Goa"
    assert result["confidence"] > 0.5


def test_understand_bed_bugs():
    result = understand_situation("My room has bed bugs. What products do I need?")
    assert result["intent_category"] == "home_problems"
    assert "bed bugs" in result["specific_problems"]
    assert len(result["safety_reminders"]) > 0
    assert any("mix" in r.lower() for r in result["safety_reminders"])


def test_understand_birthday_party():
    result = understand_situation("I'm organizing a birthday party for 20 people.")
    assert result["intent_category"] == "events"
    assert result["num_people"] == 20


def test_understand_hostel_setup():
    result = understand_situation("I'm moving into a new hostel room.")
    assert result["intent_category"] == "daily_essentials"


def test_understand_fitness_home_workout():
    result = understand_situation("I want to start working out at home.")
    assert result["intent_category"] == "fitness"


def test_understand_missing_information():
    result = understand_situation("Hello")
    assert result["intent_category"] == "daily_essentials"
    assert result["confidence"] < 0.7


def test_understand_budget():
    result = understand_situation("I'm planning a 5-day trip to Goa with a budget of ₹5000.")
    assert result["budget_inr"] == 5000.0


def test_understand_skincare():
    result = understand_situation("I want to start skincare.")
    assert result["intent_category"] == "personal_care"


def test_classify_category_travel():
    assert classify_category("going to Goa for vacation") == "travel"


def test_classify_category_home_problems():
    assert classify_category("bed bugs in my room") == "home_problems"


def test_classify_category_events():
    assert classify_category("birthday party for 20 people") == "events"


def test_classify_category_fitness():
    assert classify_category("working out at home") == "fitness"


def test_classify_category_personal_care():
    assert classify_category("start skincare routine") == "personal_care"


def test_extract_duration():
    assert extract_duration("5-day trip") == 5
    assert extract_duration("2 weeks vacation") == 14
    assert extract_duration("no timeframe") is None


def test_extract_people():
    assert extract_people("party for 20 people") == 20
    assert extract_people("trip for 1 person") == 1
    assert extract_people("no people mentioned") is None


def test_extract_budget():
    assert extract_budget("budget of ₹5000") == 5000.0
    assert extract_budget("under ₹2000") == 2000.0
    assert extract_budget("no budget") is None


def test_extract_destination():
    assert extract_destination("trip to Goa") == "Goa"
    assert extract_destination("going to Mumbai") == "Mumbai"
    assert extract_destination("no place") is None


def test_extract_problems():
    problems = extract_problems("My room has bed bugs and cockroaches.")
    assert "bed bugs" in problems
    assert "cockroach" in problems


# ---------------------------------------------------------------------------
# Need generation tests
# ---------------------------------------------------------------------------

def test_generate_requirements_travel_goa():
    understanding = understand_situation("I'm planning a 5-day trip to Goa.")
    reqs = generate_requirements(understanding)
    assert len(reqs) > 0
    assert any("sunscreen" in r.lower() for r in reqs)
    assert any("water bottle" in r.lower() for r in reqs)


def test_generate_requirements_bed_bugs():
    understanding = understand_situation("My room has bed bugs.")
    reqs = generate_requirements(understanding)
    assert len(reqs) > 0
    assert any("mattress encasement" in r.lower() for r in reqs)
    assert any("pest-control" in r.lower() for r in reqs)


def test_generate_requirements_birthday_party():
    understanding = understand_situation("birthday party for 20 people")
    reqs = generate_requirements(understanding)
    assert len(reqs) > 0
    assert any("cake" in r.lower() for r in reqs)
    assert any("plate" in r.lower() for r in reqs)


def test_generate_requirements_hostel():
    understanding = understand_situation("moving into a new hostel room")
    reqs = generate_requirements(understanding)
    assert len(reqs) > 0
    assert any("toothbrush" in r.lower() or "toothpaste" in r.lower() for r in reqs)


def test_generate_requirements_fitness():
    understanding = understand_situation("working out at home")
    reqs = generate_requirements(understanding)
    assert len(reqs) > 0
    assert any("mat" in r.lower() for r in reqs)


def test_generate_requirements_empty_understanding():
    understanding = understand_situation("")
    reqs = generate_requirements(understanding)
    assert reqs == []


def test_scale_requirements_duration():
    reqs = ["Sunscreen", "Water bottle"]
    scaled = _scale_requirements(reqs, duration=5, people=None)
    assert any("x5" in r for r in scaled)


def test_scale_requirements_people():
    reqs = ["Snacks", "Beverages"]
    scaled = _scale_requirements(reqs, duration=None, people=20)
    assert any("x20" in r for r in scaled)


def test_build_safety_notes_bed_bugs():
    understanding = understand_situation("My room has bed bugs.")
    notes = build_safety_notes(understanding)
    assert len(notes) > 0
    assert any("mix" in n.lower() for n in notes)
    assert any("skin" in n.lower() for n in notes)
    assert any("professional" in n.lower() for n in notes)


def test_build_safety_notes_personal_care():
    understanding = understand_situation("start skincare")
    notes = build_safety_notes(understanding)
    assert len(notes) > 0


# ---------------------------------------------------------------------------
# Product matching tests
# ---------------------------------------------------------------------------

def test_match_requirement_to_products_sunscreen():
    matches = match_requirement_to_products("Sunscreen (SPF 30+)", top_k=3)
    assert len(matches) > 0
    # First match should have a valid product
    assert matches[0]["product"].get("name")


def test_match_requirement_to_products_unavailable():
    # A requirement unlikely to match anything in the catalogue
    matches = match_requirement_to_products("quantum computing laptop", top_k=3)
    # Should return matches but with low scores - catalogue won't have this
    # Just verify it doesn't crash
    assert isinstance(matches, list)


def test_build_recommendations_basic():
    understanding = understand_situation("I'm planning a 5-day trip to Goa.")
    requirements = generate_requirements(understanding)
    recs, unavailable, low_conf = build_recommendations(understanding, requirements)
    assert len(recs) > 0
    for rec in recs:
        assert rec.name
        assert rec.price >= 0
        assert rec.category
        assert rec.why_recommended
        assert rec.confidence_tier in ("high", "medium", "low")


# ---------------------------------------------------------------------------
# End-to-end tests
# ---------------------------------------------------------------------------

def test_process_travel_goa():
    response = process_ask_quickcart("I'm planning a 5-day trip to Goa. What should I buy?")
    assert response.request_id
    assert response.understanding.intent_category == "travel"
    assert response.understanding.duration_days == 5
    assert response.understanding.destination == "Goa"
    assert len(response.recommendations) > 0
    assert response.estimated_total >= 0


def test_process_bed_bugs():
    response = process_ask_quickcart("My room has bed bugs. What products do I need?")
    assert response.understanding.intent_category == "home_problems"
    assert len(response.safety_notes) > 0
    assert any("mix" in n.lower() for n in response.safety_notes)
    # At least one recommendation should exist for bed bugs
    assert len(response.recommendations) > 0


def test_process_birthday_party():
    response = process_ask_quickcart("I'm organizing a birthday party for 20 people.")
    assert response.understanding.intent_category == "events"
    assert response.understanding.num_people == 20
    assert len(response.recommendations) > 0


def test_process_hostel_setup():
    response = process_ask_quickcart("I'm moving into a new hostel room.")
    assert response.understanding.intent_category == "daily_essentials"
    assert len(response.recommendations) > 0


def test_process_fitness():
    response = process_ask_quickcart("I want to start working out at home.")
    assert response.understanding.intent_category == "fitness"
    assert len(response.recommendations) > 0


def test_process_missing_information():
    response = process_ask_quickcart("Hello")
    assert response.understanding.intent_category == "daily_essentials"
    # May have few or no recommendations for vague input


def test_process_empty_query():
    response = process_ask_quickcart("")
    assert response.understanding.confidence == 0.0
    assert len(response.recommendations) == 0


def test_process_unavailable_products():
    response = process_ask_quickcart("I need a quantum computing laptop for my trip.")
    # Should not crash; unavailable items reported
    assert isinstance(response.unavailable_requirements, list)


def test_process_low_confidence():
    response = process_ask_quickcart("I need something very specific and obscure.")
    # low_confidence_requirements may or may not be populated; just verify no crash
    assert isinstance(response.low_confidence_requirements, list)


def test_estimated_total_non_negative():
    response = process_ask_quickcart("I'm planning a 5-day trip to Goa.")
    assert response.estimated_total >= 0
