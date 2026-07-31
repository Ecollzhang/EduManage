"""学籍异动模型"""
import uuid
from datetime import datetime
from app.database import db


class StudentEnrollment(db.Model):
    __tablename__ = 'student_enrollments'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = db.Column(db.String(36), db.ForeignKey('students.id'), nullable=False, comment='学生ID')
    type = db.Column(db.Enum('休学', '复学', '转专业', '退学', '毕业'), nullable=False, comment='异动类型')
    apply_date = db.Column(db.Date, nullable=False, comment='申请日期')
    effective_date = db.Column(db.Date, nullable=False, comment='生效日期')
    reason = db.Column(db.Text, nullable=False, comment='申请原因')
    status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='pending', comment='审批状态')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'type': self.type,
            'apply_date': self.apply_date.isoformat() if self.apply_date else None,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'reason': self.reason,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
