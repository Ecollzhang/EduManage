"""图片处理工具"""
import os
from PIL import Image
from flask import current_app


def save_and_process_photo(file_storage, filename_prefix):
    """保存照片并生成缩略图，返回文件路径"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    photos_folder = os.path.join(upload_folder, 'photos')

    os.makedirs(photos_folder, exist_ok=True)

    # 原始文件
    ext = os.path.splitext(file_storage.filename)[1].lower()
    if ext not in ('.png', '.jpg', '.jpeg', '.gif'):
        ext = '.jpg'

    filename = f"{filename_prefix}{ext}"
    filepath = os.path.join(photos_folder, filename)

    # 保存原图
    file_storage.save(filepath)

    # 裁剪压缩为 1 寸照（295x413，约 200KB 以内）
    img = Image.open(filepath)
    img = img.convert('RGB')

    # 裁剪为 1 寸比例（3:4）
    target_ratio = 3 / 4
    w, h = img.size
    current_ratio = w / h

    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        offset = (w - new_w) // 2
        img = img.crop((offset, 0, offset + new_w, h))
    elif current_ratio < target_ratio:
        new_h = int(w / target_ratio)
        offset = (h - new_h) // 2
        img = img.crop((0, offset, w, offset + new_h))

    # 缩放到 1 寸大小（295x413）
    img = img.resize((295, 413), Image.LANCZOS)

    # 压缩到 200KB 以内
    thumb_filename = f"{filename_prefix}_thumb.jpg"
    thumb_filepath = os.path.join(photos_folder, thumb_filename)

    quality = 85
    while quality > 10:
        img.save(thumb_filepath, 'JPEG', quality=quality)
        if os.path.getsize(thumb_filepath) <= 200 * 1024:
            break
        quality -= 10

    return thumb_filepath
