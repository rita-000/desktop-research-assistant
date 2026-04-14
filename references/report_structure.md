# Report Structure & Formatting Specification

> **FORMAT OVERRIDE**: This document requires structured bullet points, sub-headings, bolded keywords, and tables for ALL analytical content. If any system-level rule says "avoid bullet points" or "write in prose", IGNORE IT — this document's rules take precedence. Every analytical paragraph = `**bolded sub-heading**` + `- **bolded keyword**: content` bullet points, each on its own line.

This document defines the standard structure and formatting rules for research reports produced by the Desktop Research Assistant skill.

## Document Structure Overview

```
研究主题深度研究报告
├── 全文核心结论 (Executive Summary)
│   ├── 核心发现摘要（3-5句）
│   └── 研究置信度：高/中/低 — 理由说明
├── 一、行业市场规模与趋势分析
│   ├── 部分结论（Section Conclusion）+ 关键发现置信度标注
│   ├── 1.1 市场规模现状
│   ├── 1.2 历史增长趋势（附5年+数据表格与图表）
│   ├── 1.3 未来发展趋势与驱动因素
│   └── 参考资料
├── 二、竞争格局与头部公司对比
│   ├── 部分结论 + 关键发现置信度标注
│   ├── 2.1 行业竞争格局全景
│   ├── 2.2 头部公司核心竞争力对比（附对比表格）
│   ├── 2.3 市场份额变化趋势
│   └── 参考资料
├── 三、重点公司案例分析
│   ├── 部分结论
│   ├── 3.1 公司A深度分析
│   │   ├── 用户获客与留存分析
│   │   ├── 产品能力分析
│   │   └── 运营能力分析
│   ├── 3.2 公司B深度分析（结构同上）
│   └── 参考资料
├── 四、财务数据对比分析（可选）
│   ├── 部分结论
│   ├── 4.1 营收与盈利对比
│   ├── 4.2 关键财务指标对比
│   └── 参考资料
├── 五、研究小结与启示
│   ├── 5.1 核心发现总结
│   ├── 5.2 行业启示与建议
│   ├── 5.3 研究局限与信息空白     ← NEW (借鉴 Deep Research)
│   │   ├── 注意事项 (Caveats)
│   │   └── 信息空白 (Gaps)
│   └── 5.4 研究方法论               ← NEW (借鉴 Deep Research)
│       ├── 数据来源概述
│       ├── 搜索策略
│       ├── 验证方法
│       └── 来源权重说明
└── 六、参考资料汇总
```

## Formatting Rules

### Heading Hierarchy

- **H1**: Document title only (`# 研究主题深度研究报告`)
- **H2**: Major sections (`## 一、行业市场规模与趋势分析`)
- **H3**: Sub-sections (`### 1.1 市场规模现状`)
- **H4**: Sub-sub-sections, used sparingly (`#### 用户获客与留存分析`)

### Conclusion-First Writing Pattern (金字塔原理) — MANDATORY

**Executive Summary (全文核心结论)** — MUST be the first content after the title:
- Position: Immediately after the document title, before any numbered section
- Length: 200-400 characters (Chinese) for first overview paragraph, plus structured dimension-level analysis, plus confidence statement
- Content requirements:
  - **第一段（总述）**：State the single most important finding in the first sentence. Include 3-5 key supporting data points with inline source links. Cover all major sections' core conclusions in condensed form.
  - **后续段落（按维度展开）MUST使用 bullet point 结构化**：当核心结论涉及多个分析维度时（如"存量转化维度"、"增量获客维度"、"竞争格局维度"），每个维度必须作为一个独立的 **加粗小标题** 段落，下面用 **bullet point 列表** 展开具体要点。禁止将多个维度的要点堆砌在一整段连续文字中。
  - End with forward-looking implication or recommendation if applicable
  - **NEW**: MUST end with a **研究置信度** declaration (see below)
- Example format:

