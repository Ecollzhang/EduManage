"""成绩服务"""
from app.database import db
from app.models.score import Score
from app.models.student import Student
from app.models.course import Course


def _score_to_gpa(score):
    """将百分制分数转换为 4.0 绩点"""
    if score >= 95:
        return 4.0
    elif score >= 90:
        return 4.0
    elif score >= 85:
        return 3.7
    elif score >= 82:
        return 3.3
    elif score >= 78:
        return 3.0
    elif score >= 75:
        return 2.7
    elif score >= 72:
        return 2.3
    elif score >= 68:
        return 2.0
    elif score >= 64:
        return 1.5
    elif score >= 60:
        return 1.0
    else:
        return 0.0


class ScoreService:

    @staticmethod
    def get_list(student_id=None, course_id=None, semester=None,
                 page=1, page_size=20):
        """获取成绩列表，支持筛选和分页"""
        stmt = db.select(Score)

        if student_id:
            stmt = stmt.where(Score.student_id == student_id)
        if course_id:
            stmt = stmt.where(Score.course_id == course_id)
        if semester:
            stmt = stmt.where(Score.semester == semester)

        stmt = stmt.order_by(Score.semester.desc(), Score.created_at.desc())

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
    def get_by_id(score_id):
        return db.session.get(Score, score_id)

    @staticmethod
    def create(data):
        """添加一条成绩记录，自动计算绩点"""
        score = Score(
            student_id=data['student_id'],
            course_id=data['course_id'],
            score=data['score'],
            semester=data['semester'],
            exam_type=data.get('exam_type', '正考'),
            gpa=_score_to_gpa(float(data['score'])),
            remark=data.get('remark'),
        )
        db.session.add(score)
        db.session.commit()
        return score

    @staticmethod
    def update(score_id, data):
        """更新成绩"""
        score = db.session.get(Score, score_id)
        if not score:
            return None

        if 'score' in data:
            score.score = data['score']
            score.gpa = _score_to_gpa(float(data['score']))
        if 'semester' in data:
            score.semester = data['semester']
        if 'exam_type' in data:
            score.exam_type = data['exam_type']
        if 'remark' in data:
            score.remark = data['remark']
        if 'course_id' in data:
            score.course_id = data['course_id']

        db.session.commit()
        return score

    @staticmethod
    def delete(score_id):
        """删除成绩"""
        score = db.session.get(Score, score_id)
        if not score:
            return False
        db.session.delete(score)
        db.session.commit()
        return True

    @staticmethod
    def batch_create(data_list):
        """批量导入成绩"""
        scores = []
        errors = []
        for idx, data in enumerate(data_list):
            try:
                score = Score(
                    student_id=data['student_id'],
                    course_id=data['course_id'],
                    score=data['score'],
                    semester=data['semester'],
                    exam_type=data.get('exam_type', '正考'),
                    gpa=_score_to_gpa(float(data['score'])),
                    remark=data.get('remark'),
                )
                db.session.add(score)
                scores.append(score)
            except Exception as e:
                errors.append({'row': idx + 1, 'error': str(e)})

        db.session.commit()
        return {'success_count': len(scores), 'errors': errors}

    @staticmethod
    def get_student_summary(student_id):
        """获取学生成绩汇总：平均分、总学分、平均绩点"""
        scores = db.session.query(Score).filter_by(student_id=student_id).all()
        if not scores:
            return {
                'total_courses': 0,
                'total_credits': 0,
                'avg_score': 0,
                'avg_gpa': 0,
                'passed': 0,
                'failed': 0,
            }

        total_credit = 0
        weighted_gpa = 0
        total_score = 0
        passed = 0
        failed = 0

        for s in scores:
            credit = float(s.course.credit) if s.course and s.course.credit else 0
            total_credit += credit
            total_score += float(s.score)
            weighted_gpa += float(s.gpa or 0) * credit

            if float(s.score) >= 60:
                passed += 1
            else:
                failed += 1

        n = len(scores)
        return {
            'total_courses': n,
            'total_credits': round(total_credit, 1),
            'avg_score': round(total_score / n, 1) if n else 0,
            'avg_gpa': round(weighted_gpa / total_credit, 2) if total_credit else 0,
            'passed': passed,
            'failed': failed,
        }

    @staticmethod
    def get_semesters():
        """获取所有学期列表"""
        result = db.session.query(Score.semester).distinct().all()
        return sorted([r[0] for r in result if r[0]], reverse=True)

    @staticmethod
    def get_course_scores(course_id):
        """获取某门课程的所有成绩（用于教师查看授课班级成绩）"""
        stmt = db.select(Score).where(Score.course_id == course_id)\
            .order_by(Score.score.desc())
        results = db.session.execute(stmt).scalars().all()
        return {
            'items': [item.to_dict() for item in results],
            'total': len(results),
            'avg_score': round(sum(float(s.score) for s in results) / len(results), 1) if results else 0,
        }
