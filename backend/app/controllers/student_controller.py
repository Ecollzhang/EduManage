"""学生管理 API"""
import os
import uuid
from flask import Blueprint, request, jsonify, send_file, current_app
from app.services.student_service import StudentService
from app.models.enrollment import StudentEnrollment
from app.database import db
from app.utils.excel_utils import export_to_excel, parse_excel
from app.utils.image_utils import save_and_process_photo

student_bp = Blueprint('students', __name__)


def success_response(data=None, message='success'):
    return jsonify({'code': 200, 'message': message, 'data': data})


def error_response(message, code=400):
    return jsonify({'code': code, 'message': message}), code


@student_bp.route('/students', methods=['GET'])
def list_students():
    """获取学生列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        page_size = min(page_size, 100)

        result = StudentService.get_list(
            query=request.args.get('q'),
            major=request.args.get('major'),
            class_id=request.args.get('class_id'),
            grade=request.args.get('grade', type=int),
            status=request.args.get('status'),
            page=page,
            page_size=page_size,
        )
        return success_response(result)
    except Exception as e:
        return error_response(str(e), 500)


@student_bp.route('/students/<student_id>', methods=['GET'])
def get_student(student_id):
    """获取学生详情（含选课/成绩/考勤/异动记录）"""
    student = StudentService.get_by_id(student_id)
    if not student:
        return error_response('学生不存在', 404)

    data = student.to_dict()
    # 学籍异动记录
    enrollments = StudentEnrollment.query.filter_by(student_id=student_id)\
        .order_by(StudentEnrollment.created_at.desc()).all()
    data['enrollments'] = [e.to_dict() for e in enrollments]
    # 成绩记录
    from app.models.score import Score
    from app.services.score_service import ScoreService
    scores = Score.query.filter_by(student_id=student_id)\
        .order_by(Score.semester.desc(), Score.created_at.desc()).all()
    data['score_records'] = [s.to_dict() for s in scores]
    data['score_summary'] = ScoreService.get_student_summary(student_id)
    # TODO: 选课记录、考勤记录 - 后续迭代补充
    data['course_records'] = []
    data['attendance_records'] = []

    return success_response(data)


@student_bp.route('/students', methods=['POST'])
def create_student():
    """创建学生"""
    data = request.get_json() or {}

    required = ['name', 'gender', 'major', 'grade']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    try:
        student = StudentService.create(data)
        return success_response(student.to_dict(), '创建成功')
    except Exception as e:
        return error_response(str(e), 500)


@student_bp.route('/students/<student_id>', methods=['PUT'])
def update_student(student_id):
    """更新学生"""
    data = request.get_json() or {}
    student = StudentService.update(student_id, data)
    if not student:
        return error_response('学生不存在', 404)
    return success_response(student.to_dict(), '更新成功')


@student_bp.route('/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """删除学生"""
    ok = StudentService.delete(student_id)
    if not ok:
        return error_response('学生不存在', 404)
    return success_response(message='删除成功')


@student_bp.route('/students/<student_id>/photo', methods=['POST'])
def upload_photo(student_id):
    """上传学生照片"""
    if 'file' not in request.files:
        return error_response('请上传照片文件')

    file = request.files['file']
    if file.filename == '':
        return error_response('请选择文件')

    ext = os.path.splitext(file.filename)[1].lower()
    allowed = current_app.config.get('ALLOWED_PHOTO_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif'})
    if ext.lstrip('.') not in allowed:
        return error_response('不支持的文件类型')

    try:
        photo_path = save_and_process_photo(file, f"student_{student_id}_{uuid.uuid4().hex[:8]}")
        photo_url = f"/uploads/photos/{os.path.basename(photo_path)}"
        student = StudentService.update_photo(student_id, photo_url)
        if not student:
            return error_response('学生不存在', 404)
        return success_response({'photo_url': photo_url}, '上传成功')
    except Exception as e:
        return error_response(str(e), 500)


@student_bp.route('/students/import', methods=['POST'])
def import_students():
    """批量导入学生"""
    if 'file' not in request.files:
        return error_response('请上传 Excel 文件')

    file = request.files['file']
    headers, rows = parse_excel(file)

    errors = []
    success_count = 0
    for idx, row in enumerate(rows):
        try:
            if not row or not row[0]:
                continue
            data = {
                'name': str(row[0]).strip(),
                'gender': str(row[1]).strip() if len(row) > 1 and row[1] else '男',
                'major': str(row[2]).strip() if len(row) > 2 and row[2] else '',
                'grade': int(row[3]) if len(row) > 3 and row[3] else 2026,
                'origin': str(row[4]).strip() if len(row) > 4 and row[4] else None,
                'phone': str(row[5]).strip() if len(row) > 5 and row[5] else None,
                'emergency_contact': str(row[6]).strip() if len(row) > 6 and row[6] else None,
            }
            StudentService.create(data)
            success_count += 1
        except Exception as e:
            errors.append({'row': idx + 2, 'error': str(e)})

    return success_response({
        'success_count': success_count,
        'error_count': len(errors),
        'errors': errors,
    }, f'导入完成：成功 {success_count} 条，失败 {len(errors)} 条')


@student_bp.route('/students/template', methods=['GET'])
def download_student_template():
    """下载学生导入模板"""
    headers = ['姓名', '性别(男/女)', '专业', '入学年份', '生源地', '联系电话', '紧急联系人']
    output = export_to_excel(headers, [], '学生导入模板')
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='student_template.xlsx',
    )


@student_bp.route('/students/<student_id>/enrollments', methods=['GET'])
def get_enrollments(student_id):
    """查看学籍异动时间线"""
    enrollments = StudentEnrollment.query.filter_by(student_id=student_id)\
        .order_by(StudentEnrollment.created_at.desc()).all()
    return success_response([e.to_dict() for e in enrollments])


@student_bp.route('/students/<student_id>/enrollments', methods=['POST'])
def create_enrollment(student_id):
    """创建学籍异动记录"""
    data = request.get_json() or {}
    required = ['type', 'apply_date', 'effective_date', 'reason']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    from datetime import date
    enrollment = StudentEnrollment(
        student_id=student_id,
        type=data['type'],
        apply_date=date.fromisoformat(data['apply_date']),
        effective_date=date.fromisoformat(data['effective_date']),
        reason=data['reason'],
        status=data.get('status', 'pending'),
    )
    db.session.add(enrollment)
    db.session.commit()
    return success_response(enrollment.to_dict(), '创建成功')


@student_bp.route('/students/filters', methods=['GET'])
def get_student_filters():
    """获取筛选选项"""
    return success_response({
        'majors': StudentService.get_majors(),
        'grades': StudentService.get_grades(),
    })
