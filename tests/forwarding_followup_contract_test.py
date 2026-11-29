from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def body(path, start, end):
    return (ROOT / path).read_text(encoding='utf-8').split(start, 1)[1].split(end, 1)[0]


class ForwardingFollowupContracts(unittest.TestCase):
    def test_background_lease_is_scoped_to_the_active_run(self):
        panel = 'UI/SRPanel.m'
        gate = body(panel, '- (BOOL)forwardingEnvironmentIsAvailable {', '- (void)endForwardingBackgroundTask {')
        self.assertIn('!app.protectedDataAvailable', gate)
        self.assertIn('isEqual:self.smallGroupSession.currentRunID', gate)
        resign = body(panel, '- (void)resigningActive:', '- (void)enteredBackground:')
        self.assertIn('beginBackgroundTaskWithName:', resign)
        self.assertIn('entry.forwardingBackgroundToken != token', resign)
        self.assertIn('[entry.smallGroupSession becameInactive]', resign)
        active = body(panel, '- (void)becameActive:', '- (void)resigningActive:')
        self.assertIn('endForwardingBackgroundTask', active)
        self.assertNotIn('resumeRun:', active)

    def test_picker_surfaces_older_records_without_a_database_cutoff(self):
        ui = body('UI/SRLibraryScreens.m', '@implementation SRTargetPickerScreen', '- (BOOL)canAct')
        self.assertIn('24 * 60 * 60', ui)
        self.assertIn('24小时以前', ui)
        self.assertIn('记录暂不可用', ui)
        query = body('Core/SRStore.m', '- (NSDictionary<NSString *, NSDictionary *> *)libraryGroupHistoryForItem:', '#undef SRDeliveryOutcomeSQL')
        self.assertIn('t.account=? AND t.item_id=? AND t.version_id=?', query)
        self.assertNotIn('86400', query)
        self.assertIn('forwardingGroupsUnchecked:', query)
