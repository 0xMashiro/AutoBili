from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class BiliAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(100))
    sessdata = db.Column(db.String(100))
    bili_jct = db.Column(db.String(100))
    buvid3 = db.Column(db.String(100))
    dedeuserid = db.Column(db.String(100))
    ac_time_value = db.Column(db.String(100))
    last_refresh = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class TaskLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('bili_account.id'))
    dedeuserid = db.Column(db.String(20))
    bvid = db.Column(db.String(20))
    action = db.Column(db.String(50))
    status = db.Column(db.String(20))
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
