# -*- coding: utf-8 -*-
"""
配置文件 - 学员画像分析仪
Learner Profiler Config
"""
import datetime

# ============================================================
# 配色方案
# ============================================================
COLORS = {
    "primary": "#4F46E5",      # 主色：靛蓝
    "secondary": "#7C3AED",    # 辅色：紫色
    "success": "#10B981",      # 成功：翠绿
    "warning": "#F59E0B",      # 警告：琥珀
    "danger": "#EF4444",       # 危险：红色
    "info": "#3B82F6",         # 信息：蓝色
    "light": "#F3F4F6",        # 浅灰背景
    "dark": "#1F2937",         # 深灰文字
    "white": "#FFFFFF",
    "card_bg": "#FAFAFA",
}

# 能力维度定义
ABILITY_DIMENSIONS = [
    ("专业知识", "专业知识掌握程度"),
    ("技能熟练度", "实际操作技能水平"),
    ("学习速度", "新知识吸收效率"),
    ("协作能力", "团队合作与沟通"),
    ("问题解决", "分析并解决问题的能力"),
    ("创新能力", "提出新想法的能力"),
    ("执行力", "任务完成效率"),
    ("领导力", "影响和带领团队"),
]

# 标签定义
TAGS = {
    "learning": [
        "学霸型", "积极型", "观望型", "落后型", "拖延型"
    ],
    "engagement": [
        "高参与", "正常参与", "低参与", "缺勤频繁"
    ],
    "potential": [
        "高潜人才", "骨干员工", "待提升", "储备干部"
    ],
    "performance": [
        "优秀", "良好", "达标", "待改进"
    ],
    "style": [
        "视觉型学习者", "听觉型学习者", "动手型学习者", "混合型"
    ]
}

# 标签颜色
TAG_COLORS = {
    "学霸型": "#10B981",
    "积极型": "#3B82F6",
    "观望型": "#F59E0B",
    "落后型": "#EF4444",
    "拖延型": "#DC2626",
    "高参与": "#10B981",
    "正常参与": "#3B82F6",
    "低参与": "#F59E0B",
    "缺勤频繁": "#EF4444",
    "高潜人才": "#7C3AED",
    "骨干员工": "#10B981",
    "待提升": "#F59E0B",
    "储备干部": "#3B82F6",
    "优秀": "#10B981",
    "良好": "#3B82F6",
    "达标": "#F59E0B",
    "待改进": "#EF4444",
    "视觉型学习者": "#8B5CF6",
    "听觉型学习者": "#06B6D4",
    "动手型学习者": "#F97316",
    "混合型": "#6B7280",
}

# 部门列表
DEPARTMENTS = [
    "技术研发部", "产品设计部", "市场营销部", "销售部",
    "人力资源部", "财务部", "运营部", "客户支持部",
    "质量管理部", "行政部"
]

# 岗位级别
POSITION_LEVELS = [
    "初级", "中级", "高级", "专家", "管理层"
]

# 推荐培训主题
RECOMMENDED_TRAININGS = [
    ("技能提升", "专业技能深化与拓展"),
    ("领导力发展", "管理能力与战略思维"),
    ("新员工入职", "企业文化与基础技能"),
    ("合规培训", "法规与制度学习"),
    ("软技能提升", "沟通协作与情绪管理"),
    ("技术前沿", "新技术与行业趋势"),
    ("项目管理", "项目规划与执行"),
    ("数据分析", "数据驱动决策能力"),
]

# KPI阈值
KPI_THRESHOLDS = {
    "excellent": 90,
    "good": 75,
    "pass": 60,
}

