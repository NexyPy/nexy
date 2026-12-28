"""Transform JSX embedded in Python source into plain Python.

The transform is syntax-directed: it scans Python source and, when it finds
``<`` in expression position followed by a capitalized tag name (or a
fragment ``<>``), it parses the JSX element and rewrites it as calls::

    <View className="screen">
        <Text>Hello {name}</Text>
    </View>

becomes::

    View(className="screen", children=[
        Text(children=["Hello ", name]),
    ])

Tags are rewritten in place, so line numbers are preserved and tracebacks
point at the original file. Text inside f-strings and string literals is left
untouched.
"""

from __future__ import annotations

import html
import re

__all__ = ["TransformError", "transform"]


class TransformError(SyntaxError):
    """Raised when a JSX element cannot be parsed."""


_TAG_NAME_RE = re.compile(
    r"[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*)*"
    r"(?::[A-Za-z_][A-Za-z0-9_-]*)*"
)

_EXPRESSION_START = frozenset(
    {
        "(",
        "[",
        "{",
        ",",
        ":",
        "=",
        "return",
        "lambda",
        "and",
        "or",
        "not",
        "if",
        "else",
        "in",
        "is",
        "yield",
        "await",
        "assert",
        "raise",
        "for",
        "->",
        "?",
    }
)

# Mots-clés qui commencent une instruction Python (bloc avec indentation)
_STATEMENT_KEYWORDS = frozenset(
    {
        "if",
        "for",
        "while",
        "try",
        "with",
        "match",
        "class",
        "def",
        "elif",
        "else",
    }
)


def transform(source: str, filename: str = "<unknown>") -> str:
    """Rewrite every JSX element in *source* as Python calls."""
    return _Transformer(source, filename).run()


def _clean_text(text: str) -> str:
    """Apply the JSX whitespace rules.

    Ported from Babel's ``cleanJSXElementLiteralChild``: tabs become spaces,
    whitespace touching a newline is trimmed, non-empty lines are joined with
    a single space.
    """
    lines = re.split(r"\r\n|\n|\r", text)

    last_non_empty_line = 0
    for index, line in enumerate(lines):
        if line.strip(" \t"):
            last_non_empty_line = index

    parts: list[str] = []
    for index, line in enumerate(lines):
        is_first_line = index == 0
        is_last_line = index == len(lines) - 1
        is_last_non_empty_line = index == last_non_empty_line

        trimmed = line.replace("\t", " ")
        if not is_first_line:
            trimmed = trimmed.lstrip(" ")
        if not is_last_line:
            trimmed = trimmed.rstrip(" ")

        if trimmed:
            if not is_last_non_empty_line:
                trimmed += " "
            parts.append(trimmed)

    return "".join(parts)


