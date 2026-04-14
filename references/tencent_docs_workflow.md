# Tencent Docs Workflow Reference

This document provides step-by-step instructions for creating and editing Tencent Docs (腾讯文档) via MCP tools to assemble research reports.

## Prerequisite: Load the tencent-docs Skill

Before any document operations, load the tencent-docs skill:

```
use_skill("tencent-docs")
```

This ensures you have the latest instructions and conventions for working with the tencent-docs MCP server.

## Step 1: Create the Document

### Using create_smartcanvas_by_mdx (Preferred)

The primary method is to create a rich document from MDX/Markdown content:

```
MCP tool: create_smartcanvas_by_mdx
Arguments:
  title: "研究主题深度研究报告"
  mdx: "<complete markdown content of the report>"
```

**Content Preparation Rules**:
- Write complete Markdown with proper heading hierarchy (H1 = title, H2 = major sections, H3/H4 = subsections)
- Include all tables in standard Markdown table syntax
- **PREFERRED**: Upload chart images first via `upload_image`, then embed imageIDs directly in the MDX content using `<Image src="imageID" alt="title" />` (Method A — most reliable)
- The `title` parameter becomes the document title; no need to repeat it as H1 in the MDX content
- Keep the MDX under approximately 50,000 characters per call for reliability

**⚠️ CRITICAL — content_format 参数规则（必须遵守）**:

| 场景 | content_format | 说明 |
|------|---------------|------|
| 包含 `<Image>` 标签 | `mdx`（默认）或不传 | ✅ 正确：图片正常渲染 |
| 包含 `<Image>` 标签 | `markdown` | ❌ 错误：`<Image>` 被当纯文本，显示为 imageID 乱码 |
| 纯文本（无图片） | `markdown` 或 `mdx` | 均可 |

**强制规则**：当文档内容包含任何 `<Image src="..." />` 标签时，**永远不要传 `content_format: 'markdown'`**。使用默认值（mdx）即可。

**乱码修复方法**：如果已经误用 markdown 模式创建了文档导致图片乱码，可以通过以下步骤修复：
1. 用 `smartcanvas.read` 读取文档的 MDX 结构，提取包含乱码的 Paragraph Block ID
2. 重新 `upload_image` 上传图片获取新 imageID（或复用未过期的旧 imageID）
3. 用 `smartcanvas.edit` 的 `UPDATE` 操作将乱码 Paragraph 替换为 `<Image src="imageID" alt="title" />`

**For Very Long Reports** (>50,000 characters):
1. Create the document with the first portion of content (Executive Summary + first 2-3 sections)
2. Use `smartcanvas.edit` with action=INSERT_AFTER (id empty) to append remaining sections
3. This sequential approach is more reliable for large documents

### Document Creation Response

On success, the response includes:
- `file_id`: The document ID (e.g., "daiETEAhcmBf") — save this for all subsequent operations
- `file_url`: The shareable URL to the document

## Step 2: Insert Chart Images (CRITICAL — Multi-Method Approach)

After the document is created and chart images are generated:

### 2.0 Chart Insertion Strategy Overview

Chart insertion is the **most failure-prone** step. Always have fallback methods ready.

| Priority | Method | Reliability | When to Use |
|----------|--------|-------------|-------------|
| A (Best) | Embed in `create_smartcanvas_by_mdx` | ★★★★★ | Default — include images during initial doc creation |
| B | Post-creation via `smartcanvas.edit` INSERT_AFTER | ★★★★ | For charts that couldn't be embedded initially |
| C | `upload_file` + clickable link | ★★★★★ | When upload_image MCP fails |
| D | Data table only | ★★★★★ | Last resort — always works |

### 2.1 Upload Image

```
MCP tool: upload_image
Arguments:
  image_base64: "<base64-encoded image data>"
```

**Critical rules:**
- Pass the **raw base64 string**, NOT a file path or URL
- Generate base64 correctly: `base64.b64encode(open(path, 'rb').read()).decode('utf-8')`
- Do NOT include the `data:image/png;base64,` prefix — raw base64 only
- The returned `imageID` is valid for approximately **1 day**
- Generate and upload ALL images in the same session as document assembly
- If image is > 2MB, compress first: reduce DPI to 150 or use PIL optimize

### 2.2 Method A — Embed During Document Creation (PREFERRED)

When building the MDX content for `create_smartcanvas_by_mdx`, include chart images directly:

```mdx
## 一、行业趋势分析

**行业持续增长，2024年市场规模突破X万亿。**

| 年份 | 市场规模（万亿） | 增速 |
|------|----------------|------|
| 2020 | 10.2 | +12% |
| ... | ... | ... |

<Image src="imageID_from_upload" alt="图1：行业市场规模趋势" />

*数据来源：[中国银行业协会](url)*
```

This embeds the chart image as part of the document creation, which is significantly more reliable than post-creation insertion.

### 2.3 Method B — Post-Creation Insertion via smartcanvas.edit

