import re
from copy import deepcopy
from dataclasses import dataclass


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int


class Lexer:
    _NUMBER = re.compile(r"[+-]?\d+")
    _NAME = re.compile(r"[a-z][a-z0-9_]*")
    _REFERENCE = re.compile(r"#\[([a-z][a-z0-9_]*)\]")

    def __init__(self, source):
        self.source = source

    def tokenize(self):
        tokens = []
        index = 0
        line = 1
        column = 1
        while index < len(self.source):
            char = self.source[index]
            if char == "\n":
                tokens.append(Token("NEWLINE", char, line, column))
                index += 1
                line += 1
                column = 1
                continue
            if char in " \t\r":
                index += 1
                column += 1
                continue
            if self.source.startswith("REM", index):
                end = self.source.find("\n", index)
                index = len(self.source) if end == -1 else end
                continue
            token, next_index = self._read_token(index, line, column)
            tokens.append(token)
            column += next_index - index
            index = next_index
        tokens.append(Token("EOF", "", line, column))
        return tokens

    def _read_token(self, index, line, column):
        source = self.source
        reference = self._REFERENCE.match(source, index)
        if reference:
            return Token("REFERENCE", reference.group(1), line, column), (
                reference.end()
            )
        for spelling, kind in (
            ("->", "ARROW"),
            ("#[", "INVALID_REFERENCE"),
            ("{", "LBRACE"),
            ("}", "RBRACE"),
            (".", "DOT"),
            ("=", "EQUALS"),
            ("]", "RBRACKET"),
        ):
            if source.startswith(spelling, index):
                end = index + len(spelling)
                return Token(kind, spelling, line, column), end
        number = self._NUMBER.match(source, index)
        if number:
            return Token("NUMBER", number.group(), line, column), number.end()
        name = self._NAME.match(source, index)
        if name:
            return Token("NAME", name.group(), line, column), name.end()
        char = source[index]
        raise ConfigError(f"Unexpected character {char!r} at {line}:{column}")


class Parser:
    def __init__(self, source):
        self.tokens = Lexer(source).tokenize()
        self.position = 0
        self.constants = {}

    def parse(self):
        self._skip_newlines()
        while self._is_name("let"):
            self._parse_declaration()
            if self._current().kind not in ("NEWLINE", "EOF"):
                self._fail("Expected a newline after declaration")
            self._skip_newlines()
        result = self._parse_dictionary()
        self._skip_newlines()
        self._expect("EOF")
        return result

    def _parse_declaration(self):
        self._advance()
        name = self._expect("NAME").value
        self._expect("EQUALS")
        if name in self.constants:
            self._fail(f"Constant {name!r} is already defined")
        self.constants[name] = self._parse_value()

    def _parse_dictionary(self):
        self._expect("LBRACE")
        result = {}
        self._skip_newlines()
        while self._current().kind != "RBRACE":
            key = self._expect("NAME").value
            if key in result:
                self._fail(f"Duplicate dictionary key {key!r}")
            self._expect("ARROW")
            result[key] = self._parse_value()
            self._expect("DOT")
            self._skip_newlines()
        self._advance()
        return result

    def _parse_value(self):
        token = self._current()
        if token.kind == "NUMBER":
            self._advance()
            return int(token.value)
        if token.kind == "LBRACE":
            return self._parse_dictionary()
        if token.kind == "REFERENCE":
            self._advance()
            if token.value not in self.constants:
                self._fail(f"Undefined constant {token.value!r}")
            return deepcopy(self.constants[token.value])
        self._fail("Expected a number, dictionary, or constant reference")

    def _is_name(self, value):
        token = self._current()
        return token.kind == "NAME" and token.value == value

    def _skip_newlines(self):
        while self._current().kind == "NEWLINE":
            self._advance()

    def _expect(self, kind):
        token = self._current()
        if token.kind != kind:
            self._fail(f"Expected {kind}, got {token.kind}")
        return self._advance()

    def _current(self):
        return self.tokens[self.position]

    def _advance(self):
        token = self._current()
        self.position += 1
        return token

    def _fail(self, message):
        token = self._current()
        raise ConfigError(f"{message} at {token.line}:{token.column}")


def parse(source):
    return Parser(source).parse()
