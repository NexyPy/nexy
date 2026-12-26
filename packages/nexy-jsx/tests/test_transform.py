"""Tests for the JSX transform."""

from __future__ import annotations

import pytest
from nexy_jsx import JSXSyntaxError, transform

SINGLE_LINE_CASES = [
    ("x = <View />", "x = View()"),
    (
        'x = <View title="hi" count={n + 1} disabled />',
        "x = View(title='hi',count=(n + 1),disabled=True,)",
    ),
    ("x = <Text>Hello</Text>", "x = Text(children=['Hello',])"),
    ("x = <Text>Hello {name}</Text>", "x = Text(children=['Hello ',(name),])"),
    ("x = <><A /><B /></>", "x = [A(),B(),]"),
    ('s = "<View />"', 's = "<View />"'),
    ("# <View />", "# <View />"),
    ("x = a < b", "x = a < b"),
    ("x = a < B", "x = a < B"),
    ("x = (a) < B", "x = (a) < B"),
    ("x = <View {**props} />", "x = View(**(props),)"),
    (
        'x = <View aria-label="close" />',
        "x = View(**{'aria-label': 'close'},)",
    ),
    ("x = <ns:View />", "x = ns_View()"),
    ('x = <ns:View title="hi" />', "x = ns_View(title='hi',)"),
    ('x = <View xlink:href="url" />', "x = View(xlink_href='url',)"),
    ("x = <this.View />", "x = this.View()"),
    ('x = <this.View title="hi" />', "x = this.View(title='hi',)"),
    ("x = <obj.method />", "x = obj.method()"),
    ("x = <obj.method count={n} />", "x = obj.method(count=(n),)"),
    ("x = <(Cond) />", "x = (Cond)()"),
    ("x = <(cond ? A : B) />", "x = ((A if cond else B))()"),
    ('x = <View title={a ? "hi" : "ho"} />', 'x = View(title=(("hi" if a else "ho")),)'),
    ("x = <View>{a ? b : c}</View>", "x = View(children=[((b if a else c)),])"),
    ("x = <View>{cond ? A : B}</View>", "x = View(children=[((A if cond else B)),])"),
    ("x = <(cond ? (x ? y : z) : w) />", "x = (((y if x else z) if cond else w))()"),
    (
        "x = <View>{cond and <Text>hi</Text>}</View>",
        "x = View(children=[(cond and Text(children=['hi',])),])",
    ),
    ('d = {"a": <View />}', 'd = {"a": View()}'),
    ("x = <Text>it's fine</Text>", 'x = Text(children=["it\'s fine",])'),
    ("x = <Text>a &amp; b</Text>", "x = Text(children=['a & b',])"),
    ('x = <View title="a &amp; b" />', "x = View(title='a & b',)"),
    ("x = <Text>  spaced  </Text>", "x = Text(children=['  spaced  ',])"),
    ("x = <Text>\ta\t</Text>", "x = Text(children=[' a ',])"),
    ("x = <Text>{a}{b}</Text>", "x = Text(children=[(a),(b),])"),
    ("def f():\n    return <View />", "def f():\n    return View()"),
]


@pytest.mark.parametrize(("source", "expected"), SINGLE_LINE_CASES)
def test_transform(source: str, expected: str) -> None:
    result = transform(source)
    assert result == expected
    compile(result, "<test>", "exec")


MULTILINE_SOURCE = """\
def App():
    return <View>
        <Text>Hi</Text>
    </View>
"""

MULTILINE_EXPECTED = """\
def App():
    return View(children=[
        Text(children=['Hi',]),
    ])
"""


def test_multiline_keeps_line_numbers() -> None:
    result = transform(MULTILINE_SOURCE)
    assert result == MULTILINE_EXPECTED
    assert result.count("\n") == MULTILINE_SOURCE.count("\n")
    compile(result, "<test>", "exec")


def test_multiline_text_is_cleaned() -> None:
    source = "x = <Text>\n  Hello\n  World\n</Text>"
    result = transform(source)
    assert "Hello World" in result
    assert result.count("\n") == source.count("\n")
    compile(result, "<test>", "exec")


def test_lowercase_tag_is_not_transformed() -> None:
    assert transform("x = <view />") == "x = <view />"


@pytest.mark.parametrize(
    "source",
    [
        "x = <View>",
        "x = <View></Text>",
        "x = <>",
        "x = <View title={unclosed />",
        "x = <View title=unquoted />",
    ],
)
def test_errors(source: str) -> None:
    with pytest.raises(JSXSyntaxError):
        transform(source, "example.py")


def test_namespace_local_part_must_be_capitalized() -> None:
    with pytest.raises(JSXSyntaxError, match=r"example\.py:1:\d+"):
        transform("x = <ns:view />", "example.py")


def test_namespace_round_trip() -> None:
    source = "x = <ns:View><ns:Text>Hi</ns:Text></ns:View>"
    expected = "x = ns_View(children=[ns_Text(children=['Hi',]),])"
    result = transform(source)
    assert result == expected
    compile(result, "<test>", "exec")


def test_dynamic_expression_with_children() -> None:
    source = "x = <(Cond)>Hello</>"
    expected = "x = (Cond)(children=['Hello',])"
    result = transform(source)
    assert result == expected
    compile(result, "<test>", "exec")


def test_member_access_nested() -> None:
    source = "x = <this.props.component />"
    expected = "x = this.props.component()"
    result = transform(source)
    assert result == expected
    compile(result, "<test>", "exec")


def test_error_reports_location() -> None:
    with pytest.raises(JSXSyntaxError, match=r"example\.py:1:\d+"):
        transform("x = <View>", "example.py")
