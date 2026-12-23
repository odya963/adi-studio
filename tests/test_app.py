import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import agent, video


class TestApp(unittest.TestCase):
    def test_providers_registered(self):
        names = [p["name"] for p in agent.provider_status()]
        self.assertEqual(names, ["claude", "openai-compatible", "offline"])

    def test_offline_chat(self):
        result = agent.chat("مرحبا", "offline")
        self.assertEqual(result["provider"], "offline")
        self.assertIn("مرحبا", result["reply"])

    def test_video_plan_offline(self):
        result = agent.video_plan("قصة قصيرة", "offline")
        self.assertIn("title", result["plan"])
        self.assertTrue(result["plan"]["scenes"])

    def test_muse_video_honest_when_unconnected(self):
        result = video.muse_video_generate("test")
        if not result["connected"]:
            self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
