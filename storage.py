import json
import os
from pathlib import Path

import requests

LOCAL_STATE_FILE = Path("state.json")

is_github = os.getenv("GITHUB_ACTIONS") == "true"



class StateStorage:
    def __init__(self):
        self.gist_token = os.getenv("GIST_TOKEN")
        self.gist_id = os.getenv("GIST_ID")

        print("========== Storage ==========")
        print("GIST_ID:", self.gist_id)
        print("Has Token:", bool(self.gist_token))
        print("Use Gist:", self.use_gist)
        print("=============================")

    @property
    def use_gist(self):
        return bool(self.gist_token and self.gist_id)

    def load(self):
        if self.use_gist:
            try:
                return self._load_from_gist()
            except Exception as e:
                print(f"[Warning] Failed to load Gist: {e}")
                print("[Warning] Falling back to local state.json")
                if is_github:
                    raise
                return self._load_from_local()

        return self._load_from_local()

    def save(self, data):
        if self.use_gist:
            try:
                self._save_to_gist(data)
                return
            except Exception as e:
                print(f"[Warning] Failed to save Gist: {e}")
                print("[Warning] Saving locally instead")

        self._save_to_local(data)

    # ---------- Local ----------

    def _load_from_local(self):
        if not LOCAL_STATE_FILE.exists():
            return {}

        if LOCAL_STATE_FILE.stat().st_size == 0:
            return {}

        with open(LOCAL_STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_to_local(self, data):
        with open(LOCAL_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=2
            )

    # ---------- Gist ----------

    def _load_from_gist(self):
        print("Loading state from Gist...")
        url = f"https://api.github.com/gists/{self.gist_id}"

        headers = {
            "Authorization": f"Bearer {self.gist_token}",
            "Accept": "application/vnd.github+json",
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()

        gist = response.json()

        content = gist["files"]["state.json"]["content"]

        return json.loads(content)

    def _save_to_gist(self, data):
        print("Saving state to Gist...")
        url = f"https://api.github.com/gists/{self.gist_id}"

        headers = {
            "Authorization": f"Bearer {self.gist_token}",
            "Accept": "application/vnd.github+json",
        }

        payload = {
            "files": {
                "state.json": {
                    "content": json.dumps(
                        data,
                        ensure_ascii=False,
                        indent=2
                    )
                }
            }
        }

        response = requests.patch(
            url,
            headers=headers,
            json=payload
        )

        response.raise_for_status()