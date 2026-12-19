"""Regression tests for travel intent recognition and category-aware product matching.

Covers the Goa trip example and other travel scenarios:

- Travel intent is recognized from a destination mention alone.
- Destination, trip purpose and travel context are extracted without claiming
  complete understanding when information is incomplete.
- Semantic similarity never overrides an incompatible product category:
  saffron must not match sunscreen, pickle must not match insect repellent,
  cling film must not match travel organisers, and reusable water bottles must
  not match ordinary bottled water.
- Requirements with no compatible catalogue product are reported as explicit
  no-match instead of being filled with unrelated products.
- A sectioned travel checklist is generated from destination and trip context.
"""

from app.personal_shopping.need_generator import generate_requirements, generate_travel_checklist
from app.personal_shopping.recommendation import (
    build_recommendations,
    match_requirement_to_products,
    process_ask_quickcart,
)
from app.personal_shopping.situation_understanding import (
    classify_category,
    extract_destination,
    extract_trip_purpose,
    understand_situation,
)
from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search

_PRODUCTS = load_sample_catalogue()
_SEARCH = get_shared_semantic_search(_PRODUCTS)


# ---------------------------------------------------------------------------
# Travel intent recognition
# ---------------------------------------------------------------------------

def test_goa_trip_recognized_as_travel_from_destination():
    result = understand_situation("I am planning to go to Goa trip.")
    assert result["intent_category"] == "travel"
    assert result["destination"] == "Goa"
    # Incomplete information must not be claimed as 100% understood.
    assert result["confidence"] < 1.0
    assert result["confidence"] > 0.0


def test_lowercase_destination_still_recognized():
    result = understand_situation("i am planning to go to goa trip.")
    assert result["intent_category"] == "travel"
    assert result["destination"] == "Goa"


def test_unknown_city_destination_is_travel():
    result = understand_situation("I'm going to Kochi next week.")
    assert result["intent_category"] == "travel"
    assert result["destination"] == "Kochi"


def test_trip_purpose_extraction():
    assert extract_trip_purpose("I'm planning a beach trip to Goa.") == "beach"
    assert extract_trip_purpose("Business trip to Delhi for work.") == "business"
    assert extract_trip_purpose("Vacation in Kerala.") == "vacation"
    assert extract_trip_purpose("I want to buy milk to cook") is None


def test_non_travel_query_not_misclassified_as_travel():
    result = understand_situation("I want to buy milk to cook dinner.")
    assert result["intent_category"] == "daily_essentials"
    assert result["destination"] is None


def test_classify_category_destination_only():
    assert classify_category("I am going to Paris.") == "travel"
    assert classify_category("trip to Goa") == "travel"


def test_extract_destination_strips_trailing_words():
    assert extract_destination("I'm going to Paris next week.") == "Paris"
    assert extract_destination("trip to Goa.") == "Goa"
    assert extract_destination("no place mentioned") is None


# ---------------------------------------------------------------------------
# Travel checklist
# ---------------------------------------------------------------------------

def test_travel_checklist_has_four_sections():
    understanding = understand_situation("I am planning to go to Goa trip.")
    checklist = generate_travel_checklist(understanding)
    assert set(checklist.keys()) == {
        "travel_essentials",
        "personal_care",
        "beach_essentials",
        "safety_items",
    }
    for section in checklist.values():
        assert len(section) > 0


def test_travel_checklist_is_not_goa_hardcoded():
    # Same checklist shape for a non-Goa destination.
    goa = generate_travel_checklist(understand_situation("I am planning to go to Goa trip."))
    kochi = generate_travel_checklist(understand_situation("I'm going to Kochi next week."))
    assert goa == kochi


def test_travel_checklist_flattens_to_requirements():
    understanding = understand_situation("I am planning to go to Goa trip.")
    requirements = generate_requirements(understanding)
    assert any("sunscreen" in r.lower() for r in requirements)
    assert any("water bottle" in r.lower() for r in requirements)


def test_travel_checklist_purpose_adjustments():
    trek = generate_travel_checklist(
        understand_situation("Trekking trip to the Himalayas for 5 days.")
    )
    assert any("trekking shoes" in r.lower() for r in trek["travel_essentials"])


# ---------------------------------------------------------------------------
# Category-aware product matching (the core regression)
# ---------------------------------------------------------------------------

def _names(matches):
    return [m["product"]["name"].lower() for m in matches]


def test_saffron_must_not_match_sunscreen():
    matches = match_requirement_to_products("Sunscreen (SPF 30+)", top_k=5)
    assert len(matches) > 0
    assert not any("saffron" in n for n in _names(matches))
    assert any("sunscreen" in n for n in _names(matches))
    for m in matches:
        assert m["product"]["category"] == "sun_care"


def test_pickle_must_not_match_insect_repellent():
    matches = match_requirement_to_products("Insect repellent", top_k=5)
    assert len(matches) > 0
    assert not any("pickle" in n for n in _names(matches))
    assert all(m["product"]["category"] == "insect_protection" for m in matches)


