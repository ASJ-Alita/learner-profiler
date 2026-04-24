# -*- coding: utf-8 -*-
"""
学员画像分析仪 - GUI主程序
Learner Persona Analyzer
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import webbrowser
import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from data_manager import LearnerDataManager
from report import LearnerReportGenerator
from charts import (draw_radar_chart, draw_multi_radar, draw_bar_chart,
                   draw_tag_distribution, draw_department_comparison)
from config import (COLORS, ABILITY_DIMENSIONS, TAGS, TAG_COLORS,
                   DEPARTMENTS, POSITION_LEVELS)


class LearnerProfilerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("学员画像分析仪 v1.0")
        self.root.geometry("1400x800")
        self.root.configure(bg=COLORS["light"])

        # 数据管理器
        self.dm = LearnerDataManager()
        self.rg = LearnerReportGenerator()

        # 样式
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # 当前选中学员
        self.current_student_id = None
        self.comparison_ids = []

        self._setup_styles()
        self._create_ui()

        # 刷新数据
        self.refresh_all()

    def _setup_styles(self):
        """配置样式"""
        self.style.configure("Title.TLabel", font=("Arial", 18, "bold"), foreground=COLORS["primary"])
        self.style.configure("Header.TLabel", font=("Arial", 14, "bold"), foreground=COLORS["dark"])
        self.style.configure("Card.TFrame", background="white", relief="flat")
        self.style.configure("Primary.TButton", background=COLORS["primary"], foreground="white")
        self.style.configure("Success.TButton", background=COLORS["success"], foreground="white")

    def _create_ui(self):
        """创建UI"""
        # 顶部标题栏
        header_frame = tk.Frame(self.root, bg=COLORS["primary"], height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="👤 学员画像分析仪", font=("Arial", 20, "bold"),
                fg="white", bg=COLORS["primary"]).pack(side="left", padx=20)

        btn_frame = tk.Frame(header_frame, bg=COLORS["primary"])
        btn_frame.pack(side="right", padx=20)

        tk.Button(btn_frame, text="📊 演示数据", command=self.inject_demo,
                 bg=COLORS["success"], fg="white", relief="flat", padx=15, pady=5,
                 cursor="hand2", font=("Arial", 10)).pack(side="right", padx=5)
        tk.Button(btn_frame, text="🗑️ 清空数据", command=self.clear_data,
                 bg=COLORS["danger"], fg="white", relief="flat", padx=15, pady=5,
                 cursor="hand2", font=("Arial", 10)).pack(side="right", padx=5)

        # 主内容区 - 左右分栏
        main_frame = tk.Frame(self.root, bg=COLORS["light"])
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 左侧面板
        left_frame = tk.Frame(main_frame, bg=COLORS["light"], width=350)
        left_frame.pack(side="left", fill="y", padx=(0, 10))
        left_frame.pack_propagate(False)

        self._create_left_panel(left_frame)

        # 右侧面板（Notebook）
        right_frame = tk.Frame(main_frame, bg="white")
        right_frame.pack(side="right", fill="both", expand=True)

        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        # 四个Tab
        self.tab_dashboard = tk.Frame(self.notebook, bg="white")
        self.tab_profile = tk.Frame(self.notebook, bg="white")
        self.tab_comparison = tk.Frame(self.notebook, bg="white")
        self.tab_recommend = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.tab_dashboard, text="📊 仪表盘")
        self.notebook.add(self.tab_profile, text="👤 学员画像")
        self.notebook.add(self.tab_comparison, text="📈 对比分析")
        self.notebook.add(self.tab_recommend, text="🎯 培训推荐")

        self._create_dashboard_tab()
        self._create_profile_tab()
        self._create_comparison_tab()
        self._create_recommend_tab()

    def _create_left_panel(self, parent):
        """左侧面板 - 搜索和列表"""
        # 搜索框
        search_frame = tk.Frame(parent, bg="white", bd=2, relief="groove")
        search_frame.pack(fill="x", pady=(0, 10))

        tk.Label(search_frame, text="🔍 搜索学员", font=("Arial", 11, "bold"),
                bg="white", fg=COLORS["dark"]).pack(anchor="w", padx=10, pady=(10, 5))

        self.search_entry = tk.Entry(search_frame, font=("Arial", 12), relief="flat",
                                    bg="#F3F4F6")
        self.search_entry.pack(fill="x", padx=10, pady=(0, 5))
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_students())

        # 筛选
        filter_frame = tk.Frame(search_frame, bg="white")
        filter_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(filter_frame, text="部门:", font=("Arial", 10), bg="white").pack(side="left")
        self.dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(filter_frame, textvariable=self.dept_var, width=12,
                                  values=["全部"] + DEPARTMENTS, state="readonly")
        dept_combo.pack(side="left", padx=5)
        dept_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_students())

        tk.Label(filter_frame, text="岗位:", font=("Arial", 10), bg="white").pack(side="left", padx=(10, 0))
        self.pos_var = tk.StringVar()
        pos_combo = ttk.Combobox(filter_frame, textvariable=self.pos_var, width=8,
                                 values=["全部"] + POSITION_LEVELS, state="readonly")
        pos_combo.pack(side="left", padx=5)
        pos_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_students())

        # 学员列表
        list_frame = tk.Frame(parent, bg="white", bd=2, relief="groove")
        list_frame.pack(fill="both", expand=True)

        tk.Label(list_frame, text="📋 学员列表", font=("Arial", 11, "bold"),
                bg="white", fg=COLORS["dark"]).pack(anchor="w", padx=10, pady=(10, 5))

        # 列表框
        listbox_frame = tk.Frame(list_frame)
        listbox_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side="right", fill="y")

        self.student_listbox = tk.Listbox(listbox_frame, font=("Arial", 11),
                                          yscrollcommand=scrollbar.set, relief="flat",
                                          selectbackground=COLORS["primary"],
                                          selectforeground="white", activestyle="none")
        self.student_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.student_listbox.yview)

        self.student_listbox.bind("<<ListboxSelect>>", self.on_student_select)

        # 操作按钮
        btn_frame = tk.Frame(list_frame, bg="white")
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Button(btn_frame, text="➕ 新增", command=self.add_student,
                 bg=COLORS["primary"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10)).pack(side="left", padx=2, fill="x", expand=True)
        tk.Button(btn_frame, text="✏️ 编辑", command=self.edit_student,
                 bg=COLORS["info"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10)).pack(side="left", padx=2, fill="x", expand=True)
        tk.Button(btn_frame, text="🗑️ 删除", command=self.delete_student,
                 bg=COLORS["danger"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10)).pack(side="left", padx=2, fill="x", expand=True)

        # 添加到对比按钮
        add_compare_btn = tk.Button(list_frame, text="➕ 添加到对比",
                                   command=self.add_to_comparison,
                                   bg=COLORS["secondary"], fg="white", relief="flat",
                                   cursor="hand2", font=("Arial", 10))
        add_compare_btn.pack(fill="x", padx=10, pady=(0, 10))

    def _create_dashboard_tab(self):
        """仪表盘Tab"""
        canvas = tk.Canvas(self.tab_dashboard, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.tab_dashboard, orient="vertical", command=canvas.yview)
        self.dashboard_content = tk.Frame(canvas, bg="white")

        self.dashboard_content.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.dashboard_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.dashboard_canvas = canvas
        self.stats_labels = {}
        self.stats_widgets = {}

    def _create_profile_tab(self):
        """学员画像Tab"""
        self.profile_notebook = ttk.Notebook(self.tab_profile)
        self.profile_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.profile_info_frame = tk.Frame(self.tab_profile, bg="white")
        self.profile_ability_frame = tk.Frame(self.tab_profile, bg="white")
        self.profile_training_frame = tk.Frame(self.tab_profile, bg="white")

        self.profile_notebook.add(self.profile_info_frame, text="基本信息")
        self.profile_notebook.add(self.profile_ability_frame, text="能力评估")
        self.profile_notebook.add(self.profile_training_frame, text="培训记录")

        # 初始化子Tab内容
        self._init_profile_info()
        self._init_profile_ability()
        self._init_profile_training()

        self.profile_empty_label = tk.Label(self.tab_profile,
            text="👈 请从左侧选择一位学员查看详情",
            font=("Arial", 14), bg="white", fg="#9CA3AF")
        self.profile_empty_label.pack(fill="both", expand=True)

    def _init_profile_info(self):
        """画像Tab - 基本信息"""
        self.info_labels = {}
        info_container = tk.Frame(self.profile_info_frame, bg="white")
        info_container.pack(fill="both", expand=True, padx=20, pady=20)

        # 标签区域
        tag_label = tk.Label(info_container, text="学员标签", font=("Arial", 12, "bold"),
                           bg="white", fg=COLORS["primary"], anchor="w")
        tag_label.pack(anchor="w", pady=(0, 10))

        self.profile_tags_frame = tk.Frame(info_container, bg="white")
        self.profile_tags_frame.pack(anchor="w", pady=(0, 20))

        # 能力概览卡片
        overview_label = tk.Label(info_container, text="能力概览", font=("Arial", 12, "bold"),
                                 bg="white", fg=COLORS["primary"], anchor="w")
        overview_label.pack(anchor="w", pady=(0, 10))

        self.profile_overview_frame = tk.Frame(info_container, bg="white")
        self.profile_overview_frame.pack(fill="both", expand=True)

        # 备注
        notes_label = tk.Label(info_container, text="备注", font=("Arial", 12, "bold"),
                              bg="white", fg=COLORS["primary"], anchor="w")
        notes_label.pack(anchor="w", pady=(20, 10))

        self.profile_notes_text = tk.Text(info_container, font=("Arial", 11),
                                         height=4, relief="flat", bg="#F9FAFB")
        self.profile_notes_text.pack(fill="x")

        # 生成报告按钮
        btn_frame = tk.Frame(info_container, bg="white")
        btn_frame.pack(fill="x", pady=(20, 0))
        tk.Button(btn_frame, text="📄 生成个人报告", command=self.generate_report,
                 bg=COLORS["primary"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 11), padx=20, pady=8).pack()

    def _init_profile_ability(self):
        """画像Tab - 能力评估"""
        self.ability_labels = {}
        ability_container = tk.Frame(self.profile_ability_frame, bg="white")
        ability_container.pack(fill="both", expand=True, padx=20, pady=20)

        # 能力维度滑块
        tk.Label(ability_container, text="拖动滑块调整能力评分", font=("Arial", 11),
                bg="white", fg="#6B7280").pack(anchor="w", pady=(0, 15))

        self.ability_sliders = []
        for i, (dim_name, dim_desc) in enumerate(ABILITY_DIMENSIONS):
            row = tk.Frame(ability_container, bg="white")
            row.pack(fill="x", pady=5)

            tk.Label(row, text=f"{dim_name}", font=("Arial", 11), bg="white",
                    width=10, anchor="w").pack(side="left")

            var = tk.IntVar(value=70)
            slider = tk.Scale(row, from_=0, to=100, orient="horizontal",
                             variable=var, length=300, showvalue=0,
                             command=lambda v, idx=i: self._on_ability_change(idx))
            slider.pack(side="left", padx=10)
            self.ability_sliders.append(var)

            value_label = tk.Label(row, text="70", font=("Arial", 11, "bold"),
                                  bg="white", width=4)
            value_label.pack(side="left")
            self.ability_labels[i] = value_label

        # 保存按钮
        tk.Button(ability_container, text="💾 保存评估", command=self.save_abilities,
                 bg=COLORS["success"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 11), padx=20, pady=8).pack(pady=20)

        # 雷达图显示
        self.radar_label = tk.Label(ability_container, bg="#F9FAFB")
        self.radar_label.pack(pady=10)

    def _init_profile_training(self):
        """画像Tab - 培训记录"""
        training_container = tk.Frame(self.profile_training_frame, bg="white")
        training_container.pack(fill="both", expand=True, padx=20, pady=20)

        # 添加培训记录
        add_frame = tk.LabelFrame(training_container, text="添加培训记录",
                                 bg="white", font=("Arial", 11, "bold"))
        add_frame.pack(fill="x", pady=(0, 20))

        form_frame = tk.Frame(add_frame, bg="white")
        form_frame.pack(padx=10, pady=10)

        tk.Label(form_frame, text="培训名称:", bg="white").grid(row=0, column=0, sticky="w", pady=3)
        self.training_name_entry = tk.Entry(form_frame, width=25)
        self.training_name_entry.grid(row=0, column=1, padx=10, pady=3)

        tk.Label(form_frame, text="成绩:", bg="white").grid(row=0, column=2, sticky="w", pady=3)
        self.training_score_entry = tk.Entry(form_frame, width=8)
        self.training_score_entry.grid(row=0, column=3, padx=10, pady=3)

        tk.Label(form_frame, text="课时:", bg="white").grid(row=1, column=0, sticky="w", pady=3)
        self.training_hours_entry = tk.Entry(form_frame, width=8)
        self.training_hours_entry.grid(row=1, column=1, padx=10, pady=3)

        tk.Label(form_frame, text="满意度:", bg="white").grid(row=1, column=2, sticky="w", pady=3)
        self.training_satisfaction_entry = tk.Entry(form_frame, width=8)
        self.training_satisfaction_entry.grid(row=1, column=3, padx=10, pady=3)

        tk.Button(add_frame, text="➕ 添加记录", command=self.add_training_record,
                 bg=COLORS["primary"], fg="white", relief="flat", cursor="hand2",
                 font=("Arial", 10), padx=15).pack(pady=(0, 10))

        # 培训历史列表
        tk.Label(training_container, text="培训历史", font=("Arial", 12, "bold"),
                bg="white", fg=COLORS["primary"], anchor="w").pack(anchor="w", pady=(0, 10))

        self.training_list_frame = tk.Frame(training_container, bg="white")
        self.training_list_frame.pack(fill="both", expand=True)

    def _create_comparison_tab(self):
        """对比分析Tab"""
        container = tk.Frame(self.tab_comparison, bg="white")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # 顶部说明
        tk.Label(container, text="📈 学员能力对比分析",
                font=("Arial", 14, "bold"), bg="white",
                fg=COLORS["primary"]).pack(anchor="w", pady=(0, 15))

        # 对比列表
        list_frame = tk.LabelFrame(container, text="已选择的学员 (点击移除)",
                                  bg="white", font=("Arial", 11))
        list_frame.pack(fill="x", pady=(0, 15))

        self.comparison_list_frame = tk.Frame(list_frame, bg="white")
        self.comparison_list_frame.pack(padx=10, pady=10)

        # 生成对比按钮
        tk.Button(container, text="📊 生成对比报告", command=self.generate_comparison,
                 bg=COLORS["secondary"], fg="white", relief="flat",
                 cursor="hand2", font=("Arial", 11), padx=20, pady=8).pack(pady=10)

        # 对比图表区域
        self.comparison_canvas = tk.Canvas(container, bg="#F9FAFB",
                                           highlightthickness=1,
                                           highlightbackground="#E5E7EB")
        self.comparison_canvas.pack(fill="both", expand=True, pady=(15, 0))

    def _create_recommend_tab(self):
        """培训推荐Tab"""
        container = tk.Frame(self.tab_comparison, bg="white")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        self.recommend_content = tk.Frame(self.tab_recommend, bg="white")
        self.recommend_content.pack(fill="both", expand=True, padx=20, pady=20)

    def refresh_all(self):
        """刷新所有数据"""
        self.refresh_student_list()
        self.refresh_dashboard()

    def refresh_student_list(self):
        """刷新学员列表"""
        self.student_listbox.delete(0, tk.END)
        students = self.dm.get_all_students()

        for s in students:
            avg = sum(s['abilities']) / len(s['abilities']) if s.get('abilities') else 0
            self.student_listbox.insert(tk.END,
                f"{s['id']} | {s['name']} | {s['department']} | {avg:.0f}分")

    def filter_students(self):
        """筛选学员"""
        keyword = self.search_entry.get()
        dept = self.dept_var.get()
        pos = self.pos_var.get()

        students = self.dm.search_students(
            keyword=keyword,
            department=dept if dept != "全部" else "",
            position=pos if pos != "全部" else ""
        )

        self.student_listbox.delete(0, tk.END)
        for s in students:
            avg = sum(s['abilities']) / len(s['abilities']) if s.get('abilities') else 0
            self.student_listbox.insert(tk.END,
                f"{s['id']} | {s['name']} | {s['department']} | {avg:.0f}分")

    def on_student_select(self, event):
        """选中学员"""
        selection = self.student_listbox.curselection()
        if not selection:
            return

        content = self.student_listbox.get(selection[0])
        student_id = content.split("|")[0].strip()

        self.current_student_id = student_id
        self.show_student_profile(student_id)

    def show_student_profile(self, student_id):
        """显示学员画像"""
        student = self.dm.get_student(student_id)
        if not student:
            return

        # 隐藏空提示
        self.profile_empty_label.pack_forget()
        self.profile_notebook.select(0)

        # 更新基本信息
        self._update_profile_info(student)
        self._update_profile_ability(student)
        self._update_profile_training(student)
        self._update_recommendations(student)

    def _update_profile_info(self, student):
        """更新基本信息"""
        # 清除旧标签
        for widget in self.profile_tags_frame.winfo_children():
            widget.destroy()

        # 添加新标签
        for tag in student.get('tags', []):
            color = TAG_COLORS.get(tag, '#6B7280')
            tk.Label(self.profile_tags_frame, text=tag, bg=color, fg="white",
                    font=("Arial", 10), padx=10, pady=3, relief="groove",
                    cursor="hand2").pack(side="left", padx=3)

        # 能力概览
        for widget in self.profile_overview_frame.winfo_children():
            widget.destroy()

        abilities = student.get('abilities', [])
        for i, (dim_name, _) in enumerate(ABILITY_DIMENSIONS):
            score = abilities[i] if i < len(abilities) else 0
            color = self._get_score_color(score)

            row = tk.Frame(self.profile_overview_frame, bg="white")
            row.pack(fill="x", pady=2)

            tk.Label(row, text=dim_name, font=("Arial", 10), bg="white",
                    width=10, anchor="w").pack(side="left")

            bar_width = int(score / 100 * 200)
            bar = tk.Frame(row, bg=color, width=bar_width, height=16)
            bar.pack(side="left", padx=5)
            bar.pack_propagate(False)

            tk.Label(row, text=f"{score:.0f}", font=("Arial", 10, "bold"),
                    bg="white", width=4).pack(side="left")

        # 备注
        self.profile_notes_text.delete("1.0", tk.END)
        self.profile_notes_text.insert("1.0", student.get('notes', ''))

    def _update_profile_ability(self, student):
        """更新能力评估"""
        abilities = student.get('abilities', [70] * 8)
        for i, var in enumerate(self.ability_sliders):
            if i < len(abilities):
                var.set(abilities[i])
                self.ability_labels[i].config(text=str(abilities[i]))

        # 生成雷达图
        self._update_radar_chart(student)

    def _update_radar_chart(self, student):
        """更新雷达图"""
        if not student:
            return

        try:
            import os
            from PIL import Image, ImageTk

            chart_path = "temp_radar.png"
            draw_radar_chart(
                [d[0] for d in ABILITY_DIMENSIONS],
                student['abilities'],
                title="",
                color="#4F46E5",
                filename=chart_path,
                figsize=(5, 5)
            )

            img = Image.open(chart_path)
            photo = ImageTk.PhotoImage(img)
            self.radar_label.config(image=photo, width=350, height=350)
            self.radar_label.image = photo

            if os.path.exists(chart_path):
                os.remove(chart_path)
        except Exception as e:
            print(f"雷达图生成失败: {e}")

    def _update_profile_training(self, student):
        """更新培训记录"""
        for widget in self.training_list_frame.winfo_children():
            widget.destroy()

        trainings = student.get('trainings', [])
        if not trainings:
            tk.Label(self.training_list_frame, text="暂无培训记录",
                    font=("Arial", 11), bg="white", fg="#9CA3AF").pack()
            return

        for t in trainings:
            frame = tk.Frame(self.training_list_frame, bg="#F9FAFB", bd=1, relief="groove")
            frame.pack(fill="x", pady=3, padx=5)

            score_color = self._get_score_color(t.get('score', 0))
            tk.Label(frame, text=t.get('name', ''), font=("Arial", 10, "bold"),
                    bg="#F9FAFB", anchor="w").pack(side="left", padx=10, pady=8)

            tk.Label(frame, text=f"成绩: {t.get('score', 0)}",
                    font=("Arial", 10), bg="#F9FAFB", fg=score_color).pack(side="right", padx=10)

            tk.Label(frame, text=f"课时: {t.get('hours', 0)}h | 满意度: {t.get('satisfaction', 0):.1f}",
                    font=("Arial", 9), bg="#F9FAFB", fg="#6B7280").pack(side="right", padx=5)

    def _update_recommendations(self, student):
        """更新推荐"""
        for widget in self.recommend_content.winfo_children():
            widget.destroy()

        recommendations = self.dm.get_training_recommendations(student['id'])

        tk.Label(self.recommend_content, text=f"🎯 {student['name']} 的个性化培训推荐",
                font=("Arial", 14, "bold"), bg="white", fg=COLORS["primary"]).pack(anchor="w", pady=(0, 20))

        if not recommendations:
            tk.Label(self.recommend_content, text="暂无推荐",
                    font=("Arial", 12), bg="white", fg="#9CA3AF").pack()
            return

        for rec in recommendations:
            priority_color = "#EF4444" if rec['priority'] == "高" else "#F59E0B"
            frame = tk.Frame(self.recommend_content, bg="#F9FAFB", bd=2, relief="groove")
            frame.pack(fill="x", pady=5)

            header = tk.Frame(frame, bg="#F9FAFB")
            header.pack(fill="x", padx=10, pady=(10, 5))

            tk.Label(header, text=f"[{rec['type']}]", font=("Arial", 11, "bold"),
                    bg="#F9FAFB", fg=COLORS["primary"]).pack(side="left")

            tk.Label(header, text=f"优先级: {rec['priority']}",
                    font=("Arial", 10, "bold"), bg="#F9FAFB", fg=priority_color).pack(side="right")

            tk.Label(frame, text=rec['reason'], font=("Arial", 11),
                    bg="#F9FAFB", anchor="w", justify="left").pack(
                    fill="x", padx=10, pady=(0, 10))

    def _on_ability_change(self, idx):
        """能力滑块变化"""
        value = self.ability_sliders[idx].get()
        self.ability_labels[idx].config(text=str(value))

    def save_abilities(self):
        """保存能力评估"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        abilities = [var.get() for var in self.ability_sliders]
        self.dm.update_abilities(self.current_student_id, abilities)

        student = self.dm.get_student(self.current_student_id)
        if student:
            self._update_profile_info(student)
            self._update_radar_chart(student)

        messagebox.showinfo("成功", "能力评估已保存！")

    def add_training_record(self):
        """添加培训记录"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        name = self.training_name_entry.get().strip()
        score = self.training_score_entry.get().strip()
        hours = self.training_hours_entry.get().strip()
        satisfaction = self.training_satisfaction_entry.get().strip()

        if not name:
            messagebox.showwarning("提示", "请输入培训名称")
            return

        training = {
            "name": name,
            "score": int(score) if score else 0,
            "hours": int(hours) if hours else 0,
            "satisfaction": float(satisfaction) if satisfaction else 0.0
        }

        self.dm.add_training_record(self.current_student_id, training)

        student = self.dm.get_student(self.current_student_id)
        if student:
            self._update_profile_training(student)

        # 清空输入
        self.training_name_entry.delete(0, tk.END)
        self.training_score_entry.delete(0, tk.END)
        self.training_hours_entry.delete(0, tk.END)
        self.training_satisfaction_entry.delete(0, tk.END)

        messagebox.showinfo("成功", "培训记录已添加！")

    def add_student(self):
        """新增学员"""
        dialog = tk.Toplevel(self.root)
        dialog.title("新增学员")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()

        container = tk.Frame(dialog, bg="white")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        fields = {}
        row = 0

        tk.Label(container, text="新增学员", font=("Arial", 14, "bold"),
                bg="white", fg=COLORS["primary"]).grid(row=row, columnspan=2, pady=(0, 15))
        row += 1

        field_configs = [
            ("姓名:", "name"), ("部门:", "department"), ("岗位级别:", "position"),
            ("入职日期:", "entry_date"), ("学历:", "education")
        ]

        for label_text, field_name in field_configs:
            tk.Label(container, text=label_text, bg="white", anchor="w").grid(
                row=row, column=0, sticky="w", pady=5)
            entry = tk.Entry(container, width=30)
            entry.grid(row=row, column=1, pady=5, padx=10)
            fields[field_name] = entry
            row += 1

        # 部门选择
        fields["department"] = ttk.Combobox(container, width=28, values=DEPARTMENTS)
        fields["department"].grid(row=2, column=1, pady=5, padx=10)

        # 岗位选择
        fields["position"] = ttk.Combobox(container, width=28, values=POSITION_LEVELS)
        fields["position"].grid(row=3, column=1, pady=5, padx=10)

        # 备注
        tk.Label(container, text="备注:", bg="white", anchor="w").grid(
            row=row, column=0, sticky="nw", pady=5)
        fields["notes"] = tk.Text(container, width=30, height=4)
        fields["notes"].grid(row=row, column=1, pady=5, padx=10, rowspan=2)
        row += 2

        # 保存按钮
        def save():
            data = {k: v.get("1.0", tk.END).strip() if isinstance(v, tk.Text) else v.get().strip()
                   for k, v in fields.items()}
            if not data.get("name"):
                messagebox.showwarning("提示", "请输入姓名")
                return

            if "notes" in data and isinstance(data["notes"], str):
                pass
            else:
                data["notes"] = ""

            data["abilities"] = [70] * 8
            data["tags"] = ["观望型", "达标"]

            self.dm.add_student(data)
            self.refresh_all()
            dialog.destroy()
            messagebox.showinfo("成功", "学员已添加！")

        tk.Button(container, text="💾 保存", command=save,
                 bg=COLORS["primary"], fg="white", relief="flat",
                 cursor="hand2", font=("Arial", 11), padx=30, pady=8).grid(
            row=row, columnspan=2, pady=20)

    def edit_student(self):
        """编辑学员"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        student = self.dm.get_student(self.current_student_id)
        if not student:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("编辑学员")
        dialog.geometry("500x550")
        dialog.transient(self.root)
        dialog.grab_set()

        container = tk.Frame(dialog, bg="white")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        fields = {}
        row = 0

        tk.Label(container, text=f"编辑学员 - {student['name']}",
                font=("Arial", 14, "bold"), bg="white",
                fg=COLORS["primary"]).grid(row=row, columnspan=2, pady=(0, 15))
        row += 1

        field_configs = [
            ("姓名:", "name", student.get('name', '')),
            ("部门:", "department", student.get('department', '')),
            ("岗位级别:", "position", student.get('position', '')),
            ("入职日期:", "entry_date", student.get('entry_date', '')),
            ("学历:", "education", student.get('education', '')),
        ]

        for label_text, field_name, default_value in field_configs:
            tk.Label(container, text=label_text, bg="white", anchor="w").grid(
                row=row, column=0, sticky="w", pady=5)
            entry = tk.Entry(container, width=30)
            entry.insert(0, default_value)
            entry.grid(row=row, column=1, pady=5, padx=10)
            fields[field_name] = entry
            row += 1

        # 备注
        tk.Label(container, text="备注:", bg="white", anchor="w").grid(
            row=row, column=0, sticky="nw", pady=5)
        notes_text = tk.Text(container, width=30, height=4)
        notes_text.insert("1.0", student.get('notes', ''))
        notes_text.grid(row=row, column=1, pady=5, padx=10)
        fields["notes"] = notes_text
        row += 1

        def save():
            data = {}
            for k, v in fields.items():
                if isinstance(v, tk.Text):
                    data[k] = v.get("1.0", tk.END).strip()
                else:
                    data[k] = v.get().strip()

            self.dm.update_student(self.current_student_id, data)
            self.refresh_all()
            self.show_student_profile(self.current_student_id)
            dialog.destroy()
            messagebox.showinfo("成功", "学员信息已更新！")

        tk.Button(container, text="💾 保存", command=save,
                 bg=COLORS["success"], fg="white", relief="flat",
                 cursor="hand2", font=("Arial", 11), padx=30, pady=8).grid(
            row=row, columnspan=2, pady=20)

    def delete_student(self):
        """删除学员"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        if messagebox.askyesno("确认", f"确定删除学员 {self.current_student_id} 吗？"):
            self.dm.delete_student(self.current_student_id)
            self.current_student_id = None
            self.refresh_all()
            messagebox.showinfo("成功", "学员已删除！")

    def add_to_comparison(self):
        """添加到对比"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        if self.current_student_id in self.comparison_ids:
            messagebox.showinfo("提示", "该学员已在对比列表中")
            return

        if len(self.comparison_ids) >= 6:
            messagebox.showwarning("提示", "最多同时对比6位学员")
            return

        self.comparison_ids.append(self.current_student_id)
        self._update_comparison_list()
        self.notebook.select(2)

    def _update_comparison_list(self):
        """更新对比列表"""
        for widget in self.comparison_list_frame.winfo_children():
            widget.destroy()

        for sid in self.comparison_ids:
            student = self.dm.get_student(sid)
            if not student:
                continue

            avg = sum(student['abilities']) / len(student['abilities'])
            frame = tk.Frame(self.comparison_list_frame, bg="#F9FAFB", bd=1)
            frame.pack(fill="x", pady=2)

            tk.Label(frame, text=f"{student['name']} ({avg:.0f}分)",
                    font=("Arial", 10), bg="#F9FAFB", width=20,
                    anchor="w").pack(side="left", padx=10)

            tk.Button(frame, text="✕", command=lambda s=sid: self.remove_from_comparison(s),
                     bg=COLORS["danger"], fg="white", relief="flat",
                     width=3, cursor="hand2").pack(side="right", padx=5)

    def remove_from_comparison(self, student_id):
        """从对比列表移除"""
        if student_id in self.comparison_ids:
            self.comparison_ids.remove(student_id)
            self._update_comparison_list()

    def generate_comparison(self):
        """生成对比报告"""
        if len(self.comparison_ids) < 2:
            messagebox.showwarning("提示", "请至少选择2位学员进行对比")
            return

        students = [self.dm.get_student(sid) for sid in self.comparison_ids
                   if self.dm.get_student(sid)]

        if not students:
            return

        # 绘制多人雷达图
        datasets = [(s['name'], s['abilities']) for s in students]
        draw_multi_radar([d[0] for d in ABILITY_DIMENSIONS], datasets,
                        title="学员能力对比", filename="comparison_radar.png")

        # 显示
        try:
            from PIL import Image, ImageTk

            img = Image.open("comparison_radar.png")
            photo = ImageTk.PhotoImage(img)

            for widget in self.comparison_canvas.winfo_children():
                widget.destroy()

            canvas_img = self.comparison_canvas.create_image(400, 300, image=photo)
            self.comparison_canvas.image = photo
        except Exception as e:
            print(f"图表生成失败: {e}")

    def generate_report(self):
        """生成个人报告"""
        if not self.current_student_id:
            messagebox.showwarning("提示", "请先选择学员")
            return

        student = self.dm.get_student(self.current_student_id)
        if not student:
            return

        report_path = self.rg.generate_individual_report(student, self.dm.get_all_tags())

        if messagebox.askyesno("报告已生成", f"报告已保存至:\n{report_path}\n\n是否在浏览器中打开？"):
            webbrowser.open(f"file://{os.path.abspath(report_path)}")

    def refresh_dashboard(self):
        """刷新仪表盘"""
        for widget in self.dashboard_content.winfo_children():
            widget.destroy()

        students = self.dm.get_all_students()

        # 标题
        tk.Label(self.dashboard_content, text="📊 数据概览",
                font=("Arial", 16, "bold"), bg="white",
                fg=COLORS["primary"]).pack(anchor="w", padx=20, pady=(20, 10))

        # KPI卡片
        kpi_frame = tk.Frame(self.dashboard_content, bg="white")
        kpi_frame.pack(fill="x", padx=20, pady=(0, 20))

        total = len(students)
        avg_score = sum(sum(s['abilities'])/len(s['abilities']) for s in students) / total if total else 0

        # 统计各标签
        tag_dist = self.dm.get_tag_distribution()
        high_potential = tag_dist.get('高潜人才', 0)
        excellent = tag_dist.get('优秀', 0)
        needs_improve = tag_dist.get('待改进', 0)

        kpis = [
            ("👥 学员总数", str(total), COLORS["primary"]),
            ("📈 平均能力分", f"{avg_score:.1f}", COLORS["info"]),
            ("⭐ 高潜人才", str(high_potential), COLORS["secondary"]),
            ("🎯 待改进", str(needs_improve), COLORS["danger"]),
        ]

        for title, value, color in kpis:
            card = tk.Frame(kpi_frame, bg=color, bd=0)
            card.pack(side="left", padx=5, fill="both", expand=True)

            tk.Label(card, text=title, font=("Arial", 11), bg=color,
                    fg="white").pack(pady=(15, 5))
            tk.Label(card, text=value, font=("Arial", 24, "bold"),
                    bg=color, fg="white").pack(pady=(0, 15))

        # 标签分布
        if tag_dist:
            tag_label = tk.Label(self.dashboard_content, text="🏷️ 标签分布",
                               font=("Arial", 14, "bold"), bg="white",
                               fg=COLORS["primary"], anchor="w")
            tag_label.pack(anchor="w", padx=20, pady=(10, 10))

            # 绘制标签分布图
            try:
                import os
                from PIL import Image, ImageTk

                draw_tag_distribution(tag_dist, filename="tag_dist.png")
                img = Image.open("tag_dist.png")
                photo = ImageTk.PhotoImage(img)

                img_label = tk.Label(self.dashboard_content, image=photo, bg="white")
                img_label.image = photo
                img_label.pack(padx=20, pady=(0, 20))

                if os.path.exists("tag_dist.png"):
                    os.remove("tag_dist.png")
            except:
                pass

        # 学员快速列表
        list_label = tk.Label(self.dashboard_content, text="👥 学员列表",
                             font=("Arial", 14, "bold"), bg="white",
                             fg=COLORS["primary"], anchor="w")
        list_label.pack(anchor="w", padx=20, pady=(10, 10))

        for s in students[:10]:
            avg = sum(s['abilities']) / len(s['abilities'])
            color = self._get_score_color(avg)

            row = tk.Frame(self.dashboard_content, bg="#F9FAFB", bd=1)
            row.pack(fill="x", padx=20, pady=2)

            tk.Label(row, text=f"{s['id']} | {s['name']} | {s['department']}",
                    font=("Arial", 10), bg="#F9FAFB", anchor="w",
                    width=40).pack(side="left", padx=10, pady=8)

            tk.Label(row, text=f"{avg:.0f}分", font=("Arial", 11, "bold"),
                    bg="#F9FAFB", fg=color).pack(side="right", padx=10)

        self.dashboard_canvas.configure(scrollregion=self.dashboard_canvas.bbox("all"))

    def inject_demo(self):
        """注入演示数据"""
        count = self.dm.inject_demo_data()
        self.refresh_all()
        messagebox.showinfo("成功", f"已注入 {count} 条演示数据！")

    def clear_data(self):
        """清空数据"""
        if messagebox.askyesno("确认", "确定清空所有数据吗？此操作不可恢复！"):
            self.dm.clear_all_data()
            self.refresh_all()
            messagebox.showinfo("成功", "数据已清空！")

    def _get_score_color(self, score):
        """获取分数对应颜色"""
        if score >= 85:
            return '#10B981'
        elif score >= 75:
            return '#3B82F6'
        elif score >= 60:
            return '#F59E0B'
        else:
            return '#EF4444'


def main():
    root = tk.Tk()
    app = LearnerProfilerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
