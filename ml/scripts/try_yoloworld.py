import cv2
import os
import tkinter as tk
from tkinter import filedialog
import matplotlib.pyplot as plt
from ultralytics import YOLOWorld

# 1. Danh sách 200 class thực phẩm phổ biến
FOOD_CLASSES = [
    "apple", "banana", "orange", "mango", "pineapple", "watermelon", "cantaloupe", "grape", "strawberry",
    "blueberry", "raspberry", "blackberry", "cherry", "peach", "pear", "plum", "apricot", "kiwi",
    "dragon fruit", "papaya", "coconut", "lemon", "lime", "grapefruit", "pomegranate", "fig", "date",
    "avocado", "tomato", "cucumber", "bell pepper", "chili pepper", "potato", "sweet potato", "carrot", 
    "onion", "garlic", "ginger", "cabbage", "bok choy", "lettuce", "spinach", "kale", "broccoli", 
    "cauliflower", "celery", "asparagus", "zucchini", "eggplant", "pumpkin", "squash", "corn", "peas", 
    "green beans", "mushroom", "radish", "beetroot", "turnip", "bittermelon", "okra", "snow peas", 
    "bean sprouts", "bamboo shoots", "chicken breast", "chicken thigh", "chicken wings", "beef steak", 
    "ground beef", "pork chop", "pork belly", "bacon", "ham", "sausage", "lamb chop", "salmon", "tuna", 
    "shrimp", "crab", "lobster", "squid", "fish fillet", "whole fish", "oyster", "clam", "mussel",
    "egg", "milk", "cheese", "yogurt", "butter", "cream", "sour cream", "tofu", "bread", "baguette", 
    "croissant", "bagel", "tortilla", "rice", "pasta", "spaghetti", "noodles", "instant noodles", 
    "flour", "oats", "cereal", "quinoa", "canned food", "canned tuna", "canned beans", "canned corn", 
    "canned tomato", "canned fruit", "canned soup", "canned meat", "packaged snack", "potato chips", 
    "biscuit", "cookie", "chocolate bar", "candy", "instant coffee", "tea bag", "bottled water", 
    "soda can", "juice box", "milk carton", "olive oil", "vegetable oil", "soy sauce", "fish sauce", 
    "ketchup", "mayonnaise", "mustard", "salt", "sugar", "black pepper", "honey", "jam", "peanut butter",
    "frozen pizza", "frozen dumplings", "frozen vegetables", "frozen fries", "ice cream", "sandwich", 
    "burger", "hot dog", "pizza", "sushi", "dumpling", "spring roll", "fried rice", "nut", "almond", 
    "cashew", "peanut", "walnut", "raisin", "dried fruit", "seaweed", "kimchi", "pickle", "olive", 
    "capers", "tofu", "tempeh", "seitan"
]

def main():
    # 2. Khởi tạo model
    print("Đang tải model YOLO-World (lần đầu sẽ mất vài giây để tải)...")
    model = YOLOWorld("yolov8s-worldv2.pt")
    model.set_classes(FOOD_CLASSES)
    print("Tải model thành công!")

    # 3. Mở hộp thoại chọn file ảnh
    print("Vui lòng chọn một ảnh từ máy tính...")
    root = tk.Tk()
    root.withdraw() # Ẩn cửa sổ tkinter chính
    image_path = filedialog.askopenfilename(
        title="Chọn ảnh để nhận diện",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
    )

    if not image_path:
        print("Bạn chưa chọn ảnh nào. Thoát chương trình.")
        return

    print(f"Đang xử lý: {image_path}")

    # 4. Chạy inference
    # conf=0.25 là ngưỡng tin cậy, iou=0.45 để lọc các box trùng lặp
    results = model.predict(image_path, conf=0.25, iou=0.45, imgsz=640, verbose=False)

    # 5. Hiển thị kết quả
    annotated_img = results[0].plot() # Vẽ bounding box
    annotated_img_rgb = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB)

    plt.figure(figsize=(12, 8))
    plt.imshow(annotated_img_rgb)
    plt.axis('off')
    plt.title(f"YOLO-World: {os.path.basename(image_path)}")
    plt.show()

    # 6. In danh sách vật thể
    print("\n--- CÁC VẬT THỂ ĐƯỢC PHÁT HIỆN ---")
    if len(results[0].boxes) == 0:
        print("Không tìm thấy vật thể nào trong danh sách class.")
    else:
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = model.names[cls_id]
            print(f"  - {label} (Độ tin cậy: {conf:.2f})")

if __name__ == "__main__":
    main()