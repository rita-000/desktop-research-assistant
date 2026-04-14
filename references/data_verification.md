# Data Verification — Operational SOP

This document defines the **mandatory, step-by-step** process for verifying every data point before it enters the final research report. This is not a guideline — it is a gate that MUST be passed.

## 1. Data Registry Format

All numerical data collected during Phase 2 MUST be stored in a `data_registry.json` file. Each entry follows this schema:

```json
{
  "id": "CMB_revenue_2024",
  "metric": "招商银行2024年营业收入",
  "value": 3374.2,
  "unit": "亿元",
  "time_period": "FY2024",
  "entity": "招商银行",
  "entity_code": "600036.SH",
  "classification": "factual",
  "source_1": {
    "name": "招商银行2024年年度报告",
    "type": "Tier1_filing",
    "url_or_page": "p.12",
    "raw_value": 3374.2
  },
  "source_2": {
    "name": "iFinD MCP ifind_basic_data",
    "type": "Tier1_api",
    "api_call": "mcp_call_tool(ifind, ifind_basic_data, codes=600036.SH, indicators=ths_revenue_stock, params=2024-12-31)",
    "raw_value": 3374.2
  },
  "verified": true,
  "discrepancy_note": null,
  "used_in_sections": ["executive_summary", "section_4_financials"]
}
```

**Mandatory fields**: id, metric, value, unit, time_period, classification, source_1, verified.
**Mandatory for listed companies**: source_2 (from API), entity_code.

## 2. Verification Tiers — What MUST be Verified and How

### Tier A: Listed Company Financial Data (ZERO tolerance)

Applies to: revenue, net profit, total assets, ROE, ROA, NIM, cost-income ratio, dividend, EPS, and all balance sheet / income statement / cash flow items for any listed company.

**Mandatory process**:
1. Collect from primary source (annual report, earnings release)
2. **MUST** cross-check against at least ONE official API:
   - **Option 1 (PREFERRED)**: `ifind` MCP server → 通过 `mcp_call_tool(serverName="ifind", toolName="ifind_basic_data", ...)` 查询。示例：查招商银行 PE-TTM，参数 codes="600036.SH", indicators="ths_pe_ttm_stock", params="2024-12-31"
   - **Option 2**: `finance-data-retrieval` skill → Tushare API (income, balancesheet, cashflow, daily_basic, fina_indicator)
   - **Option 3**: `mx_data` skill → 东方财富妙想 data queries
3. Compare values: tolerance ≤ 1% for monetary figures, exact match for ratios/percentages
4. If mismatch > 1%: investigate definition/unit/period differences, document resolution
5. Record both values and verification status in the Data Registry

**Example API verification call**:
```
For 招商银行 2024 revenue:
→ iFinD MCP: mcp_call_tool(serverName="ifind", toolName="ifind_basic_data",
    arguments='{"codes":"600036.SH","indicators":"ths_revenue_stock","params":"2024-12-31"}')
→ Or finance-data-retrieval: "查询招商银行(600036.SH) 2024年度利润表中的营业收入"
→ Compare with annual report figure
```

### Tier B: Market Size, Industry Metrics (cross-web verification)

Applies to: TAM/SAM estimates, industry growth rates, penetration rates, market share rankings.

**Mandatory process**:
1. Collect from primary source (consulting report, industry association, government stats)
2. Search for at least ONE additional independent source via web_search or wechat-article-search
3. Perform sanity check:
   - Does top-N players' combined revenue roughly equal claimed market size?
   - Is the growth rate consistent with known macro trends?
   - Does the penetration rate make sense given population/user base?
4. If only one source available: annotate `[单一来源]` and note the source reliability tier
5. If two sources disagree by >20%: note both figures, explain likely reason, state which is used and why

### Tier C: Qualitative/Contextual Data (attribution required)

Applies to: strategy descriptions, management commentary, product features, user feedback.

**Mandatory process**:
1. Attribute to specific source (interview, earnings call transcript, press release)
2. If quoting a claim that includes numbers (e.g., "CEO said user base grew 30%"), the number itself must go through Tier A or Tier B verification
3. Distinguish between direct quotes and paraphrased summaries

## 3. Internal Consistency Checks

These checks MUST be run before writing the report and again after the report draft is complete.

### 3.1 Same-Metric Consistency

Search the Data Registry for entries where the same metric appears with different values:
- Same company, same metric, same period → values MUST match
- If collected by different subagents with different values → resolve to ONE authoritative value, delete/update the other

