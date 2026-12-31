"""Run with Hermes installed: python -m unittest test_plugin"""

import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("oaklm_plugin", Path(__file__).with_name("__init__.py"))
oaklm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oaklm)


def sent(reasoning_config, model="deepseek-v4.1-flash-1214"):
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

    def test_a_model_added_later_takes_a_level(self):
        self.assertEqual(sent({"enabled": True, "effort": "low"}, "new-model"), ({}, {"reasoning_effort": "low"}))


class PictureTest(unittest.TestCase):
    def test_names_the_models_that_read_pictures(self):
        from providers import get_provider_profile

        capabilities = get_provider_profile("oaklm").model_capabilities
        blind = {model for model, able in capabilities.items() if not able["supports_vision"]}
        self.assertEqual(blind, {"deepseek-v4-pro-0813", "glm-5.3"})
        self.assertEqual(set(capabilities), set(oaklm.MODELS))


if __name__ == "__main__":
    unittest.main()
