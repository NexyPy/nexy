"""Tests for the JSX transform."""

from __future__ import annotations

import pytest
from kuma import TransformError, transform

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
    ("x = <this.View />", "x = this.View()"),
    ('x = <this.View title="hi" />', "x = this.View(title='hi',)"),
    ("x = <obj.method />", "x = obj.method()"),
    ("x = <obj.method count={n} />", "x = obj.method(count=(n),)"),
    ("x = <(Cond) />", "x = (Cond)()"),
    ("x = <(cond ? A : B) />", "x = ((A if cond else B))()"),
    ('x = <View title={a ? "hi" : "ho"} />', 'x = View(title=(("hi" if a else "ho")),)'),
    ("x = <View>{a ? b : c}</View>", "x = View(children=[((b if a else c)),])"),
    ("x = <View>{cond ? A : B}</View>", "x = View(children=[((A if cond else B)),])"),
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


def test_lowercase_identifier_tag_is_transformed() -> None:
    # Component names follow Python identifier rules.
    assert transform("x = <view />") == "x = view()"
    assert transform("x = <button />") == "x = button()"


def test_invalid_python_tag_names_are_not_transformed() -> None:
    assert transform("x = <my-component />") == "x = <my-component />"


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
    with pytest.raises(TransformError):
        transform(source, "example.py")


def test_non_python_names_are_not_supported() -> None:
    # Noms non-Python (namespace/hyphen) ne sont pas transformés.
    assert transform("x = <ns:View />") == "x = <ns:View />"
    # Les attributs non-identifiants Python restent supportés via **{...}
    assert transform('x = <View aria-label="close" />') == "x = View(**{'aria-label': 'close'},)"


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
    with pytest.raises(TransformError, match=r"example\.py:1:\d+"):
        transform("x = <View>", "example.py")


def test_self_closing_element_before_statement_block() -> None:
    source = "x = <Page><Header />{if cond:\n    <A />\n}</Page>"
    result = transform(source)
    assert result == (
        "_kuma_children_0 = []\n"
        "_kuma_children_0.append(Header())\n"
        "if cond:\n"
        "    _kuma_children_0.append(A())\n"
        "x = Page(children=_kuma_children_0)"
    )
    compile(result, "<test>", "exec")


def test_python_keyword_attribute_uses_mapping() -> None:
    result = transform("x = <View class={styles} disabled />")
    assert result == "x = View(**{'class': (styles)},disabled=True,)"
    compile(result, "<test>", "exec")


def test_statement_block_after_child_with_expression() -> None:
    source = "x = <View><A value={n} />{if cond:\n    <B />\n}</View>"
    result = transform(source)
    assert result == (
        "_kuma_children_0 = []\n"
        "_kuma_children_0.append(A(value=(n),))\n"
        "if cond:\n"
        "    _kuma_children_0.append(B())\n"
        "x = View(children=_kuma_children_0)"
    )
    compile(result, "<test>", "exec")


def test_statement_block_child_with_own_text_children() -> None:
    source = "x = <Page><A />{if cond:\n    <View>Visible</View>\n}</Page>"
    result = transform(source)
    assert result == (
        "_kuma_children_0 = []\n"
        "_kuma_children_0.append(A())\n"
        "if cond:\n"
        "    _kuma_children_0.append(View(children=['Visible',]))\n"
        "x = Page(children=_kuma_children_0)"
    )
    compile(result, "<test>", "exec")


def test_try_except_statement_block_hoists() -> None:
    source = "x = <View>{try:\n    <A />\nexcept ValueError:\n    <B />\n}</View>"
    namespace: dict[str, object] = {
        "View": lambda **p: ("View", p),
        "A": lambda **_p: "a",
        "B": lambda **_p: "b",
    }
    exec(transform(source), namespace)
    assert namespace["x"] == ("View", {"children": ["a"]})


