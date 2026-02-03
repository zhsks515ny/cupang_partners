# -*- coding: utf-8 -*-
"""
쿠팡 파트너스 GUI 스크립트
- 매일 잘 팔릴 상품 1개 추천
- 사용자가 쿠팡 URL 입력
- 파트너스 링크로 변환 후 템플릿 출력
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import hmac
import hashlib
import time
import requests
import json
import random
import os
from datetime import datetime
from urllib.parse import quote

# ============================================================
# 쿠팡 파트너스 API 설정
# ============================================================
ACCESS_KEY = "d2b0b408-9c6c-4e0a-9b00-0b529465f837"
SECRET_KEY = "b55b143ec20eaf378f78becb071801d32315ada7"
DOMAIN = "https://api-gateway.coupang.com"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# ============================================================

# 추천 상품 리스트 (매일 다르게 추천)
PRODUCT_SUGGESTIONS = [
    {"name": "무선이어폰", "reason": "출퇴근 필수템! 꾸준한 수요"},
    {"name": "에어프라이어", "reason": "건강 요리 트렌드 지속"},
    {"name": "전기장판", "reason": "겨울철 난방비 절약 인기"},
    {"name": "가습기", "reason": "건조한 계절 필수 아이템"},
    {"name": "블루투스스피커", "reason": "캠핑/홈파티 시즌"},
    {"name": "노트북거치대", "reason": "재택근무 필수템"},
    {"name": "보조배터리", "reason": "외출 필수, 연중 수요"},
    {"name": "공기청정기", "reason": "미세먼지 시즌"},
    {"name": "로봇청소기", "reason": "스마트홈 트렌드"},
    {"name": "커피머신", "reason": "홈카페 인기 지속"},
    {"name": "애플워치", "reason": "건강관리 트렌드"},
    {"name": "닌텐도스위치", "reason": "게임 선물 인기"},
    {"name": "전동칫솔", "reason": "구강건강 관심 증가"},
    {"name": "안마기", "reason": "피로회복 아이템"},
    {"name": "드라이기", "reason": "헤어케어 필수템"},
]


def generate_hmac(method, url, secret_key, access_key):
    """HMAC 서명 생성"""
    path, *query = url.split("?")
    os_time = time.strftime('%y%m%dT%H%M%SZ', time.gmtime())

    if query:
        message = os_time + method + path + "?" + query[0]
    else:
        message = os_time + method + path

    signature = hmac.new(
        bytes(secret_key, 'utf-8'),
        bytes(message, 'utf-8'),
        hashlib.sha256
    ).hexdigest()

    return f"CEA algorithm=HmacSHA256, access-key={access_key}, signed-date={os_time}, signature={signature}"


def create_partner_link(coupang_url):
    """쿠팡 URL을 파트너스 링크로 변환"""
    try:
        api_url = "/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink"
        authorization = generate_hmac("POST", api_url, SECRET_KEY, ACCESS_KEY)

        headers = {
            "Authorization": authorization,
            "Content-Type": "application/json;charset=UTF-8"
        }

        data = {"coupangUrls": [coupang_url]}

        response = requests.post(
            DOMAIN + api_url,
            headers=headers,
            json=data,
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            if result.get("rCode") == "0" and result.get("data"):
                return result["data"][0].get("shortenUrl", "")

        return None

    except Exception as e:
        return None


def get_today_suggestion():
    """오늘의 추천 상품"""
    today_seed = int(datetime.now().strftime("%Y%m%d"))
    random.seed(today_seed)
    suggestion = random.choice(PRODUCT_SUGGESTIONS)
    random.seed()
    return suggestion


class CoupangPartnerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("쿠팡 파트너스 링크 생성기")
        self.root.geometry("600x800")
        self.root.minsize(500, 600)  # 최소 크기
        self.root.resizable(True, True)  # 크기 조절 가능

        # 스타일 설정
        style = ttk.Style()
        style.configure("TLabel", font=("맑은 고딕", 10))
        style.configure("TButton", font=("맑은 고딕", 10))
        style.configure("Header.TLabel", font=("맑은 고딕", 14, "bold"))

        self.create_widgets()

    def create_widgets(self):
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 제목
        title_label = ttk.Label(main_frame, text="쿠팡 파트너스 링크 생성기", style="Header.TLabel")
        title_label.pack(pady=(0, 20))

        # === 오늘의 추천 상품 ===
        recommend_frame = ttk.LabelFrame(main_frame, text="오늘의 추천 상품", padding="5")
        recommend_frame.pack(fill=tk.X, pady=(0, 10))

        suggestion = get_today_suggestion()
        self.recommend_name = suggestion["name"]

        self.recommend_label = ttk.Label(recommend_frame, text=f"'{suggestion['name']}' - {suggestion['reason']}", font=("맑은 고딕", 11))
        self.recommend_label.pack()

        btn_row = ttk.Frame(recommend_frame)
        btn_row.pack(pady=(5, 0))
        ttk.Button(btn_row, text="이 상품으로 검색", command=self.open_coupang_search).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_row, text="🔄 새로고침", command=self.refresh_suggestion).pack(side=tk.LEFT)

        # === 상품명 입력 ===
        name_frame = ttk.LabelFrame(main_frame, text="1. 상품명 입력", padding="5")
        name_frame.pack(fill=tk.X, pady=(0, 10))

        self.product_name = tk.StringVar(value=suggestion["name"])
        name_entry = ttk.Entry(name_frame, textvariable=self.product_name, width=50, font=("맑은 고딕", 11))
        name_entry.pack(fill=tk.X)

        # === 쿠팡 URL 입력 ===
        url_frame = ttk.LabelFrame(main_frame, text="2. 쿠팡 상품 URL 입력", padding="5")
        url_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(url_frame, text="쿠팡에서 상품 페이지 URL을 복사해서 붙여넣으세요", font=("맑은 고딕", 9)).pack(anchor=tk.W)

        self.coupang_url = tk.StringVar()
        url_entry = ttk.Entry(url_frame, textvariable=self.coupang_url, width=60, font=("맑은 고딕", 10))
        url_entry.pack(fill=tk.X, pady=(5, 0))

        # === 상품 설명 입력 ===
        desc_frame = ttk.LabelFrame(main_frame, text="3. 상품 설명 (선택사항)", padding="5")
        desc_frame.pack(fill=tk.X, pady=(0, 10))

        self.description = tk.Text(desc_frame, height=2, width=50, font=("맑은 고딕", 10))
        self.description.insert("1.0", "인기 급상승 아이템!\n- 품질 좋고 가성비 최고")
        self.description.pack(fill=tk.X)

        # === 해시태그 입력 ===
        tag_frame = ttk.LabelFrame(main_frame, text="4. 해시태그", padding="5")
        tag_frame.pack(fill=tk.X, pady=(0, 10))

        self.hashtags = tk.StringVar(value=f"#{suggestion['name']} #추천템 #가성비")
        tag_entry = ttk.Entry(tag_frame, textvariable=self.hashtags, width=50, font=("맑은 고딕", 10))
        tag_entry.pack(fill=tk.X)

        # === 변환 버튼 ===
        convert_btn = ttk.Button(main_frame, text="파트너스 링크 생성", command=self.convert_link)
        convert_btn.pack(pady=10)

        # === 결과 출력 ===
        result_frame = ttk.LabelFrame(main_frame, text="결과 (복사해서 사용하세요)", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)

        self.result_text = scrolledtext.ScrolledText(result_frame, height=15, width=60, font=("맑은 고딕", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # 복사 버튼
        btn_frame = ttk.Frame(result_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="결과 복사", command=self.copy_result).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="파일로 저장", command=self.save_to_file).pack(side=tk.LEFT)

    def open_coupang_search(self):
        """쿠팡 검색 페이지 열기"""
        import webbrowser
        keyword = quote(self.recommend_name)
        url = f"https://www.coupang.com/np/search?q={keyword}"
        webbrowser.open(url)

    def refresh_suggestion(self):
        """새로운 추천 상품으로 변경"""
        suggestion = random.choice(PRODUCT_SUGGESTIONS)
        self.recommend_name = suggestion["name"]
        self.recommend_label.config(text=f"'{suggestion['name']}' - {suggestion['reason']}")
        self.product_name.set(suggestion["name"])
        self.hashtags.set(f"#{suggestion['name']} #추천템 #가성비")

    def convert_link(self):
        """파트너스 링크 생성"""
        coupang_url = self.coupang_url.get().strip()

        if not coupang_url:
            messagebox.showwarning("경고", "쿠팡 URL을 입력해주세요!")
            return

        if "coupang.com" not in coupang_url:
            messagebox.showwarning("경고", "올바른 쿠팡 URL을 입력해주세요!")
            return

        # 로딩 표시
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", "링크 생성 중...")
        self.root.update()

        # 파트너스 링크 생성
        partner_link = create_partner_link(coupang_url)

        if partner_link:
            # 템플릿 생성
            product_name = self.product_name.get().strip() or "추천 상품"
            desc = self.description.get("1.0", tk.END).strip() or "인기 급상승 아이템!"
            tags = self.hashtags.get().strip() or "#추천템"

            template = f"""{product_name}

{desc}

가격/리뷰 확인👇
{partner_link}

"이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

{tags}"""

            self.result_text.delete("1.0", tk.END)
            self.result_text.insert("1.0", template)
            self.generated_template = template

            messagebox.showinfo("완료", "파트너스 링크가 생성되었습니다!")
        else:
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert("1.0", "링크 생성 실패. API 키를 확인해주세요.")
            messagebox.showerror("오류", "링크 생성에 실패했습니다.")

    def copy_result(self):
        """결과 클립보드에 복사"""
        result = self.result_text.get("1.0", tk.END).strip()
        if result:
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            messagebox.showinfo("복사 완료", "클립보드에 복사되었습니다!")

    def save_to_file(self):
        """결과를 파일로 저장"""
        result = self.result_text.get("1.0", tk.END).strip()
        if result:
            today = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(SCRIPT_DIR, f"쿠팡_포스팅_{today}.txt")

            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)

            messagebox.showinfo("저장 완료", f"파일이 저장되었습니다:\n{os.path.basename(filename)}")


def main():
    root = tk.Tk()
    app = CoupangPartnerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
