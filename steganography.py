"""LSB 图片隐写：把文字藏进 RGB 像素的最低位。"""

from PIL import Image
from text_codec import text_to_bits, bits_to_text

# 用一小段固定的 0/1 作为“秘密图片”的识别标记。
MAGIC_BITS = "1010110011010011"
LENGTH_BITS = 32
HEADER_BITS = len(MAGIC_BITS) + LENGTH_BITS


def set_last_bit(value, bit):
    """让一个颜色值的奇偶性与 bit 一致，每次最多只改变 1。"""
    target = int(bit)

    if value % 2 == target:
        return value

    if target == 1:
        return value + 1

    return value - 1


def hide_message(input_path, output_path, message):
    """把 message 隐藏到图片中，并保存为 PNG。"""
    image = Image.open(input_path).convert("RGB")
    pixels = list(image.getdata())

    message_bits = text_to_bits(message)
    message_bytes = len(message.encode("utf-8"))
    length_bits = format(message_bytes, "032b")

    # 图片最前面先藏“识别标记”和“消息长度”，再藏真正的消息。
    all_bits = MAGIC_BITS + length_bits + message_bits

    capacity = len(pixels) * 3
    if len(all_bits) > capacity:
        return False, 0, 0

    new_pixels = []
    bit_index = 0

    for pixel in pixels:
        r, g, b = pixel
        colors = [r, g, b]

        for i in range(3):
            if bit_index < len(all_bits):
                colors[i] = set_last_bit(colors[i], all_bits[bit_index])
                bit_index += 1

        new_pixels.append(tuple(colors))

    # 创建一张新的空白图像，大小与输入图像相同，颜色模式为 RGB
    hidden_image = Image.new("RGB", image.size)
    # 将 new_pixels 中的像素数据写入新创建的图像
    hidden_image.putdata(new_pixels)
    hidden_image.save(output_path, "PNG")

    return True, message_bytes, bit_index


def extract_message(image_path):
    """从图片的最低位中恢复隐藏文字；没有秘密时返回 None。"""
    image = Image.open(image_path).convert("RGB")
    pixels = list(image.getdata())

    bits = ""
    for r, g, b in pixels:
        bits += str(r % 2)
        bits += str(g % 2)
        bits += str(b % 2)

    # 先检查这是不是由本程序生成的秘密图片。
    if bits[:len(MAGIC_BITS)] != MAGIC_BITS:
        return None

    start = len(MAGIC_BITS)
    length_bits = bits[start:start + LENGTH_BITS]
    #将一个由二进制字符组成的字符串转换为十进制整数。
    message_bytes = int(length_bits, 2)

    message_start = HEADER_BITS
    message_end = message_start + message_bytes * 8

    if message_end > len(bits):
        return None

    message_bits = bits[message_start:message_end]
    return bits_to_text(message_bits)


def compare_images(original_path, hidden_path):
    """统计隐写前后有多少个 RGB 通道发生了变化。"""
    image1 = Image.open(original_path).convert("RGB")
    image2 = Image.open(hidden_path).convert("RGB")

    pixels1 = list(image1.getdata())
    pixels2 = list(image2.getdata())

    changed = 0
    max_change = 0

    for p1, p2 in zip(pixels1, pixels2):
        for v1, v2 in zip(p1, p2):
            diff = abs(v1 - v2)

            if diff > 0:
                changed += 1

            if diff > max_change:
                max_change = diff

    total_channels = len(pixels1) * 3
    return changed, total_channels, max_change
