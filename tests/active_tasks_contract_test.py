"""Active tasks source contracts; native queries/UI remain separate gates."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
UI = (ROOT / 'UI/SRPlanScreens.m').read_text(encoding='utf-8')
STORE = (ROOT / 'Core/SRStore.m').read_text(encoding='utf-8')
class ActiveTasksContractTests(unittest.TestCase):
    def test_home_has_six_fixed_destinations(self):
        self.assertIn('{SRHomeActiveTasks, 1, 0, 2, SRHomeForwardingRecords, 3}[path.row]', UI)
        self.assertIn('SRHomeActiveTasks = 5', (ROOT / 'UI/SRPlanScreens.h').read_text(encoding='utf-8'))
        self.assertNotIn('@"先设置母群"', UI)
    def test_active_query_is_account_scoped_read_only_and_unlimited(self):
        query = STORE.split('- (NSArray<NSDictionary *> *)activeRunsForAccount:', 1)[1].split('- (NSArray *)historyForRule:', 1)[0]
        for token in ('x.account=?', 'AS planID', 'AS ruleID', 'transaction:NO', "'running','paused','awaiting_resume'", "d.state='submitting'"):
            self.assertIn(token, query)
        self.assertNotIn('LIMIT', query)
        self.assertNotIn('UPDATE ', query)
    def test_screen_reuses_bound_detail(self):
        screen = UI.split('@implementation SRActiveTasksScreen', 1)[1].split('@end', 1)[0]
        self.assertIn('activeRunsForAccount:self.account', screen)
        self.assertIn('SRCreateRunDetail(self.store, self.execution, self.account, self.verifyAccount, run[@"planID"], run[@"ruleID"], run[@"id"])', screen)
        self.assertIn('UIApplicationWillResignActiveNotification', screen)
        self.assertNotIn('startRule:', screen)
    def test_detail_uses_projection_progress_and_source_mode(self):
        detail = UI.split('@implementation SRRunDetailScreen', 1)[1]
        for token in ('UIProgressViewStyleDefault', '[SRRunProjection runSummary:run]', 'processed / total', 'self.envelope[@"sourceKind"]', '@"消息库转发"', '@"群同步"', 'historyActions', '@"cancel"'):
            self.assertIn(token, detail)
if __name__ == '__main__':
    unittest.main()
