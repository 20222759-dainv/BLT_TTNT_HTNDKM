import cv2

for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        ret, frame = cap.read()
        print(f"Index {i}: {'Hoạt động' if ret else 'Không có tín hiệu'}")
        cap.release()
