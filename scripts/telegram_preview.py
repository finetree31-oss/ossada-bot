"""렌더링된 카드뉴스를 텔레그램으로 보내고 [올리기] [보류] 버튼을 붙입니다.

사용법: python scripts/telegram_preview.py posts/001-tax-refund-change
버튼을 누르면 telegram-approve 워크플로(10분마다 확인)가 처리해요.
"""
import sys
from contextlib import ExitStack
from pathlib import Path

import tg

ROOT = Path(__file__).resolve().parent.parent


def main(post_dir: Path):
    name = post_dir.name
    if not tg.POST_NAME.match(name):
        raise SystemExit(f"게시물 폴더 이름은 영문·숫자·-·_ 만 써주세요: {name}")
    if (post_dir / "posted.json").exists():
        raise SystemExit(f"이미 올린 게시물이에요: {name}")

    images = sorted((ROOT / "media" / name).glob("*.jpg"))
    if not 2 <= len(images) <= 10:
        raise SystemExit(f"이미지는 2~10장이어야 해요. 지금 {len(images)}장이에요.")
    caption = (post_dir / "caption.txt").read_text(encoding="utf-8").strip()

    with ExitStack() as stack:
        files = {f"img{i}": stack.enter_context(open(img, "rb")) for i, img in enumerate(images)}
        media = [{"type": "photo", "media": f"attach://img{i}"} for i in range(len(images))]
        tg.api("sendMediaGroup", files=files, chat_id=tg.chat_id(), media=media)

    keyboard = {"inline_keyboard": [[
        {"text": "✅ 인스타에 올리기", "callback_data": f"ok:{name}"},
        {"text": "⏸ 보류", "callback_data": f"no:{name}"},
    ]]}
    header = f"📮 승인 요청: {name}\n(버튼을 누르면 10분 안에 처리돼요)\n\n────────\n"
    tg.send(header + caption, reply_markup=keyboard)
    print(f"텔레그램으로 미리보기 {len(images)}장과 승인 버튼을 보냈어요.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("사용법: python scripts/telegram_preview.py posts/<게시물 폴더>")
    main((ROOT / sys.argv[1]).resolve())
