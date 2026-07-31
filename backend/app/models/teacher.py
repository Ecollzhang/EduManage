"""教师模型"""
import uuid
from datetime import datetime
from app.database import db


class Teacher(db.Model):
    __tablename__ = 'teachers'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_no = db.Column(db.String(20), unique=True, nullable=False, index=True, comment='工号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    gender = db.Column(db.Enum('男', '女'), nullable=False, comment='性别')
    birth_date = db.Column(db.Date, nullable=True, comment='出生日期')
    title = db.Column(db.Enum('助教', '讲师', '副教授', '教授'), nullable=False, index=True, comment='职称')
    dept = db.Column(db.String(50), nullable=False, index=True, comment='所属院系')
    degree = db.Column(db.String(20), nullable=True, comment='学历')
    graduate_school = db.Column(db.String(100), nullable=True, comment='毕业院校')
    research_area = db.Column(db.Text, nullable=True, comment='研究方向')
    achievements = db.Column(db.Text, nullable=True, comment='论文成果/项目经历')
    office_phone = db.Column(db.String(20), nullable=True, comment='办公电话')
    email = db.Column(db.String(100), nullable=True, comment='邮箱')
    office_location = db.Column(db.String(100), nullable=True, comment='办公地点')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def to_dict(self):
        return {
            'id': self.id,
            'job_no': self.job_no,
            'name': self.name,
            'gender': self.gender,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'title': self.title,
            'dept': self.dept,
            'degree': self.degree,
            'graduate_school': self.graduate_school,
            'research_area': self.research_area,
            'achievements': self.achievements,
            'office_phone': self.office_phone,
            'email': self.email,
            'office_location': self.office_location,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
