"""班级管理 API"""
from flask import Blueprint, request, jsonify
from app.services.class_service import ClassService

class_bp = Blueprint('classes', __name__)


def success_response(data=None, message='success'):
    return jsonify({'code': 200, 'message': message, 'data': data})


def error_response(message, code=400):
    return jsonify({'code': code, 'message': message}), code


@class_bp.route('/classes', methods=['GET'])
def list_classes():
    """获取班级列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        page_size = min(page_size, 100)

        result = ClassService.get_list(
            query=request.args.get('q'),
            major=request.args.get('major'),
            grade=request.args.get('grade', type=int),
            status=request.args.get('status'),
            page=page,
            page_size=page_size,
        )
        return success_response(result)
    except Exception as e:
        return error_response(str(e), 500)


@class_bp.route('/classes/<class_id>', methods=['GET'])
def get_class(class_id):
    """获取班级详情（含学生名单）"""
    class_ = ClassService.get_by_id(class_id)
    if not class_:
        return error_response('班级不存在', 404)
    return success_response(class_.to_detail_dict())


@class_bp.route('/classes', methods=['POST'])
def create_class():
    """创建班级"""
    data = request.get_json() or {}

    required = ['name', 'major', 'grade']
    for field in required:
        if field not in data or data[field] in (None, ''):
            return error_response(f'缺少必填字段: {field}')

    try:
        class_ = ClassService.create(data)
        return success_response(class_.to_dict(), '创建成功')
    except Exception as e:
        return error_response(str(e), 500)


@class_bp.route('/classes/<class_id>', methods=['PUT'])
def update_class(class_id):
    """更新班级"""
    data = request.get_json() or {}
    class_ = ClassService.update(class_id, data)
    if not class_:
        return error_response('班级不存在', 404)
    return success_response(class_.to_dict(), '更新成功')


@class_bp.route('/classes/<class_id>', methods=['DELETE'])
def delete_class(class_id):
    """删除班级"""
    ok = ClassService.delete(class_id)
    if not ok:
        return error_response('班级不存在', 404)
    return success_response(message='删除成功')


@class_bp.route('/classes/<class_id>/students', methods=['POST'])
def add_student(class_id):
    """添加学生到班级"""
    data = request.get_json() or {}
    student_id = data.get('student_id')
    if not student_id:
        return error_response('请提供学生 ID')
    result = ClassService.add_student(class_id, student_id)
    if result is None:
        return error_response('班级或学生不存在', 404)
    return success_response(result.to_dict(), '添加成功')


@class_bp.route('/classes/<class_id>/students/<student_id>', methods=['DELETE'])
def remove_student(class_id, student_id):
    """从班级移出学生"""
    result = ClassService.remove_student(class_id, student_id)
    if result is None:
        return error_response('班级或学生不存在', 404)
    return success_response(message='移出成功')


@class_bp.route('/classes/filters', methods=['GET'])
def get_class_filters():
    """获取筛选选项"""
    return success_response({
        'majors': ClassService.get_majors(),
        'grades': ClassService.get_grades(),
    })
