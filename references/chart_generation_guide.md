# Chart Generation Guide

This document provides detailed instructions for generating and inserting data visualizations in research reports.

## IMPORTANT: Three-Layer Chart Generation Strategy

Chart generation follows a strict priority order:

| Priority | Method | When to Use |
|----------|--------|-------------|
| **Layer 1 (PRIMARY)** | `chart-py-generator` skill | DEFAULT for all charts. Load via `use_skill("chart-py-generator")`. Handles Chinese fonts, color palettes, and sizing automatically. |
| **Layer 2 (FALLBACK)** | Bundled `scripts/generate_chart.py` | When chart-py-generator is unavailable or the chart type is not supported. |
| **Layer 3 (LAST RESORT)** | Inline matplotlib Python | For highly custom visualizations that neither Layer 1 nor 2 can handle. |

**RULE**: Always try Layer 1 first. Only fall through to Layer 2/3 on explicit failure.

### Using chart-py-generator (Layer 1)

1. Load the skill: `use_skill("chart-py-generator")`
2. Follow the skill's instructions for data format and chart type specification
3. Request output as PNG files saved to `./charts/` directory
4. The skill automatically handles:
   - Chinese font configuration (no manual font setup needed)
   - Professional color palettes
   - Appropriate DPI and sizing for document embedding
   - Data source annotations

### Chart Output Requirements (ALL layers)

All generated charts MUST meet these requirements:
- **Format**: PNG, saved to `./charts/` directory
- **Resolution**: DPI >= 200 (150 minimum for fallback)
- **Size**: Figure width 10 inches, height 6 inches (adjustable for content)
- **Chinese fonts**: Must render Chinese characters correctly
- **⚠️ Source annotation [BLOCKING — mandatory for every chart]**: Bottom of every chart MUST show data source text. This is enforced at two levels:

**双层数据来源标注（缺一不可，均为 BLOCKING defect）**：

| 层级 | 位置 | 格式 | 说明 |
|------|------|------|------|
| **层1 — 图片内嵌** | 图表 PNG 底部 | `数据来源：[来源名称]（[时间]）` | 生成图表时 `--source` 参数必填，不允许留空或传 None |
| **层2 — 文档内标注** | 腾讯文档中 `<Image>` 标签下方 | `*数据来源：[来源名称]（[时间]）*` | MDX 内容中手动添加斜体标注行 |

**来源标注内容规范**：
- 必须具体到机构名称/文件名称，如 `招商银行2024年年报`、`Nilson Report 2024`
- 不允许使用模糊表述：`公开资料整理`、`网络数据`、`互联网` 均不可接受
- 多来源时逐一列出：`招商银行2024年年报、中国银行业协会2024年度报告`
- 包含测算数据时标注：`XX年报（基础数据）；测算方法详见正文`
- 时间信息必填

- **File naming**: `{section_slug}_{chart_type}_{index}.png` (e.g., `revenue_trend_bar_01.png`)

## Chart Upload & Insertion into Tencent Docs

### CRITICAL: Multi-Method Insertion Approach

Chart insertion is the most failure-prone step. Use this escalating approach:

**Method A (Preferred): Embed during document creation**
1. Upload each chart via `upload_image` MCP tool (pass raw base64, NOT file path)
2. Include the returned imageID in the MDX content passed to `create_smartcanvas_by_mdx`:
   ```mdx
   <Image src="imageID_here" alt="图1：营收趋势" />
   ```
3. This is the most reliable method as images are created with the document

**Method B: Post-creation insertion via smartcanvas.edit**
1. Use `smartcanvas.find` to locate the anchor text (heading or table above chart position)
2. Use `smartcanvas.edit` with `action=INSERT_AFTER` and `id=anchor_block_id`:
   ```
   content: "<Image src='imageID' alt='图表标题' />"
   ```
