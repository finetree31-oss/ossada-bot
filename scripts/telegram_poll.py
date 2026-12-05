"""텔레그램 버튼 눌림을 확인하고, [올리기]면 인스타에 게시합니다.

telegram-approve 워크플로가 10분마다 실행해요.
내 채팅(TELEGRAM_CHAT_ID)에서 누른 버튼만 처리하고, 다른 사람의 요청은 무시합니다.
"""
import os
import subprocess
import sys
from pathlib import Path

import tg

ROOT = Path(__file__).resolve().parent.parent


def publish(name: str) -> tuple[bool, str]:
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "publish.py"), f"posts/{name}"],
                          cwd=ROOT, capture_output=True, text=True, env=os.environ.copy())
    out = (proc.stdout + proc.stderr).strip()
    print(out)
    return proc.returncode == 0, out


def main():
    if not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
        print("텔레그램 Secret이 아직 없어서 건너뛰어요.")
        return
    mine = tg.chat_id()
    updates = tg.api("getUpdates", timeout=0, allowed_updates=["callback_query"])
    if not updates:
        print("새로 눌린 버튼이 없어요.")
        return
    # 먼저 '읽음' 처리해서, 도중에 실패해도 같은 버튼이 두 번 처리되지 않게 해요.
    tg.api("getUpdates", offset=updates[-1]["update_id"] + 1, timeout=0)

    done = set()
    for update in updates:
        cq = update.get("callback_query")
        if not cq:
            continue
        msg = cq.get("message") or {}
        if str(msg.get("chat", {}).get("id")) != mine:
            tg.api("answerCallbackQuery", callback_query_id=cq["id"], text="권한이 없어요.")
            continue
        action, _, name = (cq.get("data") or "").partition(":")
        if action not in ("ok", "no") or not tg.POST_NAME.match(name) or not (ROOT / "posts" / name).is_dir():
            tg.api("answerCallbackQuery", callback_query_id=cq["id"], text="알 수 없는 요청이에요.")
            continue

        # 버튼은 지워서 다시 못 누르게 해요.
        tg.api("editMessageReplyMarkup", chat_id=mine, message_id=msg["message_id"],
               reply_markup={"inline_keyboard": []})
        if name in done:
            tg.api("answerCallbackQuery", callback_query_id=cq["id"], text="이미 처리했어요.")
            continue
        done.add(name)

        if action == "no":
            tg.api("answerCallbackQuery", callback_query_id=cq["id"], text="보류했어요.")
            tg.send(f"⏸ 보류: {name}\n다시 올리려면 Actions에서 승인 요청을 새로 보내주세요.")
            continue

        tg.api("answerCallbackQuery", callback_query_id=cq["id"], text="올리는 중이에요…")
        tg.send(f"⏳ 인스타에 올리는 중: {name}")
        ok, out = publish(name)
        if ok:
            last = out.splitlines()[-1] if out else ""
            tg.send(f"✅ 게시 완료: {name}\n{last}")
        else:
            tg.send(f"❌ 게시 실패: {name}\n{out[-1500:]}")


if __name__ == "__main__":
    main()
