"""种子数据脚本"""
from app import create_app
from app.database import db
from app.models.teacher import Teacher
from app.models.course import Course
from app.models.class_ import Class
from app.models.student import Student
from app.models.enrollment import StudentEnrollment
from app.models.score import Score
from app.utils.code_generator import (
    generate_course_code, generate_student_no,
    generate_teacher_job_no, generate_class_code,
)

app = create_app()

with app.app_context():
    # 检查是否已有数据
    if Teacher.query.first():
        print('数据库已有数据，跳过种子数据导入')
        exit()

    print('开始导入种子数据...')

    # 1. 创建教师
    teachers_data = [
        {'name': '张教授', 'gender': '男', 'title': '教授', 'dept': 'CS',
         'degree': '博士', 'graduate_school': '清华大学',
         'research_area': '人工智能、机器学习', 'email': 'zhang@edu.cn'},
        {'name': '李副教授', 'gender': '女', 'title': '副教授', 'dept': 'CS',
         'degree': '博士', 'graduate_school': '北京大学',
         'research_area': '计算机网络、分布式系统', 'email': 'li@edu.cn'},
        {'name': '王讲师', 'gender': '男', 'title': '讲师', 'dept': 'MATH',
         'degree': '博士', 'graduate_school': '复旦大学',
         'research_area': '应用数学、数值计算', 'email': 'wang@edu.cn'},
        {'name': '赵助教', 'gender': '女', 'title': '助教', 'dept': 'ENG',
         'degree': '硕士', 'graduate_school': '上海交通大学',
         'research_area': '英语教学', 'email': 'zhao@edu.cn'},
    ]

    teachers = []
    for t in teachers_data:
        teacher = Teacher(
            job_no=generate_teacher_job_no(t['dept'], db.session, Teacher),
            **t
        )
        db.session.add(teacher)
        teachers.append(teacher)
    db.session.commit()
    print(f'  创建 {len(teachers)} 名教师')

    # 2. 创建课程
    courses_data = [
        {'name': 'Python 程序设计', 'credit': 3, 'hours': 48, 'dept': 'CS', 'type': '必修',
         'description': '学习 Python 语言基础与进阶应用', 'exam_type': '考试',
         'semester': '2026-2027-1', 'teacher_id': teachers[0].id},
        {'name': '数据结构与算法', 'credit': 4, 'hours': 64, 'dept': 'CS', 'type': '必修',
         'description': '学习常见数据结构和算法设计', 'exam_type': '考试',
         'semester': '2026-2027-1', 'teacher_id': teachers[0].id},
        {'name': '计算机网络', 'credit': 3, 'hours': 48, 'dept': 'CS', 'type': '必修',
         'description': '学习计算机网络体系结构和协议', 'exam_type': '考试',
         'semester': '2026-2027-1', 'teacher_id': teachers[1].id},
        {'name': '高等数学', 'credit': 5, 'hours': 80, 'dept': 'MATH', 'type': '必修',
         'description': '学习微积分、线性代数等', 'exam_type': '考试',
         'semester': '2026-2027-1', 'teacher_id': teachers[2].id},
        {'name': '大学英语', 'credit': 2, 'hours': 32, 'dept': 'ENG', 'type': '公选',
         'description': '提高英语听说读写能力', 'exam_type': '考查',
         'semester': '2026-2027-1', 'teacher_id': teachers[3].id},
    ]

    courses = []
    for c in courses_data:
        course = Course(
            code=generate_course_code(c['dept'], db.session, Course),
            **c
        )
        db.session.add(course)
        courses.append(course)
    db.session.commit()
    print(f'  创建 {len(courses)} 门课程')

    # 3. 创建班级
    classes_data = [
        {'name': '计算机科学 2026 级 1 班', 'major': 'CS', 'grade': 2026,
         'advisor_id': teachers[0].id},
        {'name': '计算机科学 2026 级 2 班', 'major': 'CS', 'grade': 2026,
         'advisor_id': teachers[1].id},
        {'name': '数学 2026 级 1 班', 'major': 'MATH', 'grade': 2026,
         'advisor_id': teachers[2].id},
    ]

    classes = []
    for c in classes_data:
        class_ = Class(
            code=generate_class_code(c['major'], c['grade'], db.session, Class),
            **c
        )
        db.session.add(class_)
        classes.append(class_)
    db.session.commit()
    print(f'  创建 {len(classes)} 个班级')

    # 4. 创建学生
    students_data = [
        {'name': '张三', 'gender': '男', 'major': 'CS', 'grade': 2026,
         'class_id': classes[0].id, 'origin': '北京', 'phone': '13800001001'},
        {'name': '李四', 'gender': '女', 'major': 'CS', 'grade': 2026,
         'class_id': classes[0].id, 'origin': '上海', 'phone': '13800001002'},
        {'name': '王五', 'gender': '男', 'major': 'CS', 'grade': 2026,
         'class_id': classes[1].id, 'origin': '广州', 'phone': '13800001003'},
        {'name': '赵六', 'gender': '女', 'major': 'CS', 'grade': 2026,
         'class_id': classes[1].id, 'origin': '深圳', 'phone': '13800001004'},
        {'name': '孙七', 'gender': '男', 'major': 'MATH', 'grade': 2026,
         'class_id': classes[2].id, 'origin': '杭州', 'phone': '13800001005'},
        {'name': '周八', 'gender': '女', 'major': 'MATH', 'grade': 2026,
         'class_id': classes[2].id, 'origin': '成都', 'phone': '13800001006'},
    ]

    students = []
    for s in students_data:
        student = Student(
            stu_no=generate_student_no(s['major'], s['grade'], db.session, Student),
            **s
        )
        db.session.add(student)
        students.append(student)
    db.session.commit()
    print(f'  创建 {len(students)} 名学生')

    # 5. 创建成绩
    scores_data = [
        {'student': students[0], 'course': courses[0], 'score': 88, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[0], 'course': courses[1], 'score': 92, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[0], 'course': courses[3], 'score': 76, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[1], 'course': courses[0], 'score': 95, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[1], 'course': courses[2], 'score': 83, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[1], 'course': courses[4], 'score': 90, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[2], 'course': courses[1], 'score': 55, 'semester': '2026-2027-1', 'exam_type': '正考',
         'remark': '缺考'},
        {'student': students[2], 'course': courses[2], 'score': 78, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[3], 'course': courses[0], 'score': 85, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[3], 'course': courses[3], 'score': 61, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[4], 'course': courses[3], 'score': 88, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[4], 'course': courses[4], 'score': 72, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[5], 'course': courses[3], 'score': 94, 'semester': '2026-2027-1', 'exam_type': '正考'},
        {'student': students[5], 'course': courses[4], 'score': 80, 'semester': '2026-2027-1', 'exam_type': '正考'},
        # 补考记录
        {'student': students[2], 'course': courses[1], 'score': 66, 'semester': '2026-2027-1', 'exam_type': '补考',
         'remark': '补考通过'},
    ]

    score_count = 0
    from app.services.score_service import _score_to_gpa
    for s in scores_data:
        score = Score(
            student_id=s['student'].id,
            course_id=s['course'].id,
            score=s['score'],
            semester=s['semester'],
            exam_type=s['exam_type'],
            gpa=_score_to_gpa(float(s['score'])),
            remark=s.get('remark'),
        )
        db.session.add(score)
        score_count += 1
    db.session.commit()
    print(f'  创建 {score_count} 条成绩记录')

    print('种子数据导入完成!')
