# Claude Usage Widget

로컬 로그 파일을 기반으로 Claude API 사용량을 모니터링하는 데스크톱 위젯입니다.
**API 구독이 필요하지 않습니다!**

## 기능

- **로컬 로그 파일**: JSON 파일에 사용량 기록 저장
- **사용량 모니터링**: 토큰 사용량, 요청 수, 입출력 토큰 현황 표시
- **재설정 카운트다운**: 속도 제한 재설정까지 남은 시간 실시간 표시
- **작업표시줄 표시**: 프로그램명 - [사용량 | 재설정] 형식으로 표시
- **시스템 트레이**: 최소화 시 트레이에서 실행, 우클릭 메뉴 지원
- **자동 새로고침**: 설정 가능한 간격(기본 5분)으로 자동으로 로그 업데이트
- **새로고침 시간 설정**: UI에서 자동 갱신 간격을 분 단위로 커스터마이징

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python main.py
```

## 사용 방법

1. 실행 시 로그 파일을 선택하거나 새로 생성합니다.
2. 로그 파일 형식 (JSON):

```json
{
  "total_input_tokens": 1000,
  "total_output_tokens": 500,
  "total_requests": 10,
  "total_tokens_limit": 100000,
  "input_tokens_limit": 50000,
  "output_tokens_limit": 50000,
  "requests_limit": 1000,
  "reset_time": "2024-03-07T00:00:00+00:00",
  "entries": [
    {
      "timestamp": "2024-03-06T10:30:00+00:00",
      "input_tokens": 100,
      "output_tokens": 50,
      "requests": 1
    }
  ],
  "last_updated": "2024-03-06T10:30:00+00:00"
}
```

3. 프로그램에서 API 호출 시, 로그 파일의 `total_input_tokens`, `total_output_tokens`, `total_requests` 값을 업데이트합니다.
4. 위젯의 새로고침 버튼을 누르거나 설정된 간격으로 자동 새로고침됩니다.
5. "⏲ 5분" 버튼을 클릭하여 자동 새로고침 간격을 변경할 수 있습니다.

## 요구사항

- Python 3.10+
- PyQt6
- 로컬 로그 파일 (JSON 형식)
