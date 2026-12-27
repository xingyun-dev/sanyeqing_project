import os
from PIL import Image
from flask_jwt_extended import create_access_token, JWTManager

from pytorch_model.image_classifier import get_imgGeneral
from pytorch_model.AipImageClassify import get_prediction
from flask import Flask, jsonify, request, render_template, send_from_directory
from flask_cors import CORS
from common1.database import init_db
from common1.utility import compress_image
from config import (SECRET_KEY, JWT_SECRET_KEY, SQLALCHEMY_DATABASE_URI, CORS_ORIGINS,
                    MAX_CONTENT_LENGTH, allowed_image, safe_name)

app = Flask(__name__, static_url_path="/", static_folder="static", template_folder="templates")
CORS(app, origins=CORS_ORIGINS)  # 跨域来源由环境变量 CORS_ORIGINS 配置
app.config['SECRET_KEY'] = SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH  # 限制上传大小 16MB
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
UPLOAD_FOLDER = './static/sanyeqing_uploads/'  # 替换为实际路径
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Set the secret key for JWTs
# app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
# jwt = JWTManager(app)
# 实例化db对象
init_db(app)


# 定义404错误页面
@app.errorhandler(404)
def page_not_found(e):
    return render_template('/error/error-404.html')


# 定义500错误页面
@app.errorhandler(500)
def serve_error(e):
    return render_template('/error/error-500.html')


'''图像分类'''


def _get_upload_image():
    """取出上传的图片文件并校验扩展名，不合法返回 (None, 错误响应)。"""
    f = request.files.get('file')
    if f is None or not allowed_image(f.filename):
        return None, ("unsupported file type", 400)
    return f, None


@app.route("/file", methods=['POST'])
def upfile():
    params_file, err = _get_upload_image()
    if err:
        return err
    cont = params_file.read()  # 直接在内存中读取，不落盘
    type = int(request.form['type'])  # 获取表单数据type
    response = get_imgGeneral(type, cont)  # 返回识别结果
    return response


@app.route("/predict", methods=["POST"])
def predict():
    image, err = _get_upload_image()
    if err:
        return err
    img_bytes = image.read()
    info = get_prediction(image_bytes=img_bytes)
    return jsonify(info)


# 保存图片
@app.route("/save", methods=["GET", "POST"])
def saveImage():
    file, err = _get_upload_image()
    if err:
        return err
    # 文件名同时是图库的展示键（省份-时间-昵称），故保留语义名，但剔除路径成分，防止目录穿越
    filename = safe_name(request.form['filename'])
    if not filename.lower().endswith('.png'):  # 确保文件名以.png结尾
        filename += '.png'
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)  # 拼接文件路径
    image = Image.open(file)
    image.save(path, format='png')
    compress_image(path, path, 300)
    return "File has been saved successfully!", 200  # 返回成功信息


@app.route('/', methods=['GET', 'POST'])
def login():
    # get直接读取填写的数据
    if request.method == 'GET':
        return render_template('login.html')


@app.route('/qita', methods=['GET', 'POST'])
def qita():
    return render_template('qita.html')


@app.route('/history')
def history():
    return render_template('history.html')

#
# @app.route('/login_wx', methods=['POST'])
# def login_wx():
#     users = Users()
#     username = request.json.get('username', None)
#     password = request.json.get('password', None)
#
#     password = hashlib.md5(password.encode()).hexdigest()
#     result = users.find_by_username(username)
#
#     if len(result) == 1 and result[0].password == password:
#         access_token = create_access_token(identity=username)
#         return jsonify(access_token=access_token), 200
#
#     else:
#         return jsonify({"msg": "login-fail"}), 401


# 定义全局拦截器,实现自动登录
@app.before_request
def before():
    url = request.url
    pass_list = ['/login', '/user', '/logout']
    if url in pass_list or url.endswith('.js') or url.endswith('.css1') or url.endswith('.jpg'):
        pass

    if session.get('islogin') is None:
        username = request.cookies.get('username')
        password = request.cookies.get('password')
        if username is not None and password is not None:
            users = Users()
            result = users.find_by_username(username)
            if len(result) == 1 and result[0].password == password:
                session['islogin'] = 'true'
                session['userid'] = result[0].userid
                session['username'] = result[0].username
                session['nickname'] = result[0].nickname
                session['role'] = result[0].role
                session['avatar'] = result[0].avatar


@app.context_processor
def inject_tools_type():
    type = {
        '/person': '个人中心',
        '/photo': '我的图片',
        '/home': '我的首页'
    }
    return dict(article_type=type)


@app.template_filter('first_part')
def first_part_filter(s):
    return s.split('-')[0]


@app.template_filter('last_part')
def last_part_filter(s):
    return s.split('-')[-1]


@app.template_filter('format_date')
def format_date_filter(d, fmt):
    return d.strftime(fmt)


# 定义自定义过滤器
def my_truncate(s, length, end='...'):
    count = 0
    new_s = ''
    if len(s) <= length:
        return s
    for c in s:
        new_s += c  # 每循环一次,将一个字符添加到new_s字符串后面
        if ord(c) <= 128:  # 如果字符的ASCII码小于128,则是英文字符
            count += 1  # 英文字符占一个字符的长度
        else:
            count += 2  # 非英文字符占两个字符的长度
        if count > length:
            break
    return new_s + end


# 注册自定义过滤器
app.jinja_env.filters.update(truncate=my_truncate)


@app.route('/api/images')
def get_images():
    image_folder = os.path.join(app.root_path, 'static/sanyeqing_uploads')
    images = os.listdir(image_folder)
    return jsonify(images)


@app.route("/api/images_my")
def get_images_my():
    userid = request.args.get('userid')  # 从查询参数中获取 userid
    if userid is None:
        return jsonify({"error": "Missing userid parameter"}), 400  # 如果没有 userid，返回错误
    images = Photos().user_query_photos(user_id=userid)  # 查询所有图片
    image_data = [{"photos_name": image.photos_name, "photos_type": image.photos_type} for image in images]
    return jsonify(image_data)


@app.route('/api/images/<filename>')
def get_image(filename):
    image_folder = os.path.join(app.root_path, 'static/sanyeqing_uploads')
    return send_from_directory(image_folder, filename)


@app.route('/api/avatar/<avatar>')
def get_avatar(avatar):
    image_folder = os.path.join(app.root_path, 'static/chat_room/images')
    return send_from_directory(image_folder, avatar)


if __name__ == '__main__':
    from control.user import *

    app.register_blueprint(user)
    from control.home import *

    app.register_blueprint(home)
    from control.person import *

    app.register_blueprint(person)
    from control.photo import *

    app.register_blueprint(photo)
    from control.imageclassify import *

    app.register_blueprint(classify)
    app.run(host='0.0.0.0', port=8000, debug=True)
