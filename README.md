# 🛡️ AWS VPN Target Connectivity Monitor

AWS 인프라 환경에서 VPN 터널로 연결된 주요 타깃 장비들의 **TCP 포트(Socket) 상태를 주기적으로 모니터링**하고, 장애 발생 시 원인 진단(서버 인터넷, AWS 리전, 타깃 장비)과 함께 **텔레그램 알림을 실시간 전송**하는 Python 2/3 호환 헬스체크 스크립트입니다.

---

## 🌟 주요 기능

1. **TCP 포트 소켓 모니터링 (Socket Health Check)**
   - 지정된 타깃 IP 및 Port로 TCP 연결을 시도하여 통신 가능 여부를 검증합니다.
   - 포트 레벨까지 포함된 고유 키(`IP:Port`)로 상태 변화를 관리합니다.

2. **지능형 인프라 및 VPN 원인 진단 (`check_aws_infra`)**
   - 타깃 장비 통신 불가 발생 시 단순 알림에 그치지 않고 3단계 핑/포트 진단을 수행합니다.
     - **외부 인터넷 연결 확인**: 외부 DNS(8.8.8.8) Ping 검사
     - **AWS 리전 상태 확인**: AWS Endpoint 443 포트 접속 검사
   - 진단 결과에 따라 **`서버 네트워크 단절`**, **`AWS 리전 장애 의심`**, **`정상 (target 장비 확인)`** 상태를 구분하여 알림 메시지에 포함합니다.

3. **실시간 텔레그램 알림 (Telegram Alert)**
   - 최초 감지 및 상태 변경(장애 🔴 / 복구 🟢) 시에만 알림을 발송하여 알림 피로도를 줄입니다.
   - HTML 파싱 모드를 적용하여 가독성 높은 직관적 포맷을 제공합니다.

4. **Python 2 & 3 Cross-Compatibility**
   - `urllib.request` / `urllib2` 예외 처리를 내장하여 구버전 Linux/Python 환경에서도 별도 패키지 설치 없이 원활하게 동작합니다.

---

## 🛠️ 기술 스택 (Tech Stack)

| 구분 | 기술 / 라이브러리 |
| :--- | :--- |
| **Language** | Python 2.7+ / Python 3.x (Standard Library Only) |
| **Networking** | `socket`, `subprocess` |
| **Integrations** | Telegram Bot API (`sendMessage`) |

---

## 📋 사전 설정 (Configuration)

스크립트 상단의 주요 변수를 환경에 맞게 수정합니다.

```python
# 텔레그램 토큰 및 체널 정보 설정
TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# 모니터링 대상 리스트 설정
target_sites = [
    {"name": "Server1", "ip": "192.168.0.1", "port": 1000},
    {"name": "Server2", "ip": "192.168.0.2", "port": 1001},
]
