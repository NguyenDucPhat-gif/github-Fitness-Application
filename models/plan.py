# -*- coding: utf-8 -*-

from datetime import datetime
import re




def is_valid_date(text):
    return isinstance(text, str) and re.match(r"^(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[012])/\d{4}$" , text) is not None


def date_key(text):
    return text[6:] + text[3:5] + text[:2]

def date_with_now(date_str):
    today_str = datetime.now().strftime("%d/%m/%Y")
    return date_key(today_str) <= date_key(date_str)


class PlanItem:
    def __init__(self, date, exercise_id, planned_minutes):
        self.date = date                         
        self.exercise_id = exercise_id            
        self.planned_minutes = planned_minutes   

    @property
    def date(self):
        return self._date

    @date.setter
    def date(self, value):
        if not is_valid_date(value):
            raise ValueError("Ngày phải có dạng dd/mm/yyyy")
        self._date = value

    @property
    def exercise_id(self):
        return self._exercise_id

    @exercise_id.setter
    def exercise_id(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Mã bài tập không được để trống")
        self._exercise_id = value

    @property
    def planned_minutes(self):
        return self._planned_minutes

    @planned_minutes.setter
    def planned_minutes(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Thời lượng dự kiến phải là số lớn hơn 0")
        self._planned_minutes = value

    def to_dict(self):
        return {"date": self.date, "exercise_id": self.exercise_id,
                "planned_minutes": self.planned_minutes}

    @staticmethod
    def from_dict(d):
        return PlanItem(d["date"], d["exercise_id"], d["planned_minutes"])


class TrainingPlan:
    def __init__(self, plan_id, user_id, name, start_date, end_date, target_minutes=0, sport=None, items=None):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tên kế hoạch không được để trống")
        if not is_valid_date(start_date) or not is_valid_date(end_date):
            raise ValueError("Ngày bắt đầu và ngày kết thúc phải có dạng dd/mm/yyyy")
        if date_key(end_date) < date_key(start_date):
            raise ValueError("Ngày kết thúc phải sau hoặc bằng ngày bắt đầu")
            
        self.plan_id = plan_id
        self.user_id = user_id
        self.name = name
        self.start_date = start_date
        self.end_date = end_date
        self.target_minutes = target_minutes  
        self.sport = sport                    
        
        self.items = []
        if items is not None:
            for item in items:
                self.add_plan_item(item)

    

    @property
    def total_planned_minutes(self):
        if self.items:
            return sum(item.planned_minutes for item in self.items)
        return self.target_minutes
    
    def validate_start_date_for_new_plan(self):
        if not date_with_now(self.start_date):
            raise ValueError("Ngày bắt đầu không được ở trong quá khứ")
        
    def get_total_done_minutes(self, activities):
        if self.items:
            total = 0
            for item in self.items:
                total += self.get_done_minutes(item, activities)
            return total     
        total = 0
        start = date_key(self.start_date)
        end = date_key(self.end_date)
        sport_map = {"Chạy bộ": "Running", "Bơi lội": "Swimming", "Đạp xe": "Cycling"}
        
        for a in activities:
            if a.user_id != self.user_id:
                continue
            if self.sport and self.sport != "Tất cả":
                sport_en = sport_map.get(self.sport, self.sport)
                if a.activity_type != sport_en:
                    continue
            d = date_key(a.date)
            if start <= d <= end:
                total += a.duration
        return total

    def get_completion(self, activities):
        planned = self.total_planned_minutes
        if planned == 0:
            return 0.0
        done = self.get_total_done_minutes(activities)
        return min(100.0, round(done / planned * 100, 1))

    @staticmethod
    def from_dict(d):
        items = [PlanItem.from_dict(x) for x in d.get("items", [])]
        return TrainingPlan(
            plan_id=d.get("plan_id", d.get("id")),
            user_id=d.get("user_id", d.get("owner")),
            name=d["name"],
            start_date=d.get("start_date", d.get("start")),
            end_date=d.get("end_date", d.get("end")),
            target_minutes=d.get("target_minutes", 0),
            sport=d.get("sport", None),
            items=items
        )