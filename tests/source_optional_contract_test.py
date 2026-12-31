"""Source-optional draft contracts (native behavior is in group_planner_test.m)."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
class SourceOptionalContract(unittest.TestCase):
    def test_draft_and_operations_are_separate(self):
        source = (ROOT / 'Core/SRConfiguration.m').read_text(encoding='utf-8')
        validate = source.split('+ (BOOL)validateDraft:', 1)[1]
        self.assertNotIn('@throw @"source required"', validate)
        requirements = source.split('+ (NSArray<NSString *> *)operationsRequirementsForDraft:', 1)[1].split('+ (BOOL)row:', 1)[0]
        self.assertIn('@"source_group"', requirements)
        self.assertIn('@"source_members"', requirements)
    def test_planner_excludes_only_present_source(self):
        source = (ROOT / 'Core/SRGroupPlanner.m').read_text(encoding='utf-8')
        preview = source.split('+ (NSDictionary *)previewWithRows:', 1)[1]
        self.assertIn('if (sourceID.length) [excluded addObject:sourceID]', preview)
        self.assertNotIn('setWithObject:snapshot[@"sourceGroup"]', preview)
        self.assertNotIn('Select a valid source group before generating rules', preview)
    def test_native_cases_cover_persistence_and_account_scope(self):
        source = (ROOT / 'tests/group_planner_test.m').read_text(encoding='utf-8')
        for evidence in ('sourceOptional', 'source-optional', 'activeRunsForAccount:', 'runProgressForRun:', '@"other-account"'):
            self.assertIn(evidence, source)
if __name__ == '__main__': unittest.main()
