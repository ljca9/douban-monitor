from pathlib import Path

from playwright.sync_api import sync_playwright

COOKIE_FILE = Path("cookies/douban.json")


def main():

    COOKIE_FILE.parent.mkdir(exist_ok=True)

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
            slow_mo=100
        )

        context = browser.new_context()

        page = context.new_page()

        page.goto(
            "https://www.douban.com/",
            wait_until="domcontentloaded"
        )

        print("=" * 60)
        print("请在浏览器中登录豆瓣")
        print("登录完成以后，不要关闭浏览器")
        print("回到终端按 Enter")
        print("=" * 60)

        input()

        context.storage_state(
            path=str(COOKIE_FILE)
        )

        print()
        print("Cookie 保存成功：")
        print(COOKIE_FILE.resolve())

        browser.close()


if __name__ == "__main__":
    main()