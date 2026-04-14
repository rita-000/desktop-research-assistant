#!/usr/bin/env python3
"""
SEC EDGAR API 查询工具
=====================
用途：desktop-research-assistant skill 的 Tier 1 数据源，
     直接从 SEC 官方获取美国上市公司/投顾公司的原始文件和财务数据。

API 文档：https://www.sec.gov/search-filings/edgar-application-programming-interfaces
限频：10 requests/second（按 IP 计）
认证：无需 API Key，但必须设置包含联系邮箱的 User-Agent

使用方式：
  # 1. 按公司名/Ticker搜索CIK
  python3 sec_edgar_query.py search "Apple"
  python3 sec_edgar_query.py search "AAPL"

  # 2. 获取公司基本信息和最近提交文件
  python3 sec_edgar_query.py submissions 0000320193

  # 3. 获取公司最近的10-K/10-Q文件列表
  python3 sec_edgar_query.py filings 0000320193 --form 10-K

  # 4. 获取XBRL财务数据（特定指标）
  python3 sec_edgar_query.py concept 0000320193 us-gaap Revenue

  # 5. 获取公司所有XBRL财务数据
  python3 sec_edgar_query.py facts 0000320193

  # 6. 下载特定文件
  python3 sec_edgar_query.py download "https://www.sec.gov/Archives/edgar/data/320193/..."
"""

import sys
import json
import time
import argparse
import urllib.request
import urllib.error
import os

# SEC 要求 User-Agent 包含应用名称和联系邮箱
USER_AGENT = "DesktopResearchAssistant/1.0 (research-tool; contact@example.com)"
BASE_URL = "https://data.sec.gov"
EFTS_URL = "https://efts.sec.gov/LATEST/search-index?q={query}&dateRange=custom&startdt=2020-01-01&enddt=2026-12-31&forms=10-K,10-Q,8-K"

# Ticker → CIK 映射文件（SEC 官方提供）
TICKER_URL = "https://www.sec.gov/files/company_tickers.json"


def _request(url, max_retries=3):
    """发送 HTTP 请求，自动重试和限频"""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    req = urllib.request.Request(url, headers=headers)

    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read().decode("utf-8")
                return json.loads(data) if resp.headers.get("Content-Type", "").startswith("application/json") else data
        except urllib.error.HTTPError as e:
            if e.code == 429:  # Rate limited
                wait = 2 ** (attempt + 1)
                print(f"[Rate limited] Waiting {wait}s before retry...", file=sys.stderr)
                time.sleep(wait)
                continue
            elif e.code == 404:
                print(f"[404] Not found: {url}", file=sys.stderr)
                return None
            else:
                print(f"[HTTP {e.code}] {e.reason}: {url}", file=sys.stderr)
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                return None
        except Exception as e:
            print(f"[Error] {e}", file=sys.stderr)
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return None
    return None


def pad_cik(cik):
    """将 CIK 补零到 10 位"""
    return str(cik).zfill(10)


def search_company(query):
    """
    按公司名或 Ticker 搜索 CIK。
    使用 SEC 官方的 company_tickers.json 文件。
    """
    print(f"Searching for: {query}")
    data = _request(TICKER_URL)
    if not data:
        print("Failed to fetch ticker data", file=sys.stderr)
        return

    query_lower = query.lower().strip()
    results = []

    for _, entry in data.items():
        ticker = entry.get("ticker", "").lower()
        title = entry.get("title", "").lower()
        cik = str(entry.get("cik_str", ""))

        if query_lower == ticker or query_lower in title:
            results.append({
                "cik": pad_cik(cik),
                "ticker": entry.get("ticker", ""),
                "name": entry.get("title", "")
            })

    if not results:
        print(f"No results found for '{query}'")
        return

    # 精确 ticker 匹配排在前面
    results.sort(key=lambda x: (0 if x["ticker"].lower() == query_lower else 1, x["name"]))

    print(f"\nFound {len(results)} result(s):\n")
    print(f"{'CIK':<14} {'Ticker':<8} {'Company Name'}")
    print("-" * 60)
    for r in results[:20]:  # 最多显示 20 条
        print(f"{r['cik']:<14} {r['ticker']:<8} {r['name']}")


