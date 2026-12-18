"""Tests for image field handling in QuickCommerceAPI integration."""

from app.integrations.quickcommerce import _parse_api_response


def test_parse_api_response_with_images_list():
    """Test parsing when provider returns images as a list of URLs."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": ["https://cdn.example.com/image1.jpg", "https://cdn.example.com/image2.jpg"],
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "blinkit")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/image1.jpg"


def test_parse_api_response_with_images_list_of_objects():
    """Test parsing when provider returns images as list of objects with url field."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": [{"url": "https://cdn.example.com/image1.jpg"}, {"url": "https://cdn.example.com/image2.jpg"}],
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "zepto")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/image1.jpg"


def test_parse_api_response_with_images_string():
    """Test parsing when provider returns images as a single string URL."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": "https://cdn.example.com/image.jpg",
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "instamart")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/image.jpg"


def test_parse_api_response_with_images_dict():
    """Test parsing when provider returns images as a dict with url field."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": {"url": "https://cdn.example.com/image.jpg"},
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "blinkit")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/image.jpg"


def test_parse_api_response_with_image_url_field():
    """Test fallback to image_url field when images not present."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "image_url": "https://cdn.example.com/fallback.jpg",
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "zepto")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/fallback.jpg"


def test_parse_api_response_with_imageUrl_field():
    """Test fallback to imageUrl field (camelCase)."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "imageUrl": "https://cdn.example.com/camelcase.jpg",
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "instamart")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/camelcase.jpg"


def test_parse_api_response_with_thumbnail_field():
    """Test fallback to thumbnail field."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "thumbnail": "https://cdn.example.com/thumb.jpg",
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "blinkit")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/thumb.jpg"


def test_parse_api_response_with_no_image():
    """Test handling when no image field is present."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "zepto")
    assert len(results) == 1
    assert results[0]["image"] == ""


def test_parse_api_response_with_null_image():
    """Test handling when image field is null."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": None,
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "instamart")
    assert len(results) == 1
    assert results[0]["image"] == ""


def test_parse_api_response_with_empty_images_list():
    """Test handling when images list is empty."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": [],
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "blinkit")
    assert len(results) == 1
    assert results[0]["image"] == ""


def test_parse_api_response_with_invalid_image_url():
    """Test handling when image is not a valid URL (relative path)."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": ["/relative/path/image.jpg"],
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "zepto")
    assert len(results) == 1
    # Should still extract the relative URL (backend doesn't modify it)
    assert results[0]["image"] == "/relative/path/image.jpg"


def test_parse_api_response_priority_order():
    """Test that images field takes priority over fallback fields."""
    data = {
        "products": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": ["https://cdn.example.com/primary.jpg"],
                "image_url": "https://cdn.example.com/fallback.jpg",
                "imageUrl": "https://cdn.example.com/camelcase.jpg",
                "thumbnail": "https://cdn.example.com/thumb.jpg",
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "instamart")
    assert len(results) == 1
    # Primary images field should be used
    assert results[0]["image"] == "https://cdn.example.com/primary.jpg"


def test_parse_api_response_nested_data_structure():
    """Test parsing with nested data.products structure."""
    data = {
        "data": {
            "products": [
                {
                    "id": "123",
                    "name": "Test Product",
                    "brand": "Test Brand",
                    "price": 100,
                    "images": ["https://cdn.example.com/nested.jpg"],
                    "quantity": "500g",
                }
            ]
        }
    }
    results = _parse_api_response(data, "blinkit")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/nested.jpg"


def test_parse_api_response_with_results_key():
    """Test parsing with 'results' key."""
    data = {
        "results": [
            {
                "id": "123",
                "name": "Test Product",
                "brand": "Test Brand",
                "price": 100,
                "images": ["https://cdn.example.com/results.jpg"],
                "quantity": "500g",
            }
        ]
    }
    results = _parse_api_response(data, "zepto")
    assert len(results) == 1
    assert results[0]["image"] == "https://cdn.example.com/results.jpg"