import json
from pathlib import Path

from parser import DoubanParser

from notifier import EmailNotifier

from storage import StateStorage

CONFIG_FILE = Path("config.json")
STATE_FILE = Path("state.json")


def load_json(path: Path):
    if not path.exists():
        return {}

    if path.stat().st_size == 0:
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )


def main():

    config = load_json(CONFIG_FILE)

    storage = StateStorage()

    state = storage.load()

    parser = DoubanParser()

    parser.start()

    email_config = config["email"]

    notifier = EmailNotifier(

        smtp_server=email_config["smtp_server"],

        smtp_port=email_config["smtp_port"],

        sender=email_config["sender"],

        receiver=email_config["receiver"]

    )

    try:

        for user in config["users"]:

            try:
                latest_sid = parser.fetch_latest(
                    user["url"]
                )

                old_sid = state.get(user["url"])

                print(f"[{user['name']}]")
                print("Old:", old_sid)
                print("New:", latest_sid)

                if old_sid is None:
                    print("首次初始化")
                    state[user["url"]] = latest_sid
                    continue

                if latest_sid != old_sid:

                    print("发现新广播！")

                    notifier.send(
                        user["name"]
                    )

                    state[user["url"]] = latest_sid

                else:

                    print("没有更新")


            except Exception as e:

                print(
                    f"{user['name']} 检测失败:",
                    e
                )

                continue


    finally:

        parser.close()

    storage.save(state)

    print("Loaded state:", state)

if __name__ == "__main__":
    main()