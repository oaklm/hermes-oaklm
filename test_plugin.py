"""Run with Hermes installed: python -m unittest test_plugin"""

import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("oaklm_plugin", Path(__file__).with_name("__init__.py"))
oaklm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oaklm)


def sent(reasoning_config, model="deepseek-flash-4.1-cyber"):
    profile = oaklm.OakLMProfile(name="oaklm")
    return profile.build_api_kwargs_extras(reasoning_config=reasoning_config, model=model)


class EffortTest(unittest.TestCase):
    def test_sends_nothing_without_a_setting(self):
        for config in (None, {}, {"enabled": True}, {"enabled": True, "effort": "unknown"}):
            self.assertEqual(sent(config), ({}, {}))

    def test_sends_the_chosen_level(self):
        for effort in oaklm.EFFORTS:
            self.assertEqual(sent({"enabled": True, "effort": effort}), ({}, {"reasoning_effort": effort}))

    def test_turning_reasoning_off_sends_none(self):
        self.assertEqual(sent({"enabled": False}), ({}, {"reasoning_effort": "none"}))

    def test_leaves_the_level_out_for_a_model_without_reasoning(self):
        for model in ("nemotron-3-super-120b", "gpt-6.2-sol", "gpt-6.1-terra"):
            self.assertEqual(sent({"enabled": True, "effort": "high"}, model), ({}, {}))

    def test_a_model_added_later_takes_a_level(self):
        self.assertEqual(sent({"enabled": True, "effort": "low"}, "new-model"), ({}, {"reasoning_effort": "low"}))


if __name__ == "__main__":
    unittest.main()