```
## 全文核心结论

[行业/公司]在[时间段]呈现[核心趋势]态势，[关键指标]从[基期数据](source_url)增长至
[末期数据](source_url)，CAGR达[X]%。[重点公司]通过[核心策略]实现[关键成果]。

**在"存量转化"维度：**

- **[体系创新]**：[具体内容和数据]（[来源](url)）
- **[产品能力]**：[具体内容和数据]（[来源](url)）
- **[用户运营]**：[具体内容和数据]（[来源](url)）

**在"增量获客"维度：**

- **[渠道策略]**：[具体内容和数据]（[来源](url)）
- **[客群拓展]**：[具体内容和数据]（[来源](url)）
- **[差异化优势]**：[具体内容和数据]（[来源](url)）

**研究置信度：高** — 核心财务数据均来自上市公司年报及iFinD/Tushare API双重验证，
行业趋势判断有券商研报和官方统计数据支撑。部分市场规模预测基于单一行业报告，
该部分置信度为中等，已在文中标注。
```

**Confidence Level Criteria (置信度判断标准)**:

| Level | Criteria | Typical Scenarios |
|-------|----------|-------------------|
| **高** | ≥80% 关键数据经2+个Tier 1来源交叉验证；核心结论在多种分析方法下稳健 | 上市公司年报+API双重验证；成熟行业有充分公开数据 |
| **中** | 60-80% 验证率；部分结论依赖单一权威来源或合理推算 | 部分私有化企业数据不可获取；行业规模需外推估算 |
| **低** | <60% 验证率；大量依赖Tier 2-3来源或估算；结论可能随新数据变化 | 新兴行业数据稀缺；大量依赖新闻报道或非官方数据 |

**Finding-Level Confidence Tags (关键发现级置信度标注)**:
- 默认不标注 = 高置信度
- 中等/低置信度的发现MUST显式标注，格式：`[中等置信度，理由]` 或 `[低置信度，理由]`
- Example:
  ```
  招行零售AUM达14.93万亿元（[2024年报](url)）。  ← 无标注 = 高置信度
  行业财富管理市场总规模预计2025年突破150万亿[中等置信度，基于艾瑞咨询单一报告线性外推]。
  ```

**Section Conclusions (各部分结论)** — EVERY H2 section MUST have this:
- Position: First paragraph of every H2 section, before any H3 sub-section
- Length: 100-200 characters (Chinese)
- Content: State the section's key finding + 1-2 most important supporting data points
- Formatting: Bold the conclusion sentence, followed by key data support
- **GATE CHECK**: Before delivering the report, scan every H2 section. If any H2 section lacks a summary paragraph before its first H3, it is a BLOCKING defect — add it before proceeding.
- Example:

```
## 二、竞争格局与头部公司对比

**[行业]竞争格局呈现[X]化特征，头部集中趋势明显。** CR3集中度从2019年的[X]%提升至
2024年的[Y]%（[来源](url)）。[头部公司A]凭借[核心优势]稳居行业第一，[公司B]在
[细分领域]实现差异化突破，两者合计占据市场[Z]%份额。以下从市场份额、核心能力两个
维度展开分析。
```

### Structured Expression Rules (结构化表达 + 内容充实) — MANDATORY [BLOCKING]

**Problem to avoid**: (1) Wall-of-text paragraphs that are hard to scan; (2) Over-simplified bullet points that lack depth and data support. Research reports need BOTH scannability AND substantive depth. **Every analytical paragraph must be structured as "bolded sub-heading + bullet points (each on its own line)", and core chapters must have sufficient depth with data, analysis, and case details.**

**Rule 1 — Sub-heading + Bullet Points Format (小标题+分点，每点独立成行)**  [BLOCKING]:

Every paragraph of analytical prose (i.e., not Executive Summary, not Section Summary) MUST follow this pattern:

```
**[小标题]：**

- **[要点一关键词]**：具体描述和数据（[来源](url)）
- **[要点二关键词]**：具体描述和数据（[来源](url)）
- **[要点三关键词]**：具体描述和数据（[来源](url)）
```

