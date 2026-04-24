# -*- coding: utf-8 -*-
"""
可视化图表模块 - 学员画像分析仪
Charts Module
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from matplotlib.patches import Patch
from config import COLORS, ABILITY_DIMENSIONS, TAG_COLORS


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
plt.rcParams['axes.unicode_minus'] = False


def draw_radar_chart(labels: list, values: list, title: str = "",
                    color: str = "#4F46E5", filename: str = "radar.png",
                    figsize: tuple = (6, 6)):
    """绘制雷达图"""
    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(polar=True))

    num_vars = len(labels)
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles += angles[:1]

    values = list(values) + [values[0]]

    ax.plot(angles, values, 'o-', linewidth=2, color=color, markersize=6)
    ax.fill(angles, values, alpha=0.25, color=color)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, size=10)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], size=8, color='gray')

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=20)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_multi_radar(labels: list, datasets: list, title: str = "",
                    filename: str = "multi_radar.png", figsize: tuple = (8, 8)):
    """绘制多人雷达对比图"""
    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(polar=True))

    num_vars = len(labels)
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles += angles[:1]

    colors = ['#4F46E5', '#10B981', '#F59E0B', '#EF4444', '#7C3AED', '#3B82F6']

    for idx, (name, values) in enumerate(datasets):
        values = list(values) + [values[0]]
        color = colors[idx % len(colors)]
        ax.plot(angles, values, 'o-', linewidth=2, color=color, markersize=6, label=name)
        ax.fill(angles, values, alpha=0.1, color=color)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, size=10)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], size=8, color='gray')

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=20)

    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_bar_chart(data: dict, title: str = "", xlabel: str = "",
                  ylabel: str = "分数", filename: str = "bar.png",
                  colors: list = None, figsize: tuple = (10, 6)):
    """绘制柱状图"""
    fig, ax = plt.subplots(figsize=figsize)

    names = list(data.keys())
    values = list(data.values())

    if colors is None:
        colors = [COLORS["primary"]] * len(names)

    bars = ax.bar(names, values, color=colors, edgecolor='white', linewidth=0.5)

    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
               f'{val:.1f}', ha='center', va='bottom', fontsize=10)

    ax.set_xlabel(xlabel, size=11)
    ax.set_ylabel(ylabel, size=11)
    ax.set_ylim(0, max(values) * 1.15 if values else 100)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_horizontal_bar(data: dict, title: str = "", xlabel: str = "",
                       filename: str = "h_bar.png", colors: list = None,
                       figsize: tuple = (8, 6)):
    """绘制水平柱状图"""
    fig, ax = plt.subplots(figsize=figsize)

    names = list(data.keys())
    values = list(data.values())

    if colors is None:
        colors = [COLORS["primary"]] * len(names)

    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, values, color=colors, edgecolor='white', linewidth=0.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.set_xlabel(xlabel, size=11)
    ax.set_xlim(0, max(values) * 1.15 if values else 100)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
               f'{val:.1f}', ha='left', va='center', fontsize=10)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_pie_chart(data: dict, title: str = "", filename: str = "pie.png",
                  colors: list = None, figsize: tuple = (8, 8)):
    """绘制饼图"""
    fig, ax = plt.subplots(figsize=figsize)

    labels = list(data.keys())
    sizes = list(data.values())
    total = sum(sizes)

    if colors is None:
        default_colors = ['#4F46E5', '#10B981', '#F59E0B', '#EF4444',
                         '#7C3AED', '#3B82F6', '#06B6D4', '#F97316']
        colors = default_colors[:len(labels)]

    def autopct_func(pct):
        return f'{pct:.1f}%\n({int(pct/100*total)})'

    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct=autopct_func,
                                       colors=colors, startangle=90,
                                       wedgeprops=dict(edgecolor='white'))

    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_color('white')

    for text in texts:
        text.set_fontsize(11)

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_tag_distribution(tags: dict, title: str = "", filename: str = "tags.png",
                         figsize: tuple = (10, 6)):
    """绘制标签分布图（水平柱状图）"""
    if not tags:
        return

    fig, ax = plt.subplots(figsize=figsize)

    sorted_tags = sorted(tags.items(), key=lambda x: x[1], reverse=True)
    names = [t[0] for t in sorted_tags]
    values = [t[1] for t in sorted_tags]

    colors = [TAG_COLORS.get(name, '#6B7280') for name in names]

    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, values, color=colors, edgecolor='white', linewidth=0.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.set_xlabel('人数', size=11)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
               f'{val}', ha='left', va='center', fontsize=10, fontweight='bold')

    if title:
        ax.set_title(title, size=14, fontweight='bold', pad=10)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_department_comparison(dept_stats: dict, dimension_idx: int = 0,
                              filename: str = "dept_compare.png",
                              figsize: tuple = (10, 6)):
    """绘制部门能力对比图"""
    if not dept_stats:
        return

    dim_name = ABILITY_DIMENSIONS[dimension_idx][0] if dimension_idx < len(ABILITY_DIMENSIONS) else "综合能力"

    data = {dept: stats["avg_abilities"][dimension_idx] if stats["avg_abilities"] else 0
            for dept, stats in dept_stats.items() if stats["count"] > 0}

    draw_bar_chart(data, title=f"各部门{dim_name}均分对比",
                  xlabel="部门", ylabel="平均分数", filename=filename,
                  figsize=figsize)


def draw_ability_heatmap(students: list, dimensions: list = None,
                       filename: str = "heatmap.png", figsize: tuple = (12, 8)):
    """绘制能力热力图"""
    if not students or not dimensions:
        return

    data = []
    names = []
    for s in students:
        names.append(s["name"])
        data.append(s["abilities"][:len(dimensions)])

    data = np.array(data)

    fig, ax = plt.subplots(figsize=figsize)
    im = ax.imshow(data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)

    ax.set_xticks(np.arange(len(dimensions)))
    ax.set_xticklabels(dimensions, rotation=45, ha='right')

    ax.set_yticks(np.arange(len(names)))
    ax.set_yticklabels(names)

    for i in range(len(names)):
        for j in range(len(dimensions)):
            text = ax.text(j, i, f'{data[i, j]:.0f}',
                          ha="center", va="center", color="black", fontsize=9)

    ax.set_title("学员能力热力图", size=14, fontweight='bold', pad=10)

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label('分数', size=11)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()


def draw_gauge_chart(value: float, title: str = "", label: str = "",
                    color: str = "#4F46E5", filename: str = "gauge.png",
                    figsize: tuple = (4, 4)):
    """绘制仪表盘图"""
    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(polar=True))

    theta = np.linspace(0, np.pi, 100)
    r = np.ones(100)

    colors = ['#EF4444', '#F59E0B', '#10B981']
    thresholds = [60, 80, 100]

    for i in range(len(colors)):
        start = (thresholds[i-1] if i > 0 else 0) / 100 * np.pi
        end = thresholds[i] / 100 * np.pi
        mask = (theta >= start) & (theta <= end)
        ax.fill_between(theta[mask], 0.7, 1, alpha=0.3, color=colors[i])
        ax.plot(theta[mask], np.ones(mask.sum()) * 0.85, color=colors[i], linewidth=3)

    value_theta = value / 100 * np.pi
    ax.annotate('', xy=(value_theta, 0.9), xytext=(0, 0),
               arrowprops=dict(arrowstyle='->', color=color, lw=3))

    ax.set_xlim(0, np.pi)
    ax.set_ylim(0, 1)
    ax.set_xticks([])
    ax.set_yticks([])

    ax.text(np.pi/2, 0.4, f'{value:.0f}', ha='center', va='center',
           fontsize=24, fontweight='bold', color=color)
    if label:
        ax.text(np.pi/2, 0.25, label, ha='center', va='center', fontsize=10, color='gray')

    if title:
        ax.set_title(title, size=12, fontweight='bold', y=1.1)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