def get_submissions(cik):
    """获取公司基本信息和最近提交文件"""
    cik = pad_cik(cik)
    url = f"{BASE_URL}/submissions/CIK{cik}.json"
    print(f"Fetching submissions for CIK {cik}...")
    data = _request(url)
    if not data:
        return

    # 基本信息
    print(f"\n{'='*60}")
    print(f"Company: {data.get('name', 'N/A')}")
    print(f"CIK:     {cik}")
    print(f"SIC:     {data.get('sic', 'N/A')} ({data.get('sicDescription', 'N/A')})")
    print(f"Ticker:  {', '.join(data.get('tickers', [])) or 'N/A'}")
    print(f"Exchange: {', '.join(data.get('exchanges', [])) or 'N/A'}")
    print(f"State:   {data.get('stateOfIncorporation', 'N/A')}")
    print(f"Fiscal Year End: {data.get('fiscalYearEnd', 'N/A')}")
    print(f"{'='*60}")

    # 最近提交文件
    recent = data.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    accessions = recent.get("accessionNumber", [])
    docs = recent.get("primaryDocument", [])
    descs = recent.get("primaryDocDescription", [])

    print(f"\nRecent Filings (showing up to 20):\n")
    print(f"{'Date':<12} {'Form':<10} {'Description':<40} {'Accession'}")
    print("-" * 100)
    for i in range(min(20, len(forms))):
        desc = descs[i] if i < len(descs) else ""
        print(f"{dates[i]:<12} {forms[i]:<10} {desc[:38]:<40} {accessions[i]}")

    return data


def get_filings(cik, form_type=None, limit=10):
    """获取指定类型的文件列表"""
    cik = pad_cik(cik)
    url = f"{BASE_URL}/submissions/CIK{cik}.json"
    data = _request(url)
    if not data:
        return

    recent = data.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    accessions = recent.get("accessionNumber", [])
    docs = recent.get("primaryDocument", [])
    descs = recent.get("primaryDocDescription", [])

    print(f"\nCompany: {data.get('name', 'N/A')}")
    if form_type:
        print(f"Filter: {form_type}")

    print(f"\n{'Date':<12} {'Form':<10} {'Description':<35} {'Document URL'}")
    print("-" * 120)

    count = 0
    for i in range(len(forms)):
        if form_type and forms[i] != form_type:
            continue
        acc_clean = accessions[i].replace("-", "")
        cik_num = cik.lstrip("0")
        doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{acc_clean}/{docs[i]}"
        desc = descs[i] if i < len(descs) else ""
        print(f"{dates[i]:<12} {forms[i]:<10} {desc[:33]:<35} {doc_url}")
        count += 1
        if count >= limit:
            break

    if count == 0:
        print(f"No {form_type or ''} filings found.")


def get_company_concept(cik, taxonomy, tag):
    """获取特定 XBRL 概念的历史数据（如营收、净利润等）"""
    cik = pad_cik(cik)
    url = f"{BASE_URL}/api/xbrl/companyconcept/CIK{cik}/{taxonomy}/{tag}.json"
    print(f"Fetching {taxonomy}/{tag} for CIK {cik}...")
    data = _request(url)
    if not data:
        return

    print(f"\nCompany: {data.get('entityName', 'N/A')}")
    print(f"Concept: {data.get('tag', 'N/A')} ({data.get('label', 'N/A')})")
    print(f"Description: {data.get('description', 'N/A')[:100]}")

    units = data.get("units", {})
    for unit_name, facts in units.items():
        print(f"\nUnit: {unit_name} ({len(facts)} data points)")
        print(f"\n{'End Date':<14} {'Value':>18} {'Filed':<12} {'Form':<8} {'Frame'}")
        print("-" * 80)

        # 只显示年度数据（10-K），最近 10 年
        annual = [f for f in facts if f.get("form") == "10-K" and f.get("frame")]
        annual.sort(key=lambda x: x.get("end", ""), reverse=True)

        for f in annual[:10]:
            val = f.get("val", "N/A")
            if isinstance(val, (int, float)) and abs(val) >= 1e6:
                val_str = f"{val/1e6:>14,.1f}M"
            elif isinstance(val, (int, float)):
                val_str = f"{val:>18,}"
            else:
                val_str = f"{val:>18}"
            print(f"{f.get('end', 'N/A'):<14} {val_str} {f.get('filed', 'N/A'):<12} {f.get('form', 'N/A'):<8} {f.get('frame', 'N/A')}")


def get_company_facts(cik):
    """获取公司所有 XBRL 财务数据的概要"""
    cik = pad_cik(cik)
    url = f"{BASE_URL}/api/xbrl/companyfacts/CIK{cik}.json"
    print(f"Fetching all facts for CIK {cik}...")
    data = _request(url)
    if not data:
        return

    print(f"\nCompany: {data.get('entityName', 'N/A')}")
    print(f"CIK: {cik}")

    facts = data.get("facts", {})
    for taxonomy, tags in facts.items():
        print(f"\n{'='*60}")
        print(f"Taxonomy: {taxonomy} ({len(tags)} tags)")
        print(f"{'='*60}")

        # 按标签名排序，显示每个标签的数据点数量
        tag_summary = []
        for tag_name, tag_data in tags.items():
            label = tag_data.get("label", tag_name)
            total_points = sum(len(v) for v in tag_data.get("units", {}).values())
            tag_summary.append((tag_name, label, total_points))

        tag_summary.sort(key=lambda x: -x[2])
        print(f"\n{'Tag':<45} {'Label':<40} {'Points':>6}")
        print("-" * 95)
        for name, label, points in tag_summary[:30]:
            print(f"{name[:43]:<45} {label[:38]:<40} {points:>6}")

        if len(tag_summary) > 30:
            print(f"... and {len(tag_summary) - 30} more tags")


