from huyou_ip_studio.generate import (
    _has_lovart_keys,
    _has_openai_key,
    aspect_to_size,
    parse_simple_yaml,
    sniff_ext,
)


def test_parse_simple_yaml_strips_quotes_and_comments():
    cfg = parse_simple_yaml(
        '# comment\nbackend: "lovart"\naccess_key: ak_x  # trailing\nempty:\n'
    )
    assert cfg["backend"] == "lovart"
    assert cfg["access_key"] == "ak_x"


def test_aspect_to_size():
    assert aspect_to_size("4:3") == "1536x1024"
    assert aspect_to_size("3:4") == "1024x1536"
    assert aspect_to_size("1:1") == "1024x1024"
    assert aspect_to_size("nope") == "1024x1024"


def test_sniff_ext():
    assert sniff_ext(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16) == "png"
    assert sniff_ext(b"\xff\xd8" + b"\x00" * 8) == "jpg"
    assert sniff_ext(b"not-an-image") == ""


def test_key_helpers():
    assert _has_lovart_keys({"access_key": "ak", "secret_key": "sk"})
    assert not _has_lovart_keys({"access_key": "ak"})
    assert _has_openai_key({"api_key": "sk-real"})
    assert not _has_openai_key({"api_key": "<在这里填你自己的 key>"})
    assert not _has_openai_key({})
