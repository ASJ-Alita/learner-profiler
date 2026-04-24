# -*- coding: utf-8 -*-
"""
数据管理模块 - 学员画像分析仪
Learner Profiler Data Manager
"""
import json
import os
import datetime
from typing import List, Dict, Optional, Tuple
from config import ABILITY_DIMENSIONS, TAGS, TAG_COLORS, DEMO_STUDENTS


class LearnerDataManager:
    """学员数据管理器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.students_file = os.path.join(data_dir, "students.json")
        self.assessments_file = os.path.join(data_dir, "assessments.json")
        self.now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        os.makedirs(data_dir, exist_ok=True)
        self.students = self._load_students()
        self.assessments = self._load_assessments()

    def _load_students(self) -> List[Dict]:
        if os.path.exists(self.students_file):
            try:
                with open(self.students_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _load_assessments(self) -> List[Dict]:
        if os.path.exists(self.assessments_file):
            try:
                with open(self.assessments_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_students(self):
        with open(self.students_file, 'w', encoding='utf-8') as f:
            json.dump(self.students, f, ensure_ascii=False, indent=2)

    def _save_assessments(self):
        with open(self.assessments_file, 'w', encoding='utf-8') as f:
            json.dump(self.assessments, f, ensure_ascii=False, indent=2)

    def _generate_id(self) -> str:
        if not self.students:
            return "S001"
        max_id = max(int(s["id"][1:]) for s in self.students)
        return f"S{max_id + 1:03d}"

    # ============================================================
    # 学员管理 CRUD
    # ============================================================
    def add_student(self, data: Dict) -> Dict:
        student = {
            "id": self._generate_id(),
            "name": data.get("name", ""),
            "department": data.get("department", ""),
            "position": data.get("position", "初级"),
            "entry_date": data.get("entry_date", ""),
            "education": data.get("education", "本科"),
            "abilities": data.get("abilities", [70] * 8),
            "tags": data.get("tags", []),
            "trainings": data.get("trainings", []),
            "notes": data.get("notes", ""),
            "created_at": self.now_str,
            "updated_at": self.now_str,
        }
        self.students.append(student)
        self._save_students()
        return student

    def update_student(self, student_id: str, data: Dict) -> Optional[Dict]:
        for i, s in enumerate(self.students):
            if s["id"] == student_id:
                self.students[i].update(data)
                self.students[i]["updated_at"] = self.now_str
                self._save_students()
                return self.students[i]
        return None

    def delete_student(self, student_id: str) -> bool:
        for i, s in enumerate(self.students):
            if s["id"] == student_id:
                self.students.pop(i)
                self._save_students()
                return True
        return False

    def get_student(self, student_id: str) -> Optional[Dict]:
        for s in self.students:
            if s["id"] == student_id:
                return s
        return None

    def get_all_students(self) -> List[Dict]:
        return self.students

    def search_students(self, keyword: str = "", department: str = "",
                       position: str = "", tags: List[str] = None) -> List[Dict]:
        results = self.students

        if keyword:
            kw = keyword.lower()
            results = [s for s in results if
                      kw in s["name"].lower() or
                      kw in s["department"].lower() or
                      kw in s["id"].lower()]

        if department:
            results = [s for s in results if s["department"] == department]

        if position:
            results = [s for s in results if s["position"] == position]

        if tags:
            for tag in tags:
                results = [s for s in results if tag in s.get("tags", [])]

        return results

    # ============================================================
    # 能力评估
    # ============================================================
    def update_abilities(self, student_id: str, abilities: List[int]) -> Optional[Dict]:
        for i, s in enumerate(self.students):
            if s["id"] == student_id:
                self.students[i]["abilities"] = abilities
                self.students[i]["updated_at"] = self.now_str
                self._update_auto_tags(student_id)
                self._save_students()
                return self.students[i]
        return None

    def _update_auto_tags(self, student_id: str):
        student = self.get_student(student_id)
        if not student:
            return

        abilities = student["abilities"]
        avg_ability = sum(abilities) / len(abilities)

        auto_tags = ["学霸型", "积极型", "观望型", "落后型", "拖延型",
                     "优秀", "良好", "达标", "待改进"]
        student["tags"] = [t for t in student["tags"] if t not in auto_tags]

        if avg_ability >= 85:
            student["tags"].extend(["学霸型", "优秀"])
        elif avg_ability >= 75:
            student["tags"].extend(["积极型", "良好"])
        elif avg_ability >= 60:
            student["tags"].extend(["观望型", "达标"])
        else:
            student["tags"].extend(["落后型", "待改进"])

    # ============================================================
    # 标签管理
    # ============================================================
    def add_tag(self, student_id: str, tag: str) -> bool:
        for s in self.students:
            if s["id"] == student_id:
                if tag not in s.get("tags", []):
                    s.setdefault("tags", []).append(tag)
                    self._save_students()
                return True
        return False

    def remove_tag(self, student_id: str, tag: str) -> bool:
        for s in self.students:
            if s["id"] == student_id:
                if tag in s.get("tags", []):
                    s["tags"].remove(tag)
                    self._save_students()
                return True
        return False

    def get_all_tags(self) -> List[Tuple[str, str]]:
        all_tags = []
        for category, tags in TAGS.items():
            for tag in tags:
                color = TAG_COLORS.get(tag, "#6B7280")
                all_tags.append((tag, color))
        return all_tags

    def get_tag_distribution(self) -> Dict[str, int]:
        dist = {}
        for s in self.students:
            for tag in s.get("tags", []):
                dist[tag] = dist.get(tag, 0) + 1
        return dist

    # ============================================================
    # 培训记录
    # ============================================================
    def add_training_record(self, student_id: str, training: Dict) -> bool:
        for s in self.students:
            if s["id"] == student_id:
                s.setdefault("trainings", []).append(training)
                self._save_students()
                return True
        return False

    def get_training_history(self, student_id: str) -> List[Dict]:
        student = self.get_student(student_id)
        if student:
            return student.get("trainings", [])
        return []

    # ============================================================
    # 统计分析
    # ============================================================
    def get_department_stats(self) -> Dict[str, Dict]:
        stats = {}
        for dept in set(s["department"] for s in self.students):
            dept_students = [s for s in self.students if s["department"] == dept]
            abilities_list = [s["abilities"] for s in dept_students]
            avg_abilities = [sum(a) / len(a) for a in zip(*abilities_list)] if abilities_list else []

            stats[dept] = {
                "count": len(dept_students),
                "avg_abilities": avg_abilities,
                "avg_overall": sum(avg_abilities) / len(avg_abilities) if avg_abilities else 0,
                "tag_distribution": self._get_student_tags(dept_students),
            }
        return stats

    def _get_student_tags(self, students: List[Dict]) -> Dict[str, int]:
        dist = {}
        for s in students:
            for tag in s.get("tags", []):
                dist[tag] = dist.get(tag, 0) + 1
        return dist

    def get_ability_comparison(self, student_ids: List[str]) -> Dict:
        students = [self.get_student(sid) for sid in student_ids if self.get_student(sid)]
        if not students:
            return {}

        result = {
            "names": [s["name"] for s in students],
            "abilities": {},
            "dimensions": [d[0] for d in ABILITY_DIMENSIONS],
        }

        for i, (dim_name, _) in enumerate(ABILITY_DIMENSIONS):
            result["abilities"][dim_name] = [s["abilities"][i] for s in students]

        return result

    # ============================================================
    # 推荐系统
    # ============================================================
    def get_training_recommendations(self, student_id: str) -> List[Dict]:
        student = self.get_student(student_id)
        if not student:
            return []

        recommendations = []
        abilities = student["abilities"]

        for i, (dim_name, _) in enumerate(ABILITY_DIMENSIONS):
            if abilities[i] < 70:
                recommendations.append({
                    "type": "能力短板",
                    "reason": f"{dim_name}能力待提升（当前{abilities[i]}分）",
                    "priority": "高" if abilities[i] < 60 else "中",
                })

        tags = student.get("tags", [])
        if "高潜人才" in tags or "骨干员工" in tags:
            recommendations.append({
                "type": "发展进阶",
                "reason": "建议参加领导力或战略思维培训",
                "priority": "中",
            })

        if "待提升" in tags or "待改进" in tags:
            recommendations.append({
                "type": "基础强化",
                "reason": "建议参加基础技能培训",
                "priority": "高",
            })

        completed_trainings = [t["name"] for t in student.get("trainings", [])]
        if "Python高级编程" in completed_trainings and "机器学习实战" not in completed_trainings:
            recommendations.append({
                "type": "技能进阶",
                "reason": "建议继续学习机器学习实战",
                "priority": "中",
            })

        return recommendations

    # ============================================================
    # 演示数据
    # ============================================================
    def inject_demo_data(self):
        self.students = []
        for demo in DEMO_STUDENTS:
            self.add_student(demo.copy())
        return len(DEMO_STUDENTS)

    def clear_all_data(self):
        self.students = []
        self.assessments = []
        self._save_students()
        self._save_assessments()
