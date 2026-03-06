# Claude Usage Widget

Anthropic Claude API 사용량을 실시간으로 모니터링하는 데스크톱 위젯입니다.

## 기능

- **API 키 로그인**: Anthropic API 키로 인증 (OS 키체인에 안전하게 저장)
- **사용량 모니터링**: 토큰 사용량, 요청 수, 입출력 토큰 현황 표시
- **재설정 카운트다운**: 속도 제한 재설정까지 남은 시간 실시간 표시
- **작업표시줄 표시**: 프로그램명 - [사용량 | 재설정] 형식으로 표시
- **시스템 트레이**: 최소화 시 트레이에서 실행, 우클릭 메뉴 지원
- **자동 갱신**: 5분마다 자동으로 사용량 업데이트

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python main.py
```

## 요구사항

- Python 3.10+
- PyQt6
- Anthropic API 키 ([console.anthropic.com](https://console.anthropic.com)에서 발급)
