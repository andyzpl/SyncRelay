from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class ProgressDetailContractTests(unittest.TestCase):
    def test_factories_and_projection_are_declared(self):
        header=(ROOT/'UI/SRPlanScreens.h').read_text(encoding='utf-8')
        self.assertIn('SRActiveTasksController',header)
        self.assertIn('SRRunProgressController',header)
        self.assertIn('SRReadonlyHistoryController',header)
        ui=(ROOT/'UI/SRPlanScreens.m').read_text(encoding='utf-8')
        self.assertIn('runProgressForRun:',ui)
        self.assertIn('pauseForAccount:',ui)
        self.assertIn('resumeRun:',ui)
        self.assertIn('cancelRun:self.runID account:self.account',ui)
        self.assertIn('结束此批次？', ui)
        self.assertIn('UIProgressView', ui)
        self.assertIn('activeRunsForAccount:', ui)
        self.assertNotIn('ca,@"active"', ui)
        for key in ('pending','submitting','submitted','confirmed','failed','uncertain','cancelled'):
            self.assertIn('@"'+key+'"',ui)
    def test_capsule_end_hook_is_exposed(self):
        h=(ROOT/'UI/SRFloatingProgress.h').read_text(encoding='utf-8')
        self.assertIn('endAction',h)
if __name__=='__main__': unittest.main()

class GuardedProgressTests(unittest.TestCase):
    def test_end_preserves_observation_and_requires_confirmation(self):
        source=(ROOT/'UI/SRPlanScreens.m').read_text(encoding='utf-8').split('@interface SRRunProgressScreen',1)[1]
        self.assertIn('cancelRun:self.runID account:self.account',source)
        self.assertNotIn('endRun:',source)
        self.assertIn('结束此批次？',source)
        self.assertIn('if (![self verified] || self.readOnly || !self.session)',source)
        self.assertIn('activeRunsForAccount:self.account',source)
    def test_history_readonly_propagates(self):
        source=(ROOT/'UI/SRPlanScreens.m').read_text(encoding='utf-8')
        self.assertIn('screen.readOnly = self.readOnly;',source)
        self.assertIn('screen.readOnly = YES;',source)
        self.assertIn('- (void)ruleActions:(NSDictionary *)rule {\n    if (self.readOnly)',source)
    def test_mode_survives_progress_projection(self):
        source=(ROOT/'Core/SRExecutionProgress.m').read_text(encoding='utf-8')
        self.assertIn('@"mode": [status[@"mode"]',source)
        capsule=(ROOT/'UI/SRFloatingProgress.m').read_text(encoding='utf-8')
        for text in ('消息库转发','群同步','endPressed','self.endAction()'):
            self.assertIn(text,capsule)
