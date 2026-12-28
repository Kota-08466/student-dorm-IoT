import serial
import csv
from datetime import datetime
import time
import os

# --- 設定項目 ---
SERIAL_PORT = 'COM7' 
BAUD_RATE = 9600

# logger.py と同じフォルダーにある sensor_data.csv の絶対パスを確実に取得
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, 'sensor_data.csv')

def main():
    print(f"保存先ファイル: {CSV_FILE}")
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
        print(f"シリアルポート {SERIAL_PORT} に接続しました。")
        time.sleep(2)
        
        file_exists = os.path.exists(CSV_FILE)

        # buffering=1 (行バッファリング) を指定して書き込みを即時反映
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8', buffering=1) as f:
            writer = csv.writer(f)
            
            if not file_exists:
                writer.writerow(["timestamp", "odor", "temp", "humidity", "pressure"])
                f.flush()
                print("新しいCSVファイルを作成し、ヘッダーを書き込みました。")

            print("データ記録を開始します... (Ctrl+C で停止)")
            
            while True:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    
                    if not line or line.startswith("odor") or line.startswith("Error"):
                        continue
                    
                    parts = line.split(',')
                    if len(parts) == 4:
                        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        row = [now_str] + parts
                        
                        writer.writerow(row)
                        f.flush() # ディスクへ即座に反映
                        os.fsync(f.fileno()) # OSのキャッシュも強制フラッシュ
                        
                        print(f"[{now_str}] 保存成功: におい={parts[0]}, 気温={parts[1]}℃, 湿度={parts[2]}%, 気圧={parts[3]}hPa")
                        
    except serial.SerialException as e:
        print(f"シリアル通信エラー: {e}")
    except KeyboardInterrupt:
        print("\n記録を停止しました。")

if __name__ == '__main__':
    main()
