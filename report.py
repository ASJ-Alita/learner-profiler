# -*- coding: utf-8 -*-
"""
报告生成模块 - 学员画像分析仪
Report Generator
"""
import os
import datetime
import base64
from pathlib import Path
from charts import (draw_radar_chart, draw_bar_chart, draw_tag_distribution,
                   draw_gauge_chart, draw_ability_heatmap)
from config import COLORS, ABILITY_DIMENSIONS, TAG_COLORS


class LearnerReportGenerator:
    """学员画像报告生成器"""

    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        self.date_str = datetime.date.today().strftime("%Y%m%d")

    def _img_to_base64(self, img_path: str) -> str:
        """图片转base64"""
        if not os.path.exists(img_path):
            return ""
        with open(img_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    def generate_individual_report(self, student: dict, all_tags: list) -> str:
        """生成个人画像报告"""
        report_id = f"{student['id']}_{self.date_str}"
        reports_dir = os.path.join(self.reports_dir, report_id)
        os.makedirs(reports_dir, exist_ok=True)

        # 生成图表
        radar_path = os.path.join(reports_dir, 'radar.png')
        draw_radar_chart(
            [d[0] for d in ABILITY_DIMENSIONS],
            student['abilities'],
            title=f"{student['name']} - 能力画像",
            color="#4F46E5",
            filename=radar_path
        )

        # 能力柱状图
        bar_path = os.path.join(reports_dir, 'abilities.png')
        abilities_dict = {d[0]: student['abilities'][i] for i, d in enumerate(ABILITY_DIMENSIONS)}
        draw_bar_chart(abilities_dict, title="各项能力评分", xlabel="能力维度",
                      ylabel="分数", filename=bar_path, figsize=(10, 5))

        # 综合评分仪表盘
        gauge_path = os.path.join(reports_dir, 'gauge.png')
        avg_score = sum(student['abilities']) / len(student['abilities'])
        draw_gauge_chart(avg_score, title="综合能力评分", label="综合分",
                        color=self._get_score_color(avg_score), filename=gauge_path)

        # 图片base64
        radar_b64 = self._img_to_base64(radar_path)
        bar_b64 = self._img_to_base64(bar_path)
        gauge_b64 = self._img_to_base64(gauge_path)

        # 标签HTML
        tags_html = ""
        for tag in student.get('tags', []):
            color = TAG_COLORS.get(tag, '#6B7280')
            tags_html += f'<span class="tag" style="background:{color}">{tag}</span>'

        # 培训历史HTML
        trainings_html = ""
        for t in student.get('trainings', []):
            score_color = self._get_score_color(t.get('score', 0))
            trainings_html += f"""
            <div class="training-item">
                <div class="training-name">{t.get('name', '')}</div>
                <div class="training-meta">
                    <span class="score" style="color:{score_color}">成绩: {t.get('score', 0)}分</span>
                    <span class="hours">课时: {t.get('hours', 0)}h</span>
                    <span class="satisfaction">满意度: {t.get('satisfaction', 0):.1f}/5.0</span>
                </div>
            </div>
            """
        if not trainings_html:
            trainings_html = '<div class="no-data">暂无培训记录</div>'

        # 生成HTML
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{student['name']} - 学员画像报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #f5f7fa; color: #1f2937; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
                   color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header .meta {{ opacity: 0.9; font-size: 14px; }}
        .card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card h2 {{ font-size: 18px; color: #4F46E5; margin-bottom: 16px; border-bottom: 2px solid #EEF2FF;
                   padding-bottom: 8px; }}
        .info-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; }}
        .info-item {{ padding: 12px; background: #F9FAFB; border-radius: 8px; }}
        .info-item .label {{ font-size: 12px; color: #6B7280; margin-bottom: 4px; }}
        .info-item .value {{ font-size: 16px; font-weight: 600; color: #1f2937; }}
        .charts-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        .chart-container {{ text-align: center; }}
        .chart-container img {{ max-width: 100%; border-radius: 8px; }}
        .tag {{ display: inline-block; padding: 4px 12px; border-radius: 20px; color: white;
               font-size: 13px; margin: 4px; font-weight: 500; }}
        .training-item {{ padding: 16px; background: #F9FAFB; border-radius: 8px; margin-bottom: 12px; }}
        .training-name {{ font-weight: 600; margin-bottom: 8px; }}
        .training-meta {{ display: flex; gap: 16px; font-size: 13px; color: #6B7280; }}
        .score {{ font-weight: 600; }}
        .notes {{ background: #FEF3C7; padding: 16px; border-radius: 8px; border-left: 4px solid #F59E0B; }}
        .no-data {{ color: #9CA3AF; font-style: italic; text-align: center; padding: 20px; }}
        .footer {{ text-align: center; color: #9CA3AF; font-size: 12px; margin-top: 30px; }}
        @media (max-width: 768px) {{ .charts-row {{ grid-template-columns: 1fr; }} }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{student['name']} 学员画像报告</h1>
            <div class="meta">工号: {student['id']} | 部门: {student['department']} |
               岗位: {student['position']} | 入职: {student.get('entry_date', 'N/A')}</div>
        </div>

        <div class="card">
            <h2>基本信息</h2>
            <div class="info-grid">
                <div class="info-item">
                    <div class="label">学历</div>
                    <div class="value">{student.get('education', 'N/A')}</div>
                </div>
                <div class="info-item">
                    <div class="label">入职年限</div>
                    <div class="value">{self._calc_entry_years(student.get('entry_date', ''))}年</div>
                </div>
                <div class="info-item">
                    <div class="label">培训次数</div>
                    <div class="value">{len(student.get('trainings', []))}次</div>
                </div>
                <div class="info-item">
                    <div class="label">标签数量</div>
                    <div class="value">{len(student.get('tags', []))}个</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>能力评估</h2>
            <div class="charts-row">
                <div class="chart-container">
                    <img src="data:image/png;base64,{radar_b64}" alt="能力雷达图">
                </div>
                <div class="chart-container">
                    <img src="data:image/png;base64,{gauge_b64}" alt="综合评分">
                </div>
            </div>
        </div>

        <div class="card">
            <h2>能力详情</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{bar_b64}" alt="能力柱状图">
            </div>
        </div>

        <div class="card">
            <h2>学员标签</h2>
            <div style="padding: 16px 0;">{tags_html if tags_html else '<span class="no-data">暂无标签</span>'}</div>
        </div>

        <div class="card">
            <h2>培训历史</h2>
            {trainings_html}
        </div>

        {"<div class=\"card\"><h2>备注</h2><div class=\"notes\">" + student.get('notes', '暂无备注') + "</div></div>" if student.get('notes') else ""}

        <div class="footer">
            <p>Generated by 学员画像分析仪 | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
    </div>
</body>
</html>"""

        output_path = os.path.join(reports_dir, f'{student["id"]}_report.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return output_path

    def generate_comparison_report(self, students: list, report_name: str = "对比分析") -> str:
        """生成多人对比报告"""
        if not students:
            return ""

        report_id = f"compare_{self.date_str}"
        reports_dir = os.path.join(self.reports_dir, report_id)
        os.makedirs(reports_dir, exist_ok=True)

        # 热力图
        heatmap_path = os.path.join(reports_dir, 'heatmap.png')
        draw_ability_heatmap(
            students,
            [d[0] for d in ABILITY_DIMENSIONS],
            filename=heatmap_path
        )
        heatmap_b64 = self._img_to_base64(heatmap_path)

        # 标签分布
        tag_dist = {}
        for s in students:
            for tag in s.get('tags', []):
                tag_dist[tag] = tag_dist.get(tag, 0) + 1

        tags_path = os.path.join(reports_dir, 'tags.png')
        draw_tag_distribution(tag_dist, title="标签分布", filename=tags_path)
        tags_b64 = self._img_to_base64(tags_path)

        # 学员卡片HTML
        cards_html = ""
        for s in students:
            avg = sum(s['abilities']) / len(s['abilities'])
            color = self._get_score_color(avg)
            tags_html = "".join([f'<span class="tag" style="background:{TAG_COLORS.get(t, "#6B7280")}">{t}</span>'
                                for t in s.get('tags', [])[:4]])
            cards_html += f"""
            <div class="student-card">
                <div class="card-header" style="border-left: 4px solid {color};">
                    <div class="name">{s['name']}</div>
                    <div class="score" style="color:{color};">{avg:.1f}分</div>
                </div>
                <div class="card-body">
                    <div class="info">{s['department']} | {s['position']}</div>
                    <div class="tags">{tags_html}</div>
                </div>
            </div>
            """

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{report_name}报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #f5f7fa; color: #1f2937; line-height: 1.6; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
                   color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card h2 {{ font-size: 18px; color: #4F46E5; margin-bottom: 16px; border-bottom: 2px solid #EEF2FF;
                   padding-bottom: 8px; }}
        .chart-container {{ text-align: center; }}
        .chart-container img {{ max-width: 100%; border-radius: 8px; }}
        .cards-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }}
        .student-card {{ background: #F9FAFB; border-radius: 8px; overflow: hidden; }}
        .card-header {{ display: flex; justify-content: space-between; align-items: center;
                       padding: 16px; background: white; }}
        .name {{ font-weight: 600; font-size: 16px; }}
        .score {{ font-size: 20px; font-weight: 700; }}
        .card-body {{ padding: 16px; }}
        .info {{ font-size: 13px; color: #6B7280; margin-bottom: 8px; }}
        .tag {{ display: inline-block; padding: 2px 8px; border-radius: 12px; color: white;
               font-size: 11px; margin: 2px; }}
        .footer {{ text-align: center; color: #9CA3AF; font-size: 12px; margin-top: 30px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{report_name}</h1>
            <div class="meta">共 {len(students)} 名学员 | {datetime.datetime.now().strftime('%Y-%m-%d')}</div>
        </div>

        <div class="card">
            <h2>能力热力图</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{heatmap_b64}" alt="能力热力图">
            </div>
        </div>

        <div class="card">
            <h2>标签分布</h2>
            <div class="chart-container">
                <img src="data:image/png;base64,{tags_b64}" alt="标签分布">
            </div>
        </div>

        <div class="card">
            <h2>学员卡片</h2>
            <div class="cards-grid">{cards_html}</div>
        </div>

        <div class="footer">
            <p>Generated by 学员画像分析仪 | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
    </div>
</body>
</html>"""

        output_path = os.path.join(reports_dir, 'comparison_report.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return output_path

    def _get_score_color(self, score: float) -> str:
        """根据分数返回颜色"""
        if score >= 85:
            return '#10B981'
        elif score >= 75:
            return '#3B82F6'
        elif score >= 60:
            return '#F59E0B'
        else:
            return '#EF4444'

    def _calc_entry_years(self, entry_date: str) -> str:
        """计算入职年限"""
        if not entry_date:
            return "N/A"
        try:
            entry = datetime.datetime.strptime(entry_date, "%Y-%m-%d")
            now = datetime.datetime.now()
            years = (now - entry).days / 365
            return f"{years:.1f}"
        except:
            return "N/A"
