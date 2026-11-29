# 0.2.34 宿主自适应与转发入口修复

构建基线：origin/codex/closeout-package-20261118 @ bd7eea7。根工作区旧 operations-a 分支不代表已有转发能力；本包保留新版消息库原生 startLibraryTask 链路及可配置目标上限，无新增 20 群限制。

- Filter.Classes=MMServiceCenter，bundle ID 不参与 admission；注入器需支持 Classes 或手动注入。只读 runtime 门禁通过前不建目录/数据库/入口。
- 无母群可保存和生成目标分组，群同步启用仍要求母群和来源成员；自动补位和自定义分组语义保留。
- 首页六入口，当前账号持久活动批次读取并复用现有详情；进度条使用统一 runSummary；继续仅处理原run未尝试项。
- 详情结束使用cancel保留在途结果，移除停止观察的旧end按钮；历史入口仍只读。
- 消息库选组页补当前消息任务聚合最近时间与四类计数，原生派发和版本/身份确认不变。
- 胶囊按真实sourceKind显示消息库转发或群同步，结束确认重核账号/run。

本地Python 473项通过，生产SQL SQLite聚焦通过，diff --check通过。GitHub原生/DEB结果以绑定SHA的Actions记录为准。UIKit视觉和真机验收由用户完成，不将构建视为设备验收。未改schema、不删除数据。
