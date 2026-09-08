[English README](README.md)

获取源码目录或解压步骤，请先查看英文 README 中的发布结构说明。原始中文介绍保留如下。

# DIKWP-AION：人工智能—人工意识文明跃迁预测系统（参考实现）

DIKWP-AION 不是趋势文章生成器，也不是“某年必然出现AGI/人工意识”的口号系统。它把未来判断改造成可结算、可更新、可评分、可审计、可触发行动的预测基础设施。

## 这套原型真正做什么

1. 把预测写成有截止日期、结算标准和来源的概率问题。
2. 把证据映射为 DIKWP D/I/K/W/P/R 语义对象，并记录来源、可靠性、似然比和相关性组。
3. 用贝叶斯对数几率更新证据概率，避免同源证据无限叠加。
4. 汇总人类专家、反方与统计模型的概率，并根据历史 Brier 分数动态赋权。
5. 对 2026—2036 年能力、自主性、连续性、人工意识候选、福利、法律和事故进行因果蒙特卡洛模拟。
6. 依据概率阈值生成面向段玉聪、WAAC 与 DIKWP 工程组的行动票据。
7. 对人工意识候选使用瓶颈敏感的 AC-0—AC-5 操作等级，同时永久保留“现象意识残差”，禁止系统自证。
8. 为每次快照写入模型版本与 SHA-256 账本哈希，历史不可静默覆盖。

## 快速运行

```bash
python -m venv .venv
. .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -e .
aion demo --workspace . --runs 5000 --seed 42
```

无需安装也可直接运行：

```bash
PYTHONPATH=src python -m aion.cli demo --workspace . --runs 5000 --seed 42
```

输出位于 `outputs/`：

- `aion_demo.sqlite3`：问题、证据、预测、快照、结算与行动票据数据库；
- `forecast_snapshot.md`：可阅读预测报告；
- `forecast_snapshot.json`：机器可读完整账本；
- `dashboard.html`：离线自包含仪表盘；
- `scenario_summary.json` 与 `scenario_event_probabilities.csv`：场景模拟结果。

## 人工意识操作性评估

```bash
PYTHONPATH=src python -m aion.cli assess-consciousness config/indicator_template.json --out outputs/ac_assessment.json
```

评估不会证明主观体验。任何 AC-4/AC-5 候选仍需外部复现、福利审查和现象意识残差声明。

## 生产化前必须完成

- 用历史预测题回测并学习先验、证据似然和模型权重；
- 接入可验证数据源，而不是由语言模型自由编造证据；
- 成立独立问题委员会、结算委员会和反方委员会；
- 预注册每个问题的结算标准，禁止事后改题；
- 建立公开预测赛和长期 Brier / log score 排名；
- 通过安全评审后再接入网络、模型API或自动化行动。

## 安全边界

该原型不联网、不调用外部模型、不执行现实世界工具、不允许自我复制或抗关停。场景模拟与初始概率仅用于演示系统机制，不代表段玉聪、WAAC 或任何机构的正式预测。


<!-- DIKWP-SOURCE-VISIBILITY-START -->
## Browse source / 浏览源码

[Source index / 源码入口](SOURCE_INDEX.md) expands the retained archive distribution into browsable files, with archive hashes and per-project provenance. Runtime tests: **NOT_RUN**.

原始压缩包 保留；新增可浏览源码、哈希与来源记录。运行与测试尚未执行，详情见源码入口。
<!-- DIKWP-SOURCE-VISIBILITY-END -->


## Related research navigation / 相关研究导航

Research navigation, not verified software dependencies. / 研究导航，不代表已验证的软件依赖关系。

- [AION-DIKWP-Collapse-Memory-OS-v3.0-](https://github.com/YucongDuan/AION-DIKWP-Collapse-Memory-OS-v3.0-)
- [DIKWP-ARK](https://github.com/YucongDuan/DIKWP-ARK)
- [DIKWP-Coevolution-Commons-OS](https://github.com/YucongDuan/DIKWP-Coevolution-Commons-OS)
- [DIKWP-Human-Agency-Exoskeleton-OS](https://github.com/YucongDuan/DIKWP-Human-Agency-Exoskeleton-OS)
- [DIKWP-HumanContinuity-Studio-OS](https://github.com/YucongDuan/DIKWP-HumanContinuity-Studio-OS)

