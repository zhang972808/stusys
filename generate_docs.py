"""
生成学生信息管理系统文档：
  1. 概要设计说明书 (.docx)
  2. 中期作业汇总文档 (.docx)
"""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT_DIR = "output"

# ============================================================
# 通用工具函数
# ============================================================

def set_cell_shading(cell, color):
    """设置单元格底色"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    shading.set(qn('w:val'), 'clear')
    tcPr.append(shading)

def add_heading_with_style(doc, text, level):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)
    return h

def add_table_with_style(doc, headers, rows):
    """添加带样式的表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
        set_cell_shading(cell, '4472C4')
        for run in cell.paragraphs[0].runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
    # Data rows
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    return table

def add_normal(doc, text, bold=False, size=12, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.bold = bold
    return p

def add_code_block(doc, code_text):
    """添加代码块"""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    run = p.add_run(code_text)
    run.font.size = Pt(9)
    run.font.name = 'Consolas'
    return p

def add_cover_page(doc, title, subtitle, authors, date_str):
    """添加封面"""
    for _ in range(5):
        doc.add_paragraph()
    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = h.add_run(title)
    run.font.size = Pt(26)
    run.bold = True
    run.font.name = '黑体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    doc.add_paragraph()
    if subtitle:
        s = doc.add_paragraph()
        s.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = s.add_run(subtitle)
        run.font.size = Pt(16)
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    for _ in range(4):
        doc.add_paragraph()
    for line in authors if isinstance(authors, list) else [authors]:
        a = doc.add_paragraph()
        a.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = a.add_run(line)
        run.font.size = Pt(14)
    doc.add_paragraph()
    d = doc.add_paragraph()
    d.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = d.add_run(date_str)
    run.font.size = Pt(14)
    doc.add_page_break()

def set_default_font(doc):
    style = doc.styles['Normal']
    font = style.font
    font.name = '宋体'
    font.size = Pt(12)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ============================================================
# 1. 概要设计说明书
# ============================================================

def generate_design_doc():
    doc = Document()
    set_default_font(doc)

    # ---- 封面 ----
    add_cover_page(doc,
        title="学生信息管理系统",
        subtitle="概要设计说明书",
        authors=["曹家宁  张海亮  王嘉一杰"],
        date_str="2026年6月")

    # ---- 目录占位 ----
    add_heading_with_style(doc, "目  录", 1)
    add_normal(doc, "（生成后请在 Word 中插入自动目录：引用 → 目录 → 自动目录）")
    doc.add_page_break()

    # ---- 1. 引言 ----
    add_heading_with_style(doc, "1. 引言", 1)

    add_heading_with_style(doc, "1.1 编写目的", 2)
    add_normal(doc, "本文档为学生信息管理系统的概要设计说明书，旨在基于《软件需求规格说明书（SRS）》的需求定义，给出系统的总体架构设计、功能模块划分、数据库设计及接口设计方案。本文档作为详细设计、编码实现和系统测试的依据，预期读者为项目开发人员、测试人员及课程评审教师。", indent=True)

    add_heading_with_style(doc, "1.2 项目背景", 2)
    add_normal(doc, "学生信息管理系统是针对高校院系学生信息管理数字化需求而开发的轻量级Web应用系统，替代传统人工Excel表格管理模式，实现学生信息、课程信息、成绩信息的标准化、规范化管理。系统采用B/S架构，面向管理员、教师、学生三类用户提供服务。", indent=True)

    add_heading_with_style(doc, "1.3 定义与缩略语", 2)
    add_table_with_style(doc,
        ["术语", "解释"],
        [
            ["SRS", "Software Requirements Specification，软件需求规格说明书"],
            ["SDD", "Software Design Document，软件设计说明书"],
            ["RBAC", "Role-Based Access Control，基于角色的访问控制"],
            ["JWT", "JSON Web Token，用于用户认证的令牌机制"],
            ["ORM", "Object-Relational Mapping，对象关系映射"],
            ["GPA", "Grade Point Average，平均学分绩点"],
            ["B/S", "Browser/Server，浏览器/服务器架构"],
            ["REST", "Representational State Transfer，接口设计风格"],
        ]
    )
    doc.add_paragraph()

    add_heading_with_style(doc, "1.4 参考资料", 2)
    add_normal(doc, "• 《软件工程导论》（第六版）")
    add_normal(doc, "• 《软件需求规格说明书（SRS）》V1.0")
    add_normal(doc, "• FastAPI 官方文档 (https://fastapi.tiangolo.com/)")
    add_normal(doc, "• SQLAlchemy 2.0 官方文档 (https://docs.sqlalchemy.org/)")
    add_normal(doc, "• 《MySQL数据库设计规范》")

    # ---- 2. 系统总体设计 ----
    add_heading_with_style(doc, "2. 系统总体设计", 1)

    add_heading_with_style(doc, "2.1 系统架构概述", 2)
    add_normal(doc, "本系统采用B/S（Browser/Server）架构，即浏览器/服务器架构。用户通过浏览器访问系统，服务器端处理业务逻辑并与数据库交互。整体采用单体分层架构，将系统从上到下划分为表示层、服务层、数据访问层和数据库层，各层职责明确，依赖方向自上而下。", indent=True)
    add_normal(doc, "前端采用服务器端渲染（SSR）模式，后端使用Jinja2模板引擎将HTML页面直接返回给浏览器。同时，系统提供RESTful API接口（/api/* 前缀），可供AJAX异步调用或未来扩展移动端、前端分离等场景。", indent=True)

    add_heading_with_style(doc, "2.2 技术选型", 2)
    add_table_with_style(doc,
        ["层次", "技术", "说明"],
        [
            ["Web 框架", "FastAPI 0.111+", "高性能异步Python Web框架，支持自动生成Swagger API文档"],
            ["数据库", "SQLite (via SQLAlchemy ORM)", "轻量级关系型数据库，适合中小型部署，通过aiosqlite实现异步IO"],
            ["模板引擎", "Jinja2 + Bootstrap 5", "服务器端HTML渲染，Bootstrap提供响应式UI组件"],
            ["身份认证", "JWT (python-jose)", "无状态认证机制，支持Bearer Token和httpOnly Cookie双通道"],
            ["密码加密", "bcrypt", "单向哈希加密，保护用户密码安全"],
            ["ORM", "SQLAlchemy 2.0 (async)", "异步ORM，提供声明式模型定义和查询构建"],
            ["服务器", "Uvicorn", "ASGI服务器，支持热重载开发模式"],
        ]
    )
    doc.add_paragraph()

    add_heading_with_style(doc, "2.3 系统分层架构图", 2)
    add_code_block(doc, """
┌─────────────────────────────────────────────────────────────────┐
│                    表  示  层  (Presentation)                    │
│  ┌──────────────────────────┐  ┌────────────────────────────┐  │
│  │  Web Routes (Jinja2 SSR) │  │  API Routes (/api/* JSON)  │  │
│  │  /students /courses ...  │  │  /api/students ...         │  │
│  └──────────────────────────┘  └────────────────────────────┘  │
│                           │                                     │
├─────────────────────────────────────────────────────────────────┤
│                    服  务  层  (Service)                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────┐ │
│  │AuthService│ │Student   │ │Course    │ │Enrollment│ │Grade │ │
│  │          │ │Service   │ │Service   │ │Service   │ │Service│ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────┘ │
│                           │                                     │
├─────────────────────────────────────────────────────────────────┤
│               数 据 访 问 层  (Data Access)                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │     SQLAlchemy AsyncSession + ORM Models + Pagination    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                           │                                     │
├─────────────────────────────────────────────────────────────────┤
│                 数 据 库 层  (Database)                           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │        SQLite (aiosqlite / WAL模式 / 外键约束)          │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
""")

    add_heading_with_style(doc, "2.4 关键设计决策", 2)
    add_normal(doc, "（1）单体分层架构而非微服务：系统功能规模较小，用户量有限，采用单体架构降低开发复杂度和部署成本，后续可平滑升级为模块化架构。")
    add_normal(doc, "（2）服务器端渲染（SSR）+ RESTful API 双通道：Web页面采用Jinja2模板渲染，降低前端开发复杂度；同时提供JSON API接口，为后续功能扩展保留灵活性。")
    add_normal(doc, "（3）JWT无状态认证：支持Bearer Token和httpOnly Cookie两种传递方式，API用Header认证，Web页面用Cookie认证，安全且灵活。")
    add_normal(doc, "（4）软删除策略：用户通过is_active字段标记禁用，选课通过status字段标记退课，保留历史数据引用完整性。")
    add_normal(doc, "（5）成绩自动计算：教师录入百分制分数后，系统自动映射等级（A-F）和绩点（0-4.0），减少人工操作误差。")

    # ---- 3. 模块划分 ----
    add_heading_with_style(doc, "3. 模块划分", 1)

    add_heading_with_style(doc, "3.1 系统模块结构", 2)
    add_code_block(doc, """
学生信息管理系统 (SIMS)
│
├── 1. 用户认证与权限管理模块 (app/auth + app/dependencies)
│   ├── 用户登录/登出
│   ├── JWT Token 签发与验证
│   ├── 基于角色的访问控制 (RBAC)
│   └── 用户注册 (管理员操作)
│
├── 2. 学生信息管理模块 (app/students)
│   ├── 学生信息的增删改查
│   ├── 多条件模糊搜索与分页
│   ├── 学生详情查看
│   └── 批量导入 (CSV)
│
├── 3. 课程管理模块 (app/courses)
│   ├── 课程信息的增删改查
│   ├── 课程列表搜索与筛选（按学期、教师）
│   ├── 授课教师分配
│   └── 选课学生名单查看
│
├── 4. 选课管理模块 (app/enrollments)
│   ├── 学生选课（含容量检测、防重复）
│   ├── 学生退课
│   ├── 选课记录查询（按角色过滤）
│   └── 选课状态管理
│
├── 5. 成绩管理模块 (app/grades)
│   ├── 成绩录入（教师，自动计算等级绩点）
│   ├── 成绩修改（教师）
│   ├── 成绩查询（按角色过滤）
│   └── GPA 计算与成绩单展示
│
└── 6. 管理员模块 (app/admin)
    ├── 系统统计仪表盘
    ├── 用户管理
    └── 数据导入管理
""")

    add_heading_with_style(doc, "3.2 模块功能详细描述", 2)

    add_heading_with_style(doc, "3.2.1 用户认证与权限管理模块", 3)
    add_normal(doc, "功能：实现用户登录、登出、Token签发与验证，以及基于角色的访问控制（RBAC）。系统定义三种角色——admin（管理员）、teacher（教师）、student（学生），每个API端点和Web页面均通过require_role依赖进行角色校验。JWT Token同时支持Authorization Header（API调用）和httpOnly Cookie（Web页面）两种传递方式。密码使用bcrypt算法加密存储，不可逆。用户注册功能仅开放给管理员角色，管理员可创建任意角色的用户账号。", indent=True)

    add_heading_with_style(doc, "3.2.2 学生信息管理模块", 3)
    add_normal(doc, "功能：实现学生基本信息的完整CRUD操作。支持按姓名、学号、院系、专业、入学年份等多条件模糊搜索，查询结果分页展示。创建学生时同时创建对应的用户账号（role=student）和学生扩展信息（students表）。删除采用软删除策略（设置is_active=False）。预留批量导入接口，支持CSV文件上传批量创建学生。", indent=True)

    add_heading_with_style(doc, "3.2.3 课程管理模块", 3)
    add_normal(doc, "功能：实现课程信息的完整CRUD操作。支持按课程代码/名称搜索，按学期、授课教师筛选。管理员和教师均可创建课程，教师只能编辑自己担任授课教师的课程（系统校验teacher_id）。课程详情页展示课程基本信息和已选课学生名单（含学号、姓名、院系）。删除同样采用软删除策略。", indent=True)

    add_heading_with_style(doc, "3.2.4 选课管理模块", 3)
    add_normal(doc, "功能：实现学生选课和退课的核心业务流程。学生选课时，系统执行以下业务校验：（1）课程是否存在且激活；（2）学生是否已选该课程（防重复）；（3）课程容量是否已满（enrolled_count vs max_capacity）。选课记录按角色自动过滤范围——学生只看自己的选课，教师只看其课程的选课记录，管理员可查看全部。退课通过将status设置为'dropped'实现保留历史记录。", indent=True)

    add_heading_with_style(doc, "3.2.5 成绩管理模块", 3)
    add_normal(doc, "功能：实现成绩的录入、修改和查询，以及GPA自动计算。教师录入百分制分数（0-100）后，系统自动根据预定义的映射规则计算等级（A/A-/B+/B/B-/C+/C/C-/D/F）和绩点（4.0/3.7/3.3/3.0/2.7/2.3/2.0/1.7/1.0/0.0）。成绩录入后，对应选课记录的status自动变更为'completed'。GPA计算公式：Σ(绩点 × 学分) / Σ(学分)。学生仅可查看自己的成绩和GPA；教师可查看其授课课程的成绩列表；管理员可查看全部。教师只能为本人授课的课程录入成绩。", indent=True)

    add_heading_with_style(doc, "3.2.6 管理员模块", 3)
    add_normal(doc, "功能：提供系统级别的管理功能。仪表盘展示学生总数、教师总数、课程总数、选课记录数和成绩记录数等核心统计指标。用户管理页面支持查看所有活跃用户的列表。数据导入页面提供批量导入学生的入口指引。", indent=True)

    # ---- 4. 数据库设计 ----
    add_heading_with_style(doc, "4. 数据库设计", 1)

    add_heading_with_style(doc, "4.1 数据库选型", 2)
    add_normal(doc, "系统选用SQLite作为数据库。SQLite是一款轻量级、零配置、嵌入式的关系型数据库，具有以下优势：", indent=True)
    add_normal(doc, "• 无需独立安装数据库服务器，部署简单")
    add_normal(doc, "• 数据库存储为单个文件，便于备份和迁移")
    add_normal(doc, "• 通过WAL（Write-Ahead Logging）模式和异步IO（aiosqlite）支持并发读写")
    add_normal(doc, "• 完整支持SQL标准，包括外键、索引、事务等")
    add_normal(doc, "• 适合本系统小规模部署和教学实践场景")

    add_heading_with_style(doc, "4.2 实体-关系图（E-R图）", 2)
    add_normal(doc, "以下使用Mermaid语法描述系统E-R图：", indent=True)
    add_code_block(doc, """
erDiagram
    USER ||--o| STUDENT : "1:1 (role=student)"
    USER ||--o| TEACHER : "1:1 (role=teacher)"
    USER ||--o{ ENROLLMENT : "1:M (student_id)"
    TEACHER }o--|| USER : "属于"
    TEACHER ||--o{ COURSE : "1:M (teacher_id)"
    COURSE ||--o{ ENROLLMENT : "1:M (course_id)"
    ENROLLMENT ||--o| GRADE : "1:0..1 (enrollment_id)"
    USER ||--o{ GRADE : "1:M (recorded_by)"

    USER {
        int id PK "主键，自增"
        string username UK "用户名，唯一"
        string password_hash "bcrypt加密密码"
        string email UK "邮箱，唯一"
        string full_name "姓名"
        string role "角色: student/teacher/admin"
        bool is_active "是否激活"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    STUDENT {
        int id PK,FK "关联users.id"
        string student_number UK "学号，唯一"
        string class_name "班级名称"
        string department "院系"
        string major "专业"
        int enrollment_year "入学年份"
    }

    TEACHER {
        int id PK,FK "关联users.id"
        string teacher_number UK "工号，唯一"
        string department "院系"
        string title "职称"
    }

    COURSE {
        int id PK "主键，自增"
        string course_code UK "课程代码，唯一"
        string course_name "课程名称"
        float credits "学分"
        text description "课程描述"
        int teacher_id FK "授课教师ID→users.id"
        string semester "学期"
        int max_capacity "最大容量"
        string schedule_info "上课时间安排"
        bool is_active "是否激活"
    }

    ENROLLMENT {
        int id PK "主键，自增"
        int student_id FK "学生ID→users.id"
        int course_id FK "课程ID→courses.id"
        datetime enrollment_date "选课日期"
        string status "状态: enrolled/dropped/completed"
    }

    GRADE {
        int id PK "主键，自增"
        int enrollment_id UK,FK "选课记录ID→enrollments.id"
        float score "百分制分数"
        float grade_point "绩点(0-4.0)"
        string grade_letter "等级(A-F)"
        int recorded_by FK "录入教师ID→users.id"
        text remarks "备注"
        datetime created_at "创建时间"
    }
""")

    add_heading_with_style(doc, "4.3 数据表结构设计", 2)

    add_heading_with_style(doc, "4.3.1 users（用户表）", 3)
    add_normal(doc, "说明：存储所有用户的认证信息和基本资料。是学生（Student）和教师（Teacher）的父表，通过role字段区分用户类型。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, AUTOINCREMENT", "用户ID，主键"],
            ["username", "VARCHAR", "50", "NOT NULL, UNIQUE", "登录用户名"],
            ["password_hash", "VARCHAR", "255", "NOT NULL", "bcrypt加密密码"],
            ["email", "VARCHAR", "100", "NOT NULL, UNIQUE", "电子邮箱"],
            ["full_name", "VARCHAR", "100", "NOT NULL", "姓名"],
            ["role", "VARCHAR", "20", "NOT NULL, CHECK", "角色：student/teacher/admin"],
            ["is_active", "BOOLEAN", "-", "DEFAULT TRUE", "是否激活（软删除标记）"],
            ["created_at", "DATETIME", "-", "DEFAULT NOW", "创建时间"],
            ["updated_at", "DATETIME", "-", "DEFAULT NOW", "更新时间"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_users_username (UNIQUE), ix_users_email (UNIQUE), ix_users_role")

    add_heading_with_style(doc, "4.3.2 students（学生表）", 3)
    add_normal(doc, "说明：存储学生特有的扩展信息。id字段既是主键，也是外键，关联users.id（ON DELETE CASCADE）。与User形成1:1关系。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, FK→users.id", "学生ID，关联用户表"],
            ["student_number", "VARCHAR", "20", "NOT NULL, UNIQUE", "学号"],
            ["class_name", "VARCHAR", "50", "NOT NULL", "班级名称"],
            ["department", "VARCHAR", "100", "NOT NULL", "所属院系"],
            ["major", "VARCHAR", "100", "NOT NULL", "专业名称"],
            ["enrollment_year", "INTEGER", "-", "NOT NULL, CHECK>=2000", "入学年份"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_students_student_number (UNIQUE), ix_students_department, ix_students_enrollment_year")

    add_heading_with_style(doc, "4.3.3 teachers（教师表）", 3)
    add_normal(doc, "说明：存储教师特有的扩展信息。id字段关联users.id。与User形成1:1关系。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, FK→users.id", "教师ID，关联用户表"],
            ["teacher_number", "VARCHAR", "20", "NOT NULL, UNIQUE", "工号"],
            ["department", "VARCHAR", "100", "NOT NULL", "所属院系"],
            ["title", "VARCHAR", "50", "NOT NULL", "职称（教授/副教授/讲师等）"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_teachers_teacher_number (UNIQUE), ix_teachers_department")

    add_heading_with_style(doc, "4.3.4 courses（课程表）", 3)
    add_normal(doc, "说明：存储课程基本信息。teacher_id为可空外键（课程可暂未分配教师）。is_active实现软删除。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, AUTOINCREMENT", "课程ID，主键"],
            ["course_code", "VARCHAR", "20", "NOT NULL, UNIQUE", "课程代码"],
            ["course_name", "VARCHAR", "100", "NOT NULL", "课程名称"],
            ["credits", "FLOAT", "-", "NOT NULL, CHECK>0", "学分"],
            ["description", "TEXT", "-", "NULLABLE", "课程描述"],
            ["teacher_id", "INTEGER", "-", "FK→users.id, ON DELETE SET NULL", "授课教师ID"],
            ["semester", "VARCHAR", "20", "NOT NULL", "开课学期（如2026-Spring）"],
            ["max_capacity", "INTEGER", "-", "NOT NULL, DEFAULT 30", "最大选课人数"],
            ["schedule_info", "VARCHAR", "200", "NULLABLE", "上课时间安排"],
            ["is_active", "BOOLEAN", "-", "DEFAULT TRUE", "是否激活"],
            ["created_at", "DATETIME", "-", "DEFAULT NOW", "创建时间"],
            ["updated_at", "DATETIME", "-", "DEFAULT NOW", "更新时间"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_courses_course_code (UNIQUE), ix_courses_teacher_id, ix_courses_semester")

    add_heading_with_style(doc, "4.3.5 enrollments（选课表）", 3)
    add_normal(doc, "说明：记录学生与课程的多对多关系（选课）。student_id和course_id联合唯一约束，防止重复选课。status字段支持'enrolled'（已选）、'dropped'（已退）、'completed'（已完成）三种状态。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, AUTOINCREMENT", "选课记录ID"],
            ["student_id", "INTEGER", "-", "FK→users.id, ON DELETE CASCADE", "学生ID"],
            ["course_id", "INTEGER", "-", "FK→courses.id, ON DELETE CASCADE", "课程ID"],
            ["enrollment_date", "DATETIME", "-", "DEFAULT NOW", "选课日期"],
            ["status", "VARCHAR", "20", "DEFAULT 'enrolled', CHECK", "状态：enrolled/dropped/completed"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_enrollments_student_id, ix_enrollments_course_id, ix_enrollments_status")
    add_code_block(doc, "唯一约束: UNIQUE(student_id, course_id)")

    add_heading_with_style(doc, "4.3.6 grades（成绩表）", 3)
    add_normal(doc, "说明：存储学生的成绩记录。与选课记录（enrollment）形成1:1关系（一个选课对应至多一个成绩）。score为百分制原始分数，grade_point和grade_letter由系统自动计算。", indent=True)
    add_table_with_style(doc,
        ["字段名", "类型", "长度", "约束", "说明"],
        [
            ["id", "INTEGER", "-", "PK, AUTOINCREMENT", "成绩记录ID"],
            ["enrollment_id", "INTEGER", "-", "UNIQUE, FK→enrollments.id, CASCADE", "关联选课记录"],
            ["score", "FLOAT", "-", "CHECK 0-100", "百分制分数"],
            ["grade_point", "FLOAT", "-", "CHECK 0-4.0", "绩点（自动计算）"],
            ["grade_letter", "VARCHAR", "2", "NULLABLE", "等级：A/A-/B+/B/B-/C+/C/C-/D/F"],
            ["recorded_by", "INTEGER", "-", "FK→users.id", "录入成绩的教师ID"],
            ["remarks", "TEXT", "-", "NULLABLE", "备注"],
            ["created_at", "DATETIME", "-", "DEFAULT NOW", "录入时间"],
            ["updated_at", "DATETIME", "-", "DEFAULT NOW", "最近修改时间"],
        ]
    )
    doc.add_paragraph()
    add_code_block(doc, "索引: ix_grades_enrollment_id (UNIQUE)")

    add_heading_with_style(doc, "4.4 成绩等级与GPA映射规则", 2)
    add_table_with_style(doc,
        ["分数区间", "等级 (Grade Letter)", "绩点 (Grade Point)"],
        [
            ["90 – 100", "A", "4.0"],
            ["85 – 89", "A-", "3.7"],
            ["82 – 84", "B+", "3.3"],
            ["78 – 81", "B", "3.0"],
            ["75 – 77", "B-", "2.7"],
            ["72 – 74", "C+", "2.3"],
            ["68 – 71", "C", "2.0"],
            ["64 – 67", "C-", "1.7"],
            ["60 – 63", "D", "1.0"],
            ["0  – 59", "F", "0.0"],
        ]
    )
    doc.add_paragraph()
    add_normal(doc, "GPA 计算公式：GPA = Σ(绩点 × 课程学分) / Σ(课程学分)", bold=True)
    add_normal(doc, "说明：仅统计status='completed'（已完成）的选课记录，且grade_point不为空的成绩。")

    # ---- 5. 接口设计 ----
    add_heading_with_style(doc, "5. 接口设计", 1)

    add_heading_with_style(doc, "5.1 RESTful API 接口总览", 2)
    add_normal(doc, "系统共设计6组API端点，所有API路由以 /api 为前缀，返回JSON格式数据。认证方式为Bearer Token（Authorization Header）。以下列出各组主要端点：", indent=True)

    add_table_with_style(doc,
        ["模块", "方法", "路径", "角色", "说明"],
        [
            ["认证", "POST", "/api/auth/login", "ALL", "用户登录，返回JWT Token"],
            ["认证", "POST", "/api/auth/register", "Admin", "管理员创建用户"],
            ["认证", "GET", "/api/auth/me", "ALL", "获取当前登录用户信息"],
            ["认证", "PUT", "/api/auth/me", "ALL", "修改当前用户个人资料"],
            ["学生", "GET", "/api/students", "Admin,Teacher", "分页查询学生列表（支持搜索）"],
            ["学生", "GET", "/api/students/{id}", "Admin,Teacher", "查看学生详情"],
            ["学生", "POST", "/api/students", "Admin", "创建学生"],
            ["学生", "PUT", "/api/students/{id}", "Admin", "更新学生信息"],
            ["学生", "DELETE", "/api/students/{id}", "Admin", "软删除学生"],
            ["课程", "GET", "/api/courses", "ALL", "分页查询课程列表（支持筛选）"],
            ["课程", "POST", "/api/courses", "Admin,Teacher", "创建课程"],
            ["课程", "PUT", "/api/courses/{id}", "Admin,(Teacher if owns)", "更新课程"],
            ["课程", "DELETE", "/api/courses/{id}", "Admin", "软删除课程"],
            ["选课", "GET", "/api/enrollments", "ALL", "查询选课列表（按角色筛选）"],
            ["选课", "POST", "/api/enrollments", "Student", "选课（含容量/重复校验）"],
            ["选课", "DELETE", "/api/enrollments/{id}", "Student,Admin", "退课"],
            ["成绩", "GET", "/api/grades", "ALL", "查询成绩列表（按角色筛选）"],
            ["成绩", "POST", "/api/grades", "Teacher", "录入成绩（自动计算等级/绩点）"],
            ["成绩", "PUT", "/api/grades/{id}", "Teacher", "修改成绩"],
            ["成绩", "GET", "/api/grades/gpa/{sid}", "ALL", "查询学生GPA与成绩单"],
            ["管理", "GET", "/api/admin/dashboard", "Admin", "获取仪表盘统计数据"],
            ["管理", "GET", "/api/admin/users", "Admin", "用户管理列表"],
        ]
    )
    doc.add_paragraph()

    add_heading_with_style(doc, "5.2 Web页面路由", 2)
    add_normal(doc, "Web路由直接返回HTML页面（Jinja2渲染），无/api前缀，用户通过浏览器访问：", indent=True)
    add_table_with_style(doc,
        ["路径", "方法", "角色", "对应模板", "说明"],
        [
            ["/", "GET", "ALL", "index.html", "角色仪表盘首页"],
            ["/login", "GET", "None", "auth/login.html", "登录页面"],
            ["/login", "POST", "None", "-", "登录表单提交"],
            ["/logout", "GET", "ALL", "-", "登出（清除Cookie）"],
            ["/students", "GET", "Admin,Teacher", "students/list.html", "学生列表页"],
            ["/students/create", "GET/POST", "Admin", "students/form.html", "创建学生"],
            ["/students/{id}", "GET", "Admin,Teacher", "students/detail.html", "学生详情"],
            ["/students/{id}/edit", "GET/POST", "Admin", "students/form.html", "编辑学生"],
            ["/courses", "GET", "ALL", "courses/list.html", "课程列表页"],
            ["/courses/create", "GET/POST", "Admin,Teacher", "courses/form.html", "创建课程"],
            ["/courses/{id}", "GET", "ALL", "courses/detail.html", "课程详情"],
            ["/enrollments", "GET", "ALL", "enrollments/list.html", "选课列表"],
            ["/enrollments/enroll", "POST", "Student", "-", "提交选课"],
            ["/grades", "GET", "ALL", "grades/list.html", "成绩列表"],
            ["/grades/enter/{eid}", "GET/POST", "Teacher", "grades/form.html", "成绩录入"],
            ["/grades/student/{sid}", "GET", "ALL", "grades/gpa.html", "GPA成绩单"],
            ["/admin", "GET", "Admin", "admin/dashboard.html", "管理仪表盘"],
            ["/admin/import-students", "GET", "Admin", "admin/import.html", "批量导入页"],
        ]
    )
    doc.add_paragraph()

    add_heading_with_style(doc, "5.3 统一响应格式", 2)
    add_normal(doc, "分页响应格式：", bold=True)
    add_code_block(doc, """{
  "items": [...],    // 数据列表
  "total": 150,      // 总记录数
  "page": 1,         // 当前页码
  "size": 20,        // 每页条数
  "pages": 8         // 总页数
}""")
    add_normal(doc, "消息响应格式：", bold=True)
    add_code_block(doc, """{
  "message": "操作成功"
}""")
    add_normal(doc, "错误响应格式：", bold=True)
    add_code_block(doc, """HTTP Status Code 4xx/5xx
{
  "detail": "错误描述信息"
}""")

    # ---- 6. 系统安全设计 ----
    add_heading_with_style(doc, "6. 系统安全设计", 1)
    add_normal(doc, "（1）身份认证：使用JWT无状态令牌，设置合理的过期时间（默认8小时），防止重放攻击。")
    add_normal(doc, "（2）密码安全：所有用户密码使用bcrypt单项哈希加密存储，不可逆，不可解密。")
    add_normal(doc, "（3）访问控制：每个受保护的端点均通过require_role依赖进行角色校验，不同角色只能访问其授权范围内的资源。")
    add_normal(doc, "（4）数据校验：所有输入均通过Pydantic模型进行类型校验和约束检查，防止非法数据写入数据库。")
    add_normal(doc, "（5）Cookie安全：JWT存储在httpOnly Cookie中，防止XSS攻击窃取令牌；设置SameSite=Lax防止CSRF攻击。")
    add_normal(doc, "（6）SQL注入防护：使用SQLAlchemy ORM参数化查询，杜绝SQL注入风险。")
    add_normal(doc, "（7）软删除策略：用户禁用和数据删除均采用软删除（标记字段），防止误操作数据丢失，保留审计追溯能力。")

    # ---- 7. 项目文件结构 ----
    add_heading_with_style(doc, "7. 项目文件结构", 1)
    add_code_block(doc, """D:/PythonProject1/
├── app/
│   ├── main.py              # FastAPI 应用入口 + 中间件
│   ├── config.py             # 配置管理 (.env 读取)
│   ├── database.py           # 异步数据库引擎 & get_db 依赖
│   ├── dependencies.py       # get_current_user / require_role
│   ├── models/               # SQLAlchemy ORM 模型 (6个)
│   ├── schemas/              # Pydantic 请求/响应模型
│   ├── services/             # 业务逻辑层 (6个Service)
│   ├── routers/              # RESTful API (/api/*)
│   ├── web/                  # HTML 页面路由
│   ├── templates/            # Jinja2 模板 (16个页面)
│   ├── static/               # 静态资源 (CSS/JS)
│   └── utils/                # 工具函数 (JWT/bcrypt/分页/GPA)
├── tests/                    # 测试套件 (31个测试)
├── requirements.txt          # Python 依赖清单
├── .env                      # 环境变量配置
└── run.py                    # 启动入口""")

    # 保存
    doc.save(os.path.join(OUTPUT_DIR, "学生信息管理系统_概要设计说明书.docx"))
    print("已生成: 学生信息管理系统_概要设计说明书.docx")


# ============================================================
# 2. 中期作业汇总文档
# ============================================================

FEASIBILITY_TEXT = """
一、引言
1.1 项目背景
随着高校信息化建设的不断推进，传统依靠人工表格、纸质档案记录、统计学生信息的管理方式，逐渐暴露出效率低下、数据易丢失、查询繁琐、不易统一管理等诸多问题。目前多数中小型院校及院系的学生基础信息、班级信息、学业信息、人员权限管理工作较为零散，人工统计汇总耗时费力，极易出现数据错误、信息遗漏等问题，无法满足现代化校园高效管理的需求。

为解决上述痛点，依托软件工程课程工程化开发思想，结合软件生命周期开发流程，本次课程设计拟开发一款小型轻量化学生信息管理系统。系统聚焦学生日常信息管理核心业务，实现学生信息录入、查询、修改、删除、统计以及权限管理等功能，替代传统人工管理模式，提升学生信息管理的规范性、高效性与准确性，同时完成软件工程课程实践训练，熟练掌握软件开发全流程。

1.2 项目目的与意义
本次开发学生信息管理系统，一方面旨在解决传统学生信息管理模式的弊端，简化院校学生信息管理工作流程，实现学生数据的标准化、数字化、规范化管理，降低管理人员工作压力，提升校园信息管理效率；另一方面，通过完整的项目开发实践，亲身体验软件可行性分析、需求分析、系统设计、代码实现、软件测试等全生命周期环节，熟练掌握工程化软件开发思想与标准化文档撰写方法，锻炼独立分析问题、解决问题及团队协作开发的能力，深化对软件工程理论知识的理解。

1.3 项目范围
本系统为小型桌面/网页版学生信息管理系统，服务对象为院校管理员、授课教师、在校学生三类用户。核心业务范围包含用户权限管理、学生基础信息管理、班级专业信息管理、学生成绩信息管理、数据查询统计等基础功能，不涉及校园缴费、教务选课、校园办公等拓展功能，聚焦核心业务，保证系统简洁实用、稳定可用。

1.4 参考资料
《软件工程导论》课程教材 第六版

二、现有系统分析
目前多数院系学生信息管理仍采用人工台账+Excel表格统计的传统模式，无专用的信息化管理系统，该现有模式存在诸多缺陷，具体问题如下：
1. 工作效率低下：所有学生信息的录入、修改、统计、汇总均依靠人工操作，面对大量学生数据时，工作量大、耗时久，无法快速完成数据检索与批量处理。
2. 数据准确性差：人工录入和统计极易出现录入错误、数据遗漏、重复统计等问题，且数据核对难度大，难以保证学生信息的准确性与一致性。
3. 数据安全性低：纸质档案易损坏、丢失，电子表格无权限管控，任意人员均可修改、复制数据，存在学生隐私信息泄露、数据被恶意篡改的风险。
4. 数据共享性差：数据分散存储在不同管理人员的电脑或台账中，数据无法统一汇总、实时共享，教师、管理员、学生无法快速获取对应信息，管理协同性极差。
5. 无统计分析能力：传统模式仅能简单记录数据，无法自动完成成绩统计、班级人数汇总、信息筛选等工作，难以支撑日常管理统计需求。
综上所述，传统人工管理模式已无法适配现代化学生管理需求，开发一款专用的学生信息管理系统具备极强的必要性。

三、可行性分析
3.1 技术可行性
本次学生信息管理系统采用成熟、轻量化、易上手的开发技术，整体技术难度适中，完全符合课程设计开发要求，技术层面具备完全可行性。
开发技术选型：后端采用Python FastAPI框架，异步高性能，生态完善，适合小型系统快速开发；数据库选用SQLite轻量级关系型数据库，零配置、易部署，通过SQLAlchemy ORM实现数据库访问与操作，满足学生信息、成绩、用户数据的存储与管理需求。
系统功能简单，业务逻辑清晰，无复杂算法和高并发场景，开发过程中无技术壁垒，所有开发任务均可在现有技术储备下顺利完成，技术可行性较高。

3.2 经济可行性
本项目为软件工程课程设计实践项目，仅用于教学实践，无商业用途，整体开发成本低，经济层面完全可行。
一，本项目所使用的开发框架（FastAPI）、数据库（SQLite）、开发工具（PyCharm/VS Code）均为开源免费工具，无需支付任何软件采购、授权、服务器租赁费用，无硬件设备额外投入，仅使用学生现有电脑设备即可完成全部开发工作。
二，项目开发周期短，仅为课程设计规定周期，开发人员为课程小组学生，无人力成本支出。相较于传统人工管理模式耗费的大量人力、时间成本，本系统开发完成后可长期复用，极大节约后续学生信息管理的人力物力成本，具备良好的经济性。

3.3 操作可行性
本系统面向院校管理员、教师、学生三类用户设计，操作简洁、门槛低，适配各类使用者，操作可行性良好。
系统整体界面简洁直观，功能布局清晰，贴合日常学生管理业务流程，符合大众操作习惯。管理员可完成用户管理、学生信息批量处理、数据统计等核心操作；教师可快速完成成绩录入、查询导出；学生仅可查看个人信息与成绩，权限划分明确、操作简单。
所有操作均为可视化点击操作，无需专业计算机技能，用户无需经过复杂培训，即可快速上手使用。同时系统配备基础的错误提示、操作指引，能够有效避免误操作，适配日常教学管理使用场景，具备极强的操作实用性。

3.4 社会可行性
本系统为校园内部学生信息管理工具，开发与使用完全符合国家法律法规及校园管理规范，社会与法律层面完全可行。
第一，系统所有技术、工具均为正规开源资源，无盗版、侵权等违规问题，不存在知识产权纠纷。第二，系统仅用于校园学生信息管理，不涉及任何商业盈利、违规操作等行为，符合校园信息化建设要求。第三，系统设置严格的用户权限管控机制，区分管理员、教师、学生操作权限，严格保护学生个人隐私信息，杜绝信息泄露、滥用等问题，符合个人信息保护相关规范，无任何法律风险与社会负面影响。

四、风险分析与应对措施
4.1 技术风险
风险点：开发过程中可能出现数据库连接异常、功能逻辑漏洞、页面适配异常等问题。
应对措施：提前梳理开发流程，模块化拆分功能，逐模块开发测试；小组分工协作，遇到技术问题集中讨论解决，同时查阅官方文档、学习资料排查问题，保障系统功能正常实现。

4.2 进度风险
风险点：课程设计周期有限，可能因开发调试、文档撰写拖延导致进度滞后。
应对措施：严格按照周计划推进任务，明确组员分工，细化每日任务，定期核对开发进度，提前完成开发与文档初稿，预留充足修改调试时间。

4.3 数据风险
风险点：测试数据录入错误、数据丢失或篡改。
应对措施：开发过程中定期备份数据库数据，设置操作权限限制，录入数据后反复核对，保证数据完整、准确。

五、项目实施计划
1. 准备阶段：完成团队组队、分工、技术栈选型，复习软件工程理论知识，梳理系统业务流程，确定系统功能范围。
2. 分析阶段：完成可行性分析、需求调研，撰写可行性分析报告、软件需求规格说明书，绘制业务流程图、数据流图。
3. 设计阶段：完成系统概要设计、详细设计、数据库设计，绘制E-R图、系统架构图，编写系统设计文档。
4. 实现阶段：依据设计文档完成系统代码开发、功能实现，优化系统界面与操作逻辑。
5. 测试阶段：设计测试用例，对系统所有功能进行全面测试，修复漏洞bug，撰写软件测试报告，完成项目收尾。

六、可行性结论
综合以上技术、经济、操作、社会法律四个维度的全面分析，本次开发的学生信息管理系统功能贴合校园实际管理需求，开发技术成熟可靠、无经济成本压力、操作简单易用、无任何法律与安全风险，项目开发方案合理可行。
"""

SRS_TEXT = """
软件需求规格说明书（SRS）
项目名称：学生信息管理系统
版本：V1.0
编写日期：2026年6月1日
编写团队：曹家宁，张海亮，王嘉一杰

1. 引言
1.1 编写目的
本软件需求规格说明书旨在明确学生信息管理系统的功能需求、非功能需求、数据需求及用户交互要求，为概要设计、详细设计、编码实现和系统测试提供依据。本文档的预期读者包括项目开发人员、测试人员、项目管理者和最终用户代表。

1.2 项目范围
本系统实现对学生基本信息、课程信息、成绩信息、选课信息的全面数字化管理，面向三类用户：系统管理员、教师、学生。系统提供信息录入、修改、删除、查询、统计等核心功能，并具备用户认证与权限控制机制。

1.3 定义与缩略语
术语    解释
SRS    Software Requirements Specification，软件需求规格说明书
RBAC    基于角色的访问控制
GPA    平均学分绩点（Grade Point Average）
JWT    JSON Web Token，认证令牌
学号    学生唯一标识
工号    教师唯一标识

1.4 参考文献
《软件工程》（第X版）
课程设计任务书

2. 系统总体描述
2.1 系统目标
建立一个高效、稳定、安全的学生信息管理平台，替代传统纸质或Excel管理方式，实现：
- 数据集中存储，减少冗余，保证一致性
- 操作便捷，支持多条件模糊查询及分页
- 权限分明，不同角色只能访问授权功能
- 数据安全，密码加密存储，权限管控严格

2.2 用户角色定义
角色    描述    典型操作
系统管理员    负责系统基础数据维护和用户管理    添加/修改/删除学生、教师、课程；管理用户；查看统计数据
教师    承担教学任务的教师    录入所授课程成绩；查看所授课程学生名单；管理课程信息
学生    在校学生    查询个人信息；查看成绩与GPA；选课/退课

2.3 运行环境
- 客户端：现代浏览器（Chrome、Edge、Firefox），分辨率≥1366×768
- 服务器：Python 3.10+，FastAPI + Uvicorn ASGI服务器
- 数据库：SQLite（通过SQLAlchemy ORM访问）
- 网络：校内局域网或本地运行

3. 功能需求
3.1 功能结构图（文字描述）
系统划分为以下六大功能模块：
1. 用户认证与权限管理模块：登录、登出、用户注册、权限校验
2. 学生信息管理模块：学生增删改查、多条件模糊搜索、分页
3. 课程管理模块：课程增删改查、教师任课分配、课程筛选
4. 选课管理模块：学生选课、退课、容量检测、防重复选课
5. 成绩管理模块：成绩录入、修改、查询、GPA自动计算
6. 管理员模块：系统统计仪表盘、用户管理、数据导入

3.2 详细功能需求
3.2.1 用户认证与权限管理
编号    功能    描述
UC-01   登录    用户输入用户名和密码，系统验证后返回JWT令牌
UC-02   登出    清除会话Cookie，跳转至登录页
UC-03   用户注册  管理员创建新用户（含角色及角色特定信息）
UC-04   权限控制  基于RBAC，不同角色只能访问授权页面和API

3.2.2 学生信息管理
编号    功能    描述
SM-01   查询学生  按姓名、学号、院系、专业、入学年份等条件模糊查询，支持分页
SM-02   添加学生  创建学生用户账号及学生扩展信息
SM-03   修改学生  修改学生基本信息
SM-04   删除学生  软删除（设置is_active=False），保留历史数据
SM-05   批量导入  通过API上传文件批量导入学生

3.2.3 课程管理
编号    功能    描述
CM-01   查询课程  按课程代码/名称搜索，按学期、教师筛选
CM-02   添加课程  管理员或教师创建新课程
CM-03   修改课程  课程编辑（教师仅可编辑自己授课的课程）
CM-04   删除课程  软删除课程（设置is_active=False）

3.2.4 选课管理
编号    功能    描述
EL-01   选课      学生选择课程（校验：课程存在、未重复选课、容量未满）
EL-02   退课      学生退选已选课程（设置status='dropped'）
EL-03   选课查询  按角色过滤选课列表

3.2.5 成绩管理
编号    功能    描述
GR-01   成绩录入  教师录入百分制分数，系统自动计算等级和绩点
GR-02   成绩修改  教师修改已录入成绩
GR-03   成绩查询  学生查本人成绩，教师查授课成绩，管理员查全部
GR-04   GPA计算   系统自动计算累积GPA并展示成绩单

4. 非功能需求
类别    详细要求
性能    平均页面加载时间 ≤ 2秒；单次查询响应时间 ≤ 1秒
可靠性    系统稳定运行；数据库数据持久化存储
安全性    密码使用BCrypt加密存储；输入校验防注入；JWT令牌认证
可维护性    分层架构，模块化设计，代码注释清晰
可扩展性    预留API接口便于后续增加功能模块
易用性    界面简洁，Bootstrap响应式布局，操作符合常规习惯
"""


def generate_combined_doc():
    """生成中期作业汇总文档"""
    doc = Document()
    set_default_font(doc)

    # ===== 封面 =====
    add_cover_page(doc,
        title="学生信息管理系统",
        subtitle="中期作业——软件工程课程设计",
        authors=["曹家宁  张海亮  王嘉一杰"],
        date_str="2026年6月")

    # ===== 目录占位 =====
    add_heading_with_style(doc, "目  录", 1)
    add_normal(doc, "（生成后请在 Word 中插入自动目录：引用 → 目录 → 自动目录）")
    add_normal(doc, "")
    add_normal(doc, "本文档包含以下三个部分：")
    add_normal(doc, "  第一部分：可行性分析报告")
    add_normal(doc, "  第二部分：软件需求规格说明书（SRS）")
    add_normal(doc, "  第三部分：概要设计说明书（SDD）")
    doc.add_page_break()

    # ===== 第一部分：可行性分析报告 =====
    add_heading_with_style(doc, "第一部分：可行性分析报告", 1)
    doc.add_page_break()

    sections = FEASIBILITY_TEXT.strip().split('\n')
    for line in sections:
        line = line.strip()
        if not line:
            continue
        # 判断标题层级
        if line.startswith('一、') or line.startswith('二、') or line.startswith('三、') or \
           line.startswith('四、') or line.startswith('五、') or line.startswith('六、'):
            add_heading_with_style(doc, line, 1)
        elif line.startswith(('1.', '2.', '3.', '4.', '5.', '6.')) and '.' in line[:3]:
            add_heading_with_style(doc, line, 2)
        elif line.startswith(('3.1', '3.2', '3.3', '3.4', '4.1', '4.2', '4.3')):
            add_heading_with_style(doc, line, 2)
        else:
            add_normal(doc, line, indent=len(line) > 40)

    doc.add_page_break()

    # ===== 第二部分：SRS =====
    add_heading_with_style(doc, "第二部分：软件需求规格说明书（SRS）", 1)
    doc.add_page_break()

    srs_lines = SRS_TEXT.strip().split('\n')
    for line in srs_lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('软件需求规格说明书') or line.startswith('项目名称') or \
           line.startswith('版本') or line.startswith('编写日期') or line.startswith('编写团队'):
            add_normal(doc, line, bold=('软件需求规格说明书' in line))
        elif line.startswith(('1.', '2.', '3.', '4.', '5.', '6.')) and len(line) < 6:
            add_heading_with_style(doc, line, 1)
        elif line.startswith(('1.1', '1.2', '1.3', '1.4', '2.1', '2.2', '2.3', '3.1', '3.2')):
            add_heading_with_style(doc, line, 2)
        elif line.startswith(('3.2.1', '3.2.2', '3.2.3', '3.2.4', '3.2.5')):
            add_heading_with_style(doc, line, 3)
        else:
            add_normal(doc, line, indent=len(line) > 40)

    doc.add_page_break()

    # ===== 第三部分：概要设计 =====
    add_heading_with_style(doc, "第三部分：概要设计说明书", 1)
    add_normal(doc, "（注：完整的概要设计说明书请参见单独生成的《学生信息管理系统_概要设计说明书.docx》文件。）")
    add_normal(doc, "")

    # 从已生成的设计文档中提取核心章节
    add_heading_with_style(doc, "概要设计摘要", 2)

    add_normal(doc, "系统采用B/S架构，基于Python FastAPI + SQLite + Jinja2 + Bootstrap 5技术栈，采用严格分层单体架构，分为表示层（Web Routes + API Routes）、服务层（AuthService / StudentService / CourseService / EnrollmentService / GradeService / AdminService）、数据访问层（SQLAlchemy ORM）和数据库层（SQLite）。", indent=True)

    add_normal(doc, "系统划分为六大功能模块：用户认证与权限管理、学生信息管理、课程管理、选课管理、成绩管理、管理员模块。数据库采用6张核心表：users（用户）、students（学生）、teachers（教师）、courses（课程）、enrollments（选课）、grades（成绩），支持完整的业务数据流转。", indent=True)

    add_normal(doc, "系统提供22个RESTful API端点和18个Web页面路由，通过JWT无状态认证和基于角色的访问控制（RBAC）保障系统安全。代码实现共6个Service层模块、6个Router模块、6个Web路由模块，配备31个自动化测试用例。", indent=True)

    add_normal(doc, "")
    add_normal(doc, "详细设计请参阅独立文件：《学生信息管理系统_概要设计说明书.docx》")

    # 保存
    doc.save(os.path.join(OUTPUT_DIR, "学生信息管理系统_中期作业汇总.docx"))
    print("已生成: 学生信息管理系统_中期作业汇总.docx")


# ============================================================
# 执行
# ============================================================

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    generate_design_doc()
    generate_combined_doc()
    print(f"\n文档已生成到 {os.path.abspath(OUTPUT_DIR)}/ 目录")
