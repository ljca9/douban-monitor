# Douban Monitor

一个基于 **Playwright + GitHub Actions + Gist + SMTP** 的豆瓣广播监控工具。

当指定用户发布新的广播时，程序会自动检测，并通过邮件发送提醒。

---

# 功能

* 支持监控多个豆瓣用户
* 使用 Playwright 自动登录，无需重复扫码
* 使用 Cookie 保持登录状态
* 使用最新广播 SID 判断是否有更新
* 使用 SMTP 自动发送邮件通知
* 使用 GitHub Actions 定时运行，无需本地电脑一直开机
* 使用 GitHub Gist 保存状态，不污染 Git 提交历史
* 支持本地运行和 GitHub Actions 共用同一套代码

---

# 项目结构

```text
douban-monitor/
│
├── cookies/
│   └── douban.json
│
├── config.json
├── state.json
│
├── login.py
├── parser.py
├── notifier.py
├── storage.py
├── monitor.py
│
├── requirements.txt
├── .gitignore
│
└── .github/
    └── workflows/
        └── monitor.yml
```

---

# 工作流程

```text
GitHub Actions
        │
        ▼
启动 monitor.py
        │
        ▼
读取 Gist 中保存的 state.json
        │
        ▼
访问豆瓣广播页面
        │
        ▼
获取最新广播 SID
        │
        ▼
与历史 SID 比较
        │
        ├──────────────┐
        │              │
        ▼              ▼
   没有更新        检测到新广播
        │              │
        │              ▼
        │         发送邮件通知
        │              │
        └──────► 更新 Gist
```

---

# 环境要求

* Python 3.12+
* Playwright
* Chromium
* GitHub Actions（可选）
* GitHub Gist（推荐）
* SMTP 邮箱（163、QQ、Outlook、Gmail 等）

---

# 安装

克隆项目：

```bash
git clone https://github.com/你的用户名/douban-monitor.git
cd douban-monitor
```

安装依赖：

```bash
pip install -r requirements.txt
playwright install chromium
```

---

# 登录

第一次运行：

```bash
python login.py
```

浏览器会自动打开。

登录豆瓣后，程序会生成：

```text
cookies/douban.json
```

之后无需再次登录。

---

# 配置

## config.json

```json
{
  "users": [
    {
      "name": "示例用户",
      "url": "https://www.douban.com/people/xxxxxxxx/statuses"
    }
  ],

  "email": {
    "smtp_server": "smtp.163.com",
    "smtp_port": 465,
    "sender": "example@163.com",
    "receiver": "example@163.com"
  }
}
```

说明：

* `users`：需要监控的用户列表，可添加多个。
* `sender`：发件邮箱。
* `receiver`：收件邮箱，可与发件邮箱相同。

SMTP 密码（授权码）不会写入 `config.json`，而是通过环境变量或 GitHub Secrets 提供。

---

# 本地运行

Windows：

```bash
python monitor.py
```

Linux：

```bash
python3 monitor.py
```

---

# 邮件通知

程序检测到：

```
latest_sid != old_sid
```

会自动发送：

```
【豆瓣广播提醒】

xxx 发布了新的广播。

请打开豆瓣查看。
```

---

# GitHub Secrets

仓库：

Settings → Secrets and variables → Actions

添加以下 Secrets：

| 名称                   | 说明                                                  |
| -------------------- | --------------------------------------------------- |
| DOUBAN_STORAGE_STATE | login.py 导出的 cookies/douban.json 内容                 |
| EMAIL_PASSWORD       | SMTP 授权码                                            |
| GIST_TOKEN           | GitHub Personal Access Token（Classic，仅勾选 `gist` 权限） |
| GIST_ID              | 保存状态的 Gist ID                                       |

---

# GitHub Gist

推荐使用 Gist 保存状态，而不是提交 `state.json`。

首次创建：

```
state.json
```

内容：

```json
{}
```

程序首次运行后会自动更新，例如：

```json
{
  "https://www.douban.com/people/121778568/statuses": "9139086977"
}
```

---

# GitHub Actions

可手动运行：

```
Actions
→ Douban Monitor
→ Run workflow
```

也可启用定时任务，例如每 10 分钟运行一次：

```yaml
schedule:
  - cron: "*/10 * * * *"
```

> GitHub Actions 使用 UTC 时间，并可能存在数十秒至几分钟的调度延迟。

---

# 常见问题

## 无法发送邮件

请确认：

* SMTP 已开启。
* 使用的是授权码，而不是邮箱登录密码。
* SMTP 服务器和端口配置正确。

---

## 收不到邮件

检查：

* 垃圾邮件箱。
* 收件邮箱是否填写正确。
* 是否触发了新广播（SID 是否变化）。

---

## Cookie 失效

重新运行：

```bash
python login.py
```

更新 `cookies/douban.json` 后，将新的内容同步到 GitHub Secret：

```
DOUBAN_STORAGE_STATE
```

---

## Gist 无法读取

请检查：

* GIST_ID 是否正确。
* GIST_TOKEN 是否具有 `gist` 权限。
* Gist 中存在 `state.json` 文件。

---

## GitHub Actions 每次都是首次初始化

说明程序没有读取到历史状态。

请检查：

* GIST_ID 是否正确。
* GIST_TOKEN 是否正确。
* Gist 是否成功保存了 `state.json`。

---

## 使用 Cron-job.org（可选）

如果 GitHub Actions 的 `schedule` 存在延迟，可以使用 Cron-job.org 触发 `workflow_dispatch`。

详细配置请参考：

docs/cron-job.md

---

# License

MIT License
