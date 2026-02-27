import cv2
import os

video_path = "video.mp4"
image_dir = "top/images"
label_dir = "top/labels"
os.makedirs(image_dir, exist_ok=True)
os.makedirs(label_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)
img_id = 0

# Video FPS bilgisi
if not cap.isOpened():
    print(f"Hata: '{video_path}' açılamadı. Dosya mevcut mu? Yolu kontrol edin.")
    raise SystemExit(1)

fps = cap.get(cv2.CAP_PROP_FPS)
# Eğer FPS alınamazsa cap.get 0 dönebilir; sıfıra bölmeyi önlemek için güvenli bir fallback kullan
if fps is None or fps <= 0:
    print("Uyarı: Video FPS bilgisi alınamadı veya sıfır. Varsayılan olarak 1 FPS kullanılıyor.")
    fps = 1.0
frame_interval = max(1, int(round(fps)))  # 1 saniye = yaklaşık fps kadar frame atla

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break

    if frame_count % frame_interval == 0:
        img_path = os.path.join(image_dir, f"{img_id}.jpg")
        cv2.imwrite(img_path, frame)
        # Boş label dosyası oluştur
        label_path = os.path.join(label_dir, f"{img_id}.txt")
        with open(label_path, "w") as f:
            pass
        img_id += 1

    frame_count += 1

cap.release()
print(f"{img_id} frame çıkarıldı ve labels hazırlandı.")
