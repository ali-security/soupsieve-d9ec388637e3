"""Test performance cases."""
import unittest
import sys
import signal
import time
import soupsieve as sv
from bs4 import BeautifulSoup
from soupsieve.util import SelectorSyntaxError


class Timeout(Exception):
    """Timeout exception."""


@unittest.skipUnless(not sys.platform.startswith('win'), "Unix/Linux test")
class TestPerformance(unittest.TestCase):
    """Test performance."""

    def assert_performance(self, selector, custom=None):
        """Test performance of of specific cases."""

        LIMIT = 5.0

        signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(Timeout()))
        signal.setitimer(signal.ITIMER_REAL, LIMIT)
        dt = None
        t = 0
        try:
            t = time.perf_counter()
            sv.compile(selector, custom=custom)
            dt = time.perf_counter() - t
        except SelectorSyntaxError:
            dt = time.perf_counter() - t
        except Timeout:
            pass
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)

        hung = dt is None
        success = not hung and dt < 1.0

        if not success:
            print('Selector:', selector)
            print(f"{'> %.0f s (HANG)' % LIMIT if hung else '%.3f s' % dt}")

        self.assertTrue(success)

    def assert_select_performance(self, selector, markup, expected):
        """Test performance of matching specific cases."""

        LIMIT = 5.0

        soup = BeautifulSoup(markup, 'html.parser')

        signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(Timeout()))
        signal.setitimer(signal.ITIMER_REAL, LIMIT)
        dt = None
        count = None
        t = 0
        try:
            t = time.perf_counter()
            count = len(sv.select(selector, soup))
            dt = time.perf_counter() - t
        except Timeout:
            pass
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)

        hung = dt is None
        success = not hung and dt < 2.0

        if not success:
            print('Selector:', selector)
            print(f"{'> %.0f s (HANG)' % LIMIT if hung else '%.3f s' % dt}")

        self.assertTrue(success)
        self.assertEqual(count, expected)

    def test_performance_has_general_sibling_no_match(self):
        """Test performance of a general sibling combinator in `:has()` with no sibling to find."""

        for n in (2000, 4000, 8000):
            self.assert_select_performance("div:has(a ~ b)", "<div>" + "<a></a>" * n + "</div>", 0)

    def test_performance_has_general_sibling_far(self):
        """Test performance of a general sibling combinator in `:has()` with the sibling at the far end."""

        for n in (2000, 4000, 8000):
            self.assert_select_performance("a:has(~ b)", "<div>" + "<a></a>" * n + "<b></b></div>", n)

    def test_performance_has_general_sibling_middle(self):
        """Test performance of a general sibling combinator in `:has()` with the sibling in the middle."""

        for n in (2000, 4000, 8000):
            markup = "<div>" + "<a></a> " * n + "<b></b> " + "<a></a> " * n + "</div>"
            self.assert_select_performance("a:has(~ b)", markup, n)

    def test_performance_general_sibling_no_match(self):
        """Test performance of a general sibling combinator with no sibling to find."""

        for n in (2000, 4000, 8000):
            self.assert_select_performance("b ~ a", "<div>" + "<a></a>" * n + "</div>", 0)

    def test_performance_general_sibling_far(self):
        """Test performance of a general sibling combinator with the sibling at the far end."""

        for n in (2000, 4000, 8000):
            self.assert_select_performance("b ~ a", "<div><b></b>" + "<a></a>" * n + "</div>", n)

    def test_performance_general_sibling_middle(self):
        """Test performance of a general sibling combinator with the sibling in the middle."""

        for n in (2000, 4000, 8000):
            markup = "<div>" + "<a></a> " * n + "<b></b> " + "<a></a> " * n + "</div>"
            self.assert_select_performance("b ~ a", markup, n)

    def test_performance_caase(self):
        """Test performance cases."""

        for n in (1000, 2000, 4000, 8000):
            self.assert_performance("[a=" + "a" * n)

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" * n + "!")

        self.assert_performance("[a=" + "a" * 12000)

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" + " " * n + "b")

        self.assert_performance("a" + " " * 20000 + "b")

    def test_performance_comments(self):
        """Test performance of runs of comments."""

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" + "/**/" * n + "b")

        self.assert_performance("a" + "/**/" * 20000 + "b")

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" + " /**/" * n + " b")

    def test_performance_unterminated_comments(self):
        """Test performance of runs of unterminated comments."""

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" + "/* " * n)

        for n in (2000, 4000, 8000, 16000):
            self.assert_performance("a" + " /*" * n + "b")

    def test_performance_digit_escapes(self):
        """Test performance of runs of `\\9` escapes, which can be read as a hex escape or an escaped digit."""

        for n in (26, 2000, 8000):
            self.assert_performance("[a" + "\\9" * n + "=x]")
            self.assert_performance("[a" + "\\9" * n + "]")
            self.assert_performance("a" + "\\9" * n + " b")
            self.assert_performance(":a" + "\\9" * n + "!")
            self.assert_performance(":lang(a" + "\\9" * n)

    def test_performance_hex_escapes(self):
        """Test performance of runs of hex escapes, which can take fewer hex digits than they have."""

        for n in (20, 2000, 8000):
            self.assert_performance("[a=" + "\\0000aa" * n)
            self.assert_performance("\\0000aa" * n + "!")
            self.assert_performance(":" + "\\0000aa" * n + "!")

    def test_performance_hex_escapes_whitespace(self):
        """Test performance of runs of hex escapes, which can leave the whitespace after them unconsumed."""

        for n in (26, 2000, 8000):
            self.assert_performance(":lang(" + "\\a ," * n + "a")
            self.assert_performance(":-soup-contains(" + "\\a ," * n + "a")

    def test_performance_string_escaped_newlines(self):
        """Test performance of runs of escaped newlines in unterminated strings."""

        for n in (26, 2000, 8000):
            self.assert_performance('[a="' + "\\\f" * n)
            self.assert_performance("[a='" + "\\\r" * n)
            self.assert_performance(':lang("' + "\\\f" * n)

    def test_performance_custom_escapes(self):
        """Test performance of a custom selector name with a run of `\\9` escapes."""

        for n in (26, 2000, 8000):
            self.assert_performance("a", custom={":--a" + "\\9" * n + "!": "b"})
