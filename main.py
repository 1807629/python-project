"""实践二：图片隐写术——把秘密藏进像素。"""

import os
from steganography import hide_message, extract_message, compare_images


print("=" * 48)
print("        图片隐写术：把秘密藏进像素")
print("=" * 48)

while True:
    print("\n1. 把文字藏进图片")
    print("2. 从图片中读取秘密")
    print("0. 退出程序")

    choice = input("\n请选择：").strip()

    if choice == "1":
        input_path = input("原图片路径：").strip()

        if not os.path.exists(input_path):
            print("没有找到这张图片。")
            continue

        message = input("要隐藏的秘密：")
        output_path = "secret_image.png"

        success, message_bytes, used_bits = hide_message(
            input_path, output_path, message
        )

        if not success:
            print("图片太小，无法隐藏这么长的消息。")
            continue

        changed, total, max_change = compare_images(
            input_path, output_path
        )

        print("\n隐藏成功！")
        print("输出图片：", output_path)
        print("消息大小：", message_bytes, "字节")
        print("写入位数：", used_bits)
        print("发生变化的颜色通道：", changed, "/", total)
        print("单个颜色值最大变化：", max_change)
        print("\n肉眼观察原图和新图，通常几乎看不出区别。")
        print("注意：隐写结果必须保存为 PNG，不要再转成 JPG。")

    elif choice == "2":
        image_path = input("秘密图片路径：").strip()

        if not os.path.exists(image_path):
            print("没有找到这张图片。")
            continue

        message = extract_message(image_path)

        if message is None:
            print("\n没有检测到由本程序隐藏的信息。")
        else:
            print("\n发现隐藏信息：")
            print(message)

    elif choice == "0":
        print("程序结束。")
        break

    else:
        print("请输入 0、1 或 2。")
