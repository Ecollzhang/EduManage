"""学生服务"""
from app.database import db
from app.models.student import Student
from app.utils.code_generator import generate_student_no


class StudentService:

    @staticmethod
    def get_list(query=None, major=None, class_id=None, grade=None,
                 status=None, page=1, page_size=20):
        """获取学生列表，支持多条件筛选和分页"""
        stmt = db.select(Student)

        if query:
            stmt = stmt.where(
                db.or_(
                    Student.name.like(f'%{query}%'),
                    Student.stu_no.like(f'%{query}%'),
                )
            )
        if major:
            stmt = stmt.where(Student.major == major)
        if class_id:
            stmt = stmt.where(Student.class_id == class_id)
        if grade:
            stmt = stmt.where(Student.grade == grade)
        if status:
            stmt = stmt.where(Student.status == status)

        stmt = stmt.order_by(Student.stu_no.desc())

        pagination = db.paginate(
            stmt, page=page, per_page=page_size, error_out=False
        )

        return {
            'items': [item.to_dict() for item in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'page_size': pagination.per_page,
        }

    @staticmethod
    def get_by_id(student_id):
        """根据 ID 获取学生详情"""
        return db.session.get(Student, student_id)

    @staticmethod
    def create(data):
        """创建学生"""
        student = Student(
            stu_no=generate_student_no(data.get('major', 'CS'), data.get('grade', 2026), db.session, Student),
            name=data['name'],
            gender=data['gender'],
            id_card=data.get('id_card'),
            class_id=data.get('class_id'),
            major=data.get('major', ''),
            grade=data.get('grade', 2026),
            origin=data.get('origin'),
            phone=data.get('phone'),
            emergency_contact=data.get('emergency_contact'),
            status=data.get('status', '在读'),
        )
        db.session.add(student)
        db.session.commit()
        return student

    @staticmethod
    def update(student_id, data):
        """更新学生信息"""
        student = db.session.get(Student, student_id)
        if not student:
            return None

        updatable_fields = [
            'name', 'gender', 'id_card', 'class_id', 'major', 'grade',
            'origin', 'phone', 'emergency_contact', 'status'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(student, field, data[field])

        db.session.commit()
        return student

    @staticmethod
    def delete(student_id):
        """删除学生"""
        student = db.session.get(Student, student_id)
        if not student:
            return False
        db.session.delete(student)
        db.session.commit()
        return True

    @staticmethod
    def update_photo(student_id, photo_url):
        """更新学生照片"""
        student = db.session.get(Student, student_id)
        if not student:
            return None
        student.photo_url = photo_url
        db.session.commit()
        return student

    @staticmethod
    def get_majors():
        """获取所有专业列表"""
        result = db.session.query(Student.major).distinct().all()
        return [r[0] for r in result if r[0]]

    @staticmethod
    def get_grades():
        """获取所有年级列表"""
        result = db.session.query(Student.grade).distinct().all()
        return sorted([r[0] for r in result if r[0]], reverse=True)
