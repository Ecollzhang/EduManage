"""教师管理 API"""
from flask import Blueprint, request, jsonify
from app.services.teacher_service import TeacherService
from app.services.course_service import CourseService

teacher_bp = Blueprint('teachers', __name__)


def success_response(data=None, message='success'):
    return jsonify({'code': 200, 'message': message, 'data': data})


def error_response(message, code=400):
    return jsonify({'code': code, 'message': message}), code


@teacher_bp.route('/teachers', methods=['GET'])
def list_teachers():
    """获取教师列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        page_size = min(page_size, 100)

        result = TeacherService.get_list(
            query=request.args.get('q'),
            dept=request.args.get('dept'),
            title=request.args.get('title'),
            page=page,
            page_size=page_size,
        )
        return success_response(result)
    except Exception as e:
        return error_response(str(e), 500)


@teacher_bp.route('/teachers/search', methods=['GET'])
def search_teachers():
    """远程搜索教师（班主任选择器）"""
    query = request.args.get('q', '')
    results = TeacherService.search_by_name(query)
    return success_response(results)


@teacher_bp.route('/teachers/<teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """获取教师详情（含授课记录 + 工作量统计）"""
    teacher = TeacherService.get_by_id(teacher_id)
    if not teacher:
        return error_response('教师不存在', 404)

    data = teacher.to_dict()

    # 授课记录
    courses = CourseService.get_list(page=1, page_size=1000)
    teacher_courses = [
        c for c in courses['items'] if c.get('teacher_id') == teacher_id
    ]
    data['courses'] = teacher_courses
    data['course_count'] = len(teacher_courses)

    # TODO: 工作量统计 - 后续迭代使用 ECharts 展示
    data['workload'] = {
        'current_year': {'total_hours': sum(c['hours'] for c in teacher_courses)},
        'trend': [],  # 近3年趋势 - 后续补充
    }

    return success_response(data)


@teacher_bp.route('/teachers', methods=['POST'])
def create_teacher():
    """创建教师"""
    data = request.get_json() or {}

    required = ['name', 'gender', 'title', 'dept']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    try:
        teacher = TeacherService.create(data)
        return success_response(teacher.to_dict(), '创建成功')
    except Exception as e:
        return error_response(str(e), 500)


@teacher_bp.route('/teachers/<teacher_id>', methods=['PUT'])
def update_teacher(teacher_id):
    """更新教师"""
    data = request.get_json() or {}
    teacher = TeacherService.update(teacher_id, data)
    if not teacher:
        return error_response('教师不存在', 404)
    return success_response(teacher.to_dict(), '更新成功')


@teacher_bp.route('/teachers/<teacher_id>', methods=['DELETE'])
def delete_teacher(teacher_id):
    """删除教师"""
    ok = TeacherService.delete(teacher_id)
    if not ok:
        return error_response('教师不存在', 404)
    return success_response(message='删除成功')


@teacher_bp.route('/teachers/<teacher_id>/workload', methods=['GET'])
def get_workload(teacher_id):
    """获取教师工作量统计"""
    teacher = TeacherService.get_by_id(teacher_id)
    if not teacher:
        return error_response('教师不存在', 404)
    # TODO: 工作量统计 - 后续迭代完善
    return success_response({'total_courses': 0, 'total_hours': 0, 'trend': []})


@teacher_bp.route('/teachers/filters', methods=['GET'])
def get_teacher_filters():
    """获取筛选选项"""
    return success_response({
        'depts': TeacherService.get_depts(),
        'titles': TeacherService.get_titles(),
    })