3. **⚠️ INSERT_AFTER 对 Image 块不生效（踩坑经验 2026-03-26）**：如果锚点本身是 Image 块，INSERT_AFTER 操作会静默失败（不报错但内容未插入）。这在"图表下方添加数据来源标注"时尤为常见。**解决方案**：改用 `INSERT_BEFORE` 对图片后面的下一个 block（如 Heading、Paragraph、Divider）来实现。具体步骤：
   - 先通过 `smartcanvas.read` 获取完整文档结构
   - 找到 Image 块的 ID，然后找其后紧跟的第一个非 Image block
   - 用 `INSERT_BEFORE` 该 block 来插入数据来源标注

**Method C (Fallback): Upload file and insert link**
1. If `upload_image` fails, use the `upload_file` tool to get a shareable URL
2. Insert as a clickable link: `[📊 点击查看：图表标题](uploaded_url)`

**Method D (Last resort): Data table only**
1. If all image methods fail, ensure the data table is present
2. Add note: "图表生成失败，请参考上方数据表格"

**Post-insertion verification**: After document assembly, use `get_content` or `smartcanvas.read` to verify chart images rendered. If < 50% visible, retry with Method B or C.

**Post-insertion 数据来源标注（文档内层2标注）**: 创建文档时如果图表是通过 MDX 的 `<Image>` 标签嵌入的，来源标注行会自动跟在图表后面。但如果需要在已有文档中为图表补充来源标注，注意：
- **不要**对 Image 块使用 INSERT_AFTER（会静默失败）
- **正确做法**：用 `smartcanvas.read` 获取文档结构 → 找到 Image 块后面的下一个 block → 对该 block 使用 `INSERT_BEFORE` 来插入来源标注
- 来源标注格式：`*数据来源：[来源名称]（[时间]）*`

**Common upload_image failures and fixes:**
| Error | Fix |
|-------|-----|
| Image too large | Reduce DPI to 150, compress with PIL `save(optimize=True)` |
| Invalid base64 | Use `base64.b64encode(f.read()).decode('utf-8')` — no data URI prefix |
| imageID not rendering | Likely expired (1-day limit) — re-upload in same session |
| Persistent failure | Switch to Method C (upload_file + link) |

## Chart Type Selection Matrix

### When to Use Each Chart Type

**Line Chart (折线图)**:
- Time-series data with 4+ data points
- Showing trends, growth trajectories, cyclical patterns
- Comparing trends of 2-4 entities over time
- Examples: Revenue growth over 5 years, market size evolution, stock price trends

**Bar Chart (柱状图)**:
- Comparing discrete categories or entities
- Ranking (horizontal bars for readability with long labels)
- Showing values at a single point in time
- Examples: Market share comparison, revenue by segment, company metrics side-by-side

**Stacked Bar Chart (堆叠柱状图)**:
- Showing composition/breakdown of categories
- Comparing parts-of-whole across multiple groups or time periods
- Examples: Revenue mix by business line, customer segment distribution

**Pie/Donut Chart (饼图/环形图)**:
- Single-point-in-time composition (3-7 segments max)
- Use sparingly; prefer stacked bars for multi-period comparisons
- Examples: Market share snapshot, revenue breakdown for one year

**Scatter Plot (散点图)**:
- Relationship between two continuous variables
- Identifying clusters, outliers, correlations
- Examples: Profitability vs growth rate, valuation vs earnings growth

**Bubble Chart (气泡图)**:
- Three variables simultaneously (x, y, bubble size)
- Examples: Market share (x) vs growth (y) vs revenue (size)

**Waterfall Chart (瀑布图)**:
- Bridge/decomposition analysis
- Showing cumulative effect of positive and negative contributions
- Examples: Profit bridge (revenue - costs - taxes = net income), year-over-year change decomposition

**Area Chart (面积图)**:
- Stacked area for composition over time
- Single area for emphasizing magnitude of trend
- Examples: AUM composition evolution, market segment size over time

## Styling Specification

### Color Palette

Use a professional, accessible color palette:

