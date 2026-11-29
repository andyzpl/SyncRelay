from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class AdaptiveWorkflowTests(unittest.TestCase):
    def test_group_ui_does_not_require_source(self):
        source=(ROOT/'UI/SRPanel.m').read_text(encoding='utf-8')
        add=source.split('- (void)addRule',1)[1].split('- (BOOL)checkDraft:',1)[0]
        auto=source.split('- (void)autoGroup',1)[1].split('- (void)previewGroups:',1)[0]
        self.assertNotIn('先选择母群',add)
        self.assertNotIn('先设置统一转发条件',auto)
        self.assertIn('if (sourceID.length) [excluded addObject:sourceID]',add)
    def test_library_native_dispatch_and_dynamic_limit_remain(self):
        source=(ROOT/'UI/SRLibraryScreens.m').read_text(encoding='utf-8')
        self.assertIn('startLibraryTask:task account:self.account',source)
        self.assertNotIn('targets.count > 20',source)
        self.assertIn('forwardingTargetLimit',source)
    def test_capsule_uses_actual_source_kind(self):
        for path in ('Adapter/SRSmallGroupSession.m','Core/SRExecutionProgress.m','UI/SRFloatingProgress.m'):
            self.assertIn('sourceKind',(ROOT/path).read_text(encoding='utf-8'))
if __name__=='__main__': unittest.main()
