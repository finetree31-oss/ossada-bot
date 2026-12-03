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
```

## 올리는 법

1. GitHub 저장소 → **Actions** → **카드뉴스 올리기** → **Run workflow**
2. 게시물 폴더 이름 입력 (예: `001-tax-refund-change`)
3. 처음엔 **확인만 하기**를 체크한 채로 실행 → 미리보기 이미지 확인
4. 괜찮으면 체크를 풀고 다시 실행 → 인스타에 게시

## 필요한 Secrets

Settings → Secrets and variables → Actions

- `IG_ACCESS_TOKEN` — Instagram API with Instagram Login 사용자 토큰 (장기 토큰, 60일마다 갱신)
- `IG_USER_ID` — (선택) 인스타 계정 ID
