"""Regression coverage for session selection and external agent argv."""
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import launcher
import vimbiosis


class LauncherTests(unittest.TestCase):
    def test_selection_and_listing(self):
        cwd = os.getcwd()
        first = ("aaaaaaaa", "123:one", {"cwd": cwd, "active": {"path": "first.py"}})
        second = ("bbbbbbbb", "456:two", {"cwd": cwd, "active": {"path": "second.py"}})
        with patch.object(launcher, "discover", return_value=[first]) as discover:
            self.assertEqual(launcher.select(None), first)
            discover.return_value = [first, second]
            with redirect_stderr(io.StringIO()) as output:
                self.assertIsNone(launcher.select(None))
            self.assertIn(f"aaaaaaaa\t{cwd}\tfirst.py", output.getvalue())
            self.assertIn(f"bbbbbbbb\t{cwd}\tsecond.py", output.getvalue())
            with patch.object(launcher, "inspect", return_value=second):
                self.assertEqual(launcher.select("bbbbbbbb"), second)
            with tempfile.TemporaryDirectory() as other:
                with patch.object(launcher.os, "getcwd", return_value=other):
                    with redirect_stderr(io.StringIO()):
                        self.assertIsNone(launcher.select(None))

    def test_registry_and_stale_endpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "vimbiosis" / "sessions"
            with patch.object(vimbiosis, "registry", return_value=root):
                first = vimbiosis.publish(123, "a" * 64)
                second = vimbiosis.publish(456, "b" * 64)
            self.assertNotEqual(first, second)
            self.assertEqual(json.loads((first / "session.json").read_text()),
                             {"port": 123, "token": "a" * 64})
            with patch.object(launcher, "send_payload", return_value={"ok": False}) as request:
                self.assertIsNone(launcher.inspect(first, True))
            request.assert_called_once_with({"op": "probe"}, timeout=1,
                                            session="123:" + "a" * 64)

    @unittest.skipIf(os.name == "nt", "checks the POSIX exec handoff")
    def test_agent_arguments_and_environment(self):
        args = ["resume", "-s", "", "a b", 'a"b', "/literal"]
        for agent in ("codex", "claude"):
            with self.subTest(agent=agent), patch.object(launcher.os, "execvpe") as execute:
                launcher.launch([agent, *args], "123:token")
                executable, argv, env = execute.call_args.args
                self.assertEqual(executable, agent)
                self.assertEqual(argv[-len(args):], args)
                self.assertEqual(env["VIMBIOSIS_SESSION"], "123:token")
                self.assertEqual(env["VIMBIOSIS_MCP_BEARER"], "token")
                if agent == "codex":
                    self.assertIn("--no-daemon", argv)
                    self.assertIn('mcp_servers.vimbiosis.url="http://127.0.0.1:123/mcp"', argv)
                    self.assertIn("plugins.vimbiosis-hooks@vimbiosis-local.enabled=true", argv)
                else:
                    config = json.loads(argv[2])["mcpServers"]["vimbiosis"]
                    self.assertEqual(config["url"], "http://127.0.0.1:123/mcp")
                    settings = json.loads(argv[argv.index("--settings") + 1])
                    self.assertIs(settings["enabledPlugins"][launcher.PLUGIN_ID], True)

    def test_claude_settings_merge(self):
        original = {"model": "sonnet", "enabledPlugins": {launcher.PLUGIN_ID: False, "other@m": False}}
        inline = json.dumps(original)
        with tempfile.TemporaryDirectory() as temp:
            settings_file = Path(temp) / "my settings.json"
            settings_file.write_text(inline, encoding="utf-8")
            for option in (["--settings", inline], ["--settings=" + str(settings_file)]):
                settings, forwarded = launcher.claude_settings([*option, "--", "--settings"])
                self.assertEqual(forwarded, ["--", "--settings"])
                expected = {**original, "enabledPlugins": {launcher.PLUGIN_ID: True, "other@m": False}}
                self.assertEqual(json.loads(settings), expected)
            self.assertEqual(json.loads(settings_file.read_text(encoding="utf-8")), original)

    def test_claude_settings_reject_invalid_plugin_map(self):
        with self.assertRaisesRegex(ValueError, "JSON objects"):
            launcher.claude_settings(['--settings={"enabledPlugins":false}'])
