#!/usr/bin/env python3
"""
餐厅折扣信息网站
"""

import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.utils import secure_filename
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # 生产环境请修改
DATABASE = 'restaurants.db'

# 配置文件上传
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 菜系列表
CUISINE_TYPES = [
    '全部', '中餐', '粤菜', '川菜', '日料', '韩料', '西餐', '意大利菜',
    '火锅', '烧烤', '快餐', '茶饮', '甜品', '自助餐', '东南亚菜', '其他'
]

# 荣誉等级
AWARD_TYPES = [
    '未评定', '入选餐厅', '米其林一星', '米其林二星', '米其林三星'
]


def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库"""
    conn = get_db()
    cursor = conn.cursor()

    # 创建餐厅表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cuisine TEXT NOT NULL,
            discount TEXT,
            address TEXT,
            hours TEXT,
            phone TEXT,
            award TEXT DEFAULT '未评定',
            child_policy TEXT,
            dress_code TEXT,
            image_url TEXT,
            is_featured INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

    print("✅ 数据库初始化完成")


# 登录装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def upload_file(file):
    """处理文件上传"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 添加时间戳避免文件名冲突
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return f"/static/uploads/{filename}"
    return None


@app.route('/')
def index():
    """首页 - 餐厅列表"""
    cuisine_filter = request.args.get('cuisine', '全部')
    search = request.args.get('search', '')
    sort_by = request.args.get('sort', 'featured')

    conn = get_db()
    cursor = conn.cursor()

    # 构建查询
    query = 'SELECT * FROM restaurants WHERE 1=1'
    params = []

    # 菜系筛选
    if cuisine_filter != '全部':
        query += ' AND cuisine = ?'
        params.append(cuisine_filter)

    # 搜索
    if search:
        query += ' AND (name LIKE ? OR address LIKE ? OR cuisine LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])

    # 排序
    if sort_by == 'featured':
        query += ' AND is_featured = 1 ORDER BY is_featured DESC, created_at DESC'
    elif sort_by == 'rating':
        query += " ORDER BY CASE award WHEN '米其林三星' THEN 4 WHEN '米其林二星' THEN 3 WHEN '米其林一星' THEN 2 WHEN '入选餐厅' THEN 1 ELSE 0 END DESC"
    else:
        query += ' ORDER BY created_at DESC'

    cursor.execute(query, params)
    restaurants = cursor.fetchall()

    conn.close()

    return render_template('index.html',
                         restaurants=restaurants,
                         cuisine_types=CUISINE_TYPES,
                         current_cuisine=cuisine_filter,
                         current_search=search,
                         current_sort=sort_by)


@app.route('/restaurant/<int:id>')
def restaurant_detail(id):
    """餐厅详情页"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM restaurants WHERE id = ?', (id,))
    restaurant = cursor.fetchone()
    conn.close()

    if not restaurant:
        return redirect(url_for('index'))

    return render_template('detail.html', restaurant=restaurant)


# ============ 后台管理 ============

@app.route('/admin')
@login_required
def admin():
    """后台管理首页"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM restaurants ORDER BY created_at DESC')
    restaurants = cursor.fetchall()
    conn.close()

    return render_template('admin/index.html', restaurants=restaurants)