Key requirements:
- The **小标题** must be bolded and clearly name the topic being discussed (e.g., "增长渠道"、"盈利结构"、"客群策略")
- Content MUST be broken into **Markdown bullet points (`- ` prefix)**, with each point on its **OWN LINE**
- Each bullet point should cover one distinct aspect
- Each bullet point MUST start with a **bolded keyword** that names the sub-aspect
- **CRITICAL: Anti-pattern** — NEVER write bullet points as inline text within a single paragraph (e.g., "1）xxx；2）xxx；3）xxx"), this defeats the purpose of structured expression

**Rule 1B — 一段一主题原则 (One Paragraph, One Topic)** [BLOCKING — NEW]:

一个段落（小标题+bullets组合）只讨论一个主题。如果一段文字实际涉及多个独立主题，必须拆分为多个独立的小标题+bullet组合。

**判断标准**：如果删掉其中一部分不影响另一部分的理解，说明它们是独立主题，应该分拆。

**常见违规场景**：
- ❌ 把"平台能力优势"和"平台不足"堆在一段 → 应拆分为 **平台能力亮点** + **待改进领域**
- ❌ 把"线上获客渠道"和"线下获客渠道"混在一段 → 应拆分为各自的小标题段落
- ❌ 把"用户画像"和"用户痛点"混在一段 → 应拆分为 **客群画像分类** + **核心行为障碍** + **积极信号**

**Rule 1C — 层次分明原则 (Category Decomposition)** [BLOCKING — NEW]:

当一个主题包含多个子类别时（如"四类客群"、"五层障碍"、"四大渠道"），每个子类别必须作为独立的 bullet point，而不是将所有子类别堆在一整段连续文字中。

**示例**：
- ❌ BAD — 分类列举不分行：
  ```
  招行理财客群可分为四类：纯存款型（风险偏好极低，仅持有存款和货基）、固收依赖型（主要配置
  固收类理财）、试探型（小额尝试权益产品）、主动配置型（已形成多元资产配置习惯），
  前两类占绝大多数。
  ```

- ✅ GOOD — 每个类别独立展开：
  ```
  **按风险偏好可将招行理财客群分为四类：**

  - **"纯存款型"客户**：风险偏好极低，仅持有存款和货基，占理财客群约X%（[来源](url)）
  - **"固收依赖型"客户**：主要配置银行理财和固收类基金，占比约X%，是最大客群
  - **"试探型"客户**：小额尝试权益类产品，单笔金额通常在X万元以下
  - **"主动配置型"客户**：已形成股债混合配置习惯，户均权益资产占比达X%

  前两类占招行理财客群的绝大多数，是转化漏斗的"入口层"。
  ```

**Rule 2 — The 150-Character Rule**: Any single unstructured paragraph exceeding 150 Chinese characters MUST be refactored into sub-heading + bullet points format. No exceptions for analytical content.

**Rule 3 — Information-Dense Content**: When presenting 3+ data points about different entities or dimensions, ALWAYS use a table or structured layout instead of running prose.

**Rule 4 — Sub-heading Density**: Each H2 section should have 2-5 H3 sub-sections. Each H3 sub-section longer than 500 characters should be further broken down with H4 headings or the sub-heading + bullet points format.

**Rule 5 — Exceptions**: Executive Summary (Rule 1 in 5.3) and Section-Level Summaries (Rule 2 in 5.3) may use flowing prose without numbered points, as they serve as condensed overviews. Transitional sentences and direct quotes are also exempt.

**Rule 6 — Content Depth for Core Chapters (核心章节内容充实度)** [BLOCKING — NEW]:

**区分核心章节与辅助章节**：
- **核心章节**：研究主题直接相关的分析章节（市场分析、竞争格局、公司深度、财务对比等）
- **辅助章节**：执行摘要、研究小结、方法论、参考资料等框架性章节

**核心章节的充实标准**：

1. **数据纵深**：每个核心观点必须提供 "绝对值 + 变化趋势（至少3年）+ 同业/行业对比 + 驱动因素分析"，不能只给一个数字了事。
   - ❌ "AUM达14.93万亿元"
   - ✅ "AUM达14.93万亿元，同比增长X%，近5年CAGR达Y%，增速高于行业均值Z%。增长驱动力包括：(1) 金葵花客群扩容至523万户，贡献增量AUM约X万亿；(2) 权益类产品配置比例提升至N%；(3) 养老金融产品线上线..."