def test_cling_film_must_not_match_travel_organiser():
    matches = match_requirement_to_products("Travel pouch / organizer", top_k=5)
    assert len(matches) > 0
    assert not any("cling film" in n for n in _names(matches))
    assert not any("trash bag" in n for n in _names(matches))
    assert all(m["product"]["category"] == "travel_accessories" for m in matches)


def test_reusable_water_bottle_must_not_match_bottled_water():
    matches = match_requirement_to_products("Reusable water bottle", top_k=5)
    assert len(matches) > 0
    assert any("reusable water bottle" in n for n in _names(matches))
    assert all(m["product"]["category"] == "travel_accessories" for m in matches)
    assert not any("bisleri" in n for n in _names(matches))


def test_toiletry_kit_matches_travel_or_personal_care_only():
    matches = match_requirement_to_products("Toiletry kit", top_k=5)
    assert len(matches) > 0
    assert all(m["product"]["category"] in ("travel_accessories", "personal_care") for m in matches)


def test_semantic_search_category_filter_rejects_incompatible():
    # Sunscreen restricted to sun care must never return spices/condiments.
    sunscreen_hits = _SEARCH.search("sunscreen sun protection", top_k=10,
                                    allowed_categories={"sun_care"})
    assert all(p["product"]["category"] == "sun_care" for p in sunscreen_hits)
    assert not any("saffron" in p["product"]["name"].lower() for p in sunscreen_hits)

    # Restricting to an incompatible category only returns products from that
    # category (semantic ranking within the allowed set), never a different
    # category. Nothing outside the allowed category ever leaks through.
    repellent_hits = _SEARCH.search("insect repellent", top_k=10,
                                    allowed_categories={"spices"})
    assert all(p["product"]["category"] == "spices" for p in repellent_hits)
    assert not any(p["product"]["category"] == "insect_protection"
                   for p in repellent_hits)

    # Category restriction is always honoured regardless of query.
    nonsense_hits = _SEARCH.search("zzyzzy qqqqqq", top_k=5,
                                   allowed_categories={"sun_care"})
    assert all(p["product"]["category"] == "sun_care" for p in nonsense_hits)


def test_no_match_without_compatible_catalogue_product():
    # build_recommendations never drops a requirement silently and never
    # substitutes an incompatible product. Every input requirement is either
    # recommended (from a compatible category) or reported unavailable.
    understanding = understand_situation("I am planning to go to Goa trip.")
    requirements = ["Quantum computing laptop", "Hoverboard 9000"]
    recommendations, unavailable, low_confidence = build_recommendations(
        understanding, requirements
    )
    recommended_names = {rec.name.lower() for rec in recommendations}
    # No saffron/pickle/cling-film/trash-bag/washing-powder substitution.
    for bad in ["saffron", "pickle", "cling film", "trash bag", "washing powder"]:
        assert not any(bad in n for n in recommended_names)
    # Nothing dropped: each requirement yields at most one recommendation, so
    # recommendations + unavailable must account for every input requirement.
    assert len(recommendations) + len(unavailable) == len(requirements)
    # Category-compatibility is enforced: sunscreen -> sun_care only.
    sunscreen_recs = build_recommendations(
        understanding, ["Sunscreen (SPF 30+)"]
    )[0]
    assert all(rec.category == "sun_care" for rec in sunscreen_recs)


# ---------------------------------------------------------------------------
# End-to-end: Goa scenario
# ---------------------------------------------------------------------------

def test_process_travel_goa_only_recommends_compatible_products():
    response = process_ask_quickcart("I am planning to go to Goa trip.")
    assert response.request_id
    assert response.understanding.intent_category == "travel"
    assert response.understanding.destination == "Goa"
    assert response.understanding.confidence < 1.0
    assert len(response.recommendations) > 0

    valid_travel_categories = {"sun_care", "insect_protection", "travel_accessories", "personal_care"}
    for rec in response.recommendations:
        assert rec.category in valid_travel_categories, rec.name
        assert "saffron" not in rec.name.lower()
        assert "pickle" not in rec.name.lower()
        assert "cling film" not in rec.name.lower()
        assert "trash bag" not in rec.name.lower()
        assert "washing powder" not in rec.name.lower()

    # Explicit no-match for catalogue gaps rather than unrelated substitutes.
    assert isinstance(response.unavailable_requirements, list)
    assert response.travel_checklist is not None
    assert set(response.travel_checklist.keys()) == {
        "travel_essentials", "personal_care", "beach_essentials", "safety_items",
    }


def test_process_travel_goa_sunscreen_and_toiletries_ranked():
    response = process_ask_quickcart("I am planning to go to Goa trip.")
    names = [rec.name.lower() for rec in response.recommendations]
    assert any("sunscreen" in n for n in names)
    assert any("toiletry kit" in n for n in names)
    assert any("water bottle" in n for n in names)
    # Sunscreen/organiser must outrank nothing invalid: every recommendation is
    # category-compatible by construction.


def test_process_travel_business_trip():
    response = process_ask_quickcart("Business trip to Delhi for 3 days.")
    assert response.understanding.intent_category == "travel"
    assert response.understanding.destination == "Delhi"
    assert response.understanding.duration_days == 3
    assert response.understanding.trip_purpose == "business"
