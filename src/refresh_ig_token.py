"""Instagramの長期トークンを延長し(60日→さらに60日)、GitHub Secretsを書き換える。
24時間以上経過したトークンでないと延長できない仕様のため、週1回程度の実行を想定。"""
import os, subprocess, sys
import requests

def main():
    tok = os.environ["IG_ACCESS_TOKEN"]
    r = requests.get("https://graph.instagram.com/refresh_access_token",
                      params={"grant_type": "ig_refresh_token", "access_token": tok}, timeout=30)
    if r.status_code != 200:
        sys.exit(f"延長に失敗しました: status {r.status_code} {r.text}")
    new_tok = r.json()["access_token"]
    expires_in_days = r.json().get("expires_in", 0) // 86400
    subprocess.run(["gh", "secret", "set", "IG_ACCESS_TOKEN", "-R", os.environ["GH_REPO"]],
                    input=new_tok, text=True, check=True,
                    env={**os.environ, "GH_TOKEN": os.environ["GH_SECRETS_PAT"]})
    print(f"トークンを延長しました(あと約{expires_in_days}日有効)")

if __name__ == "__main__":
    main()
