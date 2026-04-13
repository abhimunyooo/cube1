import cv2
import numpy as np
from collections import Counter


class CubeScanner:
    def __init__(self):
        # Define color ranges in HSV for Rubik's cube colors
        # These values may need adjustment based on lighting conditions
        self.color_ranges = {
            "W": ([0, 0, 200], [180, 30, 255]),  # White
            "Y": ([20, 100, 100], [30, 255, 255]),  # Yellow
            "R": ([0, 100, 100], [10, 255, 255]),  # Red (lower range)
            "R2": ([160, 100, 100], [180, 255, 255]),  # Red (upper range)
            "O": ([10, 100, 100], [20, 255, 255]),  # Orange
            "G": ([40, 50, 50], [80, 255, 255]),  # Green
            "B": ([100, 100, 100], [130, 255, 255]),  # Blue
        }

    def detect_color(self, hsv_pixel):
        """Detect color based on HSV values"""
        h, s, v = hsv_pixel

        # Check white (high value, low saturation)
        if v > 200 and s < 30:
            return "W"

        # Check yellow
        if 20 <= h <= 30 and s > 100 and v > 100:
            return "Y"

        # Check red (two ranges)
        if ((0 <= h <= 10) or (160 <= h <= 180)) and s > 100 and v > 100:
            return "R"

        # Check orange
        if 10 <= h <= 20 and s > 100 and v > 100:
            return "O"

        # Check green
        if 40 <= h <= 80 and s > 50 and v > 50:
            return "G"

        # Check blue
        if 100 <= h <= 130 and s > 100 and v > 100:
            return "B"

        # Default to white if unsure
        return "W"

    def scan_face_from_frame(self, frame):
        """
        Scan a single face from a camera frame
        Returns a 3x3 matrix of colors
        """
        # Resize frame for easier processing
        height, width = frame.shape[:2]
        size = min(height, width)
        start_x = (width - size) // 2
        start_y = (height - size) // 2
        cropped = frame[start_y : start_y + size, start_x : start_x + size]

        # Divide into 3x3 grid
        cell_height = size // 3
        cell_width = size // 3

        result = []

        for i in range(3):
            row = []
            for j in range(3):
                # Get cell region
                y1 = i * cell_height
                y2 = (i + 1) * cell_height
                x1 = j * cell_width
                x2 = (j + 1) * cell_width

                cell = cropped[y1:y2, x1:x2]

                # Convert to HSV
                hsv_cell = cv2.cvtColor(cell, cv2.COLOR_BGR2HSV)

                # Sample multiple points in the cell for better accuracy
                samples = []
                step_y = max(1, cell_height // 3)
                step_x = max(1, cell_width // 3)

                for y in range(0, cell_height, step_y):
                    for x in range(0, cell_width, step_x):
                        if y < cell.shape[0] and x < cell.shape[1]:
                            samples.append(hsv_cell[y, x])

                # Determine most common color in the cell
                if samples:
                    colors = [self.detect_color(sample) for sample in samples]
                    # Use the most common color
                    most_common = Counter(colors).most_common(1)[0][0]
                    row.append(most_common)
                else:
                    row.append("W")  # Default to white

            result.append(row)

        return result

    def draw_grid(self, frame):
        """Draw a 3x3 grid on the frame to guide the user"""
        height, width = frame.shape[:2]
        size = min(height, width)
        start_x = (width - size) // 2
        start_y = (height - size) // 2

        # Draw outer square
        cv2.rectangle(
            frame,
            (start_x, start_y),
            (start_x + size, start_y + size),
            (255, 255, 255),
            2,
        )

        # Draw grid lines
        cell_size = size // 3
        for i in range(1, 3):
            # Horizontal lines
            cv2.line(
                frame,
                (start_x, start_y + i * cell_size),
                (start_x + size, start_y + i * cell_size),
                (255, 255, 255),
                2,
            )
            # Vertical lines
            cv2.line(
                frame,
                (start_x + i * cell_size, start_y),
                (start_x + i * cell_size, start_y + size),
                (255, 255, 255),
                2,
            )

        return frame

    def scan_all_faces(self):
        """
        Scan all 6 faces of the cube
        Returns a dictionary with face names as keys and 3x3 matrices as values
        """
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Could not open camera")

        faces = {}
        face_order = ["U", "R", "F", "D", "L", "B"]
        face_names = {
            "U": "Up (White)",
            "R": "Right (Red)",
            "F": "Front (Green)",
            "D": "Down (Yellow)",
            "L": "Left (Orange)",
            "B": "Back (Blue)",
        }

        current_face_idx = 0

        print("Starting cube scan...")
        print("Show each face to the camera when ready")
        print("Press 'c' to capture current face")
        print("Press 'q' to quit")

        while current_face_idx < len(face_order):
            face = face_order[current_face_idx]

            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break

            # Draw grid and instructions
            display_frame = frame.copy()
            display_frame = self.draw_grid(display_frame)

            # Add instructions
            cv2.putText(
                display_frame,
                f"Show {face_names[face]} face",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                display_frame,
                f"Faces done: {current_face_idx}/{len(face_order)}",
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                display_frame,
                "Press 'c' to capture, 'q' to quit",
                (10, display_frame.shape[0] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Cube Scanner", display_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("c"):
                # Capture the face
                face_matrix = self.scan_face_from_frame(frame)
                faces[face] = face_matrix
                print(f"Captured {face_names[face]} face:")
                for row in face_matrix:
                    print(" ".join(row))
                current_face_idx += 1

                # Show confirmation
                ret, frame = cap.read()
                if ret:
                    confirmation_frame = frame.copy()
                    cv2.putText(
                        confirmation_frame,
                        "Face Captured!",
                        (
                            confirmation_frame.shape[1] // 2 - 100,
                            confirmation_frame.shape[0] // 2,
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        2,
                        (0, 255, 0),
                        3,
                    )
                    cv2.imshow("Cube Scanner", confirmation_frame)
                    cv2.waitKey(1000)  # Show for 1 second

            elif key == ord("q"):
                print("Scanning cancelled by user")
                break

        cap.release()
        cv2.destroyAllWindows()

        if len(faces) == 6:
            print("All faces scanned successfully!")
            return faces
        else:
            print(f"Only scanned {len(faces)} faces. Need all 6.")
            return None


# Test function
if __name__ == "__main__":
    scanner = CubeScanner()
    # Uncomment the following line to test with actual camera
    # faces = scanner.scan_all_faces()
    # if faces:
    #     print("Scanned faces:", faces)
