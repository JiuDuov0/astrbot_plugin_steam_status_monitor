# Steam 状态监控 · Custom

[![Version](https://img.shields.io/badge/version-4.13.1--custom-blue)](https://github.com/JiuDuov0/astrbot_plugin_steam_status_monitor)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![AstrBot](https://img.shields.io/badge/AstrBot-%3E%3D4.24.2-purple)](https://github.com/AstrBotDevs/AstrBot)

基于 AstrBot 的 Steam 玩家状态监控插件。定期查询玩家状态，在群聊推送游戏和成就通知，同时提供游戏库变化播报、价格查询、排行榜与 LLM 工具。

- 定制版作者：[JiuDuo](https://github.com/JiuDuov0)
- 定制版仓库：[JiuDuov0/astrbot_plugin_steam_status_monitor](https://github.com/JiuDuov0/astrbot_plugin_steam_status_monitor)
- 版本：`4.13.1-custom`
- 上游项目：[Maoer233/astrbot_plugin_steam_status_monitor](https://github.com/Maoer233/astrbot_plugin_steam_status_monitor)

## 功能

- **状态与通知**：按群监控 Steam 玩家，上线、下线、开始及结束游戏时按配置推送；支持成就通知、文本和图片、静默时段。
- **多群管理**：同一 SteamID 可以由一个群主监控，其他群通过联动路由接收通知，避免重复轮询。
- **游戏库变化**：独立检测新入库和移出，支持详细卡片或分页合并图、过滤、抖动抑制及失败补发。
- **查询与排行**：查询 Steam 游戏详情、价格、本人游戏库、玩家状态及游戏时长排行榜；支持每日排行推送。
- **LLM 工具**：可查询插件信息；管理员可通过 AI 添加 SteamID 或申请移除，移除必须由发起人再次确认。
- **管理页面**：在 AstrBot WebUI 中管理群、绑定、插件设置及 QQ 官方机器人指令面板。

## 安装与快速开始

1. 在 AstrBot 插件管理中安装本仓库，并确认 AstrBot 版本不低于 `4.24.2`。
2. 在插件配置中填写 [Steam Web API Key](https://steamcommunity.com/dev/apikey)。按需配置 [SteamGridDB API Key](https://www.steamgriddb.com/profile/preferences/api) 和 [IsThereAnyDeal API Key](https://isthereanydeal.com/apps/)，分别用于封面和价格查询。
3. 确认被监控账号的 Steam 游戏详情公开。在目标群由管理员添加玩家并启动监控：

   ```text
   /steam addid <SteamID、好友码或个人资料链接>
   /steam on
   ```

   需要绑定用户时可使用 `/steam addid <SteamID> @用户 [备注名]`。官方 QQ 机器人使用用户和群 OpenID，不是普通 QQ 号或群号。
4. 在群内使用 `/steam list` 查看玩家状态，或在 AstrBot 插件详情中打开本插件管理页面。

依赖由 `requirements.txt` 声明。游戏、商店及封面请求需要对应的网络访问；按需在插件配置中启用代理。首次启动可在后台下载字体包，进度可通过 `/steam fonts` 查看。默认字体包来自[上游 Release](https://github.com/Maoer233/astrbot_plugin_steam_status_monitor/releases/tag/fonts-bundle)，以仓库内清单进行校验。

## 游戏库播报

游戏库使用独立后台任务，默认每 1800 秒同步一次，最小间隔 600 秒；不会因手动同步而重置后台计时。首次同步只建立基线，不播报已有游戏。同步失败或游戏详情不可见时不会将失败结果当作空库覆盖快照。

| 配置项 | 用途 | 默认值 |
| --- | --- | --- |
| `enable_owned_games_notify` | 新入库播报开关 | `false` |
| `enable_owned_games_removed_notify` | 移出播报开关，与新入库独立 | `false` |
| `owned_games_removed_confirmations` | 连续成功同步未出现的确认次数，范围 1–10 | `2` |
| `owned_games_poll_interval` | 游戏库轮询间隔（秒） | `1800` |
| `owned_games_include_free` | 包含玩过的免费游戏 | `true` |
| `owned_games_notify_style` | `auto` 自动选择、`detailed` 逐款卡片、`compact` 合并清单 | `auto` |
| `owned_games_auto_compact_threshold` | 自动切换合并图的数量阈值 | `3` |
| `owned_games_compact_page_size` | 合并图每页游戏数 | `8` |
| `owned_games_compact_max_pages` | 每轮合并图最多页数，超出部分不播报 | `3` |
| `owned_games_compact_cover_concurrency` | 合并图封面下载并发数 | `4` |
| `owned_games_max_per_notify` | 详细模式每轮最多渲染的卡片数，超出部分仅文本 | `5` |
| `owned_games_ignore_appids` | 入库和移出均忽略的 AppID，逗号分隔 | 空 |
| `owned_games_grace_days` | 移出后重新出现的入库抖动抑制窗口（天） | `7` |
| `owned_games_daily_budget` | 每日游戏库 API 调用预算 | `3000` |

开启示例：

```text
/steam set enable_owned_games_notify true
/steam set enable_owned_games_removed_notify true
/steam set owned_games_removed_confirmations 2
```

移出确认次数包含首次发现缺失的成功同步；失败不计数，游戏重新出现则取消待确认。检测结果仅说明游戏不在 Steam 接口当前返回的列表中，可能与授权、隐藏或接口变化有关，**不能判定退款或主动删除**。调整免费游戏包含范围也可能影响快照差异。

`/steam syncgames` 仅同步基线、不播报，并清除待确认的移出记录；`/steam syncgames now` 按开关播报新增和已确认移出。开关关闭期间仍会更新快照，之后开启不会追溯播报已写入快照的变化。

## 常用配置

| 配置项 | 说明 |
| --- | --- |
| `fixed_poll_interval` | 玩家状态固定轮询间隔（秒）；`0` 使用智能轮询 |
| `smart_poll_intervals` | 智能轮询间隔（分钟），默认 `1,3,5,10,20,30` |
| `game_filter_mode` / `game_filter_ids` | 全部、白名单或黑名单过滤及 AppID 列表 |
| `enable_game_start_notify` / `enable_game_end_notify` | 开始和结束游戏通知 |
| `enable_user_online_notify` / `enable_user_offline_notify` | 上线和下线通知，默认关闭 |
| `notify_send_text` / `notify_send_image` | 分别控制通知文本和图片 |
| `notify_quiet_hours` | 服务器本地时间的静默时段，如 `23,8`；`0,0` 关闭。静默时通知直接跳过，不会补发 |
| `enable_proxy` / `proxy_url` | 网络代理开关与地址 |
| `price_currency` / `price_region` / `price_compare_regions` | 价格主货币和查询地区 |
| `rank_push_hour` / `rank_push_minute` | 每日排行榜推送时间，默认 `08:30` |

完整配置、取值范围与是否需要重启，请以 AstrBot 插件配置页为准。API Key、机器人密钥等敏感配置请勿公开或提交到仓库。

## 指令

以下为主要指令；管理员操作受 AstrBot 指令权限设置约束。

| 指令 | 功能 |
| --- | --- |
| `/steam on` / `/steam off` | 启动或停止本群监控 |
| `/steam addid <SteamID> [@用户] [备注名]` | 添加玩家并可选绑定用户 |
| `/steam delid <SteamID> [群号]` | 移除监控关系 |
| `/steam list` / `/steam alllist [img\|text]` | 查看本群 / 所有群状态 |
| `/steamwho @用户` / `/在干嘛 @用户` | 查看绑定玩家状态 |
| `/steam game <AppID>` | 查询游戏详情 |
| `/steam price <游戏名或链接>` / `/steam px <游戏名>` | 查询价格；`px` 直接使用首个匹配 |
| `/steam mygames [关键词]` | 查询本人绑定的游戏库 |
| `/steam syncgames [now]` | 同步本群游戏库；`now` 允许播报 |
| `/steam rank [天数]` / `/steam allrank [天数]` | 查询本群 / 全群游玩时长排行 |
| `/steam rank_on [all\|list\|test\|del]` | 管理每日排行榜推送 |
| `/steam achievement_on` / `/steam achievement_off` | 启用或关闭本群成就推送 |
| `/steam BL [list\|del\|AppID]` | 管理游戏过滤名单 |
| `/steam achievement_blacklist [list\|names\|del]` | 查看或管理成就查询黑名单 |
| `/steam push_group <SteamID>` / `/steam delpush_group <SteamID> [群号]` | 添加或移除联动推送群 |
| `/steam config` / `/steam set <参数> <值>` | 查看或设置插件配置 |
| `/steam fonts [download\|clean]` | 查看、下载或清理字体包 |
| `/steam qq菜单同步` / `/steam qq菜单状态` / `/steam qq菜单删除` | 管理 QQ 官方机器人指令面板 |
| `/steam help` | 查看插件内帮助 |

`/steam rs`、`/steam clear_allids`、`/steam clear_groupids <群号>` 和 `/steam清除缓存` 会清理状态、名单或缓存，请确认影响后再执行。

## LLM 工具与移除确认

启用支持工具调用的 LLM 后，可直接询问本群玩家状态、绑定玩家状态、游戏详情或价格、排行和本人游戏库。`steam_owned_games` 只查询消息发送者本人绑定的游戏库；全群及部分管理状态查询仅限管理员。工具执行时仍检查 AstrBot 对原指令的权限及启用状态。

管理员可以让 LLM 在当前群添加 SteamID，或申请从当前群移除 SteamID。**移除申请不会立即执行**：同一管理员必须在原群于 5 分钟内亲自发送工具返回的 `/steam confirm_remove <确认码>`。请求保存在内存中，插件重启后失效；监控关系发生变化时需要重新申请。配置修改、清空数据等其他管理操作不通过 LLM 暴露。

## 数据与排查

- 持久化数据通常位于 AstrBot 的 `data/plugin_data/steam_status_monitor_V3/`。旧版本的 `data/steam_status_monitor/` 数据会在首次启动时复制迁移，旧目录保留。
- `owned_games.json` 保存各玩家 AppID 快照、待确认移出及待补发通知。排查前请先备份，不建议手动修改。
- 游戏库没有播报时，先检查功能开关、过滤名单、静默时段、Steam 游戏详情隐私设置及 `[游戏库]` 日志。手动执行不带 `now` 的同步不会播报。
- 网络超时或被限流时，可检查代理和 API 配置，并适当增大轮询间隔；请勿把 API Key 或日志中的敏感内容公开。

## 项目结构

- `main.py`：AstrBot 插件及 LLM 工具入口。
- `src/plugin/`：插件生命周期、配置和命令注册。
- `src/application/`：监控、游戏库、价格、排行和 LLM 服务。
- `src/presentation/`：命令、图片渲染和 WebUI 接口。
- `src/infrastructure/`：Steam 客户端、字体和持久化。
- `tests/`：单元与集成测试；更多设计记录见 [docs](docs/README.md)。

## 致谢与许可

本定制版基于 [Maoer](https://github.com/Maoer233) 的上游项目，感谢原作者及所有贡献者，包括 [@OLRainM](https://github.com/OLRainM)、[@e-legy](https://github.com/e-legy)、[@guairenwei](https://github.com/guairenwei) 和 [@Katsukizuki](https://github.com/Katsukizuki)。上游完整历史与贡献记录可在其[项目仓库](https://github.com/Maoer233/astrbot_plugin_steam_status_monitor)查看。

本项目使用 [MIT License](LICENSE)，保留上游版权声明。
