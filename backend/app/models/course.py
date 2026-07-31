"""课程模型"""
import uuid
from datetime import datetime
from app.database import db


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = db.Column(db.String(20), unique=True, nullable=False, index=True, comment='课程编号')
    name = db.Column(db.String(100), nullable=False, comment='课程名称')
    credit = db.Column(db.Numeric(3, 1), nullable=False, comment='学分')
    hours = db.Column(db.Integer, nullable=False, comment='总学时')
    dept = db.Column(db.String(50), nullable=False, index=True, comment='所属院系')
    type = db.Column(db.Enum('必修', '选修', '公选'), nullable=False, comment='课程类型')
    description = db.Column(db.Text, nullable=True, comment='课程描述')
    prerequisite = db.Column(db.String(200), nullable=True, comment='先修课程')
    textbook = db.Column(db.String(200), nullable=True, comment='教材信息')
    exam_type = db.Column(db.Enum('考试', '考查'), default='考试', comment='考核方式')
    semester = db.Column(db.String(20), nullable=True, comment='开设学期')
    teacher_id = db.Column(db.String(36), db.ForeignKey('teachers.id'), nullable=True, comment='授课教师')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联
    teacher = db.relationship('Teacher', backref='courses', lazy='joined')

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'credit': float(self.credit) if self.credit else None,
            'hours': self.hours,
            'dept': self.dept,
            'type': self.type,
            'description': self.description,
            'prerequisite': self.prerequisite,
            'textbook': self.textbook,
            'exam_type': self.exam_type,
            'semester': self.semester,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.name if self.teacher else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
