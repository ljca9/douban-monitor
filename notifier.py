import os
import smtplib
from email.mime.text import MIMEText
from email.header import Header


class EmailNotifier:


    def __init__(
        self,
        smtp_server,
        smtp_port,
        sender,
        receiver
    ):

        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender = sender
        self.receiver = receiver

        self.password = os.environ["EMAIL_PASSWORD"]


    def send(
        self,
        username
    ):

        subject = "【豆瓣广播提醒】"

        content = (
            f"{username} 发布了新的豆瓣广播。\n\n"
            "请打开豆瓣查看。"
        )


        message = MIMEText(
            content,
            "plain",
            "utf-8"
        )


        message["From"] = Header(
            self.sender
        )


        message["To"] = Header(
            self.receiver
        )

        message["Subject"] = Header(
            "【豆瓣广播提醒】",
            "utf-8"
        )


        with smtplib.SMTP_SSL(
            self.smtp_server,
            self.smtp_port
        ) as server:

            server.login(
                self.sender,
                self.password
            )

            server.sendmail(
                self.sender,
                self.receiver,
                message.as_string()
            )

        print(
            "邮件发送成功"
        )