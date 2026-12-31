"""Source contracts for the adaptive build; not native UIKit/device evidence."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / '.build-cache/host-adaptive-build'
SOURCE_PATH = BUILD / 'UI/SRLibraryScreens.m'
if not SOURCE_PATH.exists():
    SOURCE_PATH = ROOT / 'UI/SRLibraryScreens.m'
SOURCE = SOURCE_PATH.read_text(encoding='utf-8')
HEADER_PATH = BUILD / 'UI/SRLibraryScreens.h'
if not HEADER_PATH.exists():
    HEADER_PATH = ROOT / 'UI/SRLibraryScreens.h'
HEADER = HEADER_PATH.read_text(encoding='utf-8')
PICKER = SOURCE.split('@implementation SRTargetPickerScreen', 1)[1].split('@end', 1)[0] if '@implementation SRTargetPickerScreen' in SOURCE else SOURCE


@unittest.skipUnless('@implementation SRTargetPickerScreen' in SOURCE, 'adaptive library picker fixture is not present in this checkout')
class LibraryRecencyContracts(unittest.TestCase):
    def test_item_identity_uses_private_factory_without_public_breakage(self):
        self.assertIn('SRCreateItemTargetPicker(self.store, self.account, self.item,', SOURCE)
        self.assertIn('screen.itemID = itemID;', SOURCE)
        self.assertNotIn('SRCreateItemTargetPicker', HEADER)
        for name in ('SRCreateTargetPicker', 'SRCreateGroupedTargetPicker'):
            declaration = re.search(r'UIViewController \*' + name + r'\([^;]+;', HEADER).group()
            self.assertNotIn('itemID', declaration)
            self.assertIn(name + '(SRStore *store, NSString *account, BOOL (^verifyAccount)(void),', SOURCE)

    def test_recency_is_core_projection_not_freeze_or_n_plus_one(self):
        method = PICKER.split('- (void)reloadItemRecency {', 1)[1].split('- (void)reloadGroups', 1)[0]
        self.assertIn('libraryItemSendStats:self.itemID account:self.account error:NULL', method)
        self.assertIn('stats[@"lastActivityAt"]', method)
        self.assertIn('if (!self.itemID.length || ![self verified]) return;', method)
        for forbidden in ('created_at', 'createdAt', 'libraryTasksForItem', 'summaryForRun', 'sqlite'):
            self.assertNotIn(forbidden, method)
        self.assertIn('发送统计读取失败', method)
        self.assertIn('if (!stats)', method)

    def test_all_recency_bands_and_outcomes_are_visible(self):
        for label in ('24小时内', '24小时以前', '无记录', '时间待核对', '已提交', '已确认送达', '失败', '未知', 'submitted', 'confirmed', 'failed', 'uncertain'):
            self.assertIn(label, PICKER)
        self.assertIn('last > 0', PICKER)
        self.assertIn('<= 24 * 60 * 60', PICKER)
        self.assertIn('last > now ? @"时间待核对"', PICKER)
        self.assertIn('当前消息全部任务（非所选分组统计）', PICKER)
        self.assertIn('[self reloadItemRecency];', PICKER)
        background = PICKER.split('- (void)resigningActive:', 1)[1].split('- (void)becameActive:', 1)[0]
        self.assertIn('self.itemRecency = nil;', background)

    def test_stats_do_not_hide_empty_group_setup_or_dynamic_limit(self):
        footer = PICKER.split('titleForFooterInSection:', 1)[1].split('- (UITableViewCell *)', 1)[0]
        self.assertNotIn('if (self.problem || !self.rules.count)', footer)
        self.assertIn(': self.itemRecency;', footer)
        self.assertIn('去群分组', PICKER)
        self.assertIn('if (!self.rules.count) return self.openGroups ? 2 : 1;', PICKER)
        self.assertIn('self.openGroups(self);', PICKER)
        self.assertIn('self.store.forwardingTargetLimit', PICKER)
        self.assertIn('targets.count > limit', PICKER)
        self.assertNotIn('targets.count > 20', SOURCE)
        self.assertNotIn('subarrayWithRange', PICKER)

    def test_native_forwarding_and_confirmation_guards_are_preserved(self):
        for token in ('createAndStartForwardToGroups:', 'targetGroups:confirmedGroups version:version',
                      'detail.navigationController.topViewController != detail',
                      '[detail.entry[@"current_version_id"] isEqual:version]',
                      '[self.session startLibraryTask:task account:self.account error:&error]', 'self.session'):
            self.assertIn(token, SOURCE)
        for forbidden in ('startLibraryTask:', 'createLibraryTaskForAccount:'):
            self.assertNotIn(forbidden, PICKER)


if __name__ == '__main__':
    unittest.main()