class _Transformer:
    """Character-level scanner that rewrites JSX in place."""

    def __init__(self, source: str, filename: str) -> None:
        self.source = source
        self.filename = filename
        self.i = 0
        self.out: list[str] = []
        self.last = ""
        self._child_list_name: str | None = None
        self._attributes_was_self_closing: bool = False

    # -- entry point ------------------------------------------------------

    def run(self) -> str:
        self._python(stop_at_brace=False)
        return "".join(self.out)

    # -- low-level helpers -------------------------------------------------

    def _peek(self, offset: int = 0) -> str:
        index = self.i + offset
        return self.source[index] if index < len(self.source) else ""

    def _startswith(self, text: str) -> bool:
        return self.source.startswith(text, self.i)

    def _emit(self, text: str) -> None:
        self.out.append(text)

    def _advance(self, count: int = 1) -> None:
        self.i += count

    def _error(self, message: str) -> TransformError:
        line = self.source.count("\n", 0, self.i) + 1
        column = self.i - self.source.rfind("\n", 0, self.i)
        return TransformError(f"{self.filename}:{line}:{column}: {message}")

    def _skip_space(self) -> None:
        while self.i < len(self.source) and self.source[self.i] in " \t\r\n":
            self._advance()

    def _expect(self, text: str) -> None:
        if not self._startswith(text):
            raise self._error(f"expected {text!r}")
        self._advance(len(text))

    # -- Python scanning ---------------------------------------------------

    def _python(self, *, stop_at_brace: bool) -> None:
        depth = 0
        while self.i < len(self.source):
            ch = self.source[self.i]

            if stop_at_brace and ch == "}" and depth == 0:
                return

            if ch == "#":
                end = self.source.find("\n", self.i)
                end = len(self.source) if end == -1 else end
                self._emit(self.source[self.i : end])
                self._advance(end - self.i)
                continue

            if ch in "'\"":
                self._string()
                self.last = "str"
                continue

            if ch == "<" and self._is_jsx_start():
                self._element()
                continue

            if ch == "{":
                depth += 1
                self._emit(ch)
                self._advance()
                self.last = "{"
                continue

            if ch == "}":
                depth -= 1
                self._emit(ch)
                self._advance()
                self.last = "}"
                continue

            if ch.isalpha() or ch == "_":
                start = self.i
                while self.i < len(self.source) and (
                    self.source[self.i].isalnum() or self.source[self.i] == "_"
                ):
                    self._advance()
                word = self.source[start : self.i]
                self._emit(word)
                self.last = word
                continue

            if ch.isdigit():
                start = self.i
                while self.i < len(self.source) and (
                    self.source[self.i].isalnum() or self.source[self.i] in "._"
                ):
                    self._advance()
                self._emit(self.source[start : self.i])
                self.last = "number"
                continue

            self._emit(ch)
            if not ch.isspace():
                self.last = ch
            self._advance()

    def _string(self) -> None:
        quote = self.source[self.i]
        triple = self._startswith(quote * 3)
        terminator = quote * 3 if triple else quote
        self._emit(terminator)
        self._advance(len(terminator))
        while self.i < len(self.source):
            if self.source[self.i] == "\\":
                self._emit(self.source[self.i : self.i + 2])
                self._advance(2)
                continue
            if self._startswith(terminator):
                self._emit(terminator)
                self._advance(len(terminator))
                return
            self._emit(self.source[self.i])
            self._advance()

    def _read_paren_expr(self) -> str:
        """Lit une expression entre parenthèses et la retourne en chaîne.

        Gère la profondeur des parenthèses imbriquées, les chaînes de
        caractères et les commentaires.
        """
        buf: list[str] = []
        depth = 0
        while self.i < len(self.source):
            ch = self.source[self.i]

            if ch == "#":
                end = self.source.find("\n", self.i)
                end = len(self.source) if end == -1 else end
                buf.append(self.source[self.i : end])
                self._advance(end - self.i)
                continue

            if ch in "'\"":
                quote = ch
                buf.append(ch)
                self._advance()
                while self.i < len(self.source):
                    c2 = self.source[self.i]
                    buf.append(c2)
                    self._advance()
                    if c2 == "\\":
                        if self.i < len(self.source):
                            buf.append(self.source[self.i])
                            self._advance()
                        continue
                    if c2 == quote:
                        break
                continue

            if ch == "(":
                depth += 1
                buf.append(ch)
                self._advance()
                continue

            if ch == ")":
                if depth == 0:
                    return "".join(buf)
                depth -= 1
                buf.append(ch)
                self._advance()
                continue

            buf.append(ch)
            self._advance()

        return "".join(buf)

    def _convert_ternary(self, expr: str) -> str:
        """Convertit un ternaire C-style ``cond ? A : B`` en Python ``A if cond else B``.

        Gère les ternaires imbriqués et respecte les parenthèses, crochets,
        accolades et chaînes de caractères.
        """
        expr = expr.strip()
        # Enlever les parenthèses qui entourent toute l'expression
        while True:
            if not (expr.startswith("(") and expr.endswith(")")):
                break
            depth = 0
            ok = True
            for j, c in enumerate(expr):
                if c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0 and j != len(expr) - 1:
                        ok = False
                        break
            if ok and depth == 0:
                expr = expr[1:-1].strip()
            else:
                break

        depth = 0
        i = 0
        while i < len(expr):
            ch = expr[i]

            # Sauter les chaînes de caractères
            if ch in "'\"":
                j = i + 1
                while j < len(expr):
                    if expr[j] == "\\":
                        j += 2
                        continue
                    if expr[j] == ch:
                        break
                    j += 1
                i = j + 1
                continue

            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
            elif ch == "?" and depth == 0:
                # Trouver le ':' correspondant à ce '?'
                q_depth = 1
                colon_depth = 0
                j = i + 1
                colon_pos = -1
                while j < len(expr):
                    c2 = expr[j]
                    if c2 in "'\"":
                        k = j + 1
                        while k < len(expr):
                            if expr[k] == "\\":
                                k += 2
                                continue
                            if expr[k] == c2:
                                break
                            k += 1
                        j = k + 1
                        continue
                    if c2 in "([{":
                        colon_depth += 1
                    elif c2 in ")]}":
                        colon_depth -= 1
                    elif c2 == "?" and colon_depth == 0:
                        q_depth += 1
                    elif c2 == ":" and colon_depth == 0:
                        q_depth -= 1
                        if q_depth == 0:
                            colon_pos = j
                            break
                    j += 1

                if colon_pos == -1:
                    return expr

                cond = expr[:i]
                true_branch = expr[i + 1 : colon_pos]
                false_branch = expr[colon_pos + 1 :]
                return (
                    f"({self._convert_ternary(true_branch)}"
                    f" if {self._convert_ternary(cond)}"
                    f" else {self._convert_ternary(false_branch)})"
                )
            i += 1

        return expr

    def _scan_for_statements(self) -> bool:
        """Scanne le contenu à partir de la position actuelle pour détecter
        une instruction Python (if, for, elif, else, ...) dans des accolades {}.
        Ne modifie pas durablement le curseur.
        """
        saved_i = self.i
        depth = 0
        while self.i < len(self.source):
            ch = self.source[self.i]

            if ch == "#":
                end = self.source.find("\n", self.i)
                end = len(self.source) if end == -1 else end
                self._advance(end - self.i)
                continue

            if ch in "'\"":
                quote = ch
                self._advance()
                while self.i < len(self.source):
                    c2 = self.source[self.i]
                    self._advance()
                    if c2 == "\\":
                        if self.i < len(self.source):
                            self._advance()
                        continue
                    if c2 == quote:
                        break
                continue

            if ch == "{":
                depth += 1
                if depth == 1:
                    # Lire le contenu de cette accolade pour vérifier le mot-clé
                    brace_start = self.i + 1
                    brace_depth = 1
                    j = self.i + 1
                    while j < len(self.source):
                        c2 = self.source[j]
                        if c2 == "{":
                            brace_depth += 1
                        elif c2 == "}":
                            brace_depth -= 1
                            if brace_depth == 0:
                                break
                        j += 1
                    brace_content = self.source[brace_start:j]
                    first_word = (
                        brace_content.strip().split()[0] if brace_content.strip().split() else ""
                    )
                    self.i = saved_i
                    return first_word in _STATEMENT_KEYWORDS
                self._advance()
                continue

            if ch == "}":
                depth -= 1
                self._advance()
                continue

            self._advance()

        self.i = saved_i
        return False

    def _read_brace_expr(self) -> None:
        """Lit le contenu d'une expression entre { } et émet son équivalent Python.

        Les éléments JSX imbriqués sont transformés car _python est utilisé.
        Les ternaires C-style sont convertis en Python (cond ? A : B -> A if cond else B).
        Le curseur est avancé jusqu'après la '}' fermante.
        """
        start = len(self.out)
        self._python(stop_at_brace=True)
        self._expect("}")
        expr = "".join(self.out[start:])
        del self.out[start:]
        # _python émet l'accolade ouvrante '{'; l'enlever pour le ternaire
        if expr.startswith("{"):
            expr = expr[1:]
        self._emit(self._convert_ternary(expr))

    def _is_jsx_start(self) -> bool:
        if self.last not in _EXPRESSION_START:
            return False
        nxt = self._peek(1)
        if nxt == ">":
            return True
        if nxt == "(":
            # Expression dynamique: <(cond ? A : B) />
            return True
        if nxt.isalpha() and nxt.isupper():
            return True
        # Espace de noms XML: <ns:View> où le préfixe peut être minuscule.
        # On accepte si un ":" suivi d'une lettre apparaît plus loin;
        # _tag_name vérifiera que la partie locale est capitalisée.
        if nxt.isalpha():
            j = 2
            while self.i + j < len(self.source):
                ch = self.source[self.i + j]
                if ch == ":":
                    next_ch = self._peek(j + 1)
                    return next_ch.isalpha()
                if ch == ".":
                    # Accès membre: <this.View />, <obj.method />,
                    # <this.props.component />
                    next_ch = self._peek(j + 1)
                    return next_ch.isalpha()
                if not (ch.isalnum() or ch in "_-"):
                    break
                j += 1
        return False

    # -- JSX parsing --------------------------------------------------------

    def _emit_children_content(self, *, closing: str | None, wrapper: str = "element") -> None:
        """Émet le contenu des enfants (sans wrapper de fermeture).

        Gère le texte, les expressions {expr}, les éléments JSX <.../>
        et les instructions Python {if ...} / {for ...}.
        Quand self._child_list_name est défini, les enfants sont ajoutés
        avec .append() à cette liste.
        """
        if wrapper == "element":
            if self._child_list_name is not None:
                self._emit(f"children={self._child_list_name}")
            else:
                self._emit("children=[")
        elif wrapper == "list":
            self._emit("[")

        while True:
            if self.i >= len(self.source):
                raise self._error("unterminated JSX element")
            ch = self.source[self.i]

            if ch == "<" and self._peek(1) == "/":
                self._closing_tag(closing)
                break
            if ch == "<":
                self._element()
                if self._child_list_name is not None:
                    # L'élément a déjà été émis avec .append() par _element
                    pass
                else:
                    self._emit(",")
                continue
            if ch == "{":
                self._advance()  # skip {
                start = len(self.out)
                self._read_brace_expr()
                expr = "".join(self.out[start:])
                del self.out[start:]

                stripped = expr.strip()
                first_word = stripped.split()[0] if stripped.split() else ""

                if first_word in _STATEMENT_KEYWORDS:
                    # Instruction Python
                    self._emit(expr)
                    self._emit("\n")
                else:
                    # Expression simple
                    if self._child_list_name is not None:
                        self._emit(f"{self._child_list_name}.append({expr})")
                        self._emit("\n")
                    else:
                        self._emit(f"({expr}),")
                continue

            start = self.i
            while self.i < len(self.source) and self.source[self.i] not in "<{":
                self._advance()
            raw = self.source[start : self.i]
            if raw.strip():
                cleaned = _clean_text(html.unescape(raw))
                if cleaned:
                    if self._child_list_name is not None:
                        self._emit(f"{self._child_list_name}.append({cleaned!r})")
                        self._emit("\n")
                    else:
                        self._emit(f"{cleaned!r},")
                        self._emit("\n" * raw.count("\n"))
                else:
                    self._emit(raw)
            else:
                self._emit(raw)

        # Fermer le wrapper
        if (wrapper == "element" and self._child_list_name is None) or wrapper == "list":
            self._emit("]")

    def _element(self) -> None:
        self._expect("<")

        if self._peek() == ">":
            self._advance()
            self._emit_children_content(closing=None, wrapper="list")
            self.last = "]"
            return

        if self._peek() == "(":
            # Expression dynamique: <(cond ? A : B) />
            self._advance()
            raw_expr = self._read_paren_expr()
            expr = self._convert_ternary(raw_expr)
            self._emit("(")
            self._emit(expr)
            self._expect(")")
            self._skip_space()
            if self._peek() == "/":
                self._advance()
                self._expect(">")
                self._emit(")()")
                self.last = ")"
                return
            self._expect(">")
            self._emit(")(")
            self._emit_children_content(closing=None, wrapper="element")
            self._emit(")")
            self.last = ")"
            return

        name = self._tag_name()

        # Lire et capturer les attributs (ils sont avant >, donc avant les enfants)
        attrs_start = len(self.out)
        self._attributes()
        attrs_emitted = "".join(self.out[attrs_start:])
        del self.out[attrs_start:]

        # Pré-scan pour détecter les instructions Python dans les enfants
        saved_child_list_name = self._child_list_name
        saved_attrs_was_self_closing = self._attributes_was_self_closing
        if self._child_list_name is None and self._scan_for_statements():
            self._child_list_name = "_kuma_children"
            # Émettre l'initialisation de la liste avant le composant
            self._emit(f"{self._child_list_name} = []\n")
            # Émettre le contenu des enfants (instructions) avant le composant
            self._emit_children_content(closing=name)

        if self._child_list_name is not None:
            self._emit(f"{self._child_list_name}.append(")

        self._emit(name)
        self._emit("(")
        self.last = "("

        self._emit(attrs_emitted)

        if self._attributes_was_self_closing:
            self._emit(")")
            self.last = ")"
            if self._child_list_name is not None:
                self._emit(")")
            self._child_list_name = saved_child_list_name
            return

        # Pas d'auto-fermeture: _emit_children_content émet le wrapper complet
        self._emit_children_content(closing=name, wrapper="element")
        self._emit(")")

        if self._child_list_name is not None:
            self._emit(")")
        self.last = ")"

        # Restaurer _child_list_name et _attributes_was_self_closing pour l'appel parent
        self._child_list_name = saved_child_list_name
        self._attributes_was_self_closing = saved_attrs_was_self_closing

    def _tag_name(self) -> str:
        match = _TAG_NAME_RE.match(self.source, self.i)
        if match is None:
            raise self._error("expected a JSX tag name")
        name = match.group(0)
        if ":" in name:
            prefix, _, local = name.partition(":")
            if not local[0].isupper():
                raise self._error("JSX tag names must be capitalized")
        elif "." in name:
            # Accès membre: this.View, obj.method, this.props.component
            pass
        elif not name[0].isupper():
            raise self._error("JSX tag names must be capitalized")
        self._advance(len(name))
        return name.replace(":", "_")

    def _attributes(self) -> None:
        """Parse attributes. Sets self._attributes_was_self_closing."""
        self._attributes_was_self_closing = False
        while True:
            self._skip_space()
            ch = self._peek()

            if not ch:
                raise self._error("unterminated JSX tag")
            if ch == "/" and self._peek(1) == ">":
                self._advance(2)
                self._attributes_was_self_closing = True
                return
            if ch == ">":
                self._advance()
                self._attributes_was_self_closing = False
                return

            if ch == "{":
                self._advance()
                if self._startswith("**"):
                    self._advance(2)
                self._emit("**(")
                self._read_brace_expr()
                self._emit("),")
                continue

            name = self._attribute_name()
            self._skip_space()

            if self._peek() != "=":
                self._emit(f"{name}=True,")
                continue

            self._advance()
            self._skip_space()
            value_start = self._peek()

            if value_start in "'\"":
                value = self._jsx_string()
                self._emit_property(name, repr(html.unescape(value)))
            elif value_start == "{":
                self._advance()
                self._emit(f"{name}=(")
                self._read_brace_expr()
                self._emit("),")
            else:
                raise self._error(f"invalid value for attribute {name!r}")

    def _attribute_name(self) -> str:
        start = self.i
        if not (self._peek().isalpha() or self._peek() == "_"):
            raise self._error("expected an attribute name")
        self._advance()
        while self.i < len(self.source) and (
            self.source[self.i].isalnum() or self.source[self.i] in "_-:"
        ):
            self._advance()
        return self.source[start : self.i].replace(":", "_")

    def _emit_property(self, name: str, code: str) -> None:
        if name.isidentifier():
            self._emit(f"{name}={code},")
        else:
            self._emit(f"**{{{name!r}: {code}}},")

    def _jsx_string(self) -> str:
        quote = self._peek()
        self._advance()
        start = self.i
        while self.i < len(self.source) and self.source[self.i] != quote:
            self._advance()
        if self.i >= len(self.source):
            raise self._error("unterminated JSX string")
        value = self.source[start : self.i]
        self._advance()
        return value

    def _closing_tag(self, expected: str | None) -> None:
        self._expect("<")
        self._expect("/")
        if self._peek() == ">":
            self._advance()
            if expected is not None:
                raise self._error(f"expected </{expected}>")
            return
        name = self._tag_name()
        self._skip_space()
        self._expect(">")
        if expected is None:
            raise self._error("expected </> to close a fragment")
        if name != expected:
            raise self._error(f"expected </{expected}> but found </{name}>")
