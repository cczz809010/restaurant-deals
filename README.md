# 餐厅折扣信息网站

一个美观、功能完善的餐厅折扣信息展示平台，支持餐厅信息管理、筛选、搜索等功能。

## 功能特点

- 🍽️ 餐厅列表展示，支持菜系筛选和搜索
- ⭐ 推荐餐厅功能
- 🏆 荣誉等级系统（米其林星级等）
- 👶 孩童政策展示
- 👔 服饰要求展示
- 📊 完整的后台管理系统
- 🖼️ 支持图片URL和本地上传
- 📱 响应式设计，支持移动端

## 技术栈

- **后端**: Flask (Python)
- **数据库**: SQLite
- **前端**: HTML + CSS + JavaScript
- **部署**: 支持多种云平台部署

## 快速开始

### 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python3 app.py
```

访问地址：
- 前台: http://localhost:5052
- 后台: http://localhost:5052/admin
- 管理员账号: admin / admin123

## 项目结构

```
restaurant-deals/
├── app.py              # Flask主应用
├── restaurants.db       # SQLite数据库
├── requirements.txt     # Python依赖
├── templates/          # HTML模板
│   ├── index.html      # 首页
│   ├── detail.html     # 详情页
│   └── admin/         # 后台管理页面
│       ├── index.html
│       ├── login.html
│       └── form.html
├── static/            # 静态文件
│   ├── css/          # 样式文件
│   └── uploads/      # 上传的图片
└── README.md          # 项目说明
```

## 功能特性

### 餐厅信息
- 餐厅名称、菜系
- 折扣信息
- 地址、营业时间、联系电话
- 荣誉等级（米其林星级等）
- 孩童政策
- 服饰要求
- 餐厅图片（支持URL和本地上传）

### 筛选功能
- 按菜系筛选（中餐、粤菜、川菜、日料等）
- 搜索餐厅名称或地址
- 按推荐、荣誉、最新排序

### 后台管理
- 登录验证
- 餐厅CRUD操作
- 图片上传
- 推荐餐厅设置

## 部署

### 使用 Vercel

[查看 Vercel 部署指南](.render.yaml)

### 使用 Render

[查看 Render 部署指南](.render.yaml)

### 使用 CloudBase

[查看 CloudBase 部署指南](.render.yaml)

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
