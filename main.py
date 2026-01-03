import pexpect
import sys
import time
import select  # 新增這個模組，用來偵測有沒有人打字

# --- 設定區 ---
HOST = "fss.twcos.com"
PORT = "5000"
USER_ID = "light"
USER_PASS = "yeah31212"
KEEP_ALIVE_INTERVAL = 300

def main():
    print(f"準備連線至 {HOST}:{PORT} ...")

    child = pexpect.spawn(
        f'telnet {HOST} {PORT}', 
        encoding='big5hkscs',      
        codec_errors='replace'
    )

    child.logfile = sys.stdout

    try:
        # --- 自動登入流程 ---
        print("\n[系統] 正在處理 Ctrl+C 驗證...")
        child.expect(['Ctrl\+ c'], timeout=10) 
        child.send('\x03')
        child.sendline('')

        child.expect(['英文名字', 'login:'], timeout=10)
        child.sendline(USER_ID)

        child.expect(['密碼', 'Password:'], timeout=10)
        child.sendline(USER_PASS)

        print("\n[系統] 登入完成。你可以隨時輸入指令，腳本也會同時運作...")
        
        last_action_time = time.time()

        # --- 主循環 ---
        while True:
            # ==========================================
            # 1. 檢查是否有「使用者手動輸入」 (新增的部分)
            # ==========================================
            # select 檢查 sys.stdin (鍵盤) 是否有資料，等待時間 0 秒 (立刻返回)
            if select.select([sys.stdin], [], [], 0)[0]:
                # 讀取一行輸入，並去除前後空白
                user_input = sys.stdin.readline().strip()
                if user_input:
                    # 如果使用者打了字，就送給 Server
                    # print(f"[手動] 發送: {user_input}") # logfile 已經會印了，這行可省略
                    child.sendline(user_input)

            # ==========================================
            # 2. 自動監聽與掛機邏輯
            # ==========================================
            try:
                # 這裡 timeout 設短一點 (0.5秒)，讓鍵盤輸入反應靈敏一點
                index = child.expect(['rr', '> '], timeout=0.5)
                
                if index == 0:
                    print("\n[觸發] 抓到了！有人丟 rr 進來了！")
                    child.sendline('rows kennyboy')
                elif index == 1:
                    pass

            except pexpect.TIMEOUT:
                pass

            # ==========================================
            # 3. 心跳包邏輯
            # ==========================================
            current_time = time.time()
            if current_time - last_action_time > KEEP_ALIVE_INTERVAL:
                print(f"\n[系統] 5 分鐘到了，送出 'l'")
                child.sendline('l')
                last_action_time = current_time

    except pexpect.EOF:
        print("\n[錯誤] 伺服器斷開連線")
    except KeyboardInterrupt:
        print("\n[結束] 使用者手動停止程式")
    finally:
        child.close()

if __name__ == "__main__":
    main()