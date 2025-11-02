import cv2
import mediapipe as mp
import numpy as np

class SitUpCounter:
    def __init__(self):
        # Initialize MediaPipe
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Counter variables
        self.count = 0
        self.stage = None  # "down" or "up"
        self.is_running = False
        self.cap = None
        self.status_message = "Press 'S' to START"
        self.status_color = (170, 170, 170)  # Gray
        
        # Button state
        self.button_rect = None
        
    def calculate_angle(self, a, b, c):
        """Calculate angle between three points"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - \
                  np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
            
        return angle
    
    def draw_ui_overlay(self, frame):
        """Draw UI elements on the frame"""
        height, width = frame.shape[:2]
        
        # Create a semi-transparent overlay for the top section
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, 180), (30, 30, 30), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Draw "SIT-UPS" title
        cv2.putText(frame, "SIT-UPS", (width//2 - 150, 50),
                    cv2.FONT_HERSHEY_DUPLEX, 2, (255, 255, 255), 3)
        
        # Draw the count (big number)
        count_text = str(self.count)
        text_size = cv2.getTextSize(count_text, cv2.FONT_HERSHEY_DUPLEX, 5, 8)[0]
        text_x = (width - text_size[0]) // 2
        cv2.putText(frame, count_text, (text_x, 140),
                    cv2.FONT_HERSHEY_DUPLEX, 5, (0, 255, 0), 8)
        
        # Draw status message at bottom
        status_y = height - 80
        cv2.putText(frame, self.status_message, (20, status_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, self.status_color, 2)
        
        # Draw button
        button_text = "RESET (R)" if self.is_running else "START (S)"
        button_color = (0, 0, 200) if self.is_running else (0, 170, 0)
        button_width = 200
        button_height = 60
        button_x = width - button_width - 20
        button_y = height - button_height - 20
        
        cv2.rectangle(frame, (button_x, button_y), 
                     (button_x + button_width, button_y + button_height),
                     button_color, -1)
        cv2.rectangle(frame, (button_x, button_y), 
                     (button_x + button_width, button_y + button_height),
                     (255, 255, 255), 2)
        
        # Button text
        text_size = cv2.getTextSize(button_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        text_x = button_x + (button_width - text_size[0]) // 2
        text_y = button_y + (button_height + text_size[1]) // 2
        cv2.putText(frame, button_text, (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw keyboard instructions
        cv2.putText(frame, "Q: Quit", (20, height - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        return frame
    
    def process_frame(self, frame):
        """Process video frame and detect sit-ups"""
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Convert to RGB
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        
        # Detect pose
        results = self.pose.process(image)
        
        # Convert back to BGR
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        if self.is_running and results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            # Get shoulder positions (both sides)
            left_shoulder = np.array([
                landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y
            ])
            right_shoulder = np.array([
                landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y
            ])
            
            # Get knee positions (both sides)
            left_knee = np.array([
                landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].y
            ])
            right_knee = np.array([
                landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE.value].y
            ])
            
            # Calculate distances from each shoulder to each knee
            # Use the minimum distance (the visible side)
            dist_left = np.linalg.norm(left_shoulder - left_knee)
            dist_right = np.linalg.norm(right_shoulder - right_knee)
            distance = min(dist_left, dist_right)
            
            # Sit-up detection logic based on distance
            # Large distance = lying down (shoulders far from knees)
            # Small distance = sitting up (shoulders close to knees)
            if distance > 0.35:  # Lying down
                self.stage = "down"
                self.status_message = "Go UP!"
                self.status_color = (0, 100, 255)  # Orange
            if distance < 0.22 and self.stage == "down":  # Sitting up
                self.stage = "up"
                self.count += 1
                self.status_message = "Good! Keep going!"
                self.status_color = (0, 255, 0)  # Green
            
            # Draw pose landmarks
            self.mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2)
            )
            
            # Display distance on screen
            cv2.putText(image, f'Distance: {distance:.2f}', (10, 220),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        return image
    
    def toggle_counter(self):
        """Start or reset the counter"""
        if not self.is_running:
            # Start
            self.is_running = True
            self.count = 0
            self.stage = None
            self.status_message = "Get into position..."
            self.status_color = (255, 170, 0)  # Blue
        else:
            # Reset
            self.is_running = False
            self.count = 0
            self.stage = None
            self.status_message = "Press 'S' to START"
            self.status_color = (170, 170, 170)  # Gray
    
    def run(self):
        """Main loop"""
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("Error: Cannot access camera")
            return
        
        cv2.namedWindow("Sit-Up Counter", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Sit-Up Counter", 1024, 768)
        
        print("Sit-Up Counter Started!")
        print("Controls:")
        print("  S - Start/Stop counter")
        print("  R - Reset counter")
        print("  Q - Quit")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Process frame
            processed_frame = self.process_frame(frame)
            
            # Draw UI overlay
            display_frame = self.draw_ui_overlay(processed_frame)
            
            # Display
            cv2.imshow("Sit-Up Counter", display_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                break
            elif key == ord('s') or key == ord('S'):
                self.toggle_counter()
            elif key == ord('r') or key == ord('R'):
                self.count = 0
                self.stage = None
                self.status_message = "Counter reset!"
                self.status_color = (255, 170, 0)
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        self.pose.close()

def main():
    app = SitUpCounter()
    app.run()

if __name__ == "__main__":
    main()

