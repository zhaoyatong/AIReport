# AIReport 智报管家

AIReport（智报管家）是一个基于人工智能的汇报材料自动生成系统。该系统可以通过自然语言输入和相关项目资料，自动生成各种类型的汇报材料，并支持实时编辑和优化。

## 功能特点

- 🤖 AI 自动生成：利用先进的人工智能技术，自动分析项目数据并生成高质量的汇报材料
- 📊 多维度数据分析：整合项目背景、角色职责、成果产出、经验总结等多个维度的信息
- 🎨 灵活格式支持：支持多种报告类型和写作风格的选择与定制
- 💾 数据持久化：使用 SQLite 数据库存储项目信息和生成的报告
- 🔒 用户认证：内置 JWT 用户认证机制，保障数据安全
- 🌐 响应式界面：现代化的前端界面设计，适配不同设备屏幕尺寸

## 技术架构

### 后端技术栈

- Python 3.13+
- FastAPI - 高性能 Web 框架
- SQLite - 轻量级关系型数据库
- Pydantic - 数据校验和设置管理
- Uvicorn - ASGI 服务器

### AI 组件

- Deepseek GPT - 核心 AI 大模型
- [Pydantic-AI](https://github.com/pydantic/pydantic-ai) - AI 应用开发框架

### 前端技术栈

- HTML5 + CSS3 + JavaScript
- Bootstrap 5 - 响应式前端框架
- Chart.js - 数据可视化图表库

## 安装与部署

### 环境要求

- Python 3.13 或更高版本
- uv 套件包管理工具
- Deepseek API 密钥（用于 AI 功能）

### 安装步骤

1. 克隆项目代码：
```bash
git clone <repository-url>
cd AIReport
```

2. 安装依赖包：
```bash
uv sync
```

3. 配置环境变量：
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

### 运行项目

```bash
python main.py
```

运行后系统将自动打开浏览器访问 http://127.0.0.1:5462

默认登录账户：
- 用户名：admin
- 密码：asdasd

## 使用指南

### 1. 项目管理

- 添加项目信息：包括项目名称、状态、时间范围、担任角色、背景需求、成果产出、经验总结等
- 编辑项目：随时更新项目相关信息
- 删除项目：移除不需要的项目记录

### 2. 报告生成

- 选择报告类型：如工作总结、项目汇报、年度总结等
- 设置时间范围：指定需要汇总的项目时间段
- 选择重点项目：标记需要重点突出的项目
- 选择写作风格：如专业正式、简洁明了、生动形象等
- AI 自动生成：系统自动分析相关项目数据并生成报告大纲
- 内容优化：可对生成的内容进行进一步优化调整
- 导出报告：支持导出为 Word 文档格式

### 3. 系统特性

- 实时预览：所见即所得的编辑体验
- 智能推荐：根据项目内容自动推荐报告结构
- 一键导出：快速将报告导出为标准文档格式

## 目录结构

```
AIReport/
├── agent/              # AI代理模块
│   ├── assistant.py      # AI助手
│   ├── data_processor.py # 数据处理器
│   ├── data_rater.py     # 数据评分器
│   ├── outline_producer.py # 报告大纲生成器
│   ├── report_producer.py # 报告生成器
│   ├── text_optimizer.py  # 文本优化器
│   └── workflow.py       # 工作流程编排
├── api/               # RESTful API接口
├── schemas/           # 数据模型定义
├── static/            # 静态资源文件
├── utils/             # 工具类模块
├── main.py            # 程序入口文件
├── middleware.py      # 中间件
└── database.db        # SQLite数据库文件
```

## 开发说明

### 数据库设计

系统采用 SQLite 数据库存储数据，主要包含以下表：

- `user`: 用户信息表
- `project`: 项目信息表
- `action`: 行动记录表
- `report`: 报告信息表
- `report_type`: 报告类型表
- `report_style`: 报告风格表
- `report_key_project`: 报告与重点项目的关联表

### AI Agent模块

系统核心功能由多个 AI Agent模块协同完成：

1. `data_processor`: 数据处理Agent，负责清洗和整理原始项目数据
2. `data_rater`: 数据评分Agent，评估各项目的重要性和相关性
3. `outline_producer`: 大纲生成Agent，根据报告类型和风格生成报告大纲
4. `report_producer`: 报告生成Agent，综合各类信息生成完整报告
5. `text_optimizer`: 文本优化Agent，对生成内容进行润色和优化

## 许可证

本项目仅供学习交流使用。

## 联系方式

如有问题或建议，请联系项目维护者。