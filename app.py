from flask import Flask, request, jsonify, render_template
from models import db, BiliAccount, TaskLog
import asyncio
from bilibili_api import Credential, video
import json
from datetime import datetime
import time
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bilibili.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

def parse_cookies_string(cookies_str):
    """从Cookies字符串中解析所需参数"""
    try:
        # 尝试解析为JSON格式
        try:
            cookies_data = json.loads(cookies_str)
            if isinstance(cookies_data, list):
                cookies_dict = {item['name']: item['value'] for item in cookies_data if 'name' in item and 'value' in item}
            else:
                cookies_dict = cookies_data
        except json.JSONDecodeError:
            # 如果不是JSON，尝试解析cookie字符串
            cookies_dict = {}
            pairs = cookies_str.split(';')
            for pair in pairs:
                pair = pair.strip()
                if '=' in pair:
                    name, value = pair.split('=', 1)
                    cookies_dict[name.strip()] = value.strip()

        # 提取所需的值
        required_fields = ['SESSDATA', 'bili_jct', 'buvid3', 'DedeUserID']
        missing_fields = [field for field in required_fields if field not in cookies_dict]

        if missing_fields:
            raise ValueError(f"缺少必要的Cookie字段: {', '.join(missing_fields)}")

        return {
            'sessdata': cookies_dict.get('SESSDATA', ''),
            'bili_jct': cookies_dict.get('bili_jct', ''),
            'buvid3': cookies_dict.get('buvid3', ''),
            'dedeuserid': cookies_dict.get('DedeUserID', ''),
            'ac_time_value': cookies_dict.get('ac_time_value', '')
        }
    except Exception as e:
        raise ValueError(f"Cookie解析失败: {str(e)}")


def create_credential(account):
    return Credential(
        sessdata=account.sessdata,
        bili_jct=account.bili_jct,
        buvid3=account.buvid3,
        dedeuserid=account.dedeuserid,
        ac_time_value=account.ac_time_value
    )


def error_response(message):
    return jsonify({'status': 'error', 'message': message})


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/accounts', methods=['GET'])
def get_accounts():
    accounts = BiliAccount.query.all()
    return jsonify([{
        'id': acc.id,
        'nickname': acc.nickname,
        'dedeuserid': acc.dedeuserid,
        'is_active': acc.is_active
    } for acc in accounts])


@app.route('/api/accounts', methods=['POST'])
def add_account():
    try:
        nickname = request.form.get('nickname')
        cookies_str = request.form.get('cookies', '')
        
        if not nickname:
            return error_response('请提供账号昵称（仅在本软件中用于标识）')
        
        if not cookies_str:
            return error_response('请提供Cookies信息')
            
        cookies = parse_cookies_string(cookies_str)
        
        account = BiliAccount(
            nickname=nickname,
            sessdata=cookies['sessdata'],
            bili_jct=cookies['bili_jct'],
            buvid3=cookies['buvid3'],
            dedeuserid=cookies['dedeuserid'],
            ac_time_value=cookies['ac_time_value']
        )
        db.session.add(account)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        return error_response(str(e))


@app.route('/api/accounts/<int:account_id>', methods=['DELETE'])
def delete_account(account_id):
    try:
        account = BiliAccount.query.get_or_404(account_id)
        db.session.delete(account)
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        return error_response(str(e))


async def like_video(credential, bvid):
    try:
        v = video.Video(bvid=bvid, credential=credential)
        if await v.has_liked():
            return True, '视频已点赞，跳过。'
        await v.like(True)
        return True, '点赞成功~'
    except Exception as e:
        return False, str(e)


@app.route('/api/like', methods=['POST'])
def like_videos():
    data = request.json
    account_ids = data.get('account_ids', [])
    bvid = data.get('bvid', '')
    
    if not bvid or not account_ids:
        return error_response('参数错误')
    
    for account_id in account_ids:
        account = BiliAccount.query.get(account_id)
        uid = account.dedeuserid
        if not account:
            continue
            
        credential = create_credential(account)
        
        success, message = asyncio.run(like_video(credential, bvid))
        
        log = TaskLog(
            account_id=account_id,
            dedeuserid=uid,
            bvid=bvid,
            action='like',
            status='success' if success else 'failed',
            message=message
        )
        db.session.add(log)
        
        time.sleep(2)
    db.session.commit()
    return jsonify({'status': 'success'})


@app.route('/api/logs')
def get_logs():
    try:
        logs = TaskLog.query.order_by(TaskLog.created_at.desc()).limit(100).all()
        return jsonify([{
            'id': log.id,
            'account_id': log.account_id,
            'dedeuserid': log.dedeuserid,
            'bvid': log.bvid,
            'action': log.action,
            'status': log.status,
            'message': log.message,
            'created_at': log.created_at.strftime('%Y-%m-%d %H:%M:%S')
        } for log in logs])
    except Exception as e:
        return error_response(str(e))


if __name__ == '__main__':
    import webbrowser
    import threading
    import time
    
    def open_browser():
        time.sleep(1.5)  # 等待服务器启动
        webbrowser.open('http://localhost:5000')
    
    # 启动浏览器
    threading.Thread(target=open_browser, daemon=True).start()
    
    # 启动Flask应用
    app.run(debug=False, port=5000)