# 演示数据
DEMO_STUDENTS = [
    {
        "id": "S001",
        "name": "张伟",
        "department": "技术研发部",
        "position": "高级",
        "entry_date": "2019-03-15",
        "education": "硕士",
        "abilities": [92, 88, 85, 75, 90, 78, 88, 72],
        "tags": ["学霸型", "高潜人才", "优秀", "混合型"],
        "trainings": [
            {"name": "Python高级编程", "score": 95, "satisfaction": 4.8, "hours": 24},
            {"name": "机器学习实战", "score": 92, "satisfaction": 4.7, "hours": 32},
        ],
        "notes": "技术能力强，有潜力成为技术带头人"
    },
    {
        "id": "S002",
        "name": "李娜",
        "department": "市场营销部",
        "position": "中级",
        "entry_date": "2021-06-01",
        "education": "本科",
        "abilities": [78, 82, 88, 92, 80, 85, 75, 70],
        "tags": ["积极型", "骨干员工", "良好", "视觉型学习者"],
        "trainings": [
            {"name": "数字营销策略", "score": 88, "satisfaction": 4.6, "hours": 16},
            {"name": "品牌建设与管理", "score": 85, "satisfaction": 4.5, "hours": 20},
        ],
        "notes": "创意能力强，团队协作出色"
    },
    {
        "id": "S003",
        "name": "王强",
        "department": "销售部",
        "position": "初级",
        "entry_date": "2023-09-01",
        "education": "本科",
        "abilities": [65, 70, 75, 88, 68, 72, 80, 60],
        "tags": ["观望型", "待提升", "达标", "听觉型学习者"],
        "trainings": [
            {"name": "销售技巧提升", "score": 72, "satisfaction": 4.2, "hours": 16},
        ],
        "notes": "入职时间短，需要更多实战锻炼"
    },
    {
        "id": "S004",
        "name": "陈静",
        "department": "人力资源部",
        "position": "中级",
        "entry_date": "2020-11-15",
        "education": "硕士",
        "abilities": [85, 80, 82, 95, 88, 78, 85, 90],
        "tags": ["学霸型", "骨干员工", "优秀", "混合型"],
        "trainings": [
            {"name": "人才发展体系", "score": 90, "satisfaction": 4.9, "hours": 24},
            {"name": "培训师培训(TTT)", "score": 88, "satisfaction": 4.7, "hours": 32},
        ],
        "notes": "培训管理经验丰富，沟通协调能力突出"
    },
    {
        "id": "S005",
        "name": "刘洋",
        "department": "技术研发部",
        "position": "初级",
        "entry_date": "2024-01-10",
        "education": "本科",
        "abilities": [60, 68, 72, 65, 62, 70, 65, 55],
        "tags": ["拖延型", "待提升", "待改进", "动手型学习者"],
        "trainings": [
            {"name": "Java基础", "score": 58, "satisfaction": 3.8, "hours": 24},
        ],
        "notes": "学习主动性不足，需要加强督促"
    },
    {
        "id": "S006",
        "name": "赵敏",
        "department": "产品设计部",
        "position": "高级",
        "entry_date": "2018-05-20",
        "education": "硕士",
        "abilities": [90, 92, 88, 82, 92, 95, 85, 88],
        "tags": ["学霸型", "高潜人才", "优秀", "视觉型学习者"],
        "trainings": [
            {"name": "用户体验设计", "score": 95, "satisfaction": 4.9, "hours": 20},
            {"name": "产品思维训练", "score": 93, "satisfaction": 4.8, "hours": 16},
        ],
        "notes": "产品sense优秀，有项目管理经验"
    },
    {
        "id": "S007",
        "name": "孙浩",
        "department": "运营部",
        "position": "中级",
        "entry_date": "2021-03-01",
        "education": "本科",
        "abilities": [75, 78, 80, 85, 72, 68, 82, 65],
        "tags": ["积极型", "骨干员工", "良好", "动手型学习者"],
        "trainings": [
            {"name": "运营数据分析", "score": 82, "satisfaction": 4.5, "hours": 20},
        ],
        "notes": "执行力强，数据分析能力待提升"
    },
    {
        "id": "S008",
        "name": "周莉",
        "department": "财务部",
        "position": "高级",
        "entry_date": "2017-08-15",
        "education": "硕士",
        "abilities": [92, 88, 75, 78, 85, 72, 90, 82],
        "tags": ["积极型", "骨干员工", "优秀", "听觉型学习者"],
        "trainings": [
            {"name": "财务分析与决策", "score": 90, "satisfaction": 4.7, "hours": 24},
        ],
        "notes": "财务专业扎实，风险意识强"
    },
]