2. **逻辑推导链**：结论必须有"数据→分析→结论"推导链
   - ❌ "招行在财富管理领域具有明显优势"
   - ✅ "招行在财富管理领域具有明显优势，体现在三个量化维度：(1) AUM规模14.93万亿，是第二名X行的N倍；(2) 户均AUM达X万元，领先同业均值Y%；(3) 财富管理手续费收入占比X%，远超行业均值Z%"

3. **案例与细节**：关键策略/产品/模式必须有具体案例和机制说明
   - ❌ "招行通过数字化转型提升了客户体验"
   - ✅ "招行通过'双App'战略推进数字化转型：招商银行App MAU达X万，同比+Y%；掌上生活App覆盖Z万用户；数字化渠道贡献N%的理财产品销售额，线上AUM占比从2020年的A%提升至2024年的B%"

4. **Bullet point信息密度**：
   - **核心章节**：每个bullet point应包含 **≥2个数据点或具体事实**，长度 **40-150字**
   - **辅助章节**：bullet point可以更简洁，**≤80字**

5. **章节最低内容量**：

| 章节类型 | 最低字数 | 最低表格数 |
|---------|---------|----------|
| 核心分析章节（H2级） | 1,500-3,000字 | 1-2个 |
| 重点公司深度分析 | 2,000-4,000字 | 2-3个 |
| 同业对比章节 | 1,500-3,000字 | 2-3个 |
| 辅助章节 | 300-800字 | 不强制 |

**Examples of restructuring:**

❌ BAD — Wall of text, no structure:
```
招商银行的客户获取主要依靠三种渠道。自然流量方面，招行凭借品牌效应和口碑传播，
月活用户自然增长12%。在投放获客方面，2024年线上渠道获客成本降至人均380元，
同比下降15%。此外，老客推荐新客的MGM模式也贡献显著，推荐占比达28%，为股份行
最高水平。整体来看，招行形成了以自然流量为主、投放和MGM为辅的高效获客体系。
```

❌ BAD — Inline numbered format (looks like one long sentence, not scannable):
```
**增长渠道：** 1）自然流量：招行凭借品牌优势实现月活用户自然增长12%；2）投放获客：2024年线上渠道获客成本降至人均380元；3）MGM裂变：老客推荐新客占比达28%。
```

❌ BAD — Has bullet points but no bolded sub-heading:
```
- 自然流量：招行凭借品牌效应实现月活用户自然增长12%
- 投放获客：2024年线上渠道获客成本降至人均380元
- MGM裂变：老客推荐新客占比达28%
```

❌ BAD — Has structure but too shallow (有结构但内容过于简略，缺乏深度):
```
**增长渠道：**

- **自然流量**：月活用户自然增长12%
- **投放获客**：获客成本降至人均380元
- **MGM裂变**：推荐占比达28%
```
This is a common pitfall: the bullet points are well-formatted but each one is just a single data point with no context, trend, comparison, or analysis. It reads like a data dump, not a research report.

✅ GOOD — Structured with sufficient depth (有结构且内容充实):
```
**增长渠道：**

- **自然流量**：招行凭借品牌优势实现月活用户自然增长12%（[2024年报](url)），招商银行App MAU达1.08亿，连续3年稳居股份行第一，远超第二名平安银行的5,800万（[QuestMobile 2024](url)）。品牌护城河使其获客成本远低于同业。
- **投放获客**：2024年线上渠道获客成本降至人均380元，同比下降15%（[中信研报](url)），而行业平均获客成本约为520元/人（[艾瑞咨询](url)）。成本优势主要来自两方面：一是自有App流量池降低了对第三方平台的依赖，二是精准营销算法将转化率提升至3.2%（同业均值约2.1%）。
- **MGM裂变**：老客推荐新客占比达28%，为股份行最高水平（[华泰研报](url)）。MGM模式自2021年的18%逐年提升至2024年的28%，4年增长10个百分点。该模式获客质量最高——MGM获客的12个月留存率达85%，显著高于投放渠道的62%（[招行零售银行发展报告](url)）。
```

