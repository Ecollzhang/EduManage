"""编号自动生成工具"""


def generate_course_code(dept, session, model_class):
    """生成课程编号：院系代码-年份-序号（如 CS-2026-001）"""
    from datetime import datetime
    year = datetime.now().year
    prefix = f"{dept}-{year}-"

    last = session.query(model_class).filter(
        model_class.code.like(f"{prefix}%")
    ).order_by(model_class.code.desc()).first()

    if last and last.code:
        try:
            seq = int(last.code.split('-')[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1

    return f"{prefix}{seq:03d}"


def generate_student_no(major_code, grade, session, model_class):
    """生成学号：年份-院系-序号（如 2026-CS-0001）"""
    prefix = f"{grade}-{major_code}-"

    last = session.query(model_class).filter(
        model_class.stu_no.like(f"{prefix}%")
    ).order_by(model_class.stu_no.desc()).first()

    if last and last.stu_no:
        try:
            seq = int(last.stu_no.split('-')[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1

    return f"{prefix}{seq:04d}"


def generate_teacher_job_no(dept, session, model_class):
    """生成教师工号：T-院系代码-序号（如 T-CS-001）"""
    prefix = f"T-{dept}-"

    last = session.query(model_class).filter(
        model_class.job_no.like(f"{prefix}%")
    ).order_by(model_class.job_no.desc()).first()

    if last and last.job_no:
        try:
            seq = int(last.job_no.split('-')[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1

    return f"{prefix}{seq:03d}"


def generate_class_code(major_code, grade, session, model_class):
    """生成班级编号：专业-年份-序号（如 CS-2026-01）"""
    prefix = f"{major_code}-{grade}-"

    last = session.query(model_class).filter(
        model_class.code.like(f"{prefix}%")
    ).order_by(model_class.code.desc()).first()

    if last and last.code:
        try:
            seq = int(last.code.split('-')[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1

    return f"{prefix}{seq:02d}"
