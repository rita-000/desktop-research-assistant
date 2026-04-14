#!/usr/bin/env python3
"""
Desktop Research Assistant - Chart Generator

Generate publication-quality chart images for research reports.
Supports: bar, line, scatter, pie, bubble, waterfall, stacked_bar, area, grouped_bar

IMPORTANT: --source is REQUIRED. Every chart must have a data source annotation.

Usage:
    python generate_chart.py --type bar --data '{"labels":["2019","2020"],"values":[100,120]}' \
        --title "Revenue (亿元)" --source "招商银行年报（2019-2020）" --output ./chart.png

    python generate_chart.py --type line --data '{"labels":["Q1","Q2","Q3","Q4"],"series":{"A":[1,2,3,4],"B":[2,3,2,5]}}' \
        --title "Comparison" --source "各公司年报（2024）" --output ./chart.png
"""

import argparse
import json
import sys
import os

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

# ─── Configuration ───────────────────────────────────────────────────────────

COLORS = [
    '#1a73e8',  # Blue
    '#ea4335',  # Red
    '#34a853',  # Green
    '#fbbc04',  # Yellow
    '#9334e6',  # Purple
    '#ff6d01',  # Orange
    '#00acc1',  # Cyan
    '#e91e63',  # Pink
]

POSITIVE_COLOR = '#e74c3c'  # Red for increase (Chinese convention)
NEGATIVE_COLOR = '#27ae60'  # Green for decrease (Chinese convention)

CHINESE_FONTS = [
    'PingFang SC', 'Heiti SC', 'SimHei', 'STHeiti',
    'WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'Arial Unicode MS',
]

DEFAULT_DPI = 200
DEFAULT_WIDTH = 10
DEFAULT_HEIGHT = 6


def setup_chinese_font():
    """Configure matplotlib to use an available Chinese font."""
    available = set(f.name for f in fm.fontManager.ttflist)
    for font in CHINESE_FONTS:
        if font in available:
            plt.rcParams['font.sans-serif'] = [font]
            plt.rcParams['axes.unicode_minus'] = False
            return font
    # Fallback: try system default
    plt.rcParams['axes.unicode_minus'] = False
    return None


def apply_style(ax, title, source=None):
    """Apply consistent styling to a chart axes."""
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    if source:
        ax.figure.text(0.5, 0.02, f'数据来源：{source}',
                       ha='center', fontsize=8, color='#5f6368', style='italic')


# ─── Chart Types ─────────────────────────────────────────────────────────────

def chart_bar(data, title, source, output):
    """Vertical bar chart."""
    labels = data['labels']
    values = data['values']
    
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    bars = ax.bar(labels, values, color=COLORS[0], width=0.6, edgecolor='none')
    
    for bar, val in zip(bars, values):
        label = f'{val:,.1f}' if isinstance(val, float) else f'{val:,}'
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                label, ha='center', va='bottom', fontsize=9)
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_line(data, title, source, output):
    """Line chart with optional multi-series."""
    labels = data['labels']
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    if 'series' in data:
        for i, (name, values) in enumerate(data['series'].items()):
            ax.plot(labels, values, marker='o', color=COLORS[i % len(COLORS)],
                    linewidth=2, markersize=5, label=name)
        ax.legend(fontsize=10, framealpha=0.9)
    else:
        values = data['values']
        ax.plot(labels, values, marker='o', color=COLORS[0], linewidth=2, markersize=6)
        for x, y in zip(labels, values):
            label = f'{y:,.1f}' if isinstance(y, float) else f'{y:,}'
            ax.text(x, y, f'  {label}', fontsize=9, va='bottom')
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_scatter(data, title, source, output):
    """Scatter plot."""
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    x = data['x']
    y = data['y']
    labels = data.get('labels', [None] * len(x))
    
    ax.scatter(x, y, c=COLORS[0], s=80, alpha=0.7, edgecolors='white', linewidth=0.5)
    
    for xi, yi, label in zip(x, y, labels):
        if label:
            ax.annotate(label, (xi, yi), textcoords="offset points",
                       xytext=(5, 5), fontsize=8)
    
    if 'xlabel' in data:
        ax.set_xlabel(data['xlabel'], fontsize=11)
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_pie(data, title, source, output):
    """Pie / donut chart."""
    labels = data['labels']
    values = data['values']
    donut = data.get('donut', False)
    
    fig, ax = plt.subplots(figsize=(8, 8), dpi=DEFAULT_DPI)
    
    colors = COLORS[:len(labels)]
    wedges, texts, autotexts = ax.pie(
        values, labels=labels, autopct='%1.1f%%',
        colors=colors, startangle=90, pctdistance=0.75
    )
    
    for txt in autotexts:
        txt.set_fontsize(10)
    for txt in texts:
        txt.set_fontsize(10)
    
    if donut:
        centre = plt.Circle((0, 0), 0.55, fc='white')
        ax.add_patch(centre)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    if source:
        fig.text(0.5, 0.02, f'数据来源：{source}',
                ha='center', fontsize=8, color='#5f6368', style='italic')
    
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_bubble(data, title, source, output):
    """Bubble chart (x, y, size dimensions)."""
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    x = data['x']
    y = data['y']
    sizes = data['sizes']
    labels = data.get('labels', [None] * len(x))
    
    # Normalize sizes for display
    max_size = max(sizes)
    display_sizes = [s / max_size * 1000 for s in sizes]
    
    colors = COLORS[:len(x)]
    ax.scatter(x, y, s=display_sizes, c=colors, alpha=0.6, edgecolors='white', linewidth=1)
    
    for xi, yi, label in zip(x, y, labels):
        if label:
            ax.annotate(label, (xi, yi), ha='center', va='center', fontsize=9)
    
    if 'xlabel' in data:
        ax.set_xlabel(data['xlabel'], fontsize=11)
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_waterfall(data, title, source, output):
    """Waterfall chart for bridge/decomposition analysis."""
    labels = data['labels']
    values = data['values']
    
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    cumulative = [0]
    for v in values[:-1]:
        cumulative.append(cumulative[-1] + v)
    
    # Last bar shows total (starts from 0)
    bottoms = cumulative[:-1] + [0]
    
    bar_colors = []
    for i, v in enumerate(values):
        if i == len(values) - 1:  # Total bar
            bar_colors.append(COLORS[0])
        elif v >= 0:
            bar_colors.append(POSITIVE_COLOR)
        else:
            bar_colors.append(NEGATIVE_COLOR)
    
    # Adjust bottoms for negative values
    adjusted_bottoms = []
    for i, (b, v) in enumerate(zip(bottoms, values)):
        if i == len(values) - 1:
            adjusted_bottoms.append(0)
        elif v < 0:
            adjusted_bottoms.append(b + v)
        else:
            adjusted_bottoms.append(b)
    
    bars = ax.bar(labels, [abs(v) for v in values], bottom=adjusted_bottoms,
                  color=bar_colors, width=0.6, edgecolor='none')
    
    for bar, val in zip(bars, values):
        label = f'{val:+,.0f}' if val != values[-1] else f'{val:,.0f}'
        y_pos = bar.get_y() + bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, y_pos,
                label, ha='center', va='bottom', fontsize=9)
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_stacked_bar(data, title, source, output):
    """Stacked bar chart."""
    labels = data['labels']
    series = data['series']
    
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    x = np.arange(len(labels))
    bottom = np.zeros(len(labels))
    
    for i, (name, values) in enumerate(series.items()):
        ax.bar(x, values, bottom=bottom, label=name,
               color=COLORS[i % len(COLORS)], width=0.6)
        bottom += np.array(values)
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(fontsize=10, framealpha=0.9)
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_grouped_bar(data, title, source, output):
    """Grouped bar chart for comparing multiple series."""
    labels = data['labels']
    series = data['series']
    
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    n_series = len(series)
    x = np.arange(len(labels))
    width = 0.8 / n_series
    
    for i, (name, values) in enumerate(series.items()):
        offset = (i - n_series/2 + 0.5) * width
        bars = ax.bar(x + offset, values, width, label=name,
                      color=COLORS[i % len(COLORS)])
        for bar, val in zip(bars, values):
            label = f'{val:,.1f}' if isinstance(val, float) else f'{val:,}'
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    label, ha='center', va='bottom', fontsize=8)
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(fontsize=10, framealpha=0.9)
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