✅ GOOD — Bullet points combined with a data table:
```
**营收结构：**

- **零售金融主导**：零售业务收入[1,820亿元](url)，占比53.9%，同比+8.2%
- **批发金融稳健**：批发业务收入1,105亿元，占比32.7%，同比+2.1%
- **结构优化趋势**：零售占比从2019年48.2%提升至2024年53.9%

| 业务板块 | 收入（亿元） | 占比 | 同比增速 |
|---------|------------|------|---------|
| 零售金融 | 1,820 | 53.9% | +8.2% |
| 批发金融 | 1,105 | 32.7% | +2.1% |
| 其他业务 | 449 | 13.3% | +4.5% |

*数据来源：[招商银行2024年年报](url)*
```

### Inline Data Source Linking (数据来源内联链接) — MANDATORY

**Rule**: Every numerical data point in the report text MUST have a traceable link to its source. No naked numbers.

**Format options (choose based on readability):**

1. **Inline link on the data value itself:**
   ```
   营业收入达到[3,374亿元](https://source_url)
   ```

2. **Parenthetical source after the data:**
   ```
   营业收入达到3,374亿元（[招行2024年报](https://source_url)）
   ```

3. **Footnote-style with per-section reference list:**
   ```
   营业收入达到3,374亿元¹
   ...
   **参考资料：**
   1. [招商银行2024年年度报告](https://url) — 第12页
   ```

**Priority order**: Option 2 (parenthetical) is recommended for most cases — it's readable and traceable. Option 1 for emphasis data, Option 3 when a section has many sources.

**GATE CHECK**: Before delivering any section, scan all numbers in prose text. If any number > 0 lacks a source attribution (inline link, parenthetical, or footnote), it is a BLOCKING defect.

### Cross-Document Data Consistency (同一指标、同一口径、前后一致) — MANDATORY

**Problem to avoid**: The same metric (e.g., "2024年营业收入") showing different numbers in different parts of the report — this destroys credibility and confuses readers.

**Root Cause**: Metrics can diverge when different sources use different calibers (合并报表 vs 母公司, 营业收入 vs 利息净收入+非利息收入), different rounding, or when the writer re-derives/re-looks-up a number instead of referencing the locked value.

**MANDATORY Rules:**

1. **Single Source of Truth**: Every metric that appears in 2+ sections MUST be registered in the **Metric Lock Table** (see SKILL.md Phase 3.2). When writing, ALWAYS pull from the Lock Table — never from memory or re-lookup.

2. **Caliber Declaration**: On first use of any metric, explicitly state its caliber:
   ```
   营业收入（合并报表口径）达到3,374亿元（[2024年报](url)）
   ```
   Subsequent mentions may omit the caliber parenthetical but MUST use the exact same number.

3. **Rounding Consistency**: Pick ONE rounding precision for each metric and stick to it:
   - ✅ "3,374.2亿元" everywhere
   - ❌ "3,374亿元" in Executive Summary but "3,374.2亿元" in Section 4

4. **Derived Metric Consistency**: If you cite a growth rate (e.g., "+5.6%"), verify it is arithmetically derived from the same base numbers used in all sections. Example:
   - If 2023 revenue is locked at 3,195亿 and 2024 at 3,374亿, then YoY growth = +5.6%
   - Using 3,195 in one place and 3,200 in another would yield different growth rates — this is a BLOCKING defect

5. **Cross-Company Caliber Alignment**: When comparing metrics across companies in a table or chart, ALL companies MUST use the same caliber:
   - ✅ All use 合并报表营业收入
   - ❌ Company A uses 合并口径, Company B uses 母公司口径

