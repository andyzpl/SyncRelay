# 0.2.35 页面与悬浮入口修复
- 活动任务使用与其他页面一致的 InsetGrouped，保留同一导航栈，不改为额外全屏modal。
- 空闲悬浮入口恢复中文“同步”；运行时继续显示“消息库转发 / 群同步”及状态。
- Reader 将8.0.80纳入只读候选，仍逐次验证selector/ABI和账号；未放开8.0.80发送/接收器版本门禁，不代表完整版本真机适配。
- adapter native fixture覆盖8.0.80读取、群列表、账号切换和缺类；UIKit fixture检查活动列表InsetGrouped和中文入口。
- 本地Python477项通过，设备视觉由用户验收。

## UIKit 测试夹具补充核验

- 基线：`host-adaptive-build`，修改前提交 `0a61234`。修改导航测试、截图夹具与本文档，生产代码保持不变。
- 转发缩略图夹具先完成 window、navigation、列表和详情表格布局，校验列表首行可见、详情页绑定 `fixture-account / record-1`、详情首行可见且 cell 已装配，再等待真实本地图片。保留非 symbol 图片、48pt maximum/reserved、6pt cornerRadius 与 resign masking 断言。未装配 cell 的失败现在由独立断言定位。
- 活动任务的 `UITableViewStyleInsetGrouped` 断言移到导航测试入口，先于全部 forwarding 测试调用输出明确 PASS，避免后续中止遮蔽样式检查。
- 已搜索现有 8 份 `.log`：发现历史 Python 契约失败记录，未找到 UIKit forwarding thumbnail 失败原文。布局时序仍是待验证的候选原因，需原生失败日志核对。
- 只读核对：暂停详情保留“继续未发（只发未尝试项）”和“结束当前任务”；继续与结束路径重新校验 run/account，在途项阻止继续；空闲悬浮入口及现有 UIKit 夹具使用中文“同步”。本次未修改这些生产路径。
- 本地验证：Python 聚焦 `active_tasks_contract_test`、`forwarding_records_test`、`local_image_preview_test`、`ui_redesign_spec_contract_test` 共 42 项通过；完整 `python -m unittest discover -s tests -p "*test.py"` 共 477 项通过；`git diff --check` 通过。
- 当前为 Windows，未安装 `xcrun`、`xcodebuild`，UIKit 原生执行与截图待 GitHub/macOS 环境核验。本次未触发 CI、打包、安装、提交或推送。

GitHub UIKit 日志需依次核对以下文本，并确认测试入口完整完成、runner 正常退出；此处记录待核对文本：

```text
PASS: active tasks use UITableViewStyleInsetGrouped before forwarding thumbnail tests
PASS: forwarding thumbnail fixture mounts the bound detail and makes its first row visible
PASS: frozen forwarding detail uses a 48pt rounded local thumbnail and masks on resign
```

中文悬浮入口的既有 UIKit 断言需同时通过，对应文本：

```text
PASS: native UIKit idle, running, edge docking, restore, paused and ended projections
```

- 已将 `tests/ios/SRTestApp.m` 首页行数及逐行可见性检查同步为 6 行。截图沿用 runner 约定的 `after-home-five-entrances.png` 历史文件名，避免破坏证据收集契约；内容按当前六入口验收。该补充尚待原生 UIKit 执行。
