"""成绩管理 API"""
from flask import Blueprint, request, jsonify
from app.services.score_service import ScoreService
from app.services.student_service import StudentService
from app.services.course_service import CourseService

score_bp = Blueprint('scores', __name__)


def success_response(data=None, message='success'):
    return jsonify({'code': 200, 'message': message, 'data': data})


def error_response(message, code=400):
    return jsonify({'code': code, 'message': message}), code


# ==================== 成绩列表 ====================

@score_bp.route('/scores', methods=['GET'])
def list_scores():
    """获取成绩列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        page_size = min(page_size, 100)

        result = ScoreService.get_list(
            student_id=request.args.get('student_id'),
            course_id=request.args.get('course_id'),
            semester=request.args.get('semester'),
            page=page,
            page_size=page_size,
        )
        return success_response(result)
    except Exception as e:
        return error_response(str(e), 500)


# ==================== 成绩 CRUD ====================

@score_bp.route('/scores/<score_id>', methods=['GET'])
def get_score(score_id):
    score = ScoreService.get_by_id(score_id)
    if not score:
        return error_response('成绩不存在', 404)
    return success_response(score.to_dict())


@score_bp.route('/scores', methods=['POST'])
def create_score():
    """录入成绩"""
    data = request.get_json() or {}

    required = ['student_id', 'course_id', 'score', 'semester']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    # 分数范围校验
    score_val = float(data['score'])
    if score_val < 0 or score_val > 100:
        return error_response('成绩应在 0 ~ 100 之间')

    # 学生和课程存在性校验
    student = StudentService.get_by_id(data['student_id'])
    if not student:
        return error_response('学生不存在', 404)

    course = CourseService.get_by_id(data['course_id'])
    if not course:
        return error_response('课程不存在', 404)

    try:
        score = ScoreService.create(data)
        return success_response(score.to_dict(), '录入成功')
    except Exception as e:
        err_msg = str(e)
        if 'UNIQUE' in err_msg.upper() or 'unique' in err_msg.lower():
            return error_response('该学生在此课程/学期下已有同类型考试成绩，请勿重复录入')
        return error_response(err_msg, 500)


@score_bp.route('/scores/<score_id>', methods=['PUT'])
def update_score(score_id):
    """修改成绩"""
    data = request.get_json() or {}
    if 'score' in data:
        score_val = float(data['score'])
        if score_val < 0 or score_val > 100:
            return error_response('成绩应在 0 ~ 100 之间')

    score = ScoreService.update(score_id, data)
    if not score:
        return error_response('成绩不存在', 404)
    return success_response(score.to_dict(), '更新成功')


@score_bp.route('/scores/<score_id>', methods=['DELETE'])
def delete_score(score_id):
    """删除成绩"""
    ok = ScoreService.delete(score_id)
    if not ok:
        return error_response('成绩不存在', 404)
    return success_response(message='删除成功')


# ==================== 按学生查询 ====================

@score_bp.route('/students/<student_id>/scores', methods=['GET'])
def get_student_scores(student_id):
    """获取某学生的所有成绩（含汇总统计）"""
    student = StudentService.get_by_id(student_id)
    if not student:
        return error_response('学生不存在', 404)

    semester = request.args.get('semester')
    result = ScoreService.get_list(
        student_id=student_id,
        semester=semester,
        page=1,
        page_size=1000,  # 学生个人成绩通常不多，一次返回
    )
    summary = ScoreService.get_student_summary(student_id)
    result['summary'] = summary
    return success_response(result)


# ==================== 按课程查询 ====================

@score_bp.route('/courses/<course_id>/scores', methods=['GET'])
def get_course_scores(course_id):
    """获取某课程的所有成绩（教师视角：按分数排序查看班级成绩）"""
    course = CourseService.get_by_id(course_id)
    if not course:
        return error_response('课程不存在', 404)

    result = ScoreService.get_course_scores(course_id)
    return success_response(result)


# ==================== 批量导入 ====================

@score_bp.route('/scores/batch', methods=['POST'])
def batch_create_scores():
    """批量导入成绩"""
    data = request.get_json() or {}
    items = data.get('items', [])
    if not items:
        return error_response('请提供成绩数据列表')

    result = ScoreService.batch_create(items)
    msg = f'导入完成：成功 {result["success_count"]} 条'
    if result['errors']:
        msg += f'，失败 {len(result["errors"])} 条'
    return success_response(result, msg)


# ==================== 学期列表 ====================

@score_bp.route('/scores/filters', methods=['GET'])
def get_score_filters():
    return success_response({
        'semesters': ScoreService.get_semesters(),
    })