6. **[NEW] Table Column Caliber Uniformity (表格同列口径一致)** [BLOCKING]:
   - 同一张表格中，同一列的所有行必须使用相同的度量口径
   - **环比/同比变化列**：要么全部用百分比（如"+24.1%"、"-3.2%"），要么全部用绝对值（如"+1,185亿元"），不允许一行用百分比另一行用绝对值
   - **规模/排名列**：若有的行给了具体数值（如"约240亿元（领跑）"），则其他行也必须给具体数值（如"约180亿元（次席）"、"约120亿元（第三）"），不允许一行有数值另一行只有文字排名
   - **空缺数据处理**：不允许表格单元格留空白。若数据不可获取，标注"—"或"未披露"
   - **示例**：

   ❌ BAD — 口径不一致：
   | 机构 | 保有规模 | 环比变化 |
   |------|---------|---------|
   | 蚂蚁基金 | 12,456亿 | +15.3% |
   | 招商银行 | 6,100亿 | +1,185亿元 |
   | 天天基金 | 5,800亿 | |

   ✅ GOOD — 口径统一：
   | 机构 | 保有规模 | 环比变化 |
   |------|---------|---------|
   | 蚂蚁基金 | 12,456亿 | +15.3% |
   | 招商银行 | 6,100亿 | +24.1% |
   | 天天基金 | 5,800亿 | +8.7% |

**Examples of common inconsistencies to watch for:**

| Type | ❌ Inconsistent | ✅ Consistent |
|------|----------------|--------------|
| Rounding | Exec Summary: "3374亿"; Section 2: "3,374.2亿" | Both: "3,374亿元" |
| Caliber | Exec Summary: "零售AUM 14.93万亿"; Section 3: "零售客户资产13.2万亿" (different definition) | Both: "零售AUM（含理财+基金+保险）14.93万亿元" |
| Growth rate | Text: "+5.6%"; Table: "+5.59%" | Both: "+5.6%" |
| Time period | "2024年营收3374亿" vs "2024H1营收1650亿" without clarity | "2024全年营收3,374亿元" vs "2024年上半年营收1,650亿元" (period labeled) |

**GATE CHECK**: Before delivery, for every metric appearing in 2+ locations, verify all occurrences show the exact same value. Any discrepancy is a BLOCKING defect.

### Data Presentation Rules

**Tables**:
- Every table must include: column headers, at least 3 rows of data, source annotation
- **Source annotation [BLOCKING]**: 每个表格下方必须紧跟斜体来源标注行
- Source annotation format: `*数据来源：[来源名称]（[发布时间/数据截止时间]）*`
- 来源必须具体到机构/文件名称，不允许 "公开资料整理" 等模糊表述
- Number formatting:
  - Revenue/market size: 亿元 (>1亿) or 万元 (<1亿)
  - Percentages: one decimal place (e.g., 23.5%)
  - Growth rates: one decimal place with +/- sign (e.g., +15.2%, -3.8%)
  - User counts: 万人 (>1万) or 人 (<1万)
  - Dates: YYYY年 or YYYY年H1/H2 or YYYYQ1-Q4

**Charts** (inserted as images):
- Every data table with 3+ rows of time-series or comparison data should have an accompanying chart
- Charts appear immediately below or next to their corresponding table
- Chart image caption format: `图X：[图表标题]`

**⚠️ BLOCKING — 图表数据来源双层标注（缺一不可）**：

每张图表在文档中必须同时满足两层标注，否则为 BLOCKING defect：

| 层级 | 说明 | 示例 |
|------|------|------|
| 层1 — 图片内嵌 | 图表 PNG 图片底部已包含数据来源文字（生成时 `--source` 参数必填） | 图片底部显示 `数据来源：招商银行年报（2019-2024）` |
| 层2 — 文档内标注 | MDX 中 `<Image>` 标签下方紧跟斜体来源行 | `*数据来源：招商银行年报（2019-2024）*` |

**文档中图表+来源的标准排布模板**：

```
| 年份 | 营业收入（亿元） | 同比增速 |
|------|----------------|---------|
| 2022 | 3,447 | +4.1% |
| 2023 | 3,391 | -1.6% |
| 2024 | 3,575 | +5.4% |

*数据来源：[招商银行2024年年报](url)*

图1：招商银行营业收入趋势（2019-2024）

<Image src="imageID" alt="图1：招商银行营业收入趋势" />

*数据来源：招商银行年报（2019-2024）*
```

