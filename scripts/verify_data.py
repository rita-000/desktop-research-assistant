#!/usr/bin/env python3
"""
Desktop Research Assistant - Data Verification Helper

Validates a data_registry.json file for completeness, consistency, and quality.
Optionally cross-checks numbers against a report Markdown file.

Usage:
    # Validate registry only
    python verify_data.py --registry ./data_registry.json

    # Validate registry + cross-check against report draft
    python verify_data.py --registry ./data_registry.json --report ./report_draft.md

    # Output results to file
    python verify_data.py --registry ./data_registry.json --output ./data_quality_summary.md
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


# ─── Registry Validation ────────────────────────────────────────────────────

def load_registry(path: str) -> list:
    """Load and parse the data registry JSON file."""
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict) and 'entries' in data:
        return data['entries']
    if isinstance(data, list):
        return data
    raise ValueError(f"Unexpected registry format: expected list or dict with 'entries' key")


def check_required_fields(entry: dict, idx: int) -> list:
    """Check that mandatory fields are present and non-empty."""
    issues = []
    required = ['id', 'metric', 'value', 'unit', 'classification', 'source_1']
    for field in required:
        if field not in entry or entry[field] is None:
            issues.append(f"Entry #{idx} ({entry.get('id', 'UNKNOWN')}): missing required field '{field}'")
    
    # Listed company check: source_2 is mandatory
    entity_code = entry.get('entity_code', '')
    classification = entry.get('classification', '')
    if entity_code and classification == 'factual' and not entry.get('source_2'):
        issues.append(
            f"Entry #{idx} ({entry.get('id', 'UNKNOWN')}): listed company factual data "
            f"MUST have source_2 (API verification). Entity: {entity_code}"
        )
    return issues


def check_verification_status(entries: list) -> dict:
    """Compute verification statistics."""
    total = len(entries)
    verified = sum(1 for e in entries if e.get('verified') is True)
    unverified = sum(1 for e in entries if e.get('verified') is False)
    single_source = sum(1 for e in entries if not e.get('source_2'))
    with_discrepancy = sum(1 for e in entries if e.get('discrepancy_note'))
    factual = sum(1 for e in entries if e.get('classification') == 'factual')
    estimated = sum(1 for e in entries if e.get('classification') == 'estimated')
    
    return {
        'total': total,
        'verified': verified,
        'unverified': unverified,
        'single_source': single_source,
        'with_discrepancy': with_discrepancy,
        'factual': factual,
        'estimated': estimated,
        'verified_pct': round(verified / total * 100, 1) if total > 0 else 0,
        'single_source_pct': round(single_source / total * 100, 1) if total > 0 else 0,
    }


def check_duplicate_metrics(entries: list) -> list:
    """Find entries with the same metric/entity/period but different values."""
    issues = []
    key_map = defaultdict(list)
    
    for i, entry in enumerate(entries):
        key = (
            entry.get('entity', '').strip(),
            entry.get('metric', '').strip(),
            entry.get('time_period', '').strip()
        )
        key_map[key].append((i, entry))
    
    for key, items in key_map.items():
        if len(items) > 1:
            values = set()
            for idx, entry in items:
                values.add(entry.get('value'))
            if len(values) > 1:
                entity, metric, period = key
                ids = [e.get('id', f'#{i}') for i, e in items]
                vals = [str(e.get('value')) for _, e in items]
                issues.append(
                    f"CONFLICT: '{metric}' for '{entity}' ({period}) has different values: "
                    f"{', '.join(vals)} in entries: {', '.join(ids)}"
                )
    return issues


def check_arithmetic_consistency(entries: list) -> list:
    """Check basic arithmetic relationships between entries."""
    issues = []
    
    # Group by entity and time_period
    entity_period = defaultdict(list)
    for entry in entries:
        key = (entry.get('entity', ''), entry.get('time_period', ''))
        entity_period[key].append(entry)
    
    for (entity, period), group in entity_period.items():
        if not entity or not period:
            continue
        
        # Build a metric lookup for this entity+period
        metrics = {}
        for e in group:
            m = e.get('metric', '').lower()
            metrics[m] = e
        
        # Check: growth rate consistency
        for e in group:
            metric_name = e.get('metric', '').lower()
            if '增速' in metric_name or '增长率' in metric_name or 'yoy' in metric_name.lower():
                growth_rate = e.get('value')
                if growth_rate is None:
                    continue
                # Try to find the base metric
                base_metric_name = metric_name.replace('增速', '').replace('增长率', '').replace('yoy', '').strip()
                # This is a heuristic check — flag for manual review if growth rate seems extreme
                if isinstance(growth_rate, (int, float)) and abs(growth_rate) > 100:
                    issues.append(
                        f"WARNING: {entity} {period} '{e.get('metric')}' = {growth_rate}%. "
                        f"Extreme growth rate — please verify manually."
                    )
    
    return issues


def check_unit_consistency(entries: list) -> list:
    """Check for mixed units for the same type of metric."""
    issues = []
    
    # Group monetary metrics by entity
    entity_units = defaultdict(set)
    for entry in entries:
        unit = entry.get('unit', '')
        entity = entry.get('entity', '')
        if '元' in unit:  # monetary
            entity_units[entity].add(unit)
    
    for entity, units in entity_units.items():
        if len(units) > 1:
            issues.append(
                f"UNIT MIX: '{entity}' uses multiple monetary units: {', '.join(sorted(units))}. "
                f"Ensure this is intentional and clearly labeled."
            )
    
    return issues


# ─── Report Cross-Check ─────────────────────────────────────────────────────

def extract_numbers_from_report(report_path: str) -> list:
    """Extract numerical values with context from a Markdown report."""
    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern: number followed by common Chinese units
    pattern = r'(\d+(?:\.\d+)?)\s*(亿元|万元|亿|万|%|百万|十亿|元)'
    matches = []
    
    for line_num, line in enumerate(content.split('\n'), 1):
        for match in re.finditer(pattern, line):
            value_str = match.group(1)
            unit = match.group(2)
            try:
                value = float(value_str)
            except ValueError:
                continue
            
            # Get surrounding context (±30 chars)
            start = max(0, match.start() - 30)
            end = min(len(line), match.end() + 30)
            context = line[start:end].strip()
            
            matches.append({
                'value': value,
                'unit': unit,
                'line': line_num,
                'context': context,
                'raw': match.group(0)
            })
    
    return matches


def cross_check_report(entries: list, report_numbers: list) -> list:
    """Cross-check report numbers against registry entries."""
    issues = []
    
    # Build a lookup of registry values
    registry_values = {}
    for entry in entries:
        val = entry.get('value')
        unit = entry.get('unit', '')
        if val is not None:
            key = (float(val), unit)
            registry_values[key] = entry
    
    # Check each report number
    unmatched = []
    for rn in report_numbers:
        key = (rn['value'], rn['unit'])
        if key not in registry_values:
            # Try without unit match (fuzzy)
            found = False
            for (rv, ru), entry in registry_values.items():
                if abs(rv - rn['value']) < 0.01:  # exact value match
                    found = True
                    break
            if not found and rn['value'] > 1:  # skip trivial numbers like "1" or "0.5"
                unmatched.append(rn)
    
    if unmatched:
        issues.append(
            f"REPORT NUMBERS NOT IN REGISTRY: {len(unmatched)} number(s) found in the report "
            f"that do not match any registry entry. These may be unverified:"
        )
        for rn in unmatched[:20]:  # limit output
            issues.append(f"  Line {rn['line']}: {rn['raw']} — context: \"{rn['context']}\"")
        if len(unmatched) > 20:
            issues.append(f"  ... and {len(unmatched) - 20} more")
    
    return issues


# ─── Report Generation ───────────────────────────────────────────────────────

def generate_quality_summary(
    stats: dict,
    field_issues: list,
    duplicate_issues: list,
    arithmetic_issues: list,
    unit_issues: list,
    report_issues: list = None,
) -> str:
    """Generate a Markdown quality summary report."""
    lines = [
        "# Data Quality Summary",
        "",
        "## Overview",
        "",
        f"- Total data points: **{stats['total']}**",
        f"- Verified (2+ sources): **{stats['verified']}** ({stats['verified_pct']}%)",
        f"- Unverified: **{stats['unverified']}**",
        f"- Single-source only: **{stats['single_source']}** ({stats['single_source_pct']}%)",
        f"- With discrepancy notes: **{stats['with_discrepancy']}**",
        f"- Factual data points: **{stats['factual']}**",
        f"- Estimated data points: **{stats['estimated']}**",
        "",
    ]
    
    # Gate check
    verified_pct = stats['verified_pct']
    if verified_pct >= 70:
        lines.append(f"**GATE STATUS: PASS** (verified {verified_pct}% >= 70% threshold)")
    elif verified_pct >= 50:
        lines.append(f"**GATE STATUS: MARGINAL** (verified {verified_pct}% — acceptable for industry research, below threshold for company research)")
    else:
        lines.append(f"**GATE STATUS: FAIL** (verified {verified_pct}% < 50% minimum — additional verification required)")
    
    lines.append("")
    
    # Issues
    all_issues = []
    if field_issues:
        all_issues.extend(("FIELD", i) for i in field_issues)
    if duplicate_issues:
        all_issues.extend(("CONFLICT", i) for i in duplicate_issues)
    if arithmetic_issues:
        all_issues.extend(("ARITHMETIC", i) for i in arithmetic_issues)
    if unit_issues:
        all_issues.extend(("UNIT", i) for i in unit_issues)
    if report_issues:
        all_issues.extend(("REPORT", i) for i in report_issues)
    
    if all_issues:
        lines.append(f"## Issues Found ({len(all_issues)})")
        lines.append("")
        for category, issue in all_issues:
            lines.append(f"- [{category}] {issue}")
        lines.append("")
    else:
        lines.append("## Issues Found")
        lines.append("")
        lines.append("No issues detected.")
        lines.append("")
    
    # Unverified entries
    lines.append("## Action Items")
    lines.append("")
    if stats['unverified'] > 0:
        lines.append(f"- {stats['unverified']} entries need API/source verification")
    if stats['single_source'] > 0:
        lines.append(f"- {stats['single_source']} entries have only one source — seek second source where possible")
    if duplicate_issues:
        lines.append(f"- {len(duplicate_issues)} metric conflicts need resolution")
    if not any([stats['unverified'], stats['single_source'], duplicate_issues]):
        lines.append("- No action items — data quality is satisfactory")
    
    return "\n".join(lines)


# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Verify data registry for research reports')
    parser.add_argument('--registry', required=True, help='Path to data_registry.json')
    parser.add_argument('--report', default=None, help='Optional: Path to report Markdown file for cross-checking')
    parser.add_argument('--output', default=None, help='Optional: Path to save quality summary (Markdown)')
    
    args = parser.parse_args()
    
    # Load registry
    try:
        entries = load_registry(args.registry)
    except Exception as e:
        print(f"ERROR: Failed to load registry: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Loaded {len(entries)} entries from registry")
    
    # Run checks
    field_issues = []
    for i, entry in enumerate(entries):
        field_issues.extend(check_required_fields(entry, i))
    
    stats = check_verification_status(entries)
    duplicate_issues = check_duplicate_metrics(entries)
    arithmetic_issues = check_arithmetic_consistency(entries)
    unit_issues = check_unit_consistency(entries)
    
    # Optional report cross-check
    report_issues = []
    if args.report:
        report_path = Path(args.report)
        if report_path.exists():
            print(f"Cross-checking against report: {args.report}")
            report_numbers = extract_numbers_from_report(args.report)
            print(f"Found {len(report_numbers)} numbers in report")
            report_issues = cross_check_report(entries, report_numbers)
        else:
            print(f"WARNING: Report file not found: {args.report}", file=sys.stderr)
    
    # Generate summary
    summary = generate_quality_summary(
        stats, field_issues, duplicate_issues, arithmetic_issues, unit_issues, report_issues
    )
    
    # Output
    print("\n" + summary)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"\nSummary saved to: {args.output}")
    
    # Exit code: 0 if pass, 1 if issues found
    total_issues = len(field_issues) + len(duplicate_issues) + len(arithmetic_issues) + len(unit_issues) + len(report_issues)
    if total_issues > 0 or stats['verified_pct'] < 50:
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
