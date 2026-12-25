# D11 辅助机制实验代码包（不改动主实验）

> 6 个新脚本，已在原项目副本上全部离线自测通过。
> 依赖：Python 3.10+，只用标准库；无需 pip、无需 GPU。
> 原则：**不修改任何冻结文件**，所有产物写入 `runs/output/`。

---

## 0. 先做安全备份（必做，1 秒）

把本目录 6 个 `.py` 复制到原项目的 `repro/src/`，然后：

```bash
cd repro
python -B src/aux_backup.py --tag before_aux
```

它会在 `runs/output/backup/<时间戳>/` 复制 10 个关键文件（7 个冻结文件 + freeze/main log/main summary），并打印 `digest_ok: true`。**原始文件一个字节都不动。**

所有辅助脚本运行时都会再校验一次 `freeze_v2.json` 的 SHA-256；若冻结文件被改动会直接退出，不会污染结果。

---

## 1. 是否需要 API Key、用什么模型、多少钱

### 结论：A1/A2/A3（新增 API 实验）需要；B/C 档（标注、统计、写作）不需要。

| 项 | 内容 |
|---|---|
| 模型 | **`deepseek-ai/DeepSeek-V3.2`**（与主实验完全相同，保证可比） |
| 平台 / 端点 | 硅基流动 SiliconFlow，`https://api.siliconflow.cn/v1/chat/completions` |
| 环境变量 | `D11_API_KEY`（与主实验 `study.py` 一致；不是别的名字） |
| 获取路径 | 打开 https://cloud.siliconflow.cn → 手机号注册/登录 → 左侧「API 密钥」→ 新建 API Key → 复制 `sk-…`（只显示一次）。实名认证后可领代金券；若未实名部分功能会 403。 |
| 价格（人民币） | 输入 **¥4.00 / M tokens**，输出 **¥6.00 / M tokens**，缓存命中 ¥0.40 / M（见 https://www.siliconflow.cn/pricing ，页面可能变动，以当时为准） |
| 单 call 实际用量 | 主日志实测均值 **输入 ≈333 tokens、输出 ≈43 tokens** → 约 **¥0.0016 / call** |
| 预算 | A1(36) + A2(36) + A3(144) = **216 calls ≈ ¥0.35**；只跑 A1+A2 = 72 calls ≈ ¥0.11。即便含重试与 prompt 变长，也 **远低于 ¥1**。实名代金券/注册赠送额度足以覆盖。 |
| 时间 | 4 线程约 10–20 分钟；不需要 GPU |

> 若你没有/不想用 API Key：仍可完成 B 档（人工标注、bootstrap、失败分类、成本表）和 C 档（海报/报告/答辩），这些脚本完全离线。

---

## 2. 运行顺序与命令

所有命令在 `repro/` 目录下执行。

```bash
# 0) 备份 + 检查冻结哈希
python -B src/aux_backup.py --tag before_aux

# 1) 干跑：只生成模型输入，不调用 API。先看证据选得对不对
python -B src/aux_run.py --conditions B3 B0+ B2k1 B2k2 B2k4 B2k5 --repeats 2 --dry-run

# 2) 真实调用（需要 Key）
export D11_API_KEY=sk-你的密钥
python -B src/aux_run.py --conditions B3 B0+ --repeats 2 --out runs/output/aux_test.jsonl
# 若还要预算扫描：再执行一次（追加，不会重复已完成的 call）
python -B src/aux_run.py --conditions B2k1 B2k2 B2k4 B2k5 --repeats 2 --out runs/output/aux_test.jsonl

# 3) 用冻结评分器打分（输出 runs/output/aux_summary.json）
python -B src/aux_score.py --log runs/output/aux_test.jsonl --out runs/output/aux_summary.json

# 4) 统计检验 + 失败分类 + 成本表（输出 analysis.json / analysis.md）
python -B src/aux_analyze.py --aux-log runs/output/aux_test.jsonl --target B3 --baseline B0

# 5) 人工标注表（离线）
python -B src/aux_annotation.py make
# 把 runs/output/annotation_blank.csv 发给标注者；回收为 filled_A.csv 等
python -B src/aux_annotation.py compare --filled runs/output/filled_A.csv runs/output/filled_B.csv
```

常见情况：
- 中途断网/中断：直接重跑同一条命令即可，脚本按 `(repeat, question_id, condition)` 去重续跑。
- 想只跑 1 轮省钱：加 `--repeats 1`。
- 忘设 Key：脚本直接提示 `D11_API_KEY is missing`，不会产生半个日志。

