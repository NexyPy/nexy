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

Simple tags are rewritten in place, so their line numbers are preserved.
Hoisting a Python statement block inserts and merges lines, so tracebacks
after such a block can be offset from the original file. Text inside
f-strings and string literals is left untouched.
"""

from __future__ import annotations

import html
import keyword
import re
from pathlib import Path

from kuma.imports import rewrite_import_statement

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


def transform(
    source: str,
    filename: str = "<unknown>",
    *,
    root: str | Path | None = None,
    aliases: dict[str, str] | None = None,
) -> str:
    """Rewrite every JSX element and string-path import in *source*."""
    resolved_root = Path(root or Path.cwd()).resolve()
    return _Transformer(source, filename, resolved_root, aliases or {}).run()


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

    def __init__(self, source: str, filename: str, root: Path, aliases: dict[str, str]) -> None:
        self.source = source
        self.filename = filename
        self.root = root
        self.aliases = aliases
        self.i = 0
        self.out: list[str] = []
        self.last = ""
        self._child_list_name: str | None = None
        self._child_list_counter: int = 0
        self._attributes_was_self_closing: bool = False
        self._stmt_indent: str = ""
        self._import_helper_emitted = False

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

    def _out_position(self) -> int:
        return len("".join(self.out))

    def _take_out_since(self, position: int) -> str:
        """Return emitted text after *position* and reset the buffer to its prefix."""
        joined = "".join(self.out)
        self.out[:] = [joined[:position]]
        return joined[position:]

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

    def _try_import(self) -> bool:
        line_start = self.source.rfind("\n", 0, self.i) + 1
        if self.source[line_start : self.i].strip():
            return False
        try:
            rewritten = rewrite_import_statement(
                self.source[self.i :], self.filename, self.root, self.aliases
            )
        except ValueError as exc:
            raise self._error(str(exc)) from exc
        if rewritten is None:
            return False
        replacement, length = rewritten
        if "_kuma_import(" in replacement and not self._import_helper_emitted:
            replacement = "from kuma.assets import import_asset as _kuma_import; " + replacement
            self._import_helper_emitted = True
        self._emit(replacement)
        self._advance(length)
        self.last = "\n" if replacement.endswith("\n") else ";"
        return True

    def _python(self, *, stop_at_brace: bool) -> None:
        depth = 0
        while self.i < len(self.source):
            ch = self.source[self.i]

            if stop_at_brace and ch == "}" and depth == 0:
                return

            if ch.isalpha() and self._try_import():
                continue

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

    def _scan_for_statements(self, closing: str | None) -> bool:
        """Scan children for a Python statement block inside { ... }."""
        saved_i = self.i
        while self.i < len(self.source):
            if self._startswith("</"):
                if closing is None:
                    if self._startswith("</>"):
                        break
                elif self._startswith(f"</{closing}") and self._peek(len(closing) + 2) in (
                    " \t\r\n>"
                ):
                    break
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
                brace_content = self.source[brace_start:j].lstrip()
                match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", brace_content)
                if match is not None and match.group(0) in _STATEMENT_KEYWORDS:
                    self.i = saved_i
                    return True
                self.i = j + 1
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
        start = self._out_position()
        self._python(stop_at_brace=True)
        self._expect("}")
        expr = self._take_out_since(start)
        # _python émet l'accolade ouvrante '{'; l'enlever pour le ternaire
        if expr.startswith("{"):
            expr = expr[1:]
        self._emit(self._convert_ternary(expr))

    def _is_jsx_start(self) -> bool:
        nxt = self._peek(1)
        is_tag = False
        end = None

        if nxt in {">", "("}:
            is_tag = True
            end = self.i + 2
        elif nxt.isalpha() or nxt == "_":
            j = 1
            while self.i + j < len(self.source) and (
                self.source[self.i + j].isalnum() or self.source[self.i + j] in "_"
            ):
                j += 1
            # member access: this.View / obj.method
            k = j
            while self.i + k < len(self.source) and self.source[self.i + k] == ".":
                k += 1
                if self.i + k >= len(self.source) or not (
                    self.source[self.i + k].isalpha() or self.source[self.i + k] == "_"
                ):
                    k = j
                    break
                while self.i + k < len(self.source) and (
                    self.source[self.i + k].isalnum() or self.source[self.i + k] in "_"
                ):
                    k += 1
                j = k
            end = self.i + j
            # Doit ressembler à une balise: <name ...> / <name/> / <name>
            if end < len(self.source) and self.source[end] in " \t\r\n/>":
                name = self.source[self.i + 1 : end]
                # Noms Python uniquement: identifiant ou accès membre (a.b.c)
                if "." in name:
                    is_tag = all(p.isidentifier() for p in name.split("."))
                else:
                    is_tag = name.isidentifier()
            else:
                is_tag = False

        if not is_tag:
            return False

        if self.last in _EXPRESSION_START:
            return True

        # En position d'instruction (début de ligne indentée), autoriser
        # un élément JSX même après ')', ']', '}', nom, etc.
        line_start = self.source.rfind("\n", 0, self.i) + 1
        prefix = self.source[line_start : self.i]
        if prefix.strip() == "":
            return (
                self.last in {")", "]", "}", '"', "'", ":", "\n", ""}
                or self.last.isalnum()
                or self.last == "_"
            )
        return False

    # -- JSX parsing --------------------------------------------------------

    def _line_indent(self) -> str:
        joined = "".join(self.out)
        line_start = joined.rfind("\n") + 1
        prefix = joined[line_start:]
        return prefix[: len(prefix) - len(prefix.lstrip(" \t"))]

    def _emit_children_content(self, *, closing: str | None, wrapper: str = "element") -> None:
        """Émet le contenu des enfants.

        Gère le texte, les expressions {expr}, les éléments JSX <.../>
        et les instructions Python {if ...} / {for ...}.
        Quand self._child_list_name est défini, les enfants sont ajoutés
        avec .append() à cette liste.
        wrapper:
          - "element": émet children=[...] (ou children=_kuma_children)
          - "list": émet [...]
          - "statements": n'émet pas de wrapper (mode hoist)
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
                # Détecter une instruction Python (if/for/elif/else/while/...)
                save = self.i
                self._skip_space()
                word_match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", self.source[self.i :])
                keyword = word_match.group(0) if word_match else ""
                self.i = save

                if keyword in _STATEMENT_KEYWORDS:
                    self._emit_statement_block()
                    continue

                start = self._out_position()
                self._read_brace_expr()
                expr = self._take_out_since(start)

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
                elif self._child_list_name is None:
                    self._emit(raw)
            elif self._child_list_name is None:
                self._emit(raw)

        # Fermer le wrapper
        if (wrapper == "element" and self._child_list_name is None) or wrapper == "list":
            self._emit("]")

    def _emit_statement_block(self) -> None:
        """Émet un bloc d'instruction Python contenu dans { ... }.

        Supporte les formes Python réelles:
            {if cond:
                <A />
            elif other:
                <B />
            else:
                <C />
            }
            {for x in xs:
                <Item />
            }

        Le corps peut contenir des éléments JSX, des expressions {expr}
        et des instructions imbriquées.
        """
        base_indent = self._stmt_indent or self._line_indent()
        clause_continuations = {"elif", "else", "except", "finally", "case"}

        joined = "".join(self.out)
        if joined and not joined.endswith("\n"):
            self._emit("\n")

        def _emit_header() -> None:
            # Lit "if cond:" / "for x in xs:" / "elif ...:" / "else:" / etc.
            while self.i < len(self.source) and self.source[self.i] != ":":
                if self.source[self.i] == "}":
                    raise self._error("expected ':' in Python statement block")
                self._emit(self.source[self.i])
                self._advance()
            if self.i >= len(self.source):
                raise self._error("unterminated Python statement block")
            self._emit(":")
            self._advance()
            self._emit("\n")
            # Consommer espaces/newline juste après ':'
            while self.i < len(self.source) and self.source[self.i] in " \t":
                self._advance()
            if self.i < len(self.source) and self.source[self.i] == "\r":
                self._advance()
            if self.i < len(self.source) and self.source[self.i] == "\n":
                self._advance()

        self._emit(base_indent)
        _emit_header()

        clause_has_body = False
        at_line_start = True
        saved_stmt_indent = self._stmt_indent
        self._stmt_indent = base_indent
        source_base_indent: str | None = None

        while True:
            if self.i >= len(self.source):
                raise self._error("unterminated Python statement block")
            ch = self.source[self.i]

            if ch == "}":
                self._advance()
                break

            if ch == "\r":
                self._advance()
                continue
            if ch == "\n":
                self._emit("\n")
                self._advance()
                at_line_start = True
                continue

            if at_line_start and ch in " \t":
                j = self.i
                while j < len(self.source) and self.source[j] in " \t":
                    j += 1
                if j < len(self.source) and self.source[j] in "\n\r":
                    self.i = j
                    continue
                if j < len(self.source) and self.source[j] == "}":
                    self.i = j + 1
                    break

                src_indent = self.source[self.i : j]
                word_match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", self.source[j:])
                keyword = word_match.group(0) if word_match else ""

                # Continuation de clause du bloc courant (elif/else/...).
                # Elle est au niveau du header (moins indentée que le corps),
                # pas au niveau d'un if/for imbriqué dans le corps.
                is_clause = keyword in clause_continuations and (
                    source_base_indent is None or len(src_indent) < len(source_base_indent)
                )
                if is_clause:
                    if not clause_has_body:
                        self._emit(f"{base_indent}    pass\n")
                    self._emit(base_indent)
                    self.i = j
                    _emit_header()
                    clause_has_body = False
                    at_line_start = True
                    source_base_indent = None
                    continue

                if source_base_indent is None:
                    source_base_indent = src_indent
                rel = (
                    src_indent[len(source_base_indent) :]
                    if src_indent.startswith(source_base_indent)
                    else ""
                )
                self._emit(base_indent + "    " + rel)
                self.i = j
                at_line_start = False
                ch = self.source[self.i] if self.i < len(self.source) else ""
            elif at_line_start:
                if ch == "}":
                    self._advance()
                    break
                word_match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", self.source[self.i :])
                keyword = word_match.group(0) if word_match else ""
                # Continuation sans indentation (ex: "elif" au même niveau que "if")
                if keyword in clause_continuations and (
                    source_base_indent is None or len(source_base_indent) > 0
                ):
                    if not clause_has_body:
                        self._emit(f"{base_indent}    pass\n")
                    self._emit(base_indent)
                    _emit_header()
                    clause_has_body = False
                    at_line_start = True
                    source_base_indent = None
                    continue
                # Corps inline (pas de retour à la ligne après ':')
                self._emit(base_indent + "    ")
                at_line_start = False

            if ch == "":
                break

            if ch == "<" and self._is_jsx_start():
                self._element()
                clause_has_body = True
                while self.i < len(self.source) and self.source[self.i] in " \t":
                    self._advance()
                if self.i < len(self.source) and self.source[self.i] == "\r":
                    self._advance()
                if self.i < len(self.source) and self.source[self.i] == "\n":
                    self._emit("\n")
                    self._advance()
                    at_line_start = True
                else:
                    self._emit("\n")
                    at_line_start = True
                continue

            if ch == "{":
                self._advance()
                save = self.i
                self._skip_space()
                word_match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", self.source[self.i :])
                keyword = word_match.group(0) if word_match else ""
                self.i = save
                if keyword in _STATEMENT_KEYWORDS:
                    self._emit_statement_block()
                    clause_has_body = True
                    at_line_start = True
                    continue
                start = self._out_position()
                self._read_brace_expr()
                expr = self._take_out_since(start)
                if self._child_list_name is not None:
                    self._emit(f"{self._child_list_name}.append({expr})")
                else:
                    self._emit(f"({expr})")
                clause_has_body = True
                while self.i < len(self.source) and self.source[self.i] in " \t":
                    self._advance()
                if self.i < len(self.source) and self.source[self.i] == "\r":
                    self._advance()
                if self.i < len(self.source) and self.source[self.i] == "\n":
                    self._emit("\n")
                    self._advance()
                    at_line_start = True
                else:
                    self._emit("\n")
                    at_line_start = True
                continue

            # Code python brut jusqu'à fin de ligne ou { < }
            while self.i < len(self.source) and self.source[self.i] not in "\n\r{}<":
                self._emit(self.source[self.i])
                self._advance()
            clause_has_body = True
            if self.i < len(self.source) and self.source[self.i] == "\r":
                self._advance()
            if self.i < len(self.source) and self.source[self.i] == "\n":
                self._emit("\n")
                self._advance()
                at_line_start = True
            elif self.i < len(self.source) and self.source[self.i] in "{<":
                at_line_start = False
            else:
                self._emit("\n")
                at_line_start = True

        self._stmt_indent = saved_stmt_indent
        if not clause_has_body:
            self._emit(f"{base_indent}    pass\n")

    def _element(self) -> None:
        self._expect("<")

        if self._peek() == ">":
            self._advance()
            saved = self._child_list_name
            self._child_list_name = None
            self._emit_children_content(closing=None, wrapper="list")
            self._child_list_name = saved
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
            saved = self._child_list_name
            self._child_list_name = None
            self._emit_children_content(closing=None, wrapper="element")
            self._child_list_name = saved
            self._emit(")")
            self.last = ")"
            return

        name = self._tag_name()

        # Lire et capturer les attributs (ils sont avant >, donc avant les enfants)
        attrs_start = self._out_position()
        self._attributes()
        attrs_emitted = self._take_out_since(attrs_start)

        # Pré-scan pour détecter les instructions Python dans les enfants
        saved_child_list_name = self._child_list_name
        saved_attrs_was_self_closing = self._attributes_was_self_closing
        needs_hoist = not self._attributes_was_self_closing and self._scan_for_statements(name)
        if needs_hoist:
            child_list_name = f"_kuma_children_{self._child_list_counter}"
            self._child_list_counter += 1
            outer_list_name = saved_child_list_name

            joined = "".join(self.out)
            line_start = joined.rfind("\n") + 1
            line_prefix = joined[line_start:]
            indent = line_prefix[: len(line_prefix) - len(line_prefix.lstrip(" \t"))]

            # Imbriqué: déjà en mode collecte d'enfants (statements).
            # On hoiste sur place, sans déplacer le préfixe d'expression.
            nested_in_statement = outer_list_name is not None

            def _emit_indented(text: str, base_indent: str) -> None:
                for line in text.splitlines(keepends=True):
                    if not line.strip():
                        self._emit(line)
                        continue
                    if line.startswith(base_indent):
                        self._emit(line)
                    else:
                        self._emit(base_indent + line.lstrip(" \t"))

            base_indent = indent
            self.out[:] = [joined[:line_start]]

            self._child_list_name = child_list_name
            saved_stmt_indent = self._stmt_indent
            self._stmt_indent = base_indent
            _emit_indented(f"{child_list_name} = []\n", base_indent)
            before = self._out_position()
            self._emit_children_content(closing=name, wrapper="statements")
            block = self._take_out_since(before)
            _emit_indented(block, base_indent)
            self._stmt_indent = saved_stmt_indent

            if not nested_in_statement:
                self._emit(line_prefix)

            # Construire l'expression du composant
            self._child_list_name = outer_list_name
            if nested_in_statement and outer_list_name is not None:
                self._emit(f"{base_indent}{outer_list_name}.append(")

            self._emit(name)
            self._emit("(")
            self.last = "("
            self._emit(attrs_emitted)
            if saved_attrs_was_self_closing:
                self._emit(")")
            else:
                self._emit(f"children={child_list_name})")
            if nested_in_statement and outer_list_name is not None:
                self._emit(")")
            if nested_in_statement:
                self._emit("\n")
            self.last = ")"

            self._child_list_name = saved_child_list_name
            self._attributes_was_self_closing = saved_attrs_was_self_closing
            return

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
            self._attributes_was_self_closing = saved_attrs_was_self_closing
            return

        # Pas d'auto-fermeture
        self._child_list_name = None
        self._emit_children_content(closing=name, wrapper="element")
        self._emit(")")

        if saved_child_list_name is not None:
            self._emit(")")
        self.last = ")"

        # Restaurer l'état
        self._child_list_name = saved_child_list_name
        self._attributes_was_self_closing = saved_attrs_was_self_closing

    def _tag_name(self) -> str:
        match = _TAG_NAME_RE.match(self.source, self.i)
        if match is None:
            raise self._error("expected a JSX tag name")
        name = match.group(0)
        if ":" in name:
            parts = name.split(":")
            if len(parts) != 2:
                raise self._error("invalid JSX tag name")
            prefix, local = parts
            if not prefix.isidentifier() or not local.isidentifier():
                raise self._error("JSX tag names must be valid Python identifiers")
        elif "." in name:
            parts = name.split(".")
            if not all(part.isidentifier() for part in parts):
                raise self._error("JSX tag names must be valid Python identifiers")
        elif not name.isidentifier():
            raise self._error("JSX tag names must be valid Python identifiers")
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
                self._emit_property(name, "True")
                continue

            self._advance()
            self._skip_space()
            value_start = self._peek()

            if value_start in "'\"":
                value = self._jsx_string()
                self._emit_property(name, repr(html.unescape(value)))
            elif value_start == "{":
                self._advance()
                start = self._out_position()
                self._read_brace_expr()
                expr = self._take_out_since(start)
                self._emit_property(name, f"({expr})")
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
        if name.isidentifier() and not keyword.iskeyword(name):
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
