"""教师服务"""
from app.database import db
from app.models.teacher import Teacher
from app.utils.code_generator import generate_teacher_job_no


class TeacherService:

    @staticmethod
    def get_list(query=None, dept=None, title=None, page=1, page_size=20):
        """获取教师列表，支持多条件筛选和分页"""
        stmt = db.select(Teacher)

        if query:
            stmt = stmt.where(
                db.or_(
                    Teacher.name.like(f'%{query}%'),
                    Teacher.job_no.like(f'%{query}%'),
                )
            )
        if dept:
            stmt = stmt.where(Teacher.dept == dept)
        if title:
            stmt = stmt.where(Teacher.title == title)

        stmt = stmt.order_by(Teacher.job_no.desc())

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
    def get_by_id(teacher_id):
        """根据 ID 获取教师详情"""
        return db.session.get(Teacher, teacher_id)

    @staticmethod
    def create(data):
        """创建教师"""
        teacher = Teacher(
            job_no=generate_teacher_job_no(data.get('dept', 'CS'), db.session, Teacher),
            name=data['name'],
            gender=data['gender'],
            birth_date=data.get('birth_date'),
            title=data['title'],
            dept=data['dept'],
            degree=data.get('degree'),
            graduate_school=data.get('graduate_school'),
            research_area=data.get('research_area'),
            achievements=data.get('achievements'),
            office_phone=data.get('office_phone'),
            email=data.get('email'),
            office_location=data.get('office_location'),
        )
        db.session.add(teacher)
        db.session.commit()
        return teacher

    @staticmethod
    def update(teacher_id, data):
        """更新教师信息"""
        teacher = db.session.get(Teacher, teacher_id)
        if not teacher:
            return None

        updatable_fields = [
            'name', 'gender', 'birth_date', 'title', 'dept', 'degree',
            'graduate_school', 'research_area', 'achievements',
            'office_phone', 'email', 'office_location'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(teacher, field, data[field])

        db.session.commit()
        return teacher

    @staticmethod
    def delete(teacher_id):
        """删除教师"""
        teacher = db.session.get(Teacher, teacher_id)
        if not teacher:
            return False
        db.session.delete(teacher)
        db.session.commit()
        return True

    @staticmethod
    def get_depts():
        """获取所有院系列表"""
        result = db.session.query(Teacher.dept).distinct().all()
        return [r[0] for r in result if r[0]]

    @staticmethod
    def get_titles():
        """获取所有职称列表"""
        result = db.session.query(Teacher.title).distinct().all()
        return [r[0] for r in result if r[0]]

    @staticmethod
    def search_by_name(query):
        """按姓名模糊搜索教师（用于班主任选择器）"""
        stmt = db.select(Teacher).where(
            Teacher.name.like(f'%{query}%')
        ).limit(20)
        results = db.session.execute(stmt).scalars().all()
        return [{'id': t.id, 'name': t.name, 'job_no': t.job_no, 'dept': t.dept} for t in results]
