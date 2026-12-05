"""텔레그램 봇 API 공용 함수.

필요한 환경 변수 (GitHub Secrets에 저장):
  TELEGRAM_BOT_TOKEN   BotFather가 준 봇 토큰
  TELEGRAM_CHAT_ID     승인 메시지를 받을 내 채팅 ID (@userinfobot 에서 확인)

저장소가 공개라서 Actions 로그도 공개예요. 오류 메시지에 토큰이 찍히지 않도록
요청 주소는 절대 출력하지 않습니다.
"""
import json
import os
import re

import requests

POST_NAME = re.compile(r"^[0-9A-Za-z_-]{1,50}$")


def token() -> str:
    value = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not value:
        raise SystemExit("TELEGRAM_BOT_TOKEN Secret이 없어요.")
    return value


def chat_id() -> str:
    value = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not value:
        raise SystemExit("TELEGRAM_CHAT_ID Secret이 없어요.")
    return value


def api(method: str, files=None, **params):
    data = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)
            for k, v in params.items() if v is not None}
    try:
        resp = requests.post(f"https://api.telegram.org/bot{token()}/{method}",
                             data=data, files=files, timeout=120)
        body = resp.json()
    except (requests.RequestException, ValueError) as e:
        raise SystemExit(f"텔레그램 연결 실패 ({method}): {type(e).__name__}") from None
    if not body.get("ok"):
        raise SystemExit(f"텔레그램 오류 ({method}): {body.get('description')}")
    return body["result"]


def send(text: str, **extra):
    return api("sendMessage", chat_id=chat_id(), text=text[:4096],
               disable_web_page_preview="true", **extra)
