"""Legacy panel contracts for the restored direct settings workflow."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class HomeWorkflowTests(unittest.TestCase):
    def test_legacy_panel_order_and_actions(self):
        panel = (ROOT / "UI/SRPanel.m").read_text(encoding="utf-8")
        self.assertIn("self.title = @\"SyncRelay 转发\"", panel)
        self.assertIn("static const NSInteger sections[] = {1, 2, 3, 4, 0};", panel)
        self.assertIn("return 5;", panel)
        self.assertNotIn("pageMode", panel)
        self.assertIn("[self loadAccount];", panel)
    def test_group_actions_remain_available(self):
        panel = (ROOT / "UI/SRPanel.m").read_text(encoding="utf-8")
        self.assertIn("[self chooseExclusions];", panel)
        self.assertIn("[self autoGroup];", panel)
        self.assertIn("[self addRule];", panel)
        self.assertIn("[self checkAccount]", panel)
        for start, end in (("- (void)addRule {", "- (BOOL)checkDraft:"), ("- (void)autoGroup {", "- (void)previewGroups:")):
            body = panel.split(start, 1)[1].split(end, 1)[0]
            self.assertNotIn("先选择母群", body)
            self.assertNotIn("先设置统一转发条件", body)
        self.assertIn("if (sourceID.length) [excluded addObject:sourceID];", panel)
    def test_legacy_headers_and_account_reload(self):
        panel = (ROOT / "UI/SRPanel.m").read_text(encoding="utf-8")
        for title in ("来源设置", "发送间隔", "目标群与规则", "源消息与计划", "更多设置"):
            self.assertIn(title, panel)
        self.assertIn("if (self.dirty)", panel)
        self.assertIn("账号无法核对或已经改变，请重新读取", panel)
if __name__ == "__main__": unittest.main()
