import kociemba
from cube import RubiksCube


class CubeSolver:
    def __init__(self):
        self.cube = RubiksCube()
        # Color to face letter mapping for kociemba
        # W=White=U, Y=Yellow=D, R=Red=R, O=Orange=L, G=Green=F, B=Blue=B
        self.color_to_face = {
            "W": "U",  # White -> Up
            "Y": "D",  # Yellow -> Down
            "R": "R",  # Red -> Right
            "O": "L",  # Orange -> Left
            "G": "F",  # Green -> Front
            "B": "B",  # Blue -> Back
        }

    def _convert_colors_to_faces(self, color_string):
        """Convert color string to face letter string for kociemba"""
        return "".join(self.color_to_face[c] for c in color_string)

    def set_cube_state(self, state_string):
        """Set the cube state from a 54-character color string"""
        self.cube.from_string(state_string)

    def get_cube_state(self):
        """Get the current cube state as a 54-character color string"""
        return self.cube.to_string()

    def is_valid_state(self, state_string):
        """Check if the state string is valid for solving"""
        if len(state_string) != 54:
            return False, "State must be exactly 54 characters"

        # Check that we have exactly 9 of each color
        from collections import Counter

        counts = Counter(state_string)
        expected_colors = {"W", "Y", "R", "O", "G", "B"}

        if set(counts.keys()) != expected_colors:
            return (
                False,
                f"Invalid colors found. Expected {expected_colors}, got {set(counts.keys())}",
            )

        for color in expected_colors:
            if counts[color] != 9:
                return False, f"Color {color} appears {counts[color]} times, expected 9"

        return True, "Valid state"

    def solve(self, state_string):
        """Solve the cube using Kociemba algorithm"""
        # Validate the state
        is_valid, message = self.is_valid_state(state_string)
        if not is_valid:
            raise ValueError(f"Invalid cube state: {message}")

        # Set the cube state
        self.set_cube_state(state_string)

        try:
            # Convert colors to face letters for kociemba
            face_string = self._convert_colors_to_faces(state_string)
            # Solve using Kociemba
            solution = kociemba.solve(face_string)
            return solution
        except Exception as e:
            raise ValueError(f"Failed to solve cube: {str(e)}")

    def apply_move(self, move):
        """Apply a move to the cube"""
        move = move.strip()
        if not move:
            return

        # Handle prime moves (counterclockwise)
        if move.endswith("'"):
            base_move = move[0]
            if base_move == "F":
                self.cube.Fp()
            elif base_move == "B":
                self.cube.Bp()
            elif base_move == "R":
                self.cube.Rp()
            elif base_move == "L":
                self.cube.Lp()
            elif base_move == "U":
                self.cube.Up()
            elif base_move == "D":
                self.cube.Dp()
            else:
                raise ValueError(f"Unknown move: {move}")
        # Handle double moves (180 degrees)
        elif move.endswith("2"):
            base_move = move[0]
            if base_move == "F":
                self.cube.F()
                self.cube.F()
            elif base_move == "B":
                self.cube.B()
                self.cube.B()
            elif base_move == "R":
                self.cube.R()
                self.cube.R()
            elif base_move == "L":
                self.cube.L()
                self.cube.L()
            elif base_move == "U":
                self.cube.U()
                self.cube.U()
            elif base_move == "D":
                self.cube.D()
                self.cube.D()
            else:
                raise ValueError(f"Unknown move: {move}")
        # Handle regular moves (clockwise)
        else:
            if move == "F":
                self.cube.F()
            elif move == "B":
                self.cube.B()
            elif move == "R":
                self.cube.R()
            elif move == "L":
                self.cube.L()
            elif move == "U":
                self.cube.U()
            elif move == "D":
                self.cube.D()
            else:
                raise ValueError(f"Unknown move: {move}")

    def apply_solution(self, solution):
        """Apply a sequence of moves to the cube"""
        moves = solution.split()
        for move in moves:
            self.apply_move(move)

    def get_solution_steps(self, solution):
        """Break down the solution into individual steps with explanations"""
        moves = solution.split()
        steps = []
        for i, move in enumerate(moves, 1):
            # Clean up move notation for display
            display_move = move
            if move.endswith("'"):
                display_move = f"{move[0]}' (counterclockwise)"
            elif move.endswith("2"):
                display_move = f"{move[0]}2 (180 degrees)"
            else:
                display_move = f"{move} (clockwise)"

            steps.append({"step": i, "move": move, "description": display_move})

        return steps


# Test function
if __name__ == "__main__":
    solver = CubeSolver()

    # Test with solved state
    solved_state = "WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYYOOOOOOOOOBBBBBBBBB"
    print("Testing with solved state:")
    try:
        solution = solver.solve(solved_state)
        print(f"Solution: {solution}")
    except Exception as e:
        print(f"Error: {e}")

    # Test with a simple scramble
    test_state = "WWWWWWWWWRRRRRRRRGGGGGGGGGYYYYYYYYYOOOOOOOOOBBBBBBBBB"  # Just swapped U and R faces for testing
    print("\nTesting with simple state:")
    try:
        solution = solver.solve(test_state)
        print(f"Solution: {solution}")
    except Exception as e:
        print(f"Error (expected): {e}")