### 3.2 Arithmetic Consistency

| Check | Rule | Example |
|-------|------|---------|
| Segment sum | Sum of parts = total (±1%) | 零售收入 + 公司收入 + 其他 ≈ 总营收 |
| Growth rate | (End - Start) / Start × 100 = stated growth rate | 营收从3000→3374, YoY增速应为12.5% |
| Percentage composition | Sum of all segments ≈ 100% (±1%) | 各业务收入占比之和 |
| CAGR consistency | CAGR matches annual figures over the stated period | 5年CAGR与逐年数据一致 |
| Per-share metrics | EPS × shares ≈ net profit | 每股收益 × 总股本 ≈ 净利润 |
| Ratio inputs | ROE = Net Income / Equity; NIM = Net Interest Income / Average Interest-Earning Assets | 比率的分子分母一致 |

### 3.3 Unit Consistency

- All monetary values in the report use the SAME unit (default: 亿元 for large companies, 万元 for small ones)
- If mixing 亿元 and 万元, each instance MUST have an explicit unit label
- Percentages: use "12.5%" format, NOT "0.125" unless in a calculation context
- Date format: "2024年" or "FY2024", NOT mixed formats in the same table

### 3.4 Cross-Section Consistency

The same data point appearing in multiple sections MUST show the same value:
- Executive Summary ↔ Detailed Section
- Comparison Tables ↔ Individual Company Sections
- Text prose ↔ Table ↔ Chart (the "triangle rule")

### 3.5 Table Column Caliber Uniformity (表格同列口径一致) [NEW — 2026-03-26]

**This is a frequently occurring defect** — the same column in a comparison table uses different measurement calibers for different rows.

**Mandatory checks for every comparison table:**

1. **Same column, same caliber**: Every cell in a single column MUST use the same measurement type:
   - ❌ "环比变化"列：蚂蚁基金 `+15.3%`（百分比），招商银行 `+1,185亿元`（绝对值）
   - ✅ "环比变化"列：蚂蚁基金 `+15.3%`，招商银行 `+24.1%`（统一百分比）

2. **No empty cells**: 空缺数据必须显式标注"—"或"未披露"，不允许留空白。空白单元格给读者的感觉是"编辑遗漏"而非"数据不可获取"。

3. **Quantitative over qualitative**: 如果某行给了具体数值（如"约240亿元"），则同列其他行也应尽量给数值，而非仅给文字排名（如"次席"）。如果数值确实无法获取，应写"约X亿元（次席）"或"未披露（业内约第二）"。

4. **Resolution protocol when calibers conflict**:
   - Step 1: 确定该列的"目标口径"（优先选择数据最完整的口径）
   - Step 2: 对不符合目标口径的行，尝试换算（如绝对值→百分比：需要基期数据）
   - Step 3: 如果无法换算，标注"—（仅披露绝对值：+1,185亿元）"以保留原始信息
   - Step 4: 完全无数据的行标注"—"或"未披露"

**Example — Before and After fix:**

Before (口径不一致):
| 机构 | 托管规模 |
|------|---------|
| 招行 | 约240亿元（领跑） |
| 建行 | 次席 |
| 中行 | 第三 |

After (口径统一):
| 机构 | 托管规模 |
|------|---------|
| 招行 | 约240亿元（领跑） |
| 建行 | 约180亿元（次席） |
| 中行 | 约120亿元（第三） |

## 4. Source Priority Hierarchy

When multiple sources provide conflicting data, resolve using this priority:

| Priority | Source Type | Examples | Tolerance |
|----------|-----------|----------|-----------|
| 1 | Official audited filings | Annual reports, prospectuses | 0% — definitive |
| 2 | Regulatory/exchange data | CSRC filings, exchange announcements | 0% |
| 3 | Official API (structured feeds) | Tushare, iFinD, 东方财富 | ≤1% vs filings |
| 4 | Government statistics | 统计局, 央行, 银保监会 | Use as-is |
| 5 | Industry associations | 中国银行业协会, 中基协 | ≤5% vs gov stats |
| 6 | Broker research reports | 券商研报 | May contain estimates — verify underlying data |
| 7 | Consulting firm reports | McKinsey, BCG, iResearch | Methodology varies — note approach |
| 8 | Quality news sources | 财新, 21世纪经济报道 | May round figures — use for leads only |
| 9 | WeChat articles | 公众号文章 | Cross-verify ALL numbers |
| 10 | General web content | Blogs, forums | Do NOT use for numerical data |

## 5. Discrepancy Resolution Protocol

When Source A says X and Source B says Y:

```
Step 1: Definition check
  → Are they measuring the same thing?
  → e.g., "revenue" could be 营业收入 vs 营业总收入 vs 手续费及佣金净收入

Step 2: Period check
  → Same fiscal year? Same quarter? Interim vs final?

Step 3: Unit check
  → 万元 vs 亿元? RMB vs USD? Pre-tax vs post-tax?

Step 4: Recency check
  → Is one source using restated/adjusted figures?

Step 5: Priority resolution
  → Apply the hierarchy table above
  → Document: "来源A报告X亿元，来源B报告Y亿元。差异原因：[explanation]。本报告采用来源A，因其[reason]。"
```

## 6. Subagent Data Handoff Rules

**Updated 2026-04-03: Subagents now return "数据卡片" format (see SKILL.md Phase 2.2). Processing rules updated accordingly.**

When receiving data cards from research subagents:

1. **[未找到] is a GOOD result** — it means the subagent followed the accuracy red lines. Do NOT penalize or re-deploy a subagent simply because it returned many [未找到]. A subagent that returns 5 real data points + 10 [未找到] is infinitely more valuable than one that returns 15 plausible-looking but fabricated data points.

2. **Verify "出处三要素" for every data card with a value**:
   - (a) 来源名称 — is it a specific document/report, not just a website name?
   - (b) 来源URL — does it point to a specific page (not a homepage)?
   - (c) 原文摘录 — does the quoted text actually contain the claimed number?
   If any of (a)(b)(c) is missing or suspicious → treat as unverified, re-verify independently

3. **Cards without 原文摘录 are automatically suspect**: The original text excerpt is the strongest anti-fabrication signal. If a subagent provides a number and URL but no excerpt, it may have inferred the number from a search snippet rather than reading the actual page. Verify independently.

4. **Never trust subagent numerical data at face value** — even with 出处三要素, still record in Data Registry and flag for Phase 3 cross-verification

5. When subagents return conflicting data for the same metric, do NOT average — resolve through the source priority hierarchy (Section 4)

6. **If a subagent returns a table instead of data cards** (i.e., did not follow the 宁缺毋滥 prompt), treat the ENTIRE table as a `[待验证-subagent草稿]` per SKILL.md Phase 2.5 rules. Every cell must be independently verified.

## 7. Data Quality Thresholds

Before proceeding from Phase 3 to Phase 4:

| Report Type | Min Verified % | Max Single-Source % | Action if Below Threshold |
|-------------|---------------|--------------------|-----------------------------|
| Company research (公司研究) | ≥ 70% | ≤ 20% | Deploy additional API verification subagent |
| Industry research (行业研究) | ≥ 50% | ≤ 30% | Deploy additional web verification subagent |
| Quick analysis (快速分析) | ≥ 40% | ≤ 40% | Annotate prominently as preliminary |

## 8. Common Pitfalls & How to Avoid Them

| Pitfall | Example | Prevention |
|---------|---------|------------|
| Stale data from web search | Using 2022 revenue as "latest" | Always check the year; verify against API for most recent filing |
| Mixing company-level and segment-level | Reporting 零售AUM as total AUM | Always label entity level (group vs segment) |
| Rounding drift | 3374.2亿 in table, "约3400亿" in text → text reader gets wrong impression | Use exact figures in text, round only in high-level summaries with "约" prefix |
| Currency confusion | Mixing HKD and CNY for HK-listed companies | Always state currency explicitly |
| Subagent hallucination | Subagent invents plausible-sounding numbers | Enforce 宁缺毋滥 prompt (SKILL.md 2.2); require 出处三要素; verify 原文摘录 |
| **Subagent returns table not cards** | Subagent ignores 数据卡片 format, returns formatted table | Treat entire table as `[待验证-subagent草稿]`; verify every cell |
| **[未找到] panic** | Lead agent re-deploys subagents or fills gaps with guesses because too many [未找到] | [未找到] is NORMAL. Accept gaps; mark `[信息空白]` in report |
| Growth rate base error | Computing 2024 YoY growth using 2022 as base instead of 2023 | Verify base year explicitly in CAGR/YoY calculations |
| **Table column caliber mixing** | 环比变化列：蚂蚁+15.3%，招行+1,185亿元 | **同一列必须用同一口径**；空缺数据标"—"或"未披露" |
| **Incomplete table cells** | 表格某些单元格留空白 | 空缺=显式标注"—"或"未披露"，不允许空白 |
