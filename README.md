# AutoBili

一个基于 Flask 的 B 站自动点赞工具，支持多账号管理和手动 Cookie 导入。

## 功能特点

- 多账号管理：支持添加和删除多个B站账号
- Cookie 管理：通过手动导入 Cookie 的方式添加账号
- 批量点赞：支持选择多个账号同时为视频点赞
- 任务日志：记录所有点赞任务的执行状态
- 简洁界面：使用 Tailwind CSS 构建的现代化界面

## 安装和使用

### 从源码运行

1. 克隆仓库：
```bash
git clone https://github.com/cheekyshibe/AutoBili.git
cd AutoBili
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 运行应用：
```bash
python app.py
```

4. 在浏览器中访问 http://localhost:5000

## 使用说明

### 添加账号

1. 在B站网页端登录你的账号
2. 按 F12 打开开发者工具
3. 切换到 Network 标签页
4. 刷新页面
5. 点击任意请求
6. 在 Headers 中找到 Cookie
7. 复制完整的 Cookie 值
8. 在程序中点击"添加账号"，填入昵称和复制的 Cookie

### 执行点赞任务

1. 在账号列表中选择要使用的账号
2. 在"点赞任务"区域输入视频的 BV 号
3. 点击"开始点赞任务"
4. 在日志区域查看任务执行状态

## 注意事项

- Cookie 信息属于敏感数据，请勿分享给他人
- 过于频繁的操作可能会触发B站的风控机制
- 建议适度使用，避免账号被封禁

## 技术栈

- 后端：Python Flask
- 数据库：SQLite + SQLAlchemy
- 前端：HTML + JavaScript + Tailwind CSS
- API：bilibili-api-python

## 许可证

MIT License
