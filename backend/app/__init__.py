from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.database import init_db


def create_app(config_class=Config):
    """Flask 应用工厂"""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 跨域
    CORS(app, supports_credentials=True)

    # 初始化数据库
    init_db(app)

    # 健康检查
    @app.route('/api/edu/health', methods=['GET'])
    def health_check():
        return jsonify({'code': 200, 'message': 'ok', 'data': {'status': 'running'}})

    # 注册蓝图
    from app.controllers.course_controller import course_bp
    from app.controllers.student_controller import student_bp
    from app.controllers.teacher_controller import teacher_bp
    from app.controllers.class_controller import class_bp
    from app.controllers.score_controller import score_bp

    app.register_blueprint(course_bp, url_prefix='/api/edu')
    app.register_blueprint(student_bp, url_prefix='/api/edu')
    app.register_blueprint(teacher_bp, url_prefix='/api/edu')
    app.register_blueprint(class_bp, url_prefix='/api/edu')
    app.register_blueprint(score_bp, url_prefix='/api/edu')

    return app
