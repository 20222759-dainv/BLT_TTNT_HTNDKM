import cv2
import numpy as np
import os
from face_recognition.face_embedding import FaceEmbedding  # Đảm bảo đã import đúng

class FaceRecognitionModel:
    def __init__(self, faces_dir="faces"):
        # Khởi tạo FaceEmbedding để phát hiện khuôn mặt và trích xuất embedding
        self.face_embedding = FaceEmbedding()
        # Từ điển lưu trữ embeddings của các sinh viên, key là student_id dưới dạng string
        self.known_embeddings = {}
        self.faces_dir = faces_dir
        # Tải các embeddings đã lưu
        self.load_known_faces(faces_dir)

    def detect_faces(self, frame):
        """
        Phát hiện khuôn mặt trong ảnh sử dụng Haar Cascade từ FaceEmbedding.
        :param frame: Ảnh đầu vào (BGR).
        :return: (list_faces, list_boxes)
                 faces: list ảnh khuôn mặt cắt ra,
                 boxes: list tuple (x,y,w,h) vùng khuôn mặt.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        detected_faces = self.face_embedding.detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        faces = []
        boxes = []
        for (x, y, w, h) in detected_faces:
            face_img = frame[y:y + h, x:x + w]
            faces.append(face_img)
            boxes.append((x, y, w, h))
        return faces, boxes

    def save_face_and_embedding(self, student_id, face_images, embeddings):
        """
        Lưu ảnh khuôn mặt và embeddings tương ứng vào thư mục của sinh viên.
        :param student_id: ID sinh viên (string hoặc int).
        :param face_images: List các ảnh khuôn mặt (numpy arrays).
        :param embeddings: List hoặc numpy array các embedding tương ứng.
        :return: (bool, str) thông báo thành công hoặc lỗi.
        """
        student_folder = os.path.join(self.faces_dir, str(student_id))
        os.makedirs(student_folder, exist_ok=True)

        # Lưu ảnh khuôn mặt
        for idx, img in enumerate(face_images):
            img_path = os.path.join(student_folder, f"{idx}.jpg")
            cv2.imwrite(img_path, img)

        # Lưu embeddings dưới dạng file .npy
        embeddings_array = np.array(embeddings)
        np.save(os.path.join(student_folder, "embeddings.npy"), embeddings_array)

        # Cập nhật ngay trong bộ nhớ để nhận diện tức thì
        self.known_embeddings[str(student_id)] = embeddings_array
        print(f"[INFO] Đã lưu {len(face_images)} ảnh và embeddings cho sinh viên {student_id}")
        return True, f"Đã lưu {len(face_images)} ảnh và embeddings cho sinh viên {student_id}"

    def load_known_faces(self, faces_dir):
        """
        Tải embeddings đã lưu trong thư mục faces_dir.
        """
        if not os.path.exists(faces_dir):
            print(f"[WARNING] Folder '{faces_dir}' không tồn tại!")
            return
        for student_id in os.listdir(faces_dir):
            folder = os.path.join(faces_dir, student_id)
            emb_path = os.path.join(folder, "embeddings.npy")
            if os.path.exists(emb_path):
                embeddings = np.load(emb_path)
                print(f"[INFO] Loaded embeddings for {student_id}, shape: {embeddings.shape}")
                self.known_embeddings[str(student_id)] = embeddings
            else:
                print(f"[WARNING] Không tìm thấy embeddings.npy cho {student_id}")

    def detect_and_get_embedding(self, frame):
        """
        Phát hiện khuôn mặt và trích xuất embedding từ ảnh.
        :param frame: Ảnh đầu vào (BGR).
        :return: (embedding, frame_with_box) hoặc (None, None) nếu không phát hiện.
        """
        faces, boxes = self.detect_faces(frame)
        if len(faces) == 0:
            return None, None
        # Chỉ lấy khuôn mặt đầu tiên
        embedding = self.face_embedding.get_embedding(faces[0])
        # Vẽ hộp bao quanh tất cả khuôn mặt phát hiện được
        for (x, y, w, h) in boxes:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return embedding, frame

    def recognize_face(self, embedding, threshold=0.8):
        """
        So sánh embedding mới với tất cả embedding đã lưu, tìm người gần nhất.
        :param embedding: embedding mới (numpy array).
        :param threshold: ngưỡng khoảng cách nhỏ nhất để nhận diện.
        :return: (student_id, distance) nếu nhận diện thành công,
                 (None, None) nếu không nhận diện được.
        """
        if embedding is None or len(self.known_embeddings) == 0:
            return None, None

        min_dist = float('inf')
        identity = None
        for student_id, embeddings in self.known_embeddings.items():
            # Tính khoảng cách Euclidean đến tất cả embeddings của sinh viên đó, lấy min
            dists = np.linalg.norm(embeddings - embedding, axis=1)
            dist = dists.min()
            if dist < min_dist:
                min_dist = dist
                identity = student_id

        if min_dist < threshold:
            return identity, min_dist
        else:
            return None, None

    def identify_student(self, camera_id=0):
        """
        Mở webcam, nhận diện khuôn mặt và trả về MSSV nếu nhận diện thành công.
        """
        print("[INFO] Mở webcam để nhận diện khuôn mặt...")

        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print("[ERROR] Không thể mở webcam.")
            return None

        ret, frame = cap.read()
        cap.release()

        if not ret:
            print("[ERROR] Không thể đọc frame từ webcam.")
            return None

        # Trích xuất embedding từ frame
        embedding, frame_with_box = self.detect_and_get_embedding(frame)
        if embedding is None:
            print("[WARNING] Không phát hiện khuôn mặt.")
            return None

        # Nhận diện khuôn mặt
        student_id, distance = self.recognize_face(embedding)

        if student_id:
            print(f"[SUCCESS] Nhận diện thành công: MSSV = {student_id}, khoảng cách = {distance:.4f}")
            return student_id
        else:
            print("[INFO] Không nhận diện được khuôn mặt.")
            return None
