from huyou_ip_studio.config import (
    has_lovart_keys,
    mask_secret,
    parse_simple_yaml,
    render_config_yaml,
)
from huyou_ip_studio.generate import sniff_ext


def test_parse_simple_yaml_strips_quotes_and_comments():
    cfg = parse_simple_yaml(
        '# comment\nbackend: "lovart"\naccess_key: ak_x  # trailing\nempty:\n'
    )
    assert cfg["backend"] == "lovart"
    assert cfg["access_key"] == "ak_x"


def test_sniff_ext():
    assert sniff_ext(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16) == "png"
    assert sniff_ext(b"\xff\xd8" + b"\x00" * 8) == "jpg"
    assert sniff_ext(b"not-an-image") == ""


def test_lovart_key_helpers():
    assert has_lovart_keys({"access_key": "ak", "secret_key": "sk"})
    assert not has_lovart_keys({"access_key": "ak"})
    assert not has_lovart_keys({"access_key": "<你的 Lovart Access Key>", "secret_key": "sk"})
    assert not has_lovart_keys({})


def test_mask_secret_never_echoes_value():
    assert mask_secret("super-secret-value") == "********"
    assert "super-secret-value" not in mask_secret("super-secret-value")


def test_example_render_does_not_require_openai_fields():
    text = render_config_yaml(
        {
            "access_key": "<你的 Lovart Access Key>",
            "secret_key": "<你的 Lovart Secret Key>",
            "model": "generate_image_gpt_image_2_high",
        }
    )
    assert 'backend: "lovart"' in text
    assert "api_key" not in text
    assert "api.openai.com" not in text
    assert "openai-sync" not in text
    assert "lovart_script" not in text
