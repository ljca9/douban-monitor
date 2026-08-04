douban-monitor/
│
├── monitor.py              # 主程序
├── login.py                # 首次登录保存 Cookie
├── parser.py               # 广播解析
├── notifier.py             # 邮件通知
├── config.py
│
├── config.json
├── state.json
├── cookies/
│   └── douban.json
│
├── requirements.txt
│
└── .github/
    └── workflows/
        └── monitor.yml