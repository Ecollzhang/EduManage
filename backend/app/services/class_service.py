"""班级服务"""
from app.database import db
from app.models.class_ import Class
from app.models.student import Student
from app.utils.code_generator import generate_class_code


class ClassService:

    @staticmethod
    def get_list(query=None, major=None, grade=None, status=None,
                 page=1, page_size=20):
        """获取班级列表，支持多条件筛选和分页"""
        stmt = db.select(Class)

        if query:
            stmt = stmt.where(
                db.or_(
                    Class.name.like(f'%{query}%'),
                    Class.code.like(f'%{query}%'),
                )
            )
        if major:
            stmt = stmt.where(Class.major == major)
        if grade:
            stmt = stmt.where(Class.grade == grade)
        if status:
            stmt = stmt.where(Class.status == status)

        stmt = stmt.order_by(Class.code.desc())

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
    def get_by_id(class_id):
        """根据 ID 获取班级详情"""
        return db.session.get(Class, class_id)

    @staticmethod
    def create(data):
        """创建班级"""
        class_ = Class(
            code=generate_class_code(data.get('major', 'CS'), data.get('grade', 2026), db.session, Class),
            name=data['name'],
            major=data.get('major', ''),
            grade=data.get('grade', 2026),
            duration=data.get('duration', 4),
            advisor_id=data.get('advisor_id'),
            status=data.get('status', '在读'),
        )
        db.session.add(class_)
        db.session.commit()
        return class_

    @staticmethod
    def update(class_id, data):
        """更新班级信息"""
        class_ = db.session.get(Class, class_id)
        if not class_:
            return None

        updatable_fields = [
            'name', 'major', 'grade', 'duration', 'advisor_id', 'status'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(class_, field, data[field])

        db.session.commit()
        return class_

    @staticmethod
    def delete(class_id):
        """删除班级"""
        class_ = db.session.get(Class, class_id)
        if not class_:
            return False
        # 将班级下的学生班级置空
        db.session.query(Student).filter(Student.class_id == class_id).update(
            {Student.class_id: None}, synchronize_session=False
        )
        db.session.delete(class_)
        db.session.commit()
        return True

    @staticmethod
    def add_student(class_id, student_id):
        """将学生分配到班级"""
        class_ = db.session.get(Class, class_id)
        student = db.session.get(Student, student_id)
        if not class_ or not student:
            return None
        student.class_id = class_id
        db.session.commit()
        return class_

    @staticmethod
    def remove_student(class_id, student_id):
        """将学生从班级移出"""
        student = db.session.get(Student, student_id)
        if not student or student.class_id != class_id:
            return None
        student.class_id = None
        db.session.commit()
        return {'removed': True}

    @staticmethod
    def get_majors():
        """获取所有专业列表"""
        result = db.session.query(Class.major).distinct().all()
        return [r[0] for r in result if r[0]]

    @staticmethod
    def get_grades():
        """获取所有年级列表"""
        result = db.session.query(Class.grade).distinct().all()
        return sorted([r[0] for r in result if r[0]], reverse=True)