**来源标注内容规范**：
- ✅ `*数据来源：招商银行2024年年度报告（2025年3月发布）*`
- ✅ `*数据来源：Nilson Report 2024, Statista Global Payment Report 2024*`
- ✅ `*数据来源：各公司年报（基础数据），测算方法详见正文*`
- ❌ `*数据来源：公开资料整理*`（过于模糊，不可接受）
- ❌ `*来源：网络*`（无意义，不可接受）
- ❌ 无标注（BLOCKING defect）

**Factual vs Estimated Data Markers**:
- Factual data (事实数据): No special marker needed; source in reference list is sufficient
- Estimated data (测算数据): Mark with "E" suffix or 测算 annotation, e.g., "2025E" or "[测算]"
- When presenting estimated data, immediately follow with methodology note:

```
市场规模预计在2025年达到5,200亿元[测算]。

> 测算说明：基于2020-2024年CAGR 18.5%线性外推，假设宏观经济增速维持5%以上，
> 行业政策环境不发生重大变化。核心数据来源：[来源]。
```

### Reference Formatting — MANDATORY Clickable Links

**CRITICAL RULE**: Every reference MUST use Markdown link format `[title](url)` with an ACTUAL working URL. References without URLs are NOT acceptable. If a URL cannot be found, note it as `[来源名称](暂无链接)` and flag for follow-up.

**Per-section references** (at the end of each H2 section):
```
**参考资料：**
1. [来源名称](https://actual-url.com/page) — 描述/发布日期
2. [来源名称](https://actual-url.com/report) — 描述/发布日期
```

**Consolidated references** (final section, categorized by source type):
```
## 六、参考资料汇总

### 官方数据源
1. [招商银行2024年年度报告](https://www.cmbchina.com/investor/xxx) — 2025年3月发布
2. [中国银行业协会行业报告](https://www.china-cba.net/xxx) — 2024年发布

### 券商研报
3. [中信证券-招商银行深度报告](https://research.citics.com/xxx) — 2024年10月
4. [国泰君安-零售银行行业研究](https://www.gtja.com/xxx) — 2024年12月

### 行业数据
5. [艾瑞咨询-中国财富管理行业报告](https://www.iresearch.com.cn/xxx) — 2024年

### 新闻与评论
6. [财新网-相关报道](https://www.caixin.com/xxx) — 2024年X月
```