If some charts couldn't be embedded in Method A:

1. **Find anchor position:**
```
MCP tool: smartcanvas.find
Arguments:
  file_id: "<document_id>"
  query: "图1" (or the table/heading text above where chart should go)
```

2. **Insert after anchor:**
```
MCP tool: smartcanvas.edit
Arguments:
  file_id: "<document_id>"
  action: "INSERT_AFTER"
  id: "<anchor_block_id from find result>"
  content: "<Image src='imageID' alt='图表标题' />"
```

3. **⚠️ INSERT_AFTER 对 Image 块的限制（踩坑经验 2026-03-26）**：
   - `INSERT_AFTER` 对 Image 块执行时会**静默失败**（API 返回正常但内容未插入）
   - 这在"为已有图表补充数据来源标注"时尤为常见
   - **解决方案**：改用 `INSERT_BEFORE` + 图片后面的下一个 block：
     ```python
     # 1. smartcanvas.read 获取完整结构
     # 2. 找到 Image 块的 ID，找其后紧跟的第一个非 Image block（如 Heading、Paragraph）
     # 3. INSERT_BEFORE 该 block
     sc_edit("INSERT_BEFORE", next_block_id, "*数据来源：招商银行年报（2024）*")
     ```
   - **注意**：INSERT_AFTER 对 Paragraph、Heading、BulletedList、Table 等块类型均正常工作，仅 Image 块有此问题

### 2.4 Method C — Upload File and Insert Link (Fallback)

If `upload_image` MCP fails entirely:

1. Use `upload_file` tool to upload the chart PNG → get shareable URL
2. Insert the URL as a clickable link via `smartcanvas.edit`:
```
content: "[📊 点击查看：营收趋势图](https://uploaded_url)"
```

### 2.5 Method D — Data Table Only (Last Resort)

If all image methods fail:
- Ensure the corresponding data table is already in the document
- Add a note: "图表暂时无法显示，请参考上方数据表格"

### 2.6 Verify Image Placement

```
MCP tool: get_content OR smartcanvas.read
Arguments:
  file_id: "<document_id>"
```

**GATE**: Count rendered images in document. If < 50% of planned charts are visible, retry failed ones with Method B or C.

## Step 3: Edit Existing Content

### Read Current Content

```
MCP tool: get_content  (for full text)
  OR
MCP tool: smartcanvas.read  (for MDX format with block structure)
Arguments:
  file_id: "<document_id>"
```

### Search for Specific Content (to get Block IDs for editing)

```
MCP tool: smartcanvas.find
Arguments:
  file_id: "<document_id>"
  query: "<text to search for>"
```
Returns matching blocks with their `id` (block ID) and `content` (MDX format). Use these block IDs for INSERT_BEFORE/INSERT_AFTER/UPDATE/DELETE operations.

### Modify Content

```
MCP tool: smartcanvas.edit
Arguments:
  file_id: "<document_id>"
  action: "UPDATE"
  id: "<block_id>"
  content: "<new MDX content>"
```

### Delete Content

```
MCP tool: smartcanvas.edit
Arguments:
  file_id: "<document_id>"
  action: "DELETE"
  id: "<block_id>"
```

### Insert Content at Specific Position

```
MCP tool: smartcanvas.edit
Arguments:
  file_id: "<document_id>"
  action: "INSERT_AFTER"  (or "INSERT_BEFORE")
  id: "<anchor_block_id>"  (empty = append to document end)
  content: "<MDX content to insert>"
```

**Note on deprecated APIs**: The following tools are deprecated and should NOT be used:
- `smartcanvas.create_smartcanvas_element` → use `smartcanvas.edit` with INSERT_BEFORE/INSERT_AFTER
- `smartcanvas.delete_element` → use `smartcanvas.edit` with DELETE
- `smartcanvas.update_element` → use `smartcanvas.edit` with UPDATE
- `smartcanvas.append_insert_smartcanvas_by_markdown` → use `smartcanvas.edit` with INSERT_AFTER (id empty)
- `smartcanvas.get_element_info` → use `smartcanvas.find`
- `smartcanvas.get_page_info` → use `smartcanvas.read`

## Step 4: Set Document Permissions

After the document is fully assembled:

```
MCP tool: manage.set_privilege
Arguments:
  file_id: "<document_id>"
  policy: 3  # 3 = 所有人可编辑
```

Policy values:
- `0`: Private (仅自己)
- `1`: Specific members
- `2`: Everyone can view (所有人可查看)
- `3`: Everyone can edit (所有人可编辑)

## Common Issues & Solutions

### Content Truncation
- If `create_smartcanvas_by_mdx` seems to truncate long content, split into initial creation + append calls
- Use `smartcanvas.edit` with INSERT_AFTER (id empty) to append remaining sections
- Each append call should be under ~20,000 characters

