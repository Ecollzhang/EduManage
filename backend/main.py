"""Flask 应用入口"""
import os
from flask import jsonify
from app import create_app

app = create_app()


@app.route('/api/edu/health', methods=['GET'])
def health_check():
    return jsonify({'code': 200, 'message': 'ok', 'data': {'status': 'running'}})


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug, use_reloader=False)
