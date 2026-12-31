"""Source contracts only; native UIKit behavior lives in ios/SRLibraryUITests.m."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'UI/SRLibraryScreens.m').read_text(encoding='utf-8')

class LibraryUIContracts(unittest.TestCase):
    def test_library_identity_is_not_a_group_source(self):
        for forbidden in ('sqlite', 'sourceGroup', '@"sender"', '@"messageID"', 'createPlanFromConfiguration'):
            self.assertNotIn(forbidden, SOURCE)
        self.assertIn('libraryItemsForAccount:self.account', SOURCE)
        self.assertIn('libraryItem:self.item[@"id"] account:self.account', SOURCE)

    def test_group_freeze_rejects_oversize_without_truncation(self):
        self.assertIn('if (targets.count > 20)', SOURCE)
        self.assertNotIn('subarrayWithRange', SOURCE)

    def test_freeze_never_starts_dispatch(self):
        self.assertIn('createLibraryTaskForAccount:account item:itemID version:versionID', SOURCE)
        for forbidden in ('startLibraryTask:', 'resumeRun:', 'submitDelivery:', 'claimNextForRun:'):
            self.assertNotIn(forbidden, SOURCE)
        self.assertIn('任务已创建（未发送）', SOURCE)
        self.assertIn('confirmationID = NSUUID.UUID.UUIDString', SOURCE)

    def test_confirmation_rechecks_account_and_saved_groups(self):
        self.assertIn('[screen guardAccount]', SOURCE)
        self.assertIn('[current isEqual:savedConfiguration]', SOURCE)
        self.assertIn('self.configuration[@"rules"]', SOURCE)
        self.assertIn('frozenTargets', SOURCE)
        self.assertIn('去群分组', SOURCE)

    def test_stats_use_core_projection_not_task_creation_time(self):
        self.assertIn('libraryItemSendStats:row[@"id"] account:self.account', SOURCE)
        self.assertIn('stats[@"lastActivityAt"]', SOURCE)
        self.assertNotIn('stats[@"createdAt"]', SOURCE)
        for label in ('24小时内', '24小时以前', '无记录', 'submitted', 'confirmed', 'failed', 'uncertain'):
            self.assertIn(label, SOURCE)
        self.assertIn('发送统计读取失败', SOURCE)
        self.assertIn('当前消息全部任务（非所选分组统计）', SOURCE)
        self.assertIn('libraryItemSendStats:self.item[@"id"] account:self.account', SOURCE)

    def test_text_save_uses_existing_api_and_hides_background_content(self):
        self.assertIn('createLibraryItemForAccount:account kind:@"text"', SOURCE)
        self.assertIn('UIApplicationWillResignActiveNotification', SOURCE)
        self.assertIn('self.rows = @[]; self.configuration = nil;', SOURCE)

if __name__ == '__main__':
    unittest.main()
