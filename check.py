import os
import cv2
from deepface import DeepFace

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "Car phaseII")

def asset_path(filename):
    return os.path.join(ASSET_DIR, filename)

# Load car images based on gender (filenames corrected to match actual files)
male_car_images = [
    cv2.imread(asset_path("man1.jpg")),
    cv2.imread(asset_path("man2.png")),
]

female_car_images = [
    cv2.imread(asset_path("girl1.jpg")),
    cv2.imread(asset_path("girl2.jpg")),
]

# Validate image loading
for i, img in enumerate(male_car_images):
    if img is None:
        print(f"Warning: Male car image {i+1} could not be loaded.")

for i, img in enumerate(female_car_images):
    if img is None:
        print(f"Warning: Female car image {i+1} could not be loaded.")

def detect_gender_and_show_cars():
    cap = cv2.VideoCapture(0)

    car_images = []
    current_car_index = 0
    last_switch_time = 0
    car_display_interval = 2.0  # seconds between car image switches
    last_gender = None

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break

        try:
            # Detect face and classify gender
            result = DeepFace.analyze(frame, actions=['gender'], enforce_detection=False)

            # Handle the case where multiple faces are detected
            if isinstance(result, list):
                result = result[0]

            # Extract gender
            gender = result.get("dominant_gender", "Unknown")

            # Update car images list if gender changed
            if gender != last_gender:
                last_gender = gender
                current_car_index = 0
                if gender == "Man":
                    car_images = male_car_images
                elif gender == "Woman":
                    car_images = female_car_images
                else:
                    car_images = []

            # Display gender on the webcam frame
            cv2.putText(frame, f"Gender: {gender}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow("Face Detection", frame)

            # Cycle through car images on a timer (non-blocking)
            # Fixed: replaced blocking cv2.waitKey(1000) loop with time-based switching
            if car_images:
                current_time = cv2.getTickCount() / cv2.getTickFrequency()
                if current_time - last_switch_time >= car_display_interval:
                    car_image = car_images[current_car_index % len(car_images)]
                    if car_image is not None:
                        cv2.imshow(f"{gender} Car Viewer", car_image)
                    else:
                        print(f"Warning: Car image {current_car_index + 1} could not be loaded.")
                    current_car_index += 1
                    last_switch_time = current_time

        except ValueError as e:
            print(f"Error: {e}. Please ensure a face is visible in the frame.")
            cv2.putText(frame, "No Face Detected", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.imshow("Face Detection", frame)

        except Exception as e:
            print(f"Unexpected error: {e}")

        # Exit on 'q' key press (non-blocking: 1ms wait)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    detect_gender_and_show_cars()