```python
COLORS = {
    'primary': '#1a73e8',      # Blue — primary series
    'secondary': '#ea4335',    # Red — secondary series / emphasis
    'tertiary': '#34a853',     # Green — tertiary series
    'quaternary': '#fbbc04',   # Yellow — quaternary series
    'fifth': '#9334e6',        # Purple — fifth series
    'sixth': '#ff6d01',        # Orange — sixth series
    'bg': '#ffffff',           # White background
    'grid': '#e8eaed',         # Light gray grid
    'text': '#202124',         # Dark gray text
    'subtext': '#5f6368',      # Medium gray for secondary text
}
```

For financial data (Chinese convention):
- Increase/positive: `#e74c3c` (red) 红涨
- Decrease/negative: `#27ae60` (green) 绿跌

### Font Configuration

```python
import matplotlib
import matplotlib.pyplot as plt

# Try multiple Chinese fonts for cross-platform compatibility
CHINESE_FONTS = [
    'PingFang SC',       # macOS
    'Heiti SC',          # macOS alternative
    'SimHei',            # Windows
    'WenQuanYi Micro Hei', # Linux
    'Noto Sans CJK SC',  # Cross-platform
    'Arial Unicode MS',  # Fallback
]

def setup_chinese_font():
    """Configure matplotlib to use available Chinese font."""
    import matplotlib.font_manager as fm
    available = set(f.name for f in fm.fontManager.ttflist)
    for font in CHINESE_FONTS:
        if font in available:
            plt.rcParams['font.sans-serif'] = [font]
            plt.rcParams['axes.unicode_minus'] = False
            return font
    print("Warning: No Chinese font found. Charts may not render Chinese correctly.")
    return None
```

### Chart Dimensions

```python
CHART_CONFIG = {
    'figure_width': 10,        # inches
    'figure_height': 6,        # inches — adjust for content
    'dpi': 200,                # high resolution for clear text
    'title_fontsize': 14,
    'label_fontsize': 11,
    'tick_fontsize': 10,
    'legend_fontsize': 10,
    'source_fontsize': 8,
    'padding': {'left': 0.12, 'right': 0.95, 'top': 0.90, 'bottom': 0.15},
}
```

### Data Source Annotation [BLOCKING — MANDATORY for EVERY chart]

Every chart MUST include a data source annotation at the bottom. **缺少数据来源标注的图表是 BLOCKING defect，必须重新生成。**

```python
# ⚠️ 此行代码为必填，不允许省略或传空字符串
fig.text(0.5, 0.02, '数据来源：招商银行年报（2019-2024）', 
         ha='center', fontsize=8, color='#5f6368', style='italic')
```

**来源标注规范**：
- 必须具体到来源机构/文件名称 + 时间：`数据来源：招商银行年报（2019-2024）`
- 多来源：`数据来源：招商银行年报（2019-2024）、中国银行业协会报告（2024）`
- 含测算数据：`数据来源：各公司年报（基础数据），测算方法详见正文`
- ❌ 不允许：`数据来源：公开资料整理` / `数据来源：网络` / 空字符串 / None

## Chart Generation Workflow

### Step 1: Prepare Data

Convert research data into chart-ready format:

```python
import pandas as pd

# Example: Multi-year revenue data
data = {
    'year': ['2019', '2020', '2021', '2022', '2023', '2024'],
    'revenue': [2697, 2905, 3312, 3447, 3391, 3575],
    'net_profit': [928, 973, 1199, 1380, 1466, 1483],
}
df = pd.DataFrame(data)
```

### Step 2: Generate Chart

Use the bundled script or write inline Python:

```python
import matplotlib.pyplot as plt
import numpy as np

setup_chinese_font()

fig, ax = plt.subplots(figsize=(10, 6), dpi=200)

# Bar chart with value labels
bars = ax.bar(df['year'], df['revenue'], color='#1a73e8', width=0.6)
for bar, val in zip(bars, df['revenue']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
            f'{val}', ha='center', va='bottom', fontsize=10)

ax.set_title('招商银行营业收入趋势（亿元）', fontsize=14, fontweight='bold', pad=15)
ax.set_ylabel('营业收入（亿元）', fontsize=11)
ax.set_xlabel('')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='y', alpha=0.3)
fig.text(0.5, 0.02, '数据来源：招商银行年报（2019-2024）', 
         ha='center', fontsize=8, color='#5f6368')

plt.tight_layout(rect=[0, 0.05, 1, 1])
plt.savefig('charts/cmb_revenue_trend.png', bbox_inches='tight')
plt.close()
```

