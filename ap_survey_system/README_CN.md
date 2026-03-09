# AP 多中心营养调查在线系统

这是一个可部署的 Flask 版在线调查系统，已包含：
- 在线填写页面
- 提交后保存到 SQLite
- 同步追加到 CSV
- 简单统计页 `/admin/stats`
- 导出页 `/admin/export`

## 本地运行
1. 安装 Python 3.11+
2. 在项目目录执行：
   pip install -r requirements.txt
3. 运行：
   python app.py
4. 浏览器打开：
   http://127.0.0.1:5000

## 部署到 Render
1. 把整个文件夹上传到 GitHub 仓库
2. 在 Render 新建 Web Service，连接该仓库
3. Render 会读取 `render.yaml`
4. 部署成功后得到公网链接

## 主要页面
- 表单首页：`/`
- 统计页面：`/admin/stats`
- 导出 CSV：`/admin/export`

## 注意
- 当前管理页未加账号密码，正式上线前建议增加访问控制
- 数据文件位于 `data/`
