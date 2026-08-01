# EduManage GitHub Actions CI/CD 方案

## 一、项目概述

EduManage（教学管理系统）是一个前后端分离的 Web 应用：

| 层级 | 技术栈 | 包管理 | 构建产物 |
|------|--------|--------|----------|
| 后端 | Python 3.12 + Flask + SQLAlchemy | pip (requirements.txt) | —（解释型语言无需构建） |
| 前端 | Vue 3 + Vite + Element Plus | npm (package.json) | `frontend/dist/`（纯静态文件） |

---

## 二、GitHub Actions 是什么

GitHub Actions 是 GitHub 内置的 **CI/CD 服务**。只需在仓库中创建 `.github/workflows/*.yml` 文件，GitHub 就会在指定事件发生时自动执行定义好的任务。

核心概念：

- **Workflow**：一个 YAML 文件定义的工作流，包含一个或多个 Job
- **Event**：触发工作流的事件（push、PR、手动触发等）
- **Job**：在独立 runner（虚拟机）上执行的一组 Step
- **Step**：Job 中的最小执行单元（shell 命令或社区 Actions）
- **Runner**：执行 Job 的服务器（`ubuntu-latest` / `windows-latest` / `macos-latest`）

---

## 三、Workflow 文件

### 文件位置：`.github/workflows/ci.yml`

```yaml
name: Build and Test

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]
  workflow_dispatch:          # ← 必须包含，平台手动触发依赖此项
    inputs:
      environment:
        description: '部署环境'
        required: false
        default: 'staging'
        type: choice
        options:
          - staging
          - production

jobs:
  backend-test:               # Job 1：后端冒烟测试
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Seed database
        run: python seed.py
      - name: Run smoke tests
        run: python test_smoke.py

  frontend-build:             # Job 2：前端构建
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-artifact@v4   # 保留构建产物 7 天
        with:
          name: frontend-dist
          path: frontend/dist/

  check-all:                  # Job 3：汇总门禁（依赖前两个都通过）
    needs: [backend-test, frontend-build]
    runs-on: ubuntu-latest
    steps:
      - run: echo "All checks passed"
```

### 工作流执行逻辑

```
 push / PR / workflow_dispatch
               │
     ┌─────────┴─────────┐
     ▼                   ▼
 backend-test      frontend-build
 (Python 3.12)      (Node.js 20)
     │                   │
     ▼                   ▼
 seed.py → test       npm ci → build
     │                   │
     └─────────┬─────────┘
               ▼
          check-all
        (门禁通过)
```

三个 Job 中 `backend-test` 和 `frontend-build` **并行执行**（约 30~60 秒），`check-all` 等前面两个都通过后才执行。

---

## 四、冒烟测试覆盖

`backend/test_smoke.py` 覆盖 9 项检查：

| # | 测试项 | 说明 |
|---|--------|------|
| 1 | test_app_creation | Flask 应用能否创建 |
| 2 | test_blueprints_registered | 所有 API 路由是否注册 |
| 3 | test_health_endpoint | Health 端点是否可达 |
| 4 | test_courses_api | 课程列表 API |
| 5 | test_students_api | 学生列表 API |
| 6 | test_teachers_api | 教师列表 API |
| 7 | test_classes_api | 班级列表 API |
| 8 | test_scores_api | 成绩列表 API |
| 9 | test_db_accessible | 数据库是否可读写 |

---

## 五、操作步骤

### 第一步：确认 workflow 文件就位

项目已创建好 `.github/workflows/ci.yml`，无需额外操作。

### 第二步：推送代码到 GitHub

```bash
git add .github/workflows/ci.yml backend/test_smoke.py ...
git commit -m "feat: add GitHub Actions CI workflow"
git push origin feature/REQ-0BA893-feature
```

### 第三步：在 GitHub 上确认

1. 打开仓库的 **Actions** 标签页
2. 应看到 workflow `Build and Test` 出现在左侧列表
3. 推送后会自动触发一次运行
4. 也可以点击 **Run workflow** 按钮手动触发，选择 `staging` 或 `production` 环境

### 第四步：（可选）设置分支保护规则

在仓库 Settings → Branches → Add rule：

- Branch name pattern: `main`
- Require status checks to pass before merging: `backend-test`, `frontend-build`

---

## 六、运行效果示例

推送代码后，Actions 页面会显示：

```
Build and Test #1
  ├── backend-test     ✓ (42s)
  ├── frontend-build   ✓ (28s)
  └── check-all        ✓ (1s)
```

点击每个 Job 可展开查看详细日志，例如：

```
Run python test_smoke.py
=== EduManage Backend Smoke Tests ===
  [OK] App created
  [OK] 48 API routes registered
  [OK] Health endpoint
  [OK] Courses API
  [OK] Students API
  ...
Result: 9/9 passed, 0 failed
All passed!
```

---

## 七、后续扩展方向

当前 CI 仅做基础冒烟测试 + 前端构建，后续可以扩展：

| 扩展项 | 实现方式 |
|--------|---------|
| 单元测试 | 后端引入 `pytest`，前端引入 `vitest` |
| 代码质量 | `pylint` / `flake8`（后端），`eslint`（前端） |
| 自动部署 | 构建产物上传后，通过 `scp` / `rsync` / Docker 部署到服务器 |
| 多环境部署 | workflow_dispatch 的 `environment` 参数驱动不同部署目标 |
| 数据库迁移 | 使用 Alembic / Flask-Migrate 管理表结构变更 |

---

*文档版本：v1.0 | 日期：2026-08-01*