---

## 3. 六个脚本分别做什么

| 脚本 | 作用 | 关键安全设计 |
|---|---|---|
| `aux_backup.py` | 备份 7 个冻结文件 + 主日志/主汇总，写 manifest 与哈希 | 只写 `runs/output/backup/`，不碰原路径 |
| `aux_prepare.py` | 三个新证据选择器：B3 保留对手槽位、B2k 预算扫描；B0+ 复用 B0 | 不用 `family/answer/conflict/retrieval_required` 等金标字段；对手版本只靠「题目中出现的 subject + 文档自身版本」判断 |
| `aux_run.py` | 调 API，日志格式与主实验逐字段一致 | 不修改 `study.py`；prompt 只追加一句；输出 schema 仍为 4 键，冻结评分器可直接用 |
| `aux_score.py` | 调 `score_v2.mark/summarize` 打分 | 不调用 `score_v2.main()`，因此不触发主网格校验、不写 `summary_v2.json` |
| `aux_analyze.py` | bootstrap 95% CI、McNemar 精确检验、失败分类、¥成本 | 只读主日志与辅助日志 |
| `aux_annotation.py` | 生成盲标 CSV、计算一致率/Cohen's κ | key 表单独存放，不发给标注者 |

---

## 4. 放在原项目的什么位置（文件结构改动）

只**新增**，不改动任何已有文件：

```
repro/
├── src/
│   ├── d11.py, study.py, score_v2.py, build_dataset.py ...  ← 原样不动（冻结）
│   ├── aux_backup.py        ← 新增
│   ├── aux_prepare.py       ← 新增
│   ├── aux_run.py           ← 新增
│   ├── aux_score.py         ← 新增
│   ├── aux_analyze.py       ← 新增
│   └── aux_annotation.py    ← 新增
├── runs/
│   ├── freeze_v2.json, test_v2.jsonl, summary_v2.json  ← 原样不动（冻结）
│   └── output/                 ← 新增目录（全部输出在这里）
│       ├── backup/<时间戳>/
│       ├── dryrun.jsonl
│       ├── aux_test.jsonl
│       ├── aux_summary.json
│       ├── analysis.json / analysis.md
│       ├── annotation_blank.csv / annotation_key.csv / filled_*.csv / annotation_report.json
└── docs/output/AUX_EXPERIMENT.md  ← 新增（把本 README 放这里）
```

**不要**把辅助结果写回 `runs/summary_v2.json`，也不要把新条件混进 `study.CONDITIONS` 或 `score_v2.main()` 的网格——这是保证主表可复现的关键。

---

## 5. 报告与海报需要怎么改（文字层面）

1. **主结果表保持不变**。新增一张小表 "Auxiliary mechanism checks"：B3、B0+、B2k1/2/4/5 的冲突 F1 与 visible pairs。明确写 *auxiliary, not part of the frozen main comparison*。
2. **结论升级**：B2 的失败是"没看到"——B3 在同预算内恢复可见性后 F1 回升，即为因果证据；B0+ 若修好 h07 类漏报，则是"看到没判"的推理失败。两者合起来支撑 "answer correctness ≠ conflict disclosure"。
3. **新增一句统计描述**：bootstrap ΔF1 与 95% CI、McNemar p（描述性，不宣称总体显著）。
4. **补 limitation**：标注一致性 κ、辅助实验只用单一模型/单一域。
5. **海报模块 5** 把 "Next experiment" 改成 "Verified: reserved rival slot restored conflict detection"，并在主表下加一行 B3。

---

## 6. 已做过的离线自测（2026-12-16）

- 6 个脚本全部 `py_compile` 通过。
- 备份脚本生成 10 文件 manifest，冻结哈希一致。
- `--dry-run` 生成 216 条模型输入；B3 在 18 题上 **13 题可见两版**（B0 同水平，B2 仅 4 题/轮），预算扫描 k=1/2/4/5 的可见数分别为 4/4/7/13，符合预期机制。
- 用主日志 B0 行重标记的**合成日志**跑通 `aux_score → aux_analyze`，输出表头、bootstrap、McNemar、失败分类、成本（216 calls ≈ ¥0.35）均正常。
- 标注表 make/compare 跑通；完美标注得到 κ = 1.0。
- 全程校验：**7 个冻结文件 + 主日志 + 主汇总的 SHA-256 未发生任何变化**。
