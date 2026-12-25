"""Every Korean text on the page has an English version, so a new one can't be forgotten."""
import re

from photo_tidy.server import STATIC

HANGUL = re.compile("[가-힣]")
STYLE, REST = (STATIC / "index.html").read_text().split("</style>")
MARKUP, SCRIPT = REST.split("<script>")


def arguments(js, i):
    """The arguments of a call whose "(" ends at i, and where the call ends."""
    args, start, stack = [], i, [")"]
    while stack:
        c, top = js[i], stack[-1]
        if top in "\"'`":
            if c == "\\":
                i += 1
            elif c == top:
                stack.pop()
            elif top == "`" and js.startswith("${", i):
                stack.append("}")
                i += 1
        elif c == top:
            stack.pop()
        elif c in "\"'`([{":
            stack.append({"(": ")", "[": "]", "{": "}"}.get(c, c))
        elif c == "," and len(stack) == 1:
            args.append(js[start:i].strip())
            start = i + 1
        i += 1
    return args + [js[start:i - 1].strip()], i


def test_script_text_goes_through_L():
    js = re.sub(r"/\*.*?\*/|(?m:(^|\s)//.*$)", "", SCRIPT)
    rest, end = "", 0
    for m in re.finditer(r"\bL\(", js):
        if m.start() >= end:  # not inside another L()
            rest += js[end:m.start()]
            args, end = arguments(js, m.end())
            assert len(args) == 2 and not HANGUL.search(args[1]), args
            assert args[1] != '""' or args[0] == '"장"', args  # a bare number needs no unit in English
    left = [line.strip() for line in (rest + js[end:]).splitlines() if HANGUL.search(line)]
    assert [re.findall("[가-힣]+", line) for line in left] == [["한국어"]], left  # only the language switch names itself


def test_fixed_markup_has_english():
    for tag, text in re.findall(r"(<[^>]+>)([^<]*)", MARKUP):
        assert not HANGUL.search(text) or re.search(r'data-en="[^"가-힣]+"', tag), tag + text
        assert not re.search(r'\stitle="[^"]*[가-힣]', tag) or re.search(r'data-en-title="[^"가-힣]+"', tag), tag


def test_css_text_has_english():
    css = re.sub(r"/\*.*?\*/", "", STYLE, flags=re.S)
    for selector in re.findall(r"^\s*([^{\n]+?)\s*\{[^}]*content:\"[^\"]*[가-힣]", css, re.M):
        assert f"html[lang=en] {selector} {{" in css, selector
