"""Source-optional grouping contracts; native behavior lives in group_planner_test.m."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SourceOptionalContracts(unittest.TestCase):
    def text(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_rules_do_not_require_source_but_members_still_do(self):
        configuration = self.text("Core/SRConfiguration.m")
        validation = configuration.split("+ (BOOL)validateDraft:", 1)[1]
        self.assertIn('if (!source.count && senders.count) @throw @"source required";', validation)
        self.assertNotIn("senders.count || rules.count", validation)
        self.assertIn('if (source.count && ![self row:source group:YES])', validation)

    def test_operations_still_require_source_and_members(self):
        operations = self.text("Core/SRConfiguration.m").split("+ (NSArray<NSString *> *)operationsRequirementsForDraft:", 1)[1].split("+ (BOOL)row:", 1)[0]
        self.assertIn('if (![self row:draft[@"sourceGroup"] group:YES]) [missing addObject:@"source_group"];', operations)
        self.assertIn("senders.count > 0", operations)
        self.assertIn('if (!membersValid) [missing addObject:@"source_members"];', operations)

    def test_preview_validates_without_source_gate_and_never_inserts_nil(self):
        planner = self.text("Core/SRGroupPlanner.m")
        preview = planner.split("executionLimit:(NSUInteger)executionLimit error:(NSError **)error {", 2)[2]
        self.assertIn("if (![SRConfiguration validateDraft:snapshot error:NULL])", preview)
        self.assertNotIn('![snapshot[@"sourceGroup"] count]', preview)
        self.assertNotIn('setWithObject:snapshot[@"sourceGroup"][@"id"]', preview)
        self.assertIn('NSString *sourceID = snapshot[@"sourceGroup"][@"id"];', preview)
        self.assertIn("if (sourceID.length) [excluded addObject:sourceID];", preview)

    def test_topup_custom_and_unbounded_grouping_are_preserved(self):
        planner = self.text("Core/SRGroupPlanner.m")
        self.assertIn('if (topUp && ![rule[@"origin"] isEqual:@"custom"]) {', planner)
        self.assertIn("MIN(capacity, executionLimit)", planner)
        self.assertIn("BOOL custom = (intent == SRGroupingIntentCustom);", planner)
        self.assertIn('if (!custom) created[@"capacity"] = @(size);', planner)
        self.assertEqual(re.findall(r"(?<![0-9])20(?![0-9])", planner), [])

    def test_native_regression_is_wired(self):
        native = self.text("tests/group_planner_test.m")
        self.assertIn("static void testSourceOptionalGrouping(void)", native)
        self.assertIn("        testSourceOptionalGrouping();", native)
        for marker in ('@"source_group", @"source_members"', 'targetIDs(configured).count == 37',
                       'topped[@"topUpCount"] isEqual:@63', 'custom[@"topUpCount"] isEqual:@0',
                       'operationsRequirementsForDraft:ready].count == 0'):
            self.assertIn(marker, native)


if __name__ == "__main__":
    unittest.main()
