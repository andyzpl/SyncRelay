"""Source/plist contracts only; native gate behavior lives in bootstrap_host_gate_test.m."""
from pathlib import Path
import plistlib
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BootstrapContracts(unittest.TestCase):
    def test_filter_has_class_selection_without_bundle_whitelist(self):
        with (ROOT / 'SyncRelay.plist').open('rb') as stream:
            value = plistlib.load(stream)
        self.assertEqual({'Classes': ['MMServiceCenter']}, value['Filter'])

    def test_unknown_bundle_com_tencent_qy_does_not_participate_in_admission(self):
        unknown_bundle = 'com.tencent.qy'
        plist = (ROOT / 'SyncRelay.plist').read_text(encoding='utf-8')
        gate = (ROOT / 'Adapter/SRHostGate.m').read_text(encoding='utf-8')
        bootstrap = (ROOT / 'Tweak/SRBootstrap.m').read_text(encoding='utf-8')
        self.assertNotIn('com.tencent', plist)
        for source in (gate, bootstrap):
            self.assertNotIn('bundleIdentifier', source)
            self.assertNotIn(unknown_bundle, source)
        self.assertEqual({'Classes': ['MMServiceCenter']},
                         plistlib.loads(plist.encode('utf-8'))['Filter'])

    def test_gate_precedes_all_bootstrap_side_effects(self):
        source = (ROOT / 'Tweak/SRBootstrap.m').read_text(encoding='utf-8')
        body = source.split('static void SRInitialize(void)', 1)[1]
        self.assertNotIn('bundleIdentifier', source)
        self.assertNotIn('com.tencent.xin', source)
        gate = body.index('if (!SRHostGateAllowsBootstrap(')
        self.assertIn('return NSClassFromString(name); })) return;', body)
        for effect in ('dispatch_async', 'URLsForDirectory:', 'createDirectoryAtURL:',
                       'enablePersistenceAtPath:', '[[SRStore alloc]',
                       'recoverInterruptedRuns:', 'SRShowSettings('):
            self.assertLess(gate, body.index(effect))

    def test_gate_uses_only_existing_reader_selector_inventory(self):
        gate = (ROOT / 'Adapter/SRHostGate.m').read_text(encoding='utf-8')
        reader = (ROOT / 'Adapter/SRWeChatReader.m').read_text(encoding='utf-8')
        names = re.findall(r'SRHostMethod\([^,]+, @"([^"]+)"', gate)
        self.assertEqual(9, len(names))
        for name in names:
            self.assertIn('@"' + name + '"', reader)
        self.assertIn('class_getInstanceMethod', gate)
        self.assertIn('class_getClassMethod', gate)
        for active in ('objc_msgSend', 'NSInvocation', 'SRReadObject(',
                       'methodSignatureForSelector:', 'NSFileManager', 'SRStore', 'UIKit'):
            self.assertNotIn(active, gate)


if __name__ == '__main__':
    unittest.main()
