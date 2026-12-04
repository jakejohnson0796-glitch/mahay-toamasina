def test_wikimedia_photo_origin_is_allowed_only_for_images():
    from app.security_headers import _construire_csp

    csp = _construire_csp("nonce-wikimedia-photo")
    image_policy = csp.split("img-src ", 1)[1].split(";", 1)[0]
    script_policy = csp.split("script-src ", 1)[1].split(";", 1)[0]
    connection_policy = csp.split("connect-src ", 1)[1].split(";", 1)[0]

    assert "https://thumb.wikimedia.org" in image_policy
    assert "https://thumb.wikimedia.org" not in script_policy
    assert "https://thumb.wikimedia.org" not in connection_policy