@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    """管理员登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 简单验证（生产环境应该使用更安全的方式）
        if username == 'admin' and password == 'admin123':
            session['logged_in'] = True
            return redirect(url_for('admin'))

        return render_template('admin/login.html', error='用户名或密码错误')

    return render_template('admin/login.html')


@app.route('/admin/logout')
def logout():
    """管理员退出"""
    session.pop('logged_in', None)
    return redirect(url_for('index'))


@app.route('/admin/restaurant/new', methods=['GET', 'POST'])
@login_required
def restaurant_new():
    """添加餐厅"""
    if request.method == 'POST':
        data = request.form
        file = request.files.get('image_file')

        # 处理文件上传
        image_url = data.get('image_url')
        if file and file.filename:
            uploaded_path = upload_file(file)
            if uploaded_path:
                image_url = uploaded_path

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO restaurants (name, cuisine, discount, address, hours, phone, award, child_policy, dress_code, image_url, is_featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name'),
            data.get('cuisine'),
            data.get('discount'),
            data.get('address'),
            data.get('hours'),
            data.get('phone'),
            data.get('award', '未评定'),
            data.get('child_policy'),
            data.get('dress_code'),
            image_url,
            1 if data.get('is_featured') else 0
        ))

        conn.commit()
        conn.close()

        return redirect(url_for('admin'))

    return render_template('admin/form.html', cuisine_types=CUISINE_TYPES)


@app.route('/admin/restaurant/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def restaurant_edit(id):
    """编辑餐厅"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM restaurants WHERE id = ?', (id,))
    restaurant = cursor.fetchone()

    if request.method == 'POST':
        data = request.form
        file = request.files.get('image_file')

        # 处理文件上传
        image_url = data.get('image_url')
        if file and file.filename:
            uploaded_path = upload_file(file)
            if uploaded_path:
                image_url = uploaded_path
        elif not image_url:
            # 保持原有图片
            image_url = restaurant['image_url']

        cursor.execute('''
            UPDATE restaurants SET
                name = ?, cuisine = ?, discount = ?, address = ?, hours = ?,
                phone = ?, award = ?, child_policy = ?, dress_code = ?, image_url = ?, is_featured = ?, updated_at = ?
            WHERE id = ?
        ''', (
            data.get('name'),
            data.get('cuisine'),
            data.get('discount'),
            data.get('address'),
            data.get('hours'),
            data.get('phone'),
            data.get('award', '未评定'),
            data.get('child_policy'),
            data.get('dress_code'),
            image_url,
            1 if data.get('is_featured') else 0,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for('admin'))

    conn.close()
    return render_template('admin/form.html', restaurant=restaurant, cuisine_types=CUISINE_TYPES)


@app.route('/admin/restaurant/<int:id>/delete', methods=['POST'])
@login_required
def restaurant_delete(id):
    """删除餐厅"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM restaurants WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})


@app.route('/admin/restaurant/<int:id>/toggle_featured', methods=['POST'])
@login_required
def toggle_featured(id):
    """切换推荐状态"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE restaurants SET is_featured = NOT is_featured WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True})


# ============ API接口 ============

@app.route('/api/restaurants')
def api_restaurants():
    """获取餐厅列表API"""
    cuisine_filter = request.args.get('cuisine', '')
    search = request.args.get('search', '')

    conn = get_db()
    cursor = conn.cursor()

    query = 'SELECT * FROM restaurants WHERE 1=1'
    params = []

    if cuisine_filter and cuisine_filter != '全部':
        query += ' AND cuisine = ?'
        params.append(cuisine_filter)

    if search:
        query += ' AND name LIKE ?'
        params.append(f'%{search}%')

    query += ' ORDER BY created_at DESC'

    cursor.execute(query, params)
    restaurants = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify(restaurants)


@app.route('/api/restaurant/<int:id>')
def api_restaurant_detail(id):
    """获取餐厅详情API"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM restaurants WHERE id = ?', (id,))
    restaurant = cursor.fetchone()
    conn.close()

    if restaurant:
        return jsonify(dict(restaurant))
    return jsonify({'error': 'Restaurant not found'}), 404


if __name__ == '__main__':
    # 初始化数据库
    init_db()

    print("\n" + "=" * 60)
    print("  🍽️  餐厅折扣信息网站")
    print("=" * 60)
    print("  前台: http://localhost:5050")
    print("  后台: http://localhost:5050/admin")
    print("  管理员账号: admin / admin123")
    print("=" * 60 + "\n")

    app.run(host='0.0.0.0', port=5051, debug=True)
