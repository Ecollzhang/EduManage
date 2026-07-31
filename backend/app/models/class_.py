"""班级模型"""
import uuid
from datetime import datetime
from app.database import db


class Class(db.Model):
    __tablename__ = 'classes'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = db.Column(db.String(20), unique=True, nullable=False, index=True, comment='班级编号')
    name = db.Column(db.String(100), nullable=False, comment='班级名称')
    major = db.Column(db.String(50), nullable=False, index=True, comment='所属专业')
    grade = db.Column(db.Integer, nullable=False, index=True, comment='年级')
    duration = db.Column(db.SmallInteger, default=4, comment='学制（年）')
    advisor_id = db.Column(db.String(36), db.ForeignKey('teachers.id'), nullable=True, comment='班主任')
    status = db.Column(db.Enum('在读', '已毕业'), default='在读', comment='班级状态')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联
    advisor = db.relationship('Teacher', backref='advised_classes', lazy='joined', foreign_keys=[advisor_id])

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'major': self.major,
            'grade': self.grade,
            'duration': self.duration,
            'advisor_id': self.advisor_id,
            'advisor_name': self.advisor.name if self.advisor else None,
            'status': self.status,
            'student_count': len(self.students) if hasattr(self, 'students') else 0,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def to_detail_dict(self):
        data = self.to_dict()
        data['students'] = [s.to_dict() for s in self.students] if hasattr(self, 'students') else []
        return data
