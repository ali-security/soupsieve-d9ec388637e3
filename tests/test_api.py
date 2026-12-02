"""Test Soup Sieve API."""
import soupsieve as sv
import bs4
from . import util
import copy
import random
import pytest
import pickle


class TestSoupSieve(util.TestCase):
    """Test Soup Sieve."""

    def test_select(self):
        """Test select."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.select('span[id]', soup)]

        self.assertEqual(sorted(['5', 'some-id']), sorted(ids))

    def test_select_order(self):
        """Test select order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.select('[id]', soup.body)]

        self.assertEqual(['1', '2', '3', '4', '5', 'some-id', '6'], ids)

    def test_select_limit(self):
        """Test select limit."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')

        ids = [el.attrs['id'] for el in sv.select('span[id]', soup, limit=1)]

        self.assertEqual(sorted(['5']), sorted(ids))

    def test_select_one(self):
        """Test select one."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        self.assertEqual(
            sv.select('span[id]', soup, limit=1)[0].attrs['id'],
            sv.select_one('span[id]', soup).attrs['id']
        )

    def test_select_one_none(self):
        """Test select one returns none for no match."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        self.assertEqual(None, sv.select_one('h1', soup))

    def test_iselect(self):
        """Test select iterator."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')

        ids = [el.attrs['id'] for el in sv.iselect('span[id]', soup)]

        self.assertEqual(sorted(['5', 'some-id']), sorted(ids))

    def test_iselect_order(self):
        """Test select iterator order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.iselect('[id]', soup)]

        self.assertEqual(['1', '2', '3', '4', '5', 'some-id', '6'], ids)

    def test_match(self):
        """Test matching."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.select('span[id]', soup)
        self.assertTrue(sv.match('span#\\35', nodes[0]))
        self.assertFalse(sv.match('span#\\35', nodes[1]))

    def test_filter_tag(self):
        """Test filter tag."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.filter('pre#\\36', soup.html.body)
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].attrs['id'], '6')

    def test_filter_tag_order(self):
        """Test filter tag order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [tag['id'] for tag in sv.filter('[id]', soup.html.body.p)]
        self.assertEqual(['2', '3'], ids)

    def test_filter_list(self):
        """
        Test filter list.

        Even if a list is created from the content of a tag, as long as the
        content is document nodes, filter will still handle it.  It doesn't have
        to be just tags.
        """

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.filter('pre#\\36', list(soup.html.body.children))
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].attrs['id'], '6')

    def test_closest_match_parent(self):
        """Test match parent closest."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('#div-02', el).attrs['id'] == 'div-02')

    def test_closest_match_complex_parent(self):
        """Test closest match complex parent."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('article > div', el).attrs['id'] == 'div-01')
        self.assertTrue(sv.closest(':not(div)', el).attrs['id'] == 'article')

    def test_closest_match_self(self):
        """Test closest match self."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('div div', el).attrs['id'] == 'div-03')

    def test_closest_must_be_parent(self):
        """Test that closest only matches parents or self."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('div #div-05', el) is None)
        self.assertTrue(sv.closest('a', el) is None)

    def test_escape_hyphen(self):
        """Test escape hyphen cases."""

        self.assertEqual(r'\-', sv.escape('-'))
        self.assertEqual(r'--', sv.escape('--'))

    def test_escape_numbers(self):
        """Test escape hyphen cases."""

        self.assertEqual(r'\33 ', sv.escape('3'))
        self.assertEqual(r'-\33 ', sv.escape('-3'))
        self.assertEqual(r'--3', sv.escape('--3'))

    def test_escape_null(self):
        """Test escape null character."""

        self.assertEqual('\ufffdtest', sv.escape('\x00test'))

    def test_escape_ctrl(self):
        """Test escape control character."""

        self.assertEqual(r'\1 test', sv.escape('\x01test'))

    def test_escape_special(self):
        """Test escape special character."""

        self.assertEqual(r'\{\}\[\]\ \(\)', sv.escape('{}[] ()'))

    def test_escape_wide_unicode(self):
        """Test handling of wide Unicode."""

        self.assertEqual('Emoji\\ \U0001F60D', sv.escape('Emoji \U0001F60D'))

    def test_copy_pickle(self):
        """Test copy and pickle."""

        # Test that we can pickle and unpickle
        # We force a pattern that contains all custom types:
        # `Selector`, `NullSelector`, `SelectorTag`, `SelectorAttribute`,
        # `SelectorNth`, `SelectorLang`, `SelectorList`, `Namespaces`,
        # `SelectorContains`, and `CustomSelectors`.
        p1 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'}
        )
        sp1 = pickle.dumps(p1)
        pp1 = pickle.loads(sp1)
        self.assertTrue(pp1 == p1)

        # Test that we pull the same one from cache
        p2 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'}
        )
        self.assertTrue(p1 is p2)

        # Test that we compile a new one when providing a different flags
        p3 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'},
            flags=0x10
        )
        self.assertTrue(p1 is not p3)
        self.assertTrue(p1 != p3)

        # Test that the copy is equivalent, but not same.
        p4 = copy.copy(p1)
        self.assertTrue(p4 is not p1)
        self.assertTrue(p4 == p1)

        p5 = copy.copy(p3)
        self.assertTrue(p5 is not p3)
        self.assertTrue(p5 == p3)
        self.assertTrue(p5 is not p4)

    def test_pickle_nested(self):
        """Test pickling selectors that contain nested selector objects."""

        # Avoid "no match" pseudo-classes, such as `:focus`, as they reduce the entire compound
        # selector to `ct.SelectorNull`, and none of the nested objects would be pickled.
        markup = """
        <div>
        <p id="id" class="class a" lang="en">some text<span class="b"></span></p>
        <p id="other" class="class" lang="en">some text<span class="b"></span></p>
        </div>
        <h1 id="header"></h1>
        """

        p1 = sv.compile(
            'div > p.class#id[id]:nth-child(1 of .class):lang(en):-soup-contains("text"):has(> span:is(.a, .b)), '
            ':--header',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2'}
        )
        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 is not p1)
        self.assertTrue(pp1 == p1)

        # Deep copies are made in the same way as pickling.
        p2 = copy.deepcopy(p1)
        self.assertTrue(p2 is not p1)
        self.assertTrue(p2 == p1)

        soup = self.soup(markup, 'html.parser')
        ids = ['id', 'header']
        self.assertEqual([el.attrs['id'] for el in p1.select(soup)], ids)
        self.assertEqual([el.attrs['id'] for el in pp1.select(soup)], ids)
        self.assertEqual([el.attrs['id'] for el in p2.select(soup)], ids)

    def test_pickle_null_and_selector(self):
        """Test pickling a selector list that mixes null selectors with real selectors."""

        # `:focus` can never match, so the first selector is `ct.SelectorNull`, while the second is a real selector.
        p1 = sv.compile('p:focus, div')
        self.assertTrue(isinstance(p1.selectors[0], sv.ct.SelectorNull))
        self.assertTrue(isinstance(p1.selectors[1], sv.ct.Selector))

        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 == p1)
        self.assertTrue(isinstance(pp1.selectors[0], sv.ct.SelectorNull))
        self.assertTrue(isinstance(pp1.selectors[1], sv.ct.Selector))
        self.assertTrue(pp1.selectors[1] is not p1.selectors[1])

    def test_pickle_shared(self):
        """Test that objects shared within a selector are still shared after pickling."""

        # The built-in selector list for `:checked` is reused each time it is referenced.
        p1 = sv.compile(':checked:checked')
        first, second = p1.selectors[0].selectors
        self.assertTrue(first is second)

        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 == p1)
        first, second = pp1.selectors[0].selectors
        self.assertTrue(first is second)
        self.assertTrue(first is not p1.selectors[0].selectors[0])

        # A shared object is only stored once, so referencing it twice doesn't add to what is pickled.
        _, (nodes1,) = sv.ct._pickle(p1)
        _, (nodes2,) = sv.ct._pickle(sv.compile(':checked'))
        self.assertEqual(len(nodes1), len(nodes2))

    def test_equal_shared(self):
        """Test equality of distinct selectors that share nested objects."""

        # Different namespaces cause separate compiles, but the built-in selector list for `:checked`
        # is reused by both, so the comparison reaches the same nested object on both sides.
        p1 = sv.compile(':checked').selectors
        p2 = sv.compile(':checked', namespaces={'x': 'y'}).selectors
        self.assertTrue(p1 is not p2)
        self.assertTrue(p1[0].selectors[0] is p2[0].selectors[0])
        self.assertTrue(p1 == p2)
        self.assertFalse(p1 != p2)

    @pytest.mark.skipif(hash(-1) != hash(-2), reason='requires `-1` and `-2` to have the same hash')
    def test_equal_hash_collision(self):
        """Test that selectors with the same hash, but different values, are not equal."""

        # `-1` and `-2` have the same hash in CPython (and PyPy), so these selectors only differ by `a`
        # in `an+b`, which isn't reflected in the hash. Equality must compare the values.
        # This is an implementation detail, so the test is skipped where it doesn't hold.
        p1 = sv.compile(':nth-child(-n+3)').selectors
        p2 = sv.compile(':nth-child(-2n+3)').selectors
        self.assertEqual(p1[0].nth[0].a, -1)
        self.assertEqual(p2[0].nth[0].a, -2)
        self.assertEqual(hash(p1), hash(p2))
        self.assertFalse(p1 == p2)
        self.assertTrue(p1 != p2)

    def test_cache(self):
        """Test cache."""

        sv.purge()
        self.assertEqual(sv.cp._cached_css_compile.cache_info().currsize, 0)
        for _x in range(1000):
            value = f'[value="{random.randint(1, 10000)!s}"]'
            p = sv.compile(value)
            self.assertTrue(p.pattern == value)
            self.assertTrue(sv.cp._cached_css_compile.cache_info().currsize > 0)
        self.assertTrue(sv.cp._cached_css_compile.cache_info().currsize == 500)
        sv.purge()
        self.assertEqual(sv.cp._cached_css_compile.cache_info().currsize, 0)

    def test_recompile(self):
        """If you feed through the same object, it should pass through unless you change parameters."""

        p1 = sv.compile('p[id]')
        p2 = sv.compile(p1)
        self.assertTrue(p1 is p2)

        with pytest.raises(ValueError):
            sv.compile(p1, flags=sv.DEBUG)

        with pytest.raises(ValueError):
            sv.compile(p1, namespaces={"": ""})

        with pytest.raises(ValueError):
            sv.compile(p1, custom={":--header": 'h1, h2, h3, h4, h5, h6'})

    def test_immutable_dict_size(self):
        """Test immutable dictionary."""

        idict = sv.ct.ImmutableDict({'a': 'b', 'c': 'd'})
        self.assertEqual(2, len(idict))


