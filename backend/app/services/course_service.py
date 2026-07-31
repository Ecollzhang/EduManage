"""课程服务"""
from app.database import db
from app.models.course import Course
from app.utils.code_generator import generate_course_code


class CourseService:

    @staticmethod
    def get_list(query=None, dept=None, course_type=None, credit_min=None,
                 credit_max=None, semester=None, page=1, page_size=20):
        """获取课程列表，支持多条件筛选和分页"""
        stmt = db.select(Course)

        if query:
            stmt = stmt.where(
                db.or_(
                    Course.name.like(f'%{query}%'),
                    Course.code.like(f'%{query}%'),
                )
            )
        if dept:
            stmt = stmt.where(Course.dept == dept)
        if course_type:
            stmt = stmt.where(Course.type == course_type)
        if credit_min is not None:
            stmt = stmt.where(Course.credit >= credit_min)
        if credit_max is not None:
            stmt = stmt.where(Course.credit <= credit_max)
        if semester:
            stmt = stmt.where(Course.semester == semester)

        stmt = stmt.order_by(Course.code.desc())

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
    def get_by_id(course_id):
        """根据 ID 获取课程详情"""
        return db.session.get(Course, course_id)

    @staticmethod
    def create(data):
        """创建课程"""
        course = Course(
            code=generate_course_code(data.get('dept', 'CS'), db.session, Course),
            name=data['name'],
            credit=data['credit'],
            hours=data['hours'],
            dept=data['dept'],
            type=data['type'],
            description=data.get('description'),
            prerequisite=data.get('prerequisite'),
            textbook=data.get('textbook'),
            exam_type=data.get('exam_type', '考试'),
            semester=data.get('semester'),
            teacher_id=data.get('teacher_id'),
        )
        db.session.add(course)
        db.session.commit()
        return course

    @staticmethod
    def update(course_id, data):
        """更新课程信息"""
        course = db.session.get(Course, course_id)
        if not course:
            return None

        updatable_fields = [
            'name', 'credit', 'hours', 'dept', 'type', 'description',
            'prerequisite', 'textbook', 'exam_type', 'semester', 'teacher_id'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(course, field, data[field])

        db.session.commit()
        return course

    @staticmethod
    def delete(course_id):
        """删除课程"""
        course = db.session.get(Course, course_id)
        if not course:
            return False
        db.session.delete(course)
        db.session.commit()
        return True

    @staticmethod
    def batch_delete(course_ids):
        """批量删除课程"""
        count = db.session.query(Course).filter(Course.id.in_(course_ids)).delete(synchronize_session=False)
        db.session.commit()
        return count

    @staticmethod
    def batch_update(course_ids, data):
        """批量修改课程"""
        update_data = {k: v for k, v in data.items() if k in ('dept', 'type', 'semester')}
        if not update_data:
            return 0
        count = db.session.query(Course).filter(Course.id.in_(course_ids)).update(update_data, synchronize_session=False)
        db.session.commit()
        return count

    @staticmethod
    def get_depts():
        """获取所有院系列表"""
        result = db.session.query(Course.dept).distinct().all()
        return [r[0] for r in result if r[0]]

    @staticmethod
    def get_semesters():
        """获取所有学期列表"""
        result = db.session.query(Course.semester).distinct().all()
        return [r[0] for r in result if r[0]]
