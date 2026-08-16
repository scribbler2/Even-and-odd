from bs4 import BeautifulSoup

from email_finder.crawler import EMAIL_RE, _extract_title_context, _is_generic


def test_email_regex_finds_addresses():
    text = "Kontakt: marko.markovic@firma.rs ili info@firma.rs za opsta pitanja."
    assert EMAIL_RE.findall(text) == ["marko.markovic@firma.rs", "info@firma.rs"]


def test_is_generic():
    assert _is_generic("info@firma.rs") is True
    assert _is_generic("marko.markovic@firma.rs") is False


def test_extract_title_context_finds_nearby_title():
    html = """
    <div>
      <p>Marko Markovic</p>
      <p>Direktor firme</p>
      <p>marko.markovic@firma.rs</p>
    </div>
    """
    soup = BeautifulSoup(html, "html.parser")
    context = _extract_title_context(soup, "marko.markovic@firma.rs")
    assert "direktor" in context.lower()


def test_extract_title_context_empty_when_no_title_nearby():
    html = "<div><p>Nasumican tekst</p><p>info@firma.rs</p></div>"
    soup = BeautifulSoup(html, "html.parser")
    context = _extract_title_context(soup, "info@firma.rs")
    assert context == ""