class TestInvalid(util.TestCase):
    """Test invalid."""

    def test_immutable_object(self):
        """Test immutable object."""

        obj = sv.ct.Immutable()

        with self.assertRaises(AttributeError):
            obj.member = 3

    def test_immutable_dict_read_only(self):
        """Test immutable dictionary is read only."""

        idict = sv.ct.ImmutableDict({'a': 'b', 'c': 'd'})
        with self.assertRaises(TypeError):
            idict['a'] = 'f'

    def test_immutable_dict_hashable_value(self):
        """Test immutable dictionary has a hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict([[3, {}]])

    def test_immutable_dict_hashable_key(self):
        """Test immutable dictionary has a hashable key."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict([[{}, 3]])

    def test_immutable_dict_hashable_value_dict(self):
        """Test immutable dictionary has a hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict({3: {}})

    def test_invalid_namespace_type(self):
        """Test invalid namespace type."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces(((3, 3),))

    def test_invalid_namespace_hashable_value(self):
        """Test namespace has hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({'a': {}})

    def test_invalid_namespace_hashable_key(self):
        """Test namespace key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({{}: 'string'})

    def test_invalid_namespace_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({3: 'string'})

    def test_invalid_custom_type(self):
        """Test invalid custom selector type."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors(((3, 3),))

    def test_invalid_custom_hashable_value(self):
        """Test custom selector has hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({'a': {}})

    def test_invalid_custom_hashable_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({{}: 'string'})

    def test_invalid_custom_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({3: 'string'})

    def test_invalid_type_input_match(self):
        """Test bad input into the match API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.match('div', "not a tag", flags=flags)

    def test_invalid_type_input_select(self):
        """Test bad input into the select API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.select('div', "not a tag", flags=flags)

    def test_invalid_type_input_filter(self):
        """Test bad input into the filter API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.filter('div', "not a tag", flags=flags)

    def test_excessive_selectors(self):
        """Test excessive selectors."""

        # Build a 500 KB selector string: "a,a,a,...,a" (250,000 items)
        count = 10000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(selector)

    def test_excessive_custom_selectors(self):
        """Test excessive custom selectors."""

        # Build a 500 KB selector string: "a,a,a,...,a" (250,000 items)
        count = 10000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile('div:--custom', custom={':--custom': selector})

    def test_excessive_custom_and_normal_selectors(self):
        """Test excessive custom and normal selectors."""

        count = 5000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(f':is({selector}):--custom', custom={':--custom': selector})


class TestSyntaxErrorReporting(util.TestCase):
    """Test reporting of syntax errors."""

    def test_syntax_error_has_text_and_position(self):
        """Test that selector syntax errors contain the position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile('input.field[type=42]')
        e = cm.exception
        self.assertEqual(e.context, 'input.field[type=42]\n           ^')
        self.assertEqual(e.line, 1)
        self.assertEqual(e.col, 12)

    def test_syntax_error_with_multiple_lines(self):
        """Test that multiline selector errors have the right position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile(
                'input\n'
                '.field[type=42]')
        e = cm.exception
        self.assertEqual(e.context, '    input\n--> .field[type=42]\n          ^')
        self.assertEqual(e.line, 2)
        self.assertEqual(e.col, 7)

    def test_syntax_error_on_third_line(self):
        """Test that multiline selector errors have the right position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile(
                'input:is(\n'
                '  [name=foo]\n'
                '  [type=42]\n'
                ')\n'
            )
        e = cm.exception
        self.assertEqual(e.line, 3)
        self.assertEqual(e.col, 3)

    def test_simple_syntax_error(self):
        """Test a simple syntax error (no context)."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            raise sv.SelectorSyntaxError('Syntax Message')

        e = cm.exception
        self.assertEqual(e.context, None)
        self.assertEqual(e.line, None)
        self.assertEqual(e.col, None)
        self.assertEqual(str(e), 'Syntax Message')


class TestDeepNesting(util.TestCase):
    """
    Test that deeply nested selectors and documents do not exhaust the Python call stack.

    Nesting deeper than the recursion limit used to raise `RecursionError` while parsing,
    freezing, matching, pickling, comparing, or representing selectors.
    """

    # Deeper than Python's default recursion limit, but within the selector limit.
    DEPTH = 1500

    def nest(self, start, inner, end=')'):
        """Nest `inner` between `start` and `end`, `DEPTH` times."""

        return start * self.DEPTH + inner + end * self.DEPTH

    def html(self, markup):
        """Parse markup with a parser that doesn't recurse on nested elements."""

        return bs4.BeautifulSoup(markup, 'html.parser')

    def test_nested_pseudo_class_compile(self):
        """Test compiling pseudo-classes with selector lists nested deeper than the recursion limit."""

        soup = self.html('<div id="1"><span id="2"></span></div>')
        for start, expected in (
            (':is(', ['2']),
            (':where(', ['2']),
            (':not(', ['2']),
            (':has(', []),
            (':host-context(', []),
            (':nth-child(1 of ', None),
            (':nth-last-child(2n + 1 of ', None)
        ):
            pattern = self.nest(start, 'span')
            selector = sv.compile(pattern)
            self.assertEqual(selector.pattern, pattern)
            if expected is not None:
                self.assertEqual([el.attrs['id'] for el in selector.select(soup)], expected)

    def test_nested_pseudo_class_errors(self):
        """Test that bad deeply nested selectors fail with the documented exceptions."""

        # Unclosed
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':is(' * self.DEPTH + 'span')

        # Empty
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(self.nest(':not(', ''))

        # Nesting is bound by the selector limit
        depth = sv.cp.SELECTOR_LIMIT + 1
        with self.assertRaises(ValueError):
            sv.compile(':is(' * depth + 'span' + ')' * depth)

    def test_nested_pseudo_class_match(self):
        """Test matching pseudo-classes nested deeper than the recursion limit against a deep document."""

        soup = self.html(self.nest('<div>', '<span></span>', '</div>'))
        top = soup.div

        self.assertTrue(sv.match(self.nest('div:has(> ', 'span'), top))
        self.assertFalse(sv.match(self.nest('div:has(> ', 'p'), top))

    def prebuilt(self, name):
        """Build selector lists nested `DEPTH` times without the parser: `:is(:is(...name))`."""

        selectors = sv.ct.SelectorList(
            [sv.ct.Selector(sv.ct.SelectorTag(name, None), (), (), (), (), (), sv.ct.SelectorList(), None, (), (), 0)]
        )
        for _ in range(self.DEPTH):
            selectors = sv.ct.SelectorList(
                [sv.ct.Selector(None, (), (), (), (), (selectors,), sv.ct.SelectorList(), None, (), (), 0)]
            )
        return selectors

    def test_prebuilt_nested_selector_match(self):
        """Test matching deeply nested selector lists that were not created by the parser."""

        selectors = self.prebuilt('span')

        soup = self.html('<div><span></span></div>')
        self.assertTrue(sv.cm.CSSMatch(selectors, soup.span, None, 0).match(soup.span))
        self.assertFalse(sv.cm.CSSMatch(selectors, soup.div, None, 0).match(soup.div))

    def test_prebuilt_nested_selector_equal(self):
        """Test comparing deeply nested selector lists that were not created by the parser."""

        s1 = self.prebuilt('span')
        s2 = self.prebuilt('span')
        s3 = self.prebuilt('div')
        self.assertTrue(s1 is not s2)

        self.assertTrue(s1 == s2)
        self.assertFalse(s1 != s2)
        self.assertFalse(s1 == s3)
        self.assertTrue(s1 != s3)

    def test_prebuilt_nested_selector_pickle(self):
        """Test pickling and copying deeply nested selector lists that were not created by the parser."""

        s1 = self.prebuilt('span')
        data = pickle.dumps(s1)
        ps1 = pickle.loads(data)
        self.assertTrue(ps1 is not s1)
        self.assertTrue(isinstance(ps1, sv.ct.SelectorList))
        self.assertEqual(hash(ps1), hash(s1))

        cs1 = copy.deepcopy(s1)
        self.assertTrue(cs1 is not s1)
        self.assertEqual(hash(cs1), hash(s1))

        soup = self.html('<div><span></span></div>')
        for s in (ps1, cs1):
            self.assertTrue(sv.cm.CSSMatch(s, soup.span, None, 0).match(soup.span))
            self.assertFalse(sv.cm.CSSMatch(s, soup.div, None, 0).match(soup.div))

    def test_prebuilt_nested_selector_repr(self):
        """Test representing deeply nested selector lists that were not created by the parser."""

        text = repr(self.prebuilt('span'))
        self.assertTrue(text.startswith('SelectorList(selectors=(Selector(tag=None, ids=(), classes=(), '))
        self.assertEqual(text.count("SelectorTag(name='span', prefix=None)"), 1)
        self.assertEqual(text.count('SelectorList('), (self.DEPTH + 1) * 2)
        self.assertEqual(str(self.prebuilt('span')), text)

    def test_long_combinator_chain(self):
        """Test compiling and matching chains of combinators longer than the recursion limit."""

        soup = self.html(self.nest('<div>', '', '</div>'))
        divs = soup.find_all('div')
        self.assertEqual(len(divs), self.DEPTH)
        top = divs[0]
        deepest = divs[-1]

        self.assertTrue(sv.match(' > '.join(['div'] * self.DEPTH), deepest))
        self.assertFalse(sv.match(' > '.join(['div'] * (self.DEPTH + 1)), deepest))
        self.assertTrue(sv.match(' '.join(['div'] * self.DEPTH), deepest))
        self.assertTrue(sv.match(':has(> ' + ' > '.join(['div'] * (self.DEPTH - 1)) + ')', top))
        self.assertFalse(sv.match(':has(> ' + ' > '.join(['div'] * self.DEPTH) + ')', top))

        soup = self.html('<div>' + '<p></p>' * self.DEPTH + '</div>')
        last = soup.find_all('p')[-1]
        self.assertTrue(sv.match(' + '.join(['p'] * self.DEPTH), last))
        self.assertFalse(sv.match(' + '.join(['p'] * (self.DEPTH + 1)), last))

    def test_deep_document_direction(self):
        """Test resolving directionality in documents nested deeper than the recursion limit."""

        for text, ltr in (('text', True), ('שלום', False)):
            soup = self.html('<div dir="auto">' + self.nest('<span>', text, '</span>') + '</div>')
            deepest = soup.find_all('span')[-1]

            # Directionality of the root is found from text nested deep inside of it.
            self.assertEqual(sv.match(':dir(ltr)', soup.div), ltr)
            self.assertEqual(sv.match(':dir(rtl)', soup.div), not ltr)

            # Directionality of the deepest element is inherited from the root.
            self.assertEqual(sv.match(':dir(ltr)', deepest), ltr)
            self.assertEqual(sv.match(':dir(rtl)', deepest), not ltr)

    def test_deep_selector_pickle_copy_equal_repr(self):
        """Test pickling, copying, comparing, and representing deeply nested selectors."""

        pattern = self.nest(':is(', 'div > ' * self.DEPTH + 'span')
        p1 = sv.compile(pattern)

        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 is not p1)
        self.assertTrue(pp1 == p1)
        self.assertFalse(pp1 != p1)

        p2 = copy.deepcopy(p1)
        self.assertTrue(p2 is not p1)
        self.assertTrue(p2 == p1)

        p3 = copy.copy(p1)
        self.assertTrue(p3 is not p1)
        self.assertTrue(p3 == p1)

        # Separate compiles of different patterns are not equal.
        p4 = sv.compile(self.nest(':is(', 'div > ' * self.DEPTH + 'p'))
        self.assertTrue(p4 != p1)
        self.assertFalse(p4 == p1)

        # Separate compiles of the same pattern are equal.
        sv.purge()
        p5 = sv.compile(pattern)
        self.assertTrue(p5 is not p1)
        self.assertTrue(p5 == p1)

        text = repr(p1.selectors)
        self.assertTrue(text.startswith('SelectorList(selectors=(Selector(tag=SelectorTag('))
        self.assertEqual(text.count('SelectorList('), repr(pp1.selectors).count('SelectorList('))
        self.assertTrue(text.count('SelectorList(') > self.DEPTH * 2)
        self.assertEqual(str(p1.selectors), text)

        soup = self.html(self.nest('<div>', '<span></span>', '</div>'))
        for p in (p1, pp1, p2, p3):
            self.assertTrue(p.match(soup.span))
            self.assertFalse(p.match(soup.div))

    def test_long_custom_selector_chain(self):
        """Test custom selectors that depend on each other in a chain longer than the recursion limit."""

        soup = self.html('<div id="1"><span id="2"></span></div>')

        custom = {f':--c{i}': f':--c{i + 1}' for i in range(self.DEPTH)}
        custom[f':--c{self.DEPTH}'] = 'span'
        self.assertEqual([el.attrs['id'] for el in sv.compile(':--c0', custom=custom).select(soup)], ['2'])

        # Dependencies can be defined in any order.
        sv.purge()
        reverse = dict(reversed(list(custom.items())))
        self.assertEqual([el.attrs['id'] for el in sv.compile('div, :--c0', custom=reverse).select(soup)], ['1', '2'])

        # A circular dependency is still caught.
        custom[f':--c{self.DEPTH}'] = 'span:--c0'
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':--c0', custom=custom)
