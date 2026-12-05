"""카드뉴스 HTML 슬라이드를 인스타용 JPEG로 변환합니다.

사용법: python scripts/render.py posts/001-tax-refund-change
결과:   media/001-tax-refund-change/01.jpg, 02.jpg ...
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTH, HEIGHT = 1080, 1350
ROOT = Path(__file__).resolve().parent.parent


def render(post_dir: Path) -> list[Path]:
    slides = sorted((post_dir / "slides").glob("*.html"))
    if not slides:
        raise SystemExit(f"슬라이드가 없어요: {post_dir / 'slides'}")
    if len(slides) > 10:
        raise SystemExit("인스타 카드뉴스는 최대 10장까지예요.")

    out_dir = ROOT / "media" / post_dir.name
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        for slide in slides:
            page.goto(slide.resolve().as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            broken = page.evaluate(
                "[...document.images].filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.src)")
            if broken:
                raise SystemExit(f"사진을 불러오지 못했어요 ({slide.name}): {broken}")
            page.wait_for_timeout(300)
            out = out_dir / f"{slide.stem}.jpg"
            page.screenshot(path=str(out), type="jpeg", quality=92,
                            clip={"x": 0, "y": 0, "width": WIDTH, "height": HEIGHT})
            outputs.append(out)
            print(f"만듦: {out.relative_to(ROOT)}")
        browser.close()
    return outputs


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("사용법: python scripts/render.py posts/<게시물 폴더>")
    render((ROOT / sys.argv[1]).resolve())
