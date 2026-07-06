# -*- coding: utf-8 -*-
import socket
import time
import sys
import subprocess

# Python 버전별 urllib 호환성 처리
try:
    import urllib.request as url_lib
    import urllib.parse as url_parse
except ImportError:
    import urllib2 as url_lib
    import urllib as url_parse

# 텔레그램 설정
TOKEN = "token"
CHAT_ID = "chatid"

# AWS 검증용 주소
EXTERNAL_IP = "8.8.8.8"
AWS_ENDPOINT = "ec2.ap-northeast-2.amazonaws.com"

if len(sys.argv) < 2:
    print("Usage: python vpn_ping_check.py [AWS1|AWS2]")
    sys.exit(1)

SERVER_NAME = sys.argv[1]

# [대상 리스트]
target_sites = [
    {"name": "target1", "ip": "192.168.0.1", "port": 1000},
    {"name": "target2", "ip": "192.168.0.2", "port": 1001},
]

# 포트번호까지 포함한 고유 키 생성
last_status = {site['ip'] + ":" + str(site['port']): None for site in target_sites}

def send_telegram(text):
    if not text: return
    url = "https://api.telegram.org/bot{0}/sendMessage".format(TOKEN)
    params = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
    try:
        data = url_parse.urlencode(params).encode("utf-8")
        req = url_lib.Request(url, data=data)
        url_lib.urlopen(req, timeout=10)
    except Exception as e:
        print("Telegram Send Error: {0}".format(e))

def check_port(ip, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    try:
        return sock.connect_ex((ip, port)) == 0
    except:
        return False
    finally:
        sock.close()

def check_aws_infra():
    """AWS 인프라 및 인터넷 상태 진단"""
    try:
        with open('/dev/null', 'w') as devnull:
            internet_up = subprocess.call(["ping", "-c", "1", "-W", "2", EXTERNAL_IP], stdout=devnull, stderr=devnull) == 0
    except: internet_up = False
    
    aws_up = check_port(AWS_ENDPOINT, 443)
    
    if internet_up and aws_up: return "정상 (target 장비 확인)"
    elif internet_up and not aws_up: return "AWS 리전 장애 의심"
    else: return "서버 네트워크 단절"

def monitor():
    print("--- VPN 모니터링 시작 (AWS 마름모 버전): {0} ---".format(SERVER_NAME))
    
    while True:
        curr_time = time.strftime('%Y-%m-%d %H:%M:%S')
        status_changes = []
        
        # 장애 시 사용할 진단 결과
        infra_diag = check_aws_infra()
        
        for site in target_sites:
            ip, port, name = site['ip'], site['port'], site['name']
            site_key = ip + ":" + str(port)
            is_open = check_port(ip, port)
            
            if is_open != last_status[site_key]:
                if not is_open:
                    # 🔴 🔶 [AWS] 장애발생 형식
                    line = "🔴 🔶 <b>[{0}] 통신불가</b>\n".format(SERVER_NAME)
                    line += "target: {0} ({1}:{2})\n".format(name, ip, port)
                    line += "시간: {0}\n".format(curr_time)
                    line += "VPN 진단: {0}".format(infra_diag)
                    status_changes.append(line)
                elif is_open and last_status[site_key] is False:
                    # 🟢 🔶 [AWS] 복구완료 형식
                    line = "🟢 🔶 <b>[{0}] 복구완료</b>\n".format(SERVER_NAME)
                    line += "target: {0}\n".format(name)
                    line += "시간: {0}".format(curr_time)
                    status_changes.append(line)
                
                last_status[site_key] = is_open
        
        if status_changes:
            msg = "\n\n".join(status_changes)
            send_telegram(msg)
            print("[{0}] 상태 변경 감지 - 메시지 전송".format(curr_time))
        
        time.sleep(60)

if __name__ == "__main__":
    monitor()