def download_file(url, output_dir="./sec_downloads"):
    """下载 SEC 文件到本地"""
    os.makedirs(output_dir, exist_ok=True)
    filename = url.split("/")[-1]
    output_path = os.path.join(output_dir, filename)

    print(f"Downloading: {url}")
    headers = {"User-Agent": USER_AGENT}
    req = urllib.request.Request(url, headers=headers)

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            with open(output_path, "wb") as f:
                f.write(resp.read())
        size = os.path.getsize(output_path)
        print(f"Saved to: {output_path} ({size/1024:.1f} KB)")
        return output_path
    except Exception as e:
        print(f"Download failed: {e}", file=sys.stderr)
        return None


# ============================================================
# 常用 XBRL 标签速查表（供 skill 参考）
# ============================================================
COMMON_TAGS = {
    # 收入相关
    "Revenue": ("us-gaap", "Revenues"),
    "RevenueNet": ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    # 利润相关
    "NetIncome": ("us-gaap", "NetIncomeLoss"),
    "GrossProfit": ("us-gaap", "GrossProfit"),
    "OperatingIncome": ("us-gaap", "OperatingIncomeLoss"),
    # 资产相关
    "TotalAssets": ("us-gaap", "Assets"),
    "TotalLiabilities": ("us-gaap", "Liabilities"),
    "StockholdersEquity": ("us-gaap", "StockholdersEquity"),
    "Cash": ("us-gaap", "CashAndCashEquivalentsAtCarryingValue"),
    # 每股数据
    "EPS": ("us-gaap", "EarningsPerShareBasic"),
    "EPSDiluted": ("us-gaap", "EarningsPerShareDiluted"),
    "SharesOutstanding": ("dei", "EntityCommonStockSharesOutstanding"),
    # 其他
    "EmployeeCount": ("dei", "EntityNumberOfEmployees"),
}


def main():
    parser = argparse.ArgumentParser(description="SEC EDGAR API Query Tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # search
    sp = subparsers.add_parser("search", help="Search company by name or ticker")
    sp.add_argument("query", help="Company name or ticker symbol")

    # submissions
    sp = subparsers.add_parser("submissions", help="Get company info and recent filings")
    sp.add_argument("cik", help="CIK number (will be zero-padded)")

    # filings
    sp = subparsers.add_parser("filings", help="Get specific filing type list")
    sp.add_argument("cik", help="CIK number")
    sp.add_argument("--form", "-f", default=None, help="Filter by form type (e.g., 10-K, 10-Q, 8-K)")
    sp.add_argument("--limit", "-n", type=int, default=10, help="Max results")

    # concept
    sp = subparsers.add_parser("concept", help="Get XBRL concept data (e.g., Revenue)")
    sp.add_argument("cik", help="CIK number")
    sp.add_argument("taxonomy", help="Taxonomy (e.g., us-gaap, dei, ifrs-full)")
    sp.add_argument("tag", help="XBRL tag (e.g., Revenues, NetIncomeLoss)")

    # facts
    sp = subparsers.add_parser("facts", help="Get all XBRL facts summary")
    sp.add_argument("cik", help="CIK number")

    # download
    sp = subparsers.add_parser("download", help="Download a specific SEC filing")
    sp.add_argument("url", help="Full URL of the filing document")
    sp.add_argument("--output", "-o", default="./sec_downloads", help="Output directory")

    # tags
    subparsers.add_parser("tags", help="Show common XBRL tag reference")

    args = parser.parse_args()

    if args.command == "search":
        search_company(args.query)
    elif args.command == "submissions":
        get_submissions(args.cik)
    elif args.command == "filings":
        get_filings(args.cik, args.form, args.limit)
    elif args.command == "concept":
        get_company_concept(args.cik, args.taxonomy, args.tag)
    elif args.command == "facts":
        get_company_facts(args.cik)
    elif args.command == "download":
        download_file(args.url, args.output)
    elif args.command == "tags":
        print("\nCommon XBRL Tags Reference:")
        print(f"\n{'Shortcut':<20} {'Taxonomy':<12} {'Tag'}")
        print("-" * 70)
        for shortcut, (tax, tag) in sorted(COMMON_TAGS.items()):
            print(f"{shortcut:<20} {tax:<12} {tag}")
        print(f"\nUsage: python3 sec_edgar_query.py concept <CIK> <taxonomy> <tag>")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
