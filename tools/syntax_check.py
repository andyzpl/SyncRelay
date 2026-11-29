"""Optional Windows check using an explicitly supplied SDK/libclang cache."""
import argparse
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cache', required=True, type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
cache = args.cache.resolve()
sys.path.insert(0, str(cache / 'python-tools'))
from clang import cindex

sdk = cache / 'syntax/iPhoneOS16.5.sdk'
resources = cache / 'python-tools/ziglang/lib/include'
index = cindex.Index.create()
results = []
for arch in ('arm64', 'arm64e'):
    flags = ['-target', f'{arch}-apple-ios15.0', '-isysroot', str(sdk),
             '-isystem', str(sdk / 'usr/include'), '-isystem', str(resources),
             '-isystem', str(sdk / 'usr/include/pthread'),
             '-F', str(sdk / 'System/Library/Frameworks'), '-I', str(root),
             '-fobjc-arc', '-fblocks', '-Wall', '-Wextra', '-Werror']
    for file in ('Adapter/SRHostGate.m', 'Core/SRStore.m', 'Core/SRConfiguration.m', 'Core/SRSelection.m', 'Core/SRGroupPlanner.m',
                 'Core/SRSourceMessage.m', 'Core/SRImageAssetStore.m', 'Core/SRMediaAlertState.m', 'Core/SRSourceCapture.m', 'Core/SRRunner.m', 'Core/SRRelayCoordinator.m',
                 'Adapter/SRRuntime.m', 'Adapter/SRWeChatImageSource.m', 'Adapter/SRWeChatReader.m', 'Adapter/SRWeChatReceiver.m', 'Adapter/SRSourceTimeProbe.m', 'Adapter/SRWeChatSendProbe.m',
                 'Adapter/SRWeChatTextSendAdapter.m', 'Adapter/SRWeChatTextSendHost.m', 'Adapter/SRWeChatImageSendProbe.m',
                 'Adapter/SRWeChatImageSendHost.m', 'Adapter/SRWeChatImageMaterial.m',
                 'Adapter/SRSmallGroupSession.m', 'Core/SRExecutionProgress.m', 'UI/SRFloatingProgress.m',
                 'Core/SRRunProjection.m',
                 'Core/SRMediaProjection.m', 'UI/SRLibraryScreens.m', 'Core/SRLibraryIntake.m', 'Adapter/SRMessageMenuHook.m', 'Adapter/SRMenuABIProbe.m',
                 'Adapter/SRWeChatSettingsEntry.m', 'Core/SREntryPreferences.m', 'Core/SRRuntimeLog.m',
                 'UI/SRPanel.m', 'UI/SRPlanScreens.m', 'UI/SRSettingsFallback.m',
                 'Tweak/SRBootstrap.m', 'tests/store_test.m', 'tests/adapter_test.m',
                 'tests/relay_pipeline_test.m', 'tests/relay_coordinator_test.m', 'tests/automatic_progress_test.m', 'tests/small_group_session_test.m', 'tests/group_planner_test.m',
                 'tests/receive_test.m', 'tests/source_time_probe_test.m', 'tests/plan_queries_test.m', 'tests/send_probe_test.m',
                 'tests/single_text_send_adapter_test.m', 'tests/text_send_host_test.m',
                 'tests/ios/SRFloatingProgressTests.m', 'tests/ios/SRNavigationTests.m', 'UI/SRNavigationController.m',
                 'tests/image_source_test.m', 'tests/image_asset_test.m', 'tests/library_test.m', 'tests/library_task_test.m', 'tests/media_budget_test.m', 'tests/image_send_probe_test.m', 'tests/image_send_host_test.m', 'tests/settings_entry_test.m', 'tests/runtime_log_test.m', 'tests/run_projection_test.m', 'tests/media_projection_test.m', 'tests/library_intake_test.m', 'tests/library_intake_lifecycle_test.m', 'tests/message_menu_hook_test.m', 'tests/menu_abi_probe_test.m'):
        unit = index.parse(str(root / file), args=flags)
        diagnostics = [str(d) for d in unit.diagnostics]
        passed = not any(d.severity >= cindex.Diagnostic.Warning for d in unit.diagnostics)
        results.append(dict(arch=arch, file=file, passed=passed, diagnostics=diagnostics))
        print(f'{"PASS" if passed else "FAIL"} {arch} {file}')
        for diagnostic in diagnostics:
            print(diagnostic)
output = root / '.build-cache'
output.mkdir(exist_ok=True)
(output / 'syntax-report.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print('Syntax check only; no linking, package build or device behavior verified.')
sys.exit(0 if all(r['passed'] for r in results) else 1)