### Image Display Issues
- Ensure `upload_image` receives actual base64 data, not file paths
- If images don't display, verify the imageID is still valid (1-day expiry)
- **Escalation path**: upload_image fail → upload_file + link → data table only
- NEVER spend more than 2 retry attempts on upload_image before switching to fallback

### ⚠️ Image Garbled as Encoded Text (图片显示为乱码字符串)
**Symptom**: 文档中图片位置显示一长串随机字符（如 `<Image src="KlCYcLj1..." alt="图1..." />`），而不是正常的图片。

**Root Cause**: 使用 `content_format: 'markdown'` 创建文档时，`<Image>` 是 MDX 组件语法，不被 Markdown 解析器识别，被当作纯文本原样输出。反斜杠转义进一步将标签变为不可读的乱码。

**Prevention**: 包含 `<Image>` 标签时，**始终使用 `content_format: 'mdx'`（默认值）**。不要显式传 `content_format: 'markdown'`。

**Fix (if already happened)**:
1. `smartcanvas.read` → 获取文档 MDX 结构
2. 从输出中提取包含乱码 `<Image` 文本的 Paragraph Block ID
3. `upload_image` → 获取新 imageID（如旧的未过期也可复用）
4. `smartcanvas.edit` action=UPDATE, id=<block_id>, content=`<Image src="imageID" alt="title" />`
5. 逐一替换所有乱码段落，每次替换后确认 SUCCESS

### ⚠️ Markdown ![alt](imageID) 语法不渲染为图片（踩坑经验 2026-03-31）
**Symptom**: 使用 `content_format: 'markdown'` 创建文档，图片使用标准 Markdown 语法 `![alt](imageID)` 引用。结果：图片**完全不显示**——不是乱码，而是图片 Block 根本不存在于文档中，只剩下文字标题。

**Root Cause**: 腾讯文档的 Markdown 解析器**不支持**将 `![alt](非URL字符串)` 解析为图片。`imageID` 不是 URL（不以 http/https 开头），所以被忽略或当作无效引用。只有 MDX 格式的 `<Image src='imageID' />` 组件语法才能正确引用 upload_image 返回的 imageID。

**Prevention（强制规则）**: **所有包含图片的研究报告，必须使用 `content_format: 'mdx'`（默认值）创建文档。** 即使文档内容是标准 Markdown 格式（无需 MDX 高级组件），只要包含图片就必须用 MDX 模式 + `<Image>` 标签。

**Fix (if already happened)**:
1. `smartcanvas.find` → 搜索图表标题文字（如"图1"），获取标题 Block ID
2. `smartcanvas.edit` action=INSERT_AFTER, id=<标题block_id>, content=`<Image src='imageID' alt='图表标题' />`
3. 逐张补插所有图片
4. 用 `get_content` 通读全文确认所有图片均正确显示

### Document Read Issues
- `smartcanvas.find` may return empty if query text doesn't match exactly — try shorter query strings
- Use `smartcanvas.read` (page_id empty) to get the first page's full content
- Use `get_content` for a simpler text-only view

### INSERT_AFTER Anchor Type Limitations (踩坑经验 2026-03-26)
- `INSERT_AFTER` 对 **Image 块** 执行时会静默失败（API 返回 SUCCESS 但内容未插入）
- 对 Paragraph、Heading、BulletedList、Divider、Table 块均正常
- **典型场景**：给图表添加数据来源标注时，如果尝试 INSERT_AFTER Image 块会失败
- **解决方案**：用 `smartcanvas.read` 获取结构 → 找到 Image 块后的下一个 block → `INSERT_BEFORE` 该 block
- **UPDATE 后原 block id 会失效**（状态变为 disabled），需通过 `smartcanvas.find` 或 `smartcanvas.read` 获取新 id
- **INSERT_AFTER 不会改变锚点 block 的 id**（只有 UPDATE 才会），可以对同一锚点连续 INSERT
- **`- ` 前缀的内容**被腾讯文档自动转换为 `BulletedList` 元素（非 Paragraph），搜索和编辑时需注意元素类型

## Workflow Summary

```
1. Load tencent-docs skill
2. Load chart-py-generator skill
3. Prepare report content as Markdown (with inline source links)
4. Generate chart images via chart-py-generator → save to ./charts/
5. Upload images via upload_image → get imageIDs
6. Create document via create_smartcanvas_by_mdx (embed imageIDs in MDX)
7. Save file_id and file_url
8. Verify content via get_content / smartcanvas.read
9. For any missing charts: retry with Method B (smartcanvas.edit) or C (upload_file + link)
10. Set permissions via manage.set_privilege (policy=3)
11. Deliver file_url to user
```

**Quality gates before delivery:**
- [ ] Executive summary present at top
- [ ] Every H2 section has section-level summary paragraph
- [ ] No paragraph exceeds 150 Chinese characters without bullet/structure
- [ ] All numbers have inline source links
- [ ] Chart count meets minimum quota
- [ ] All reference URLs are real clickable links
