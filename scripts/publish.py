"""렌더링된 카드뉴스를 인스타그램에 캐러셀(여러 장) 게시물로 올립니다.

필요한 환경 변수 (GitHub Secrets에 저장):
  IG_ACCESS_TOKEN   액세스 토큰 (Meta 앱 > API setup with Unified login 에서 발급)
선택:
  IG_USER_ID        인스타 계정 ID (없으면 토큰으로 자동 조회)
  GRAPH_HOST        API 주소 (기본 https://graph.facebook.com)
  IMAGE_BASE_URL    이미지 공개 주소의 앞부분 (워크플로가 자동으로 넣어요)
  DRY_RUN=1         실제로 올리지 않고 토큰·이미지 주소만 확인

사용법: python scripts/publish.py posts/001-tax-refund-change
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
API = os.environ.get("GRAPH_HOST", "").strip() or "https://graph.facebook.com"
VERSION = os.environ.get("GRAPH_VERSION", "").strip()
BASE = f"{API}/{VERSION}" if VERSION else API


def call(method: str, path: str, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    resp = requests.request(method, f"{BASE}/{path}", data=params if method == "POST" else None,
                            params=params if method == "GET" else None, timeout=60)
    body = resp.json()
    if resp.status_code != 200 or "error" in body:
        err = body.get("error", body)
        raise SystemExit(f"인스타 API 오류 ({path}): {json.dumps(err, ensure_ascii=False)}")
    return body


def wait_for_url(url: str, timeout: int = 300):
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.head(url, timeout=30, allow_redirects=True)
        if r.status_code == 200:
            return
        time.sleep(10)
    raise SystemExit(f"이미지 주소에 접근할 수 없어요: {url}")


def wait_for_container(container_id: str, timeout: int = 300):
    deadline = time.time() + timeout
    while time.time() < deadline:
        status = call("GET", container_id, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise SystemExit(f"이미지 처리 실패 ({container_id}): {status}")
        time.sleep(5)
    raise SystemExit(f"이미지 처리 시간이 너무 오래 걸려요: {container_id}")


def main(post_dir: Path):
    dry_run = os.environ.get("DRY_RUN") == "1"
    record = post_dir / "posted.json"
    if record.exists() and not dry_run:
        raise SystemExit(f"이미 올린 게시물이에요: {record.read_text(encoding='utf-8')}")

    images = sorted((ROOT / "media" / post_dir.name).glob("*.jpg"))
    if not 2 <= len(images) <= 10:
        raise SystemExit(f"이미지는 2~10장이어야 해요. 지금 {len(images)}장이에요. render.py를 먼저 실행하세요.")
    caption = (post_dir / "caption.txt").read_text(encoding="utf-8").strip()
    base_url = os.environ["IMAGE_BASE_URL"].rstrip("/")
    urls = [f"{base_url}/media/{post_dir.name}/{img.name}" for img in images]

    ig_id = os.environ.get("IG_USER_ID", "").strip()
    if not ig_id:
        accounts = call("GET", "me/assigned_instagram_accounts").get("data", [])
        if len(accounts) != 1:
            raise SystemExit(f"인스타 계정을 하나로 정할 수 없어요. IG_USER_ID를 넣어주세요: {accounts}")
        ig_id = accounts[0]["id"]
    username = call("GET", ig_id, fields="username").get("username")
    if username != "ossada.jp":
        raise SystemExit(f"연결된 계정이 @ossada.jp가 아니에요: @{username}")
    print(f"계정: @{username} (ID {ig_id})")

    for url in urls:
        wait_for_url(url)
    print(f"이미지 {len(urls)}장 공개 주소 확인 완료")

    if dry_run:
        print("DRY_RUN: 여기까지 확인만 하고 올리지 않았어요.")
        return

    children = []
    for url in urls:
        child = call("POST", f"{ig_id}/media", image_url=url, is_carousel_item="true")["id"]
        wait_for_container(child)
        children.append(child)
        print(f"이미지 준비 완료: {url.rsplit('/', 1)[-1]}")

    carousel = call("POST", f"{ig_id}/media", media_type="CAROUSEL",
                    children=",".join(children), caption=caption)["id"]
    wait_for_container(carousel)
    media_id = call("POST", f"{ig_id}/media_publish", creation_id=carousel)["id"]
    permalink = call("GET", media_id, fields="permalink").get("permalink")

    record.write_text(json.dumps({
        "media_id": media_id,
        "permalink": permalink,
        "posted_at": datetime.now(timezone.utc).isoformat(),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"게시 완료: {permalink}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("사용법: python scripts/publish.py posts/<게시물 폴더>")
    main((ROOT / sys.argv[1]).resolve())