def test_hoisted_children_keep_indentation_with_nested_hoist() -> None:
    source = (
        "def App(cond, items):\n"
        "    return <View>\n"
        "        <Header />\n"
        "        {if cond:\n"
        "            <View>{for item in items:\n"
        "                <Cell v={item} />\n"
        "            }</View>\n"
        "        }\n"
        "    </View>\n"
    )
    namespace: dict[str, object] = {
        "View": lambda **props: ("View", props),
        "Header": lambda **_props: "header",
        "Cell": lambda **props: ("Cell", props),
    }
    exec(transform(source), namespace)
    assert namespace["App"](True, [1]) == (
        "View",
        {"children": ["header", ("View", {"children": [("Cell", {"v": 1})]})]},
    )


def test_nested_hoisted_element_inside_statement_block() -> None:
    source = (
        "def App(cond, items):\n"
        "    return <View>\n"
        "        {if cond:\n"
        "            <View>{for item in items:\n"
        "                <View>{item}</View>\n"
        "            }</View>\n"
        "        }\n"
        "    </View>\n"
    )
    namespace: dict[str, object] = {"View": lambda **props: ("View", props)}
    exec(transform(source), namespace)
    assert namespace["App"](True, [1, 2]) == (
        "View",
        {
            "children": [
                ("View", {"children": [("View", {"children": [1]}), ("View", {"children": [2]})]})
            ]
        },
    )


def test_triple_nested_for_loops() -> None:
    source = (
        "def App(xs, ys, zs):\n"
        "    return <View>\n"
        "        {for a in xs:\n"
        "            for b in ys:\n"
        "                for c in zs:\n"
        "                    <Cell a={a} b={b} c={c} />\n"
        "        }\n"
        "    </View>\n"
    )
    namespace: dict[str, object] = {
        "View": lambda **props: ("View", props),
        "Cell": lambda **props: ("Cell", props),
    }
    exec(transform(source), namespace)
    result = namespace["App"]([1], [2], [3])
    assert result == ("View", {"children": [("Cell", {"a": 1, "b": 2, "c": 3})]})


def test_triple_nested_if_blocks() -> None:
    source = (
        "def App(a, b, c):\n"
        "    return <View>\n"
        "        {if a:\n"
        "            if b:\n"
        "                if c:\n"
        "                    <Hit />\n"
        "        }\n"
        "    </View>\n"
    )
    namespace: dict[str, object] = {
        "View": lambda **props: ("View", props),
        "Hit": lambda **_props: "hit",
    }
    exec(transform(source), namespace)
    assert namespace["App"](True, True, True) == ("View", {"children": ["hit"]})
    assert namespace["App"](True, True, False) == ("View", {"children": []})


def test_mixed_control_flow_blocks() -> None:
    source = (
        "def App(items, flag):\n"
        "    return <View>\n"
        "        {for item in items:\n"
        "            if flag:\n"
        "                <On value={item} />\n"
        "            elif item > 2:\n"
        "                <High value={item} />\n"
        "            else:\n"
        "                <Low value={item} />\n"
        "        }\n"
        "        {while flag:\n"
        "            flag = False\n"
        "            <Done />\n"
        "        }\n"
        "        {with context() as ctx:\n"
        "            <Ctx value={ctx} />\n"
        "        }\n"
        "    </View>\n"
    )
    namespace: dict[str, object] = {
        "View": lambda **props: ("View", props),
        "On": lambda **props: ("On", props),
        "High": lambda **props: ("High", props),
        "Low": lambda **props: ("Low", props),
        "Done": lambda **_props: "done",
        "Ctx": lambda **props: ("Ctx", props),
        "context": lambda: _NullContext(),
    }
    exec(transform(source), namespace)
    children = namespace["App"]([1, 3], True)[1]["children"]
    assert children == [
        ("On", {"value": 1}),
        ("On", {"value": 3}),
        "done",
        ("Ctx", {"value": "ctx"}),
    ]


class _NullContext:
    def __enter__(self) -> str:
        return "ctx"

    def __exit__(self, *_args: object) -> None:
        return None
