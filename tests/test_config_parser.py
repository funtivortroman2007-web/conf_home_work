import unittest

from src.config_parser import ConfigError, parse
from src.yaml_writer import to_yaml


class ConfigParserTests(unittest.TestCase):
    def test_dictionary_with_signed_numbers_and_comments(self):
        source = "REM settings\n{ retries -> -2.\n"
        source += "port -> +8080. } REM trailing"
        self.assertEqual(parse(source), {"retries": -2, "port": 8080})

    def test_nested_dictionary_and_empty_dictionary(self):
        source = "{ service -> { timeout -> 30. }.\nmetadata -> {}. }"
        self.assertEqual(
            parse(source),
            {"service": {"timeout": 30}, "metadata": {}},
        )

    def test_constants_are_interpolated_in_order(self):
        source = "let base = 100\nlet values = { limit -> 5. }\n"
        source += "{ port -> #[base]. options -> #[values]. }"
        self.assertEqual(
            parse(source),
            {"port": 100, "options": {"limit": 5}},
        )

    def test_reference_to_undefined_constant_fails(self):
        with self.assertRaisesRegex(ConfigError, "Undefined constant"):
            parse("{ port -> #[missing]. }")

    def test_duplicate_keys_and_constants_fail(self):
        with self.assertRaisesRegex(ConfigError, "Duplicate dictionary key"):
            parse("{ port -> 1. port -> 2. }")
        with self.assertRaisesRegex(ConfigError, "already defined"):
            parse("let port = 1\nlet port = 2\n{}")

    def test_invalid_syntax_fails_with_location(self):
        with self.assertRaisesRegex(ConfigError, r"Expected DOT.*at 1:"):
            parse("{ port -> 8080 }")
        error = r"Unexpected character.*at 1:"
        with self.assertRaisesRegex(ConfigError, error):
            parse("{ port -> 8@. }")

    def test_yaml_serialization(self):
        value = {"server": {"port": 8080, "metadata": {}}, "enabled": 1}
        self.assertEqual(
            to_yaml(value),
            "server:\n  port: 8080\n  metadata: {}\nenabled: 1\n",
        )
        self.assertEqual(to_yaml({}), "{}\n")


if __name__ == "__main__":
    unittest.main()
