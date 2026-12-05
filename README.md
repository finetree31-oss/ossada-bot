# ossada-bot

인스타그램 [@ossada.jp](https://www.instagram.com/ossada.jp/) (오싸다 | 오사카 할인·쿠폰) 카드뉴스 자동 업로드 봇.

## 구조

```
posts/<번호-이름>/
  slides/01.html ...   카드뉴스 슬라이드 (1080×1350, 최대 10장)
  caption.txt          인스타 캡션
  posted.json          게시 후 자동 생성 (중복 업로드 방지)
media/<번호-이름>/     렌더링된 JPEG (워크플로가 자동 생성)
scripts/render.py      HTML → JPEG
scripts/publish.py     인스타그램 캐러셀 업로드
scripts/telegram_preview.py  텔레그램으로 미리보기 + 승인 버튼 보내기
scripts/telegram_poll.py     버튼 눌림 확인 → 인스타 게시 (10분마다)
```

## 올리는 법 (텔레그램 승인)

1. GitHub 저장소 → **Actions** → **카드뉴스 올리기** → **Run workflow**
2. 게시물 폴더 이름 입력 (예: `001-tax-refund-change`), 방법은 **텔레그램으로 승인 요청** 그대로
3. 텔레그램에 카드뉴스 이미지와 캡션, **[✅ 인스타에 올리기] [⏸ 보류]** 버튼이 와요
4. **올리기**를 누르면 10분 안에 인스타에 게시되고, 결과가 텔레그램으로 와요

다른 방법:
- **확인만 하기 (인스타 토큰 점검)** — 올리지 않고 토큰·이미지 주소만 확인
- **바로 인스타에 올리기** — 승인 없이 바로 게시

## 필요한 Secrets

Settings → Secrets and variables → Actions

- `TELEGRAM_BOT_TOKEN` — BotFather가 준 봇 토큰
- `TELEGRAM_CHAT_ID` — 내 텔레그램 ID 숫자 (@userinfobot 에게 아무 말이나 보내면 알려줘요)
- `IG_ACCESS_TOKEN` — Meta 앱의 "API setup with Unified login"에서 발급한 토큰
- `IG_USER_ID` — (선택) 인스타 계정 ID
