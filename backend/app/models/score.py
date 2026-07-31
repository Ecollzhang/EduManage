"""成绩模型"""
import uuid
from datetime import datetime
from app.database import db


class Score(db.Model):
    __tablename__ = 'scores'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = db.Column(db.String(36), db.ForeignKey('students.id'), nullable=False, index=True, comment='学生ID')
    course_id = db.Column(db.String(36), db.ForeignKey('courses.id'), nullable=False, comment='课程ID')
    score = db.Column(db.Numeric(4, 1), nullable=False, comment='成绩分数')
    semester = db.Column(db.String(20), nullable=False, comment='学期')
    exam_type = db.Column(db.Enum('正考', '补考', '重修'), default='正考', comment='考试类型')
    gpa = db.Column(db.Numeric(3, 2), nullable=True, comment='绩点')
    remark = db.Column(db.String(200), nullable=True, comment='备注')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', 'semester', 'exam_type', name='uq_student_course_semester_exam'),
    )

    # 关联
    student = db.relationship('Student', backref='scores', lazy='joined')
    course = db.relationship('Course', backref='scores', lazy='joined')

    def to_dict(self):
        course_name = self.course.name if self.course else ''
        course_code = self.course.code if self.course else ''
        credit = float(self.course.credit) if self.course and self.course.credit else 0
        student_name = self.student.name if self.student else ''
        student_no = self.student.stu_no if self.student else ''

        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': student_name,
            'student_no': student_no,
            'course_id': self.course_id,
            'course_name': course_name,
            'course_code': course_code,
            'credit': credit,
            'score': float(self.score) if self.score else 0,
            'semester': self.semester,
            'exam_type': self.exam_type,
            'gpa': float(self.gpa) if self.gpa else None,
            'remark': self.remark,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