### Step 3: Upload and Insert

Follow the **Multi-Method Insertion Approach** described at the top of this document. Quick reference:

```python
import base64

# Read chart image as base64
with open('charts/cmb_revenue_trend.png', 'rb') as f:
    image_b64 = base64.b64encode(f.read()).decode('utf-8')

# Upload via MCP: upload_image(image_base64=image_b64)
# Returns imageID valid for ~1 day
# Use imageID in document creation or post-insertion
```

### Step 4: Verify Placement

After insertion, use `get_content` or `smartcanvas.read` to verify images appear at correct positions. Count rendered images vs planned charts. If gap > 50%, retry with fallback methods.

## Common Chart Templates

### Template 1: Multi-Year Trend with Growth Rate

Combines bars (absolute values) with a line (growth rate) on dual y-axes:

```python
fig, ax1 = plt.subplots(figsize=(10, 6), dpi=200)
ax2 = ax1.twinx()

# Bars for absolute values
ax1.bar(years, values, color='#1a73e8', alpha=0.8, width=0.5)
# Line for growth rate
ax2.plot(years, growth_rates, color='#ea4335', marker='o', linewidth=2)

ax1.set_ylabel('金额（亿元）')
ax2.set_ylabel('同比增速（%）')
```

### Template 2: Company Comparison Grouped Bar

```python
x = np.arange(len(metrics))
width = 0.25

fig, ax = plt.subplots(figsize=(12, 6), dpi=200)
ax.bar(x - width, company_a_values, width, label='公司A', color='#1a73e8')
ax.bar(x, company_b_values, width, label='公司B', color='#ea4335')
ax.bar(x + width, company_c_values, width, label='公司C', color='#34a853')

ax.set_xticks(x)
ax.set_xticklabels(metrics)
ax.legend()
```

### Template 3: Market Share Pie/Donut

```python
fig, ax = plt.subplots(figsize=(8, 8), dpi=200)
wedges, texts, autotexts = ax.pie(
    shares, labels=companies, autopct='%1.1f%%',
    colors=['#1a73e8', '#ea4335', '#34a853', '#fbbc04', '#9334e6'],
    startangle=90, pctdistance=0.85
)
# Donut effect
centre = plt.Circle((0, 0), 0.55, fc='white')
ax.add_patch(centre)
```

## Troubleshooting

### Chinese Characters Not Rendering
1. **Layer 1 (chart-py-generator)**: Should auto-handle; if not, report as skill bug
2. **Layer 2/3 (matplotlib)**: Check available fonts: `matplotlib.font_manager.fontManager.ttflist`
3. Install a Chinese font and rebuild font cache: `matplotlib.font_manager._load_fontmanager(try_read_cache=False)`
4. macOS font priority: PingFang SC > Heiti SC > Arial Unicode MS
5. As last resort, use English labels

### Charts Too Large for Upload
- Reduce DPI to 150 (minimum for readable text)
- Reduce figure dimensions to 8x5 inches
- Compress PNG: `from PIL import Image; img = Image.open(path); img.save(path, optimize=True)`
- Target file size: < 1MB per chart image

### Image Upload Fails (upload_image MCP)
- Ensure base64 string is clean (no `data:image/png;base64,` prefix)
- Check image size (recommend < 2MB)
- Retry once with reduced size
- If persistent → switch to Method C (upload_file + link) immediately, do NOT waste time on repeated retries

### Images Not Visible in Document After Insertion
- imageID may have expired (1-day limit) — regenerate and re-upload
- Check if the MDX syntax is correct: `<Image src="imageID" alt="title" />`
- Try Method B (post-creation insertion) if Method A failed
- Final fallback: Method C (upload_file + clickable link)
