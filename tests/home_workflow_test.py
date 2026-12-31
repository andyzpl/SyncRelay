"""Source contracts only; no UIKit rendering or native dispatch evidence."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
class HomeWorkflowTests(unittest.TestCase):
    def test_home_order(self):
        panel = (ROOT / 'UI/SRPanel.m').read_text(encoding='utf-8')
        self.assertIn('@[@"进行中的任务", @"消息库转发", @"群同步", @"群分组", @"转发记录", @"设置"]', panel)
        self.assertIn('SRActiveTasksController(self.store', panel)
        self.assertIn('SRReadonlyHistoryController(self.store', panel)
    def test_group_actions_have_no_source_prerequisite(self):
        panel = (ROOT / 'UI/SRPanel.m').read_text(encoding='utf-8')
        for start, end in (('- (void)addRule {', '- (BOOL)checkDraft:'), ('- (void)autoGroup {', '- (void)previewGroups:')):
            body = panel.split(start, 1)[1].split(end, 1)[0]
            self.assertNotIn('先选择母群', body)
            self.assertNotIn('先设置统一转发条件', body)
        self.assertIn('if (sourceID.length) [excluded addObject:sourceID];', panel)
    def test_library_entry_uses_only_saved_groups_not_source(self):
        panel = (ROOT / 'UI/SRPanel.m').read_text(encoding='utf-8')
        entry = panel.split('if (path.row == 1) {\n            if (self.dirty)', 1)[1].split('if (path.row == 2)', 1)[0]
        self.assertIn('SRLibraryController(', entry)
        self.assertNotIn('sourceGroup', entry)
        self.assertNotIn('senders', entry)
    def test_modes_separate_sync_groups_and_common_settings(self):
        panel = (ROOT / 'UI/SRPanel.m').read_text(encoding='utf-8')
        self.assertIn('if ([self.pageMode isEqual:@"groups"]) return @[@3];', panel)
        self.assertIn('if ([self.pageMode isEqual:@"sync"]) return @[@1, @4];', panel)
        self.assertIn('return @[@2, @0];', panel)
if __name__ == '__main__': unittest.main()