def chart_area(data, title, source, output):
    """Area chart (single or stacked)."""
    labels = data['labels']
    fig, ax = plt.subplots(figsize=(DEFAULT_WIDTH, DEFAULT_HEIGHT), dpi=DEFAULT_DPI)
    
    if 'series' in data:
        series_names = list(data['series'].keys())
        series_values = [data['series'][k] for k in series_names]
        ax.stackplot(labels, *series_values,
                     labels=series_names,
                     colors=COLORS[:len(series_names)],
                     alpha=0.7)
        ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
    else:
        values = data['values']
        ax.fill_between(labels, values, alpha=0.3, color=COLORS[0])
        ax.plot(labels, values, color=COLORS[0], linewidth=2)
    
    if 'ylabel' in data:
        ax.set_ylabel(data['ylabel'], fontsize=11)
    
    apply_style(ax, title, source)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(output, bbox_inches='tight', facecolor='white')
    plt.close()


# ─── Main ────────────────────────────────────────────────────────────────────

CHART_TYPES = {
    'bar': chart_bar,
    'line': chart_line,
    'scatter': chart_scatter,
    'pie': chart_pie,
    'bubble': chart_bubble,
    'waterfall': chart_waterfall,
    'stacked_bar': chart_stacked_bar,
    'grouped_bar': chart_grouped_bar,
    'area': chart_area,
}


def main():
    global DEFAULT_WIDTH, DEFAULT_HEIGHT, DEFAULT_DPI
    
    parser = argparse.ArgumentParser(description='Generate research chart images')
    parser.add_argument('--type', required=True, choices=CHART_TYPES.keys(),
                        help='Chart type')
    parser.add_argument('--data', required=True,
                        help='JSON string with chart data')
    parser.add_argument('--title', required=True,
                        help='Chart title')
    parser.add_argument('--source', required=True,
                        help='Data source annotation (MANDATORY). E.g., "招商银行年报（2019-2024）"')
    parser.add_argument('--output', required=True,
                        help='Output file path (.png)')
    parser.add_argument('--width', type=float, default=DEFAULT_WIDTH,
                        help='Figure width in inches')
    parser.add_argument('--height', type=float, default=DEFAULT_HEIGHT,
                        help='Figure height in inches')
    parser.add_argument('--dpi', type=int, default=DEFAULT_DPI,
                        help='Output DPI')
    
    args = parser.parse_args()
    
    # Setup
    font = setup_chinese_font()
    if font:
        print(f"Using Chinese font: {font}")
    
    DEFAULT_WIDTH = args.width
    DEFAULT_HEIGHT = args.height
    DEFAULT_DPI = args.dpi
    
    # Parse data
    try:
        data = json.loads(args.data)
    except json.JSONDecodeError as e:
        print(f"Error parsing data JSON: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # Generate chart
    chart_func = CHART_TYPES[args.type]
    chart_func(data, args.title, args.source, args.output)
    
    print(f"Chart saved to: {args.output}")


if __name__ == '__main__':
    main()