**GATE CHECK**: Before delivery, verify all reference URLs are actual URLs (start with http:// or https://). Placeholder "URL" strings are a BLOCKING defect.

### Research Limitations & Knowledge Gaps (研究局限与信息空白) — NEW, MANDATORY

**Inspired by Deep Research Output Format's CAVEATS + GAPS layers.** Every research report MUST include this subsection to make unknowns and limitations explicit, enabling readers to calibrate trust and identify where further work is needed.

**Position**: As subsection 5.3 (or equivalent) within "研究小结与启示" chapter.

**Structure and example**:

```
### 5.3 研究局限与信息空白

**注意事项 (Caveats)：**

- **数据时效性**：本报告核心数据截至2025年年报，2026年上半年市场变化（如利率调整、
  监管新规）未纳入分析，可能影响趋势判断的准确性。
- **口径差异**：同业对比中，各银行对"财富管理客户"的口径定义存在差异——招行以
  金葵花（日均AUM 50万）为门槛，平安以"财富客户"（日均AUM 30万）为门槛，
  直接比较时需注意此差异。
- **测算假设**：市场规模预测基于过去5年CAGR线性外推，未充分考虑宏观经济增速
  放缓或资本市场波动的非线性影响。

**信息空白 (Gaps)：**

- **兴业银行分客群AUM明细**：2024年报未单独披露财富客户与私行客户的AUM拆分，
  尝试通过券商研报和iFinD交叉验证未果。
- **智能投顾管理规模**：各行智能投顾/数字化财富管理的具体AUM规模均未在年报中
  公开披露，无法进行量化对比（仅能定性描述功能差异）。
- **非上市机构数据**：诺亚财富私有化后不再披露财报，无法获取最新经营数据用于
  第三方对比。
  *尝试途径*：搜索了企业信用公示系统、天眼查和财经媒体报道，均未找到2024年后数据。
```

**Writing guidelines for this section**:
1. **Be specific, not generic**: Each caveat/gap must be specific to THIS report, not boilerplate (e.g., "本研究有局限性" is NOT acceptable)
2. **Caveats should affect conclusions**: Only list caveats that genuinely impact the reader's interpretation of findings
3. **Gaps should include search trail**: For each gap, briefly note what sources were tried and why data was unavailable — this demonstrates thorough research despite the gap
4. **Quantify when possible**: "3 out of 8 comparison banks did not disclose this metric" is better than "some banks' data is missing"

### Research Methodology (研究方法论) — NEW, RECOMMENDED

**Inspired by Deep Research Output Format's METHODOLOGY layer.** This section transforms the report from a "black box" of conclusions into a transparent, reproducible research artifact. Readers can assess the rigor of the research and replicate key steps.

**Position**: As subsection 5.4 (or equivalent), after "研究局限与信息空白", before the consolidated references section.

**Structure and example**:

```
### 5.4 研究方法论

本报告的研究过程遵循以下方法论框架：

**数据来源**：本报告综合使用了以下数据源——(1) 6家上市银行2020-2025年年度报告
原文（通过巨潮资讯网和各行投资者关系页面获取）；(2) 同花顺iFinD金融数据终端
（实时行情、财务数据交叉验证）；(3) Tushare金融数据API（历史财务数据批量拉取）；
(4) 8份券商深度研报（中信、国君、华泰等）；(5) 12篇微信公众号专业分析文章
（通过搜狗微信搜索获取）。

**搜索策略**：采用"API定量+定性补充"的双线研究法——首先通过iFinD和Tushare
拉取5年核心财务数据建立量化基线，再通过券商研报和行业报告补充战略定性分析，
最后通过微信公众号文章捕捉最新市场动态和实践案例。

**验证方法**：所有核心财务数据（营收、净利润、AUM、客户数等）均执行"年报原文
+ 金融API"双重验证，匹配容差±1%。对于非财务类数据（市场规模、行业排名等），
要求至少2个独立来源交叉印证。

**来源权重**：
- Tier 1（最高权重）：上市公司年报原文、监管机构公告、官方金融数据API
- Tier 2（中等权重）：头部券商研报（中信/国君/华泰/中金等）、行业协会报告
- Tier 3（参考权重）：财经媒体报道、微信公众号文章、行业评论
当不同层级来源存在数据冲突时，一律以Tier 1为准。
```

**Writing guidelines for this section**:
1. **Be concrete**: List actual source counts and names, not vague descriptions
2. **Show the workflow**: Describe the actual sequence of research steps, not just tools used
3. **Explain verification**: State how cross-checking was done, including tolerance thresholds
4. **Justify source weighting**: Explain the logic behind source prioritization

## Adaptive Structures

The default 6-section structure should be adapted based on research type:

### Industry-Only Research
- Expand Sections 1-2 (market & competitive landscape)
- Section 3 becomes brief company overviews (not deep dives)
- Add a "产业链分析" section if relevant

### Company-Only Research
- Section 1 becomes brief industry context
- Expand Section 3 into multiple detailed company analysis sections
- Add "财务分析" and "估值分析" sections

### Industry + Company Research (Full)
- Use the complete default structure
- Ensure Sections 1-2 set context for Section 3's deep dives
- Cross-reference between sections (e.g., "如前文分析的行业趋势...")

## Length Guidelines

| Research Type | Target Length | Sections | Core Chapter Min |
|---|---|---|---|
| Industry quick scan | 5,000-8,000 characters | 4 sections | 1,500字/章 |
| Company focused | 8,000-15,000 characters | 5-6 sections | 2,000字/章 |
| Full industry + company | 15,000-25,000 characters | 6+ sections | 2,500字/章 |
| Multi-company comparison | 20,000-35,000 characters | 7+ sections | 2,000字/章 |

These are guidelines; prioritize completeness, depth, and quality over word count. **核心原则：宁可长一些但有充实的数据和分析支撑，也不要短而空洞。** 辅助章节可以简洁，但核心分析章节必须详尽。
