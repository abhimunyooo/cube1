# Rubik's Cube Solver

A Python application to emulate and solve 3x3 Rubik's cubes using:
- OpenCV for face scanning
- Streamlit for interactive interface
- Kociemba algorithm for solving (under 20 moves)
- Custom cube representation with move logic

## Features

- Interactive 3D cube visualization (using colored grids)
- Scan cube faces using webcam
- Manual editing of cube state
- Verify cube orientation validity
- Solve scramble using Kociemba algorithm
- Display step-by-step solution guidance

## Project Structure

```
rubiks_cube_solver/
├── app.py              # Main Streamlit application
├── cube.py             # Cube state representation and move logic
├── scanner.py          # OpenCV-based face scanning
├── solver.py           # Kociemba integration and solving logic
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure you have a working webcam for scanning functionality

## Usage

Run the application:
```bash
streamlit run app.py
```

### Steps to Use

1. **Scan Cube**: Click "Scan Cube Faces" and show each face of your cube to the camera when prompted
2. **Verify Orientation**: Click "Verify Orientation" to check if the scanned state is valid
3. **Solve Cube**: Click "Solve Cube" to get the solution (typically under 20 moves)
4. **Follow Solution**: Follow the step-by-step instructions to solve your cube
5. **Manual Edit**: Use "Manual Edit" to input a cube state manually
6. **Reset**: Click "Reset Cube" to return to solved state

## Implementation Notes

- The cube state is represented as a 54-character string in the order: UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB
  where each letter represents a color: W=white, Y=yellow, R=red, O=orange, G=green, B=blue
- Move logic for face rotations is partially implemented (F, R, U, D, B moves have basic implementations; L move needs completion)
- The Kociemba algorithm is used for optimal solving
- Face scanning uses OpenCV to capture and process images from webcam
- Interface built with Streamlit for easy interaction

## Future Improvements

- Complete and verify all move implementations (especially L moves)
- Add 3D cube rendering using a library like PyOpenGL or plotly
- Improve color detection robustness under varying lighting
- Add animation of moves and solution steps
- Implement cube rotation for better scanning experience
- Add ability to save and load cube states

## Dependencies

- streamlit
- opencv-python
- numpy
- kociemba

## Acknowledgments

- Kociemba's two-phase algorithm for Rubik's Cube solving
- OpenCV for computer vision capabilities
- Streamlit for rapid web application development