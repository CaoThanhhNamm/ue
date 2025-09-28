import os
import time
import subprocess

CONFIG_DIR = "/home/truc/UERANSIM/config"
run_files = set()

def run_ueransim_with_config(file_path):
    try:
        file_name = os.path.basename(file_path)

        # Nếu là gNB thì bỏ qua
        if file_name == "open5gs-gnb.yaml":
            print(f"⏩ Bỏ qua file cấu hình gNB: {file_name}")
            return

        log_file = os.path.splitext(file_path)[0] + ".log"
        print(f"▶️ Khởi động UERANSIM UE với config {file_name}, log → {log_file}")

        with open(log_file, "w") as lf:
            process = subprocess.Popen(
                ["sudo", "/home/truc/UERANSIM/build/nr-ue", "-c", file_path],
                stdout=lf,
                stderr=lf,
                text=True
            )
        print(f"✅ Đã khởi chạy UERANSIM UE {file_name}, PID={process.pid}")

    except Exception as e:
        print(f"❌ Exception khi chạy UERANSIM: {e}")

def main():
    print(f"🔍 Bắt đầu theo dõi thư mục {CONFIG_DIR} để chạy UERANSIM ...")
    while True:
        try:
            files = [f for f in os.listdir(CONFIG_DIR) if f.endswith(".yaml")]
            for f in files:
                full_path = os.path.join(CONFIG_DIR, f)
                if full_path not in run_files:
                    run_ueransim_with_config(full_path)
                    run_files.add(full_path)
        except Exception as e:
            print(f"❌ Lỗi khi theo dõi thư mục: {e}")

        time.sleep(0.1)

if __name__ == "__main__":
    main()

