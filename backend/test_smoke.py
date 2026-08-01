"""
CI smoke test: verify Flask app starts, all blueprints registered, DB readable.
Exit code 0 = pass, non-zero = fail.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.database import db


def test_app_creation():
    app = create_app()
    assert app is not None, "App creation failed"
    print("  [OK] App created")


def test_blueprints_registered():
    app = create_app()
    rules = [r.rule for r in app.url_map.iter_rules()]
    api_rules = [r for r in rules if r.startswith('/api/edu')]
    assert len(api_rules) > 0, "No /api/edu routes found"
    print(f"  [OK] {len(api_rules)} API routes registered")


def test_health_endpoint():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/health')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['code'] == 200
    print("  [OK] Health endpoint")


def test_courses_api():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/courses?page=1&page_size=2')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['code'] == 200
        assert 'items' in data['data']
        assert 'total' in data['data']
    print("  [OK] Courses API")


def test_students_api():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/students?page=1&page_size=2')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['code'] == 200
    print("  [OK] Students API")


def test_teachers_api():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/teachers?page=1&page_size=2')
        assert resp.status_code == 200
    print("  [OK] Teachers API")


def test_classes_api():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/classes?page=1&page_size=2')
        assert resp.status_code == 200
    print("  [OK] Classes API")


def test_scores_api():
    app = create_app()
    with app.test_client() as c:
        resp = c.get('/api/edu/scores?page=1&page_size=2')
        assert resp.status_code == 200
    print("  [OK] Scores API")


def test_db_accessible():
    from app.models.student import Student
    app = create_app()
    with app.app_context():
        count = Student.query.count()
        assert count >= 0, "Cannot query Student table"
        print(f"  [OK] DB readable (students: {count} records)")


def run_all():
    print("\n=== EduManage Backend Smoke Tests ===\n")
    tests = [
        test_app_creation,
        test_blueprints_registered,
        test_health_endpoint,
        test_courses_api,
        test_students_api,
        test_teachers_api,
        test_classes_api,
        test_scores_api,
        test_db_accessible,
    ]
    failed = 0
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"  [FAIL] {test.__name__}: {e}")
            failed += 1
    print(f"\n{'=' * 40}")
    print(f"Result: {len(tests) - failed}/{len(tests)} passed, {failed} failed")
    if failed:
        sys.exit(1)
    else:
        print("All passed!\n")
        sys.exit(0)


if __name__ == '__main__':
    run_all()
