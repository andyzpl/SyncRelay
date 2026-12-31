# 本轮宿主、分组与 UI 实现记录

## 已落地
- plist 使用 Filter.Classes = MMServiceCenter，取消 bundle 白名单。兼容性取决于注入器支持 Classes；手动注入仍先过只读 runtime 门禁。
- 门禁校验四类和现有 Reader selector/ABI 元数据，通过前不创建目录、数据库或入口。
- 配置保存和分组生成允许空母群；群同步 operations requirements 仍要求母群与来源成员。
- 首页六入口；分组、群同步和通用设置分开；活动任务读取当前账号持久 runs。
- 详情页进度条、七种计数、逐群记录；群同步继续复用原 run，结束经 cancelRun 二次确认保留在途。
- 消息库独立条目/版本/已保存目标分组选择、文本保存和显式任务冻结；不构造群同步来源。
- 最近发送时间来自真实 attempts，不把任务冻结时间算发送；当前是 item 全任务聚合。

## 明确未完成
- 消息库原生派发未接通，页面仅创建冻结任务，未开放开始发送；库任务现有 1–20 目标限制保留。
- 精确到目标分组的最近发送统计未完成；多分组统一任务和分组级进度未完成。
- 胶囊有模式和结束入口，但库消息执行未接通，故暂无真实库转发胶囊路径；结束入口进入活动任务详情执行二次确认。
- UIKit 无 Before/After 截图；UI 原生编译、iOS XCTest target 与真机验收均待完成。

## 本地证据
- 修改前 Python 237 项通过；修改后完整回归 261 项通过（最终运行见 .build-cache/round-final-tests.log）。
- 新增生产只读 SELECT 在 SQLite 实际执行；Objective-C 行为未由 Python 代验。
- 新增 bootstrap native fixture 已接既有 macOS CI 清单，但未触发 CI。
- 无母群原生用例加入已有 group_planner_test.m；iOS UI fixture 位于 tests/ios/SRLibraryUITests.m，未执行。
- NDK clang C 编译尝试缺 Windows CRT math.h/assert.h；Objective-C 语法脚本缺 clang Python 模块和所需 SDK/cache。
- 本地无 Theos/make/dpkg-deb/xcrun，WSL 无发行版。本轮未生成 DEB，未安装设备，未提交或推送。
