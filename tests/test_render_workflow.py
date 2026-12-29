import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("render_workflow", ROOT / "scripts/render_workflow.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RenderWorkflowTests(unittest.TestCase):
    def setUp(self):
        sample = (ROOT / "examples/workflow.example.json").read_text(encoding="utf-8")
        self.example = json.loads(sample)
        self.config = json.loads(sample.replace("REPLACE_ME", "LOCAL_EXAMPLE"))

    def test_render_example_only_with_explicit_flag(self):
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(self.example)
        rendered = MODULE.render(self.example, allow_example=True)
        self.assertIn("REPLACE_ME", rendered)
        self.assertIn("任务读取与领取", rendered)
        self.assertNotIn("{{CONFIG_JSON}}", rendered)

    def test_render_valid_configuration(self):
        rendered = MODULE.render(self.config)
        self.assertIn('# WeCom AI Dev Workflow', rendered)
        self.assertIn('"allowed_environment": "test"', rendered)
        self.assertNotIn("REPLACE_ME", rendered)
        self.assertIn("截图", rendered)

    def test_missing_field_rejected(self):
        config = copy.deepcopy(self.config)
        del config["task_source"]["fields"]["id"]
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(config)

    def test_production_rejected(self):
        config = copy.deepcopy(self.config)
        config["verification"]["allowed_environment"] = "production"
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(config)

    def test_parallel_without_atomic_claim_rejected(self):
        config = copy.deepcopy(self.config)
        config["policy"]["parallel_tasks"] = True
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(config)

    def test_credential_field_rejected(self):
        config = copy.deepcopy(self.config)
        config["task_source"]["api_key"] = "not-a-real-credential"
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(config)

    def test_invalid_duplicate_task_states_rejected(self):
        config = copy.deepcopy(self.config)
        config["state_map"]["blocked"] = config["state_map"]["queued"]
        with self.assertRaises(MODULE.ConfigError):
            MODULE.render(config)

    def test_json_backticks_cannot_close_markdown_fence(self):
        config = copy.deepcopy(self.config)
        config["task_source"]["read_method"] = "```"
        rendered = MODULE.render(config)
        self.assertIn(r"\u0060\u0060\u0060", rendered)


if __name__ == "__main__":
    unittest.main()
