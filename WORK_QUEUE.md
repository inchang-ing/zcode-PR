# 贡献工作队列

生成时间：2026-12-03T05:18:25.365133+00:00

分数是调度规则，不是合并概率；缺关键核验时只能进入核验队列。来源核验有效期 24 小时。
仅调度外部仓库贡献，排除当前账号自有仓库；反馈分类可用 pr-action 修正。
探路预算 20 分钟；实际修复预算按任务评估。提交前仍执行 RULES.md 五查、终检和并发限制。

缓存 OPEN 数：74（仅跟踪范围；不是实时提交许可）。

| 类型 | 任务 | 阶段 | 分数 | 下一步 | 依据 |
| --- | --- | --- | --- | --- | --- |
| pr | [qdrant/qdrant-client#1694](https://github.com/qdrant/qdrant-client/pull/1694) | review | 90 | 存在已确认的合并冲突；同步分支后重新验证 | 存在已确认的合并冲突；同步分支后重新验证 |
| pr | [wandb/wandb#13336](https://github.com/wandb/wandb/pull/13336) | review | 90 | 存在已确认的合并冲突；同步分支后重新验证 | 存在已确认的合并冲突；同步分支后重新验证 |
| pr | [agentscope-ai/agentscope#3770](https://github.com/agentscope-ai/agentscope/pull/3770) | discussion | 20 | Current publishedf6ce2d24 observed. Historic explicit contributor-personal-review hold on prepared unpublished patch remains; delegated continuation is not a statement that the user personally reviewed it. No old local-test count asserted for this newer head. | Current publishedf6ce2d24 observed. Historic explicit contributor-personal-review hold on prepared unpublished patch remains; delegated continuation is not a statement that the user personally reviewed it. No old local-test count asserted for this newer head. |
| pr | [berriai/litellm#46262](https://github.com/berriai/litellm/pull/46262) | discussion | 20 | 当前021c260仅CLA、0 CheckRuns，旧6a18b73/4cb55382验证不是本tip证明。已纠正正文当前测试/全CI/自动评审勾选，改Part of避免误关含非流式问题的原issue；mixed reasoning保留仍未验证。需处理原issue先前认领与当前政策live proxy/provider全路由证明，不登记等待或扩大同仓投递。 | 当前021c260仅CLA、0 CheckRuns，旧6a18b73/4cb55382验证不是本tip证明。已纠正正文当前测试/全CI/自动评审勾选，改Part of避免误关含非流式问题的原issue；mixed reasoning保留仍未验证。需处理原issue先前认领与当前政策live proxy/provider全路由证明，不登记等待或扩大同仓投递。 |
| pr | [berriai/litellm#48309](https://github.com/berriai/litellm/pull/48309) | discussion | 20 | 已移除无法证明的账户本人审阅声明，保留真实AI工具披露；改Part of48299，因只改UI build pin，运行时镜像发布要求未解决。官方DockerHub index digest与diff匹配，未建立Docker build/完整安全覆盖，当前仅CLA无CheckRuns，不宣称全通过。 | 已移除无法证明的账户本人审阅声明，保留真实AI工具披露；改Part of48299，因只改UI build pin，运行时镜像发布要求未解决。官方DockerHub index digest与diff匹配，未建立Docker build/完整安全覆盖，当前仅CLA无CheckRuns，不宣称全通过。 |
| pr | [pydata/xarray#11759](https://github.com/pydata/xarray/pull/11759) | discussion | 20 | Current publishedce6fa26c observed. Historic explicit contributor-personal-review/own-rationale hold on prepared unpublished patch remains; no personal-review attestation supplied. No old local-test count asserted for this newer head. | Current publishedce6fa26c observed. Historic explicit contributor-personal-review/own-rationale hold on prepared unpublished patch remains; no personal-review attestation supplied. No old local-test count asserted for this newer head. |
| pr | [sphinx-doc/sphinx#14857](https://github.com/sphinx-doc/sphinx/pull/14857) | discussion | 20 | 准确CI正文稿已备好，原CI head未变，35例Linux对照工件核验完成。连接器保存正文403已停止；待已发出的单项gh正文保存授权。尚未改远端正文、未推代码或发评论。 | 准确CI正文稿已备好，原CI head未变，35例Linux对照工件核验完成。连接器保存正文403已停止；待已发出的单项gh正文保存授权。尚未改远端正文、未推代码或发评论。 |
| pr | [deepset-ai/haystack#13633](https://github.com/deepset-ai/haystack/pull/13633) | 先核验 | 10 | 状态过期或查询失败，先刷新 PR 状态；CI 观测过期或缺少时间，运行 monitor_oss.py 刷新 | 状态过期或查询失败，先刷新 PR 状态；CI 观测过期或缺少时间，运行 monitor_oss.py 刷新 |
| issue | [arize-ai/openinference#4145](https://github.com/arize-ai/openinference/issues/4145) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4152](https://github.com/arize-ai/openinference/issues/4152) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4167](https://github.com/arize-ai/openinference/issues/4167) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4171](https://github.com/arize-ai/openinference/issues/4171) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4178](https://github.com/arize-ai/openinference/issues/4178) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4183](https://github.com/arize-ai/openinference/issues/4183) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4185](https://github.com/arize-ai/openinference/issues/4185) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4186](https://github.com/arize-ai/openinference/issues/4186) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4190](https://github.com/arize-ai/openinference/issues/4190) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4199](https://github.com/arize-ai/openinference/issues/4199) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4205](https://github.com/arize-ai/openinference/issues/4205) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [arize-ai/openinference#4206](https://github.com/arize-ai/openinference/issues/4206) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bashtage/linearmodels#780](https://github.com/bashtage/linearmodels/issues/780) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bashtage/linearmodels#853](https://github.com/bashtage/linearmodels/issues/853) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15642](https://github.com/bokeh/bokeh/issues/15642) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15644](https://github.com/bokeh/bokeh/issues/15644) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15657](https://github.com/bokeh/bokeh/issues/15657) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15662](https://github.com/bokeh/bokeh/issues/15662) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15685](https://github.com/bokeh/bokeh/issues/15685) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15690](https://github.com/bokeh/bokeh/issues/15690) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15712](https://github.com/bokeh/bokeh/issues/15712) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15776](https://github.com/bokeh/bokeh/issues/15776) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15778](https://github.com/bokeh/bokeh/issues/15778) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15779](https://github.com/bokeh/bokeh/issues/15779) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15781](https://github.com/bokeh/bokeh/issues/15781) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15794](https://github.com/bokeh/bokeh/issues/15794) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15801](https://github.com/bokeh/bokeh/issues/15801) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15802](https://github.com/bokeh/bokeh/issues/15802) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15829](https://github.com/bokeh/bokeh/issues/15829) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15835](https://github.com/bokeh/bokeh/issues/15835) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bokeh/bokeh#15840](https://github.com/bokeh/bokeh/issues/15840) | 先核验 | 5 | 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7464](https://github.com/bytedance/deer-flow/issues/7464) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7466](https://github.com/bytedance/deer-flow/issues/7466) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7468](https://github.com/bytedance/deer-flow/issues/7468) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7471](https://github.com/bytedance/deer-flow/issues/7471) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7480](https://github.com/bytedance/deer-flow/issues/7480) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7481](https://github.com/bytedance/deer-flow/issues/7481) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7487](https://github.com/bytedance/deer-flow/issues/7487) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7488](https://github.com/bytedance/deer-flow/issues/7488) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7491](https://github.com/bytedance/deer-flow/issues/7491) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7508](https://github.com/bytedance/deer-flow/issues/7508) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |
| issue | [bytedance/deer-flow#7520](https://github.com/bytedance/deer-flow/issues/7520) | 需核验 | 5 | 完整容量快照超过 24 小时或时间无效，需实时核验; 尚未完成共享核验；运行 monitor_round.py --pending; 扫描过期或缺少核验时间，重扫; policy 未通过或已过期; collision 未通过或已过期; intent 未通过或已过期 | 本地缓存有同仓合并经验 +5（非合并概率） |

展示 50/2322 个可见任务；全部结果见 work_queue_view.json；refresh --limit 0 展示全部。
隐藏已退出/延期/过滤任务：15021；明细见 work_queue_view.json。
候选不在本轮快照时保留其历史状态，但不继续推荐。

队列仅校验记录结构、证据路径及用于反馈确认的来源；提交前仍须执行完整证据检查。
