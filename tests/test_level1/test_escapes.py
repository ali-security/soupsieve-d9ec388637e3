"""Test escapes."""
from .. import util


class TestEscapes(util.TestCase):
    """Test escapes."""

    def test_escapes(self):
        """Test escapes."""

        markup = """
        <div>
        <p>Some text <span id="1" class="foo:bar:foobar"> in a paragraph</span>.
        <a id="2" class="bar" href="http://google.com">Link</a>
        </p>
        </div>
        """

        self.assert_selector(
            markup,
            ".foo\\:bar\\3a foobar",
            ["1"],
            flags=util.HTML
        )

    def test_escape_runs(self):
        """Test that runs of escapes are read correctly."""

        markup = """
        <div>
        <p id="1" title="abc">Text</p>
        <p id="2" title="a&#9;&#9;">Text</p>
        <p id="3" lang="en">Text</p>
        <p id="4" lang="de">Text</p>
        </div>
        """

        # Hex escapes consume the whitespace after them
        self.assert_selector(markup, "[\\74 itle=\\61\\62 c]", ["1"], flags=util.HTML)
        # Hex escapes consume at most 6 hex digits
        self.assert_selector(markup, "[title=\\000061bc]", ["1"], flags=util.HTML)
        # Digits are read as hex escapes
        self.assert_selector(markup, "[title=a\\9\\9]", ["2"], flags=util.HTML)
        # Hex escapes with whitespace in a list
        self.assert_selector(markup, ":lang(\\65 n, d\\65 )", ["3", "4"], flags=util.HTML)
        # Escaped newlines in strings
        self.assert_selector(markup, '[title="a\\\nbc"]', ["1"], flags=util.HTML)
        self.assert_selector(markup, '[title="a\\\r\nbc"]', ["1"], flags=util.HTML)
