import qrcode
import csv
import os

def generate_qr_from_csv(csv_file):
    output_dir = "danin_qr"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 漢字の役職を数字に変換するリスト
    role_map = {
        "主催": "0", "副主催": "1", "助手": "2", "キャスト": "3",
        "照明": "4", "音響": "5", "運営（広報）": "6", "運営（運営）": "7",
        "大道具": "8", "衣装": "9"
    }

    try:
        with open(csv_file, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row['name']
                role_input = row['role']
                # 文字列を数値に変換（intに変える）
                order_num = int(row['oeder'])
                age_num = int(row['age'])

                # 役職が漢字なら数字に変換、数字ならそのまま
                role_code = role_map.get(role_input, role_input)

                # 加盟順を10からに調整 (+9)
                new_order = order_num + 10
                
                # 個人コード生成
                member_code = f"{age_num % 100:02d}{role_code}{new_order:02d}"

                # QR作成
                qr = qrcode.make(member_code)
                file_path = os.path.join(output_dir, f"{member_code}_{name}.png")
                qr.save(file_path)
                print(f"作成完了！ {name} さん（コード: {member_code}）")
        
        print("\n★【祝！】ついにQRコードがすべて完成しました！★")

    except Exception as e:
        print(f"エラーが発生しました: {e}")

# 実行
generate_qr_from_csv("members.csv")