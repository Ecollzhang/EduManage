"""学生模型"""
import uuid
from datetime import datetime
from app.database import db


class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    stu_no = db.Column(db.String(20), unique=True, nullable=False, index=True, comment='学号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    gender = db.Column(db.Enum('男', '女'), nullable=False, comment='性别')
    id_card = db.Column(db.String(200), nullable=True, comment='身份证号（加密存储）')
    class_id = db.Column(db.String(36), db.ForeignKey('classes.id'), nullable=True, index=True, comment='所属班级')
    major = db.Column(db.String(50), nullable=False, index=True, comment='专业')
    grade = db.Column(db.Integer, nullable=False, comment='入学年份')
    origin = db.Column(db.String(100), nullable=True, comment='生源地')
    phone = db.Column(db.String(200), nullable=True, comment='联系电话（加密存储）')
    emergency_contact = db.Column(db.String(50), nullable=True, comment='紧急联系人')
    photo_url = db.Column(db.String(500), nullable=True, comment='照片URL')
    status = db.Column(db.Enum('在读', '休学', '退学', '毕业'), default='在读', comment='学籍状态')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联
    class_ = db.relationship('Class', backref='students', lazy='joined', foreign_keys=[class_id])
    enrollments = db.relationship('StudentEnrollment', backref='student', lazy='dynamic',
                                  cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'stu_no': self.stu_no,
            'name': self.name,
            'gender': self.gender,
            'id_card': self._mask_id_card() if self.id_card else None,
            'class_id': self.class_id,
            'class_name': self.class_.name if self.class_ else None,
            'major': self.major,
            'grade': self.grade,
            'origin': self.origin,
            'phone': self._mask_phone() if self.phone else None,
            'emergency_contact': self.emergency_contact,
            'photo_url': self.photo_url,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def _mask_id_card(self):
        """身份证号脱敏展示"""
        if not self.id_card:
            return None
        return self.id_card[:6] + '********' + self.id_card[-4:]

    def _mask_phone(self):
        """手机号脱敏展示"""
        if not self.phone:
            return None
        return self.phone[:3] + '****' + self.phone[-4:]
