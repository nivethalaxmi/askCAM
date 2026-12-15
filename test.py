import cv2, os

print("Video file exists:", os.path.exists("data/video.mp4"))

cap = cv2.VideoCapture(0)
print("Webcam opens:", cap.isOpened())
