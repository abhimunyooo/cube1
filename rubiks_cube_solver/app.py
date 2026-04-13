import streamlit as st
import numpy as np
import random
from cube import RubiksCube
from solver import CubeSolver
from scanner import CubeScanner
import io
from PIL import Image

# Initialize session state
if "cube" not in st.session_state:
    st.session_state.cube = RubiksCube()
if "solver" not in st.session_state:
    st.session_state.solver = CubeSolver()
if "scanner" not in st.session_state:
    st.session_state.scanner = CubeScanner()
if "cube_state" not in st.session_state:
    st.session_state.cube_state = (
        "WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYYOOOOOOOOOBBBBBBBBB"
    )
if "solution" not in st.session_state:
    st.session_state.solution = ""
if "scanned_faces" not in st.session_state:
    st.session_state.scanned_faces = {}


def main():
    st.set_page_config(page_title="Rubik's Cube Solver", page_icon="🧊", layout="wide")

    st.title("🧊 Rubik's Cube Solver")
    st.markdown("---")

    # Sidebar for controls
    with st.sidebar:
        st.header("Controls")

        # Scan button
        if st.button("📷 Scan Cube Faces"):
            with st.spinner("Opening camera... Please show each face to the camera"):
                try:
                    faces = st.session_state.scanner.scan_all_faces()
                    if faces:
                        st.session_state.scanned_faces = faces
                        # Convert scanned faces to cube state string
                        state_string = ""
                        face_order = ["U", "R", "F", "D", "L", "B"]
                        for face in face_order:
                            face_matrix = faces[face]
                            for row in face_matrix:
                                state_string += "".join(row)
                        st.session_state.cube_state = state_string
                        st.session_state.cube.from_string(state_string)
                        st.success("Cube faces scanned successfully!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error during scanning: {str(e)}")

        # Manual edit button
        if st.button("✏️ Manual Edit"):
            st.session_state.manual_edit_mode = True
            st.rerun()

        # Verify orientation
        if st.button("🔍 Verify Orientation"):
            is_valid, message = st.session_state.solver.is_valid_state(
                st.session_state.cube_state
            )
            if is_valid:
                st.success("✅ Valid cube orientation!")
            else:
                st.error(f"❌ Invalid orientation: {message}")

        # Solve button
        if st.button("🧮 Solve Cube"):
            with st.spinner("Solving cube..."):
                try:
                    # Debug information
                    state = st.session_state.cube_state
                    st.write(f"Debug: State length = {len(state)}")
                    st.write(f"Debug: State = {state}")
                    from collections import Counter

                    counts = Counter(state)
                    st.write(f"Debug: Color counts = {dict(counts)}")

                    solution = st.session_state.solver.solve(state)
                    st.session_state.solution = solution
                    st.success(f"Solution found in {len(solution.split())} moves!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error solving cube: {str(e)}")
                    # Show debug info on error too
                    state = st.session_state.cube_state
                    st.write(f"Debug: State length on error = {len(state)}")
                    st.write(f"Debug: State on error = {state}")
                    from collections import Counter

                    counts = Counter(state)
                    st.write(f"Debug: Color counts on error = {dict(counts)}")

        # Reset cube
        if st.button("🔄 Reset Cube"):
            st.session_state.cube = RubiksCube()
            st.session_state.cube_state = st.session_state.cube.to_string()
            st.session_state.solution = ""
            st.session_state.scanned_faces = {}
            st.rerun()

        # Scramble cube
        if st.button("🔀 Scramble Cube"):
            # Apply a series of random moves
            moves = ["F", "B", "R", "L", "U", "D"]
            scramble_moves = []
            for _ in range(25):  # 25 random moves for a good scramble
                move = random.choice(moves)
                # Sometimes add a prime or double move
                if random.random() < 0.3:
                    move += "'" if random.random() < 0.5 else "2"
                scramble_moves.append(move)
                # Apply the move to the cube
                st.session_state.solver.apply_move(move)

            # Update the cube state
            st.session_state.cube_state = st.session_state.solver.get_cube_state()
            st.session_state.solution = ""  # Clear any previous solution
            st.success(f"Cube scrambled with: {' '.join(scramble_moves)}")
            st.rerun()

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Cube State")

        # Display current cube state as text
        st.text("Current State String:")
        st.code(st.session_state.cube_state)

        # Display cube faces as colored grids
        st.text("Cube Faces:")
        faces = ["U", "R", "F", "D", "L", "B"]
        face_names = {
            "U": "Up (White)",
            "R": "Right (Red)",
            "F": "Front (Green)",
            "D": "Down (Yellow)",
            "L": "Left (Orange)",
            "B": "Back (Blue)",
        }

        # Create a grid to display faces
        face_cols = st.columns(3)

        # Up face
        with face_cols[1]:
            st.markdown(f"**{face_names['U']}**")
            display_face(st.session_state.cube.get_face("U"))

        # Middle row: Left, Front, Right, Back
        mid_cols = st.columns(4)
        with mid_cols[0]:
            st.markdown(f"**{face_names['L']}**")
            display_face(st.session_state.cube.get_face("L"))
        with mid_cols[1]:
            st.markdown(f"**{face_names['F']}**")
            display_face(st.session_state.cube.get_face("F"))
        with mid_cols[2]:
            st.markdown(f"**{face_names['R']}**")
            display_face(st.session_state.cube.get_face("R"))
        with mid_cols[3]:
            st.markdown(f"**{face_names['B']}**")
            display_face(st.session_state.cube.get_face("B"))

        # Down face
        with face_cols[1]:
            st.markdown(f"**{face_names['D']}**")
            display_face(st.session_state.cube.get_face("D"))

    with col2:
        st.subheader("Solution")
        if st.session_state.solution:
            st.success(f"Solution: {st.session_state.solution}")
            st.info(f"Number of moves: {len(st.session_state.solution.split())}")

            # Show solution steps
            steps = st.session_state.solver.get_solution_steps(
                st.session_state.solution
            )
            st.subheader("Solution Steps:")
            for step in steps:
                st.text(f"{step['step']}. {step['description']}")
        else:
            st.info("No solution yet. Scan or set cube state and click 'Solve Cube'.")

        # Manual edit section
        if st.session_state.get("manual_edit_mode", False):
            st.subheader("Manual Edit")
            st.warning(
                "Manual edit mode - enter 54-character string representing cube state"
            )
            st.text("Format: UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB")
            st.text("Where U=White, Y=Yellow, R=Red, O=Orange, G=Green, B=Blue")

            manual_input = st.text_input(
                "Enter cube state:", value=st.session_state.cube_state
            )

            col_manual1, col_manual2 = st.columns(2)
            with col_manual1:
                if st.button("Apply Manual State"):
                    if len(manual_input) == 54:
                        st.session_state.cube_state = manual_input
                        st.session_state.cube.from_string(manual_input)
                        st.session_state.manual_edit_mode = False
                        st.rerun()
                    else:
                        st.error("Please enter exactly 54 characters")
            with col_manual2:
                if st.button("Cancel"):
                    st.session_state.manual_edit_mode = False
                    st.rerun()


def display_face(face_matrix):
    """Display a 3x3 face as colored squares"""
    # Color mapping
    color_map = {
        "W": "#FFFFFF",  # White
        "Y": "#FFFF00",  # Yellow
        "R": "#FF0000",  # Red
        "O": "#FFA500",  # Orange
        "G": "#008000",  # Green
        "B": "#0000FF",  # Blue
    }

    # Create HTML for the face
    html = "<div style='display: grid; grid-template-columns: repeat(3, 30px); grid-gap: 2px;'>"
    for i in range(3):
        for j in range(3):
            color = face_matrix[i][j]
            html_color = color_map.get(color, "#FFFFFF")
            html += f"<div style='width: 30px; height: 30px; background-color: {html_color}; border: 1px solid #000;'></div>"
    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
