"""课程管理 API"""
from flask import Blueprint, request, jsonify, send_file
from app.services.course_service import CourseService
from app.utils.excel_utils import export_to_excel, parse_excel
import io

course_bp = Blueprint('courses', __name__)


def success_response(data=None, message='success'):
    return jsonify({'code': 200, 'message': message, 'data': data})


def error_response(message, code=400):
    return jsonify({'code': code, 'message': message}), code


@course_bp.route('/courses', methods=['GET'])
def list_courses():
    """获取课程列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        page_size = min(page_size, 100)

        result = CourseService.get_list(
            query=request.args.get('q'),
            dept=request.args.get('dept'),
            course_type=request.args.get('type'),
            credit_min=request.args.get('credit_min', type=float),
            credit_max=request.args.get('credit_max', type=float),
            semester=request.args.get('semester'),
            page=page,
            page_size=page_size,
        )
        return success_response(result)
    except Exception as e:
        return error_response(str(e), 500)


@course_bp.route('/courses/<course_id>', methods=['GET'])
def get_course(course_id):
    """获取课程详情"""
    course = CourseService.get_by_id(course_id)
    if not course:
        return error_response('课程不存在', 404)
    return success_response(course.to_dict())


@course_bp.route('/courses', methods=['POST'])
def create_course():
    """创建课程"""
    data = request.get_json() or {}

    # 必填字段校验
    required = ['name', 'credit', 'hours', 'dept', 'type']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    # 学分范围校验
    credit = float(data['credit'])
    if credit < 0.5 or credit > 10:
        return error_response('学分范围应在 0.5 ~ 10 之间')

    # 学时范围校验
    hours = int(data['hours'])
    if hours < 8 or hours > 128:
        return error_response('学时范围应在 8 ~ 128 之间')

    # 学分/学时联动校验
    if hours / credit < 16:
        return error_response(f'警告：每学分学时不足 16 小时（当前 {hours / credit:.1f}h/学分）', 422)

    try:
        course = CourseService.create(data)
        return success_response(course.to_dict(), '创建成功')
    except Exception as e:
        return error_response(str(e), 500)


@course_bp.route('/courses/<course_id>', methods=['PUT'])
def update_course(course_id):
    """更新课程"""
    data = request.get_json() or {}
    course = CourseService.update(course_id, data)
    if not course:
        return error_response('课程不存在', 404)
    return success_response(course.to_dict(), '更新成功')


@course_bp.route('/courses/<course_id>', methods=['DELETE'])
def delete_course(course_id):
    """删除课程"""
    ok = CourseService.delete(course_id)
    if not ok:
        return error_response('课程不存在', 404)
    return success_response(message='删除成功')


@course_bp.route('/courses/batch-delete', methods=['POST'])
def batch_delete_courses():
    """批量删除课程"""
    data = request.get_json() or {}
    ids = data.get('ids', [])
    if not ids:
        return error_response('请提供要删除的课程 ID 列表')
    count = CourseService.batch_delete(ids)
    return success_response({'deleted': count}, f'成功删除 {count} 门课程')


@course_bp.route('/courses/batch-update', methods=['POST'])
def batch_update_courses():
    """批量修改课程"""
    data = request.get_json() or {}
    ids = data.get('ids', [])
    update_data = data.get('data', {})
    if not ids:
        return error_response('请提供课程 ID 列表')
    count = CourseService.batch_update(ids, update_data)
    return success_response({'updated': count}, f'成功更新 {count} 门课程')


@course_bp.route('/courses/export', methods=['GET'])
def export_courses():
    """导出课程列表 Excel"""
    result = CourseService.get_list(
        query=request.args.get('q'),
        dept=request.args.get('dept'),
        course_type=request.args.get('type'),
        page=1,
        page_size=10000,  # 导出全部
    )
    items = result['items']
    headers = ['课程编号', '课程名称', '学分', '学时', '院系', '类型', '考核方式', '学期', '先修课程', '教材', '授课教师']
    rows = []
    for item in items:
        rows.append([
            item['code'], item['name'], item['credit'], item['hours'],
            item['dept'], item['type'], item['exam_type'], item.get('semester', ''),
            item.get('prerequisite', ''), item.get('textbook', ''), item.get('teacher_name', ''),
        ])

    output = export_to_excel(headers, rows, '课程列表')
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='courses.xlsx',
    )


@course_bp.route('/courses/template', methods=['GET'])
def download_template():
    """下载课程导入模板"""
    headers = ['课程名称', '学分', '学时', '院系', '类型(必修/选修/公选)', '考核方式(考试/考查)',
               '学期', '课程描述', '先修课程', '教材']
    output = export_to_excel(headers, [], '课程导入模板')
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='course_template.xlsx',
    )


@course_bp.route('/courses/import', methods=['POST'])
def import_courses():
    """批量导入课程"""
    if 'file' not in request.files:
        return error_response('请上传 Excel 文件')

    file = request.files['file']
    headers, rows = parse_excel(file)

    errors = []
    success_count = 0
    for idx, row in enumerate(rows):
        try:
            if not row[0]:
                continue
            data = {
                'name': str(row[0]).strip(),
                'credit': float(row[1]) if row[1] else 0,
                'hours': int(row[2]) if row[2] else 0,
                'dept': str(row[3]).strip() if row[3] else '',
                'type': str(row[4]).strip() if row[4] else '选修',
                'exam_type': str(row[5]).strip() if row[5] else '考试',
                'semester': str(row[6]).strip() if len(row) > 6 and row[6] else None,
                'description': str(row[7]).strip() if len(row) > 7 and row[7] else None,
                'prerequisite': str(row[8]).strip() if len(row) > 8 and row[8] else None,
                'textbook': str(row[9]).strip() if len(row) > 9 and row[9] else None,
            }
            CourseService.create(data)
            success_count += 1
        except Exception as e:
            errors.append({'row': idx + 2, 'error': str(e)})

    return success_response({
        'success_count': success_count,
        'error_count': len(errors),
        'errors': errors,
    }, f'导入完成：成功 {success_count} 条，失败 {len(errors)} 条')


@course_bp.route('/courses/filters', methods=['GET'])
def get_course_filters():
    """获取筛选选项"""
    return success_response({
        'depts': CourseService.get_depts(),
        'semesters': CourseService.get_semesters(),
    })
