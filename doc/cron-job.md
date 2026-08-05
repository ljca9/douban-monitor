# 可选：使用 Cron-job.org 提高定时稳定性

GitHub Actions 自带的 `schedule` 定时任务对于免费仓库可能会出现延迟甚至漏执行的情况。

如果希望任务更加稳定地按固定时间运行，可以使用 **Cron-job.org** 定时调用 GitHub Actions 的 `workflow_dispatch` API。

整体架构如下：

```text
Cron-job.org
      │
      │ Every 10 minutes
      ▼
GitHub API (workflow_dispatch)
      │
      ▼
GitHub Actions
      │
      ▼
monitor.py
      │
      ├── 读取 Gist
      ├── 检查最新广播
      ├── 发送邮件通知
      └── 更新 Gist
```

---

## 第一步：修改 monitor.yml

保留手动触发：

```yaml
on:
  workflow_dispatch:
```

如果已经使用 Cron-job.org，则可以删除：

```yaml
schedule:
  - cron: "*/10 * * * *"
```

---

## 第二步：创建 GitHub Personal Access Token（Classic）

进入：

```
GitHub
→ Settings
→ Developer settings
→ Personal access tokens
→ Tokens (classic)
→ Generate new token (classic)
```

建议：

* Token Name：`cron-job-trigger`
* Expiration：根据需要选择

权限：

公开仓库：

```
workflow
```

私有仓库：

```
repo
workflow
```

生成后保存 Token。

---

## 第三步：创建 Cron-job.org 任务

注册并登录 Cron-job.org。

点击：

```
Create cronjob
```

填写：

### Title

```
Douban Monitor
```

### URL

```
https://api.github.com/repos/<GitHub用户名>/<仓库名>/actions/workflows/monitor.yml/dispatches
```

例如：

```
https://api.github.com/repos/example/douban-monitor/actions/workflows/monitor.yml/dispatches
```

### Method

```
POST
```

### Schedule

```
Every 10 Minutes
```

---

## 第四步：HTTP Headers

添加三个 Header：

| Header        | Value                       |
| ------------- | --------------------------- |
| Accept        | application/vnd.github+json |
| Authorization | Bearer `<你的PAT>`            |
| Content-Type  | application/json            |

注意：

```
Bearer 后面需要有一个空格。
```

例如：

```
Authorization

Bearer ghp_xxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 第五步：Request Body

如果默认分支是：

```
main
```

填写：

```json
{
  "ref": "main"
}
```

如果默认分支是：

```
master
```

填写：

```json
{
  "ref": "master"
}
```

---

## 第六步：测试

在 Cron-job.org 中点击：

```
Run now
```

GitHub 仓库的 **Actions** 页面应立即出现一次新的工作流运行。

运行详情顶部应显示：

```
Triggered via workflow_dispatch
```

说明 Cron-job.org 已成功触发 GitHub Actions。

---

## 推荐保留的 GitHub Secrets

| Secret               | 用途                |
| -------------------- | ----------------- |
| DOUBAN_STORAGE_STATE | Playwright Cookie |
| EMAIL_PASSWORD       | SMTP 授权码          |
| GIST_TOKEN           | GitHub Gist Token |
| GIST_ID              | Gist ID           |

Cron-job.org 使用的是单独创建的 GitHub Personal Access Token，不需要添加到 GitHub Secrets 中。

---

## 优势

相比 GitHub Actions 自带的 `schedule`：

* 定时更加稳定
* 不容易出现数小时未触发的情况
* GitHub 仅负责执行工作流
* 配置完成后无需额外维护

适合需要长期稳定运行的自动监控项目。
