import numpy as np
import os
import pickle

# The board and pieces configurations you provided
board = np.array([[0, 1, 1, 1, 1, 1, 1],
                  [0, 1, 1, 1, 1, 1, 1],
                  [1, 1, 1, 1, 1, 1, 1],
                  [1, 1, 1, 1, 1, 1, 1],
                  [1, 1, 1, 1, 1, 1, 1],
                  [1, 1, 1, 1, 1, 1, 1],
                  [1, 1, 1, 0, 0, 0, 0]])

pieces =  [np.array([[1, 1],
                     [1, 1],
                     [1, 1]]),
           np.array([[1, 1],
                     [1, 1],
                     [0, 1]]),
           np.array([[1, 0],
                     [1, 0],
                     [1, 1],
                     [0, 1]]),
           np.array([[1, 0],
                     [1, 0],
                     [1, 1],
                     [1, 0]]),
           np.array([[1, 1, 1],
                     [0, 1, 0],
                     [0, 1, 0]]),
           np.array([[1, 0],
                     [1, 0],
                     [1, 0],
                     [1, 1]]),
           np.array([[1, 1],
                     [1, 0],
                     [1, 1]]),
           np.array([[1, 1, 1],
                     [1, 0, 0],
                     [1, 0, 0]]),
           ]

# Function to fit a piece into the board
def fit(board, piece, x, y):
    piece_height, piece_width = piece.shape
    board_height, board_width = board.shape
    if x < 0 or x + piece_height > board_height or y < 0 or y + piece_width > board_width:
        return False
    board_slice = board[x:x+piece_height, y:y+piece_width]
    return np.logical_and(board_slice, piece).sum() == piece.sum()

# Function to place a piece into the board
def place(board, piece, x, y):
    piece_height, piece_width = piece.shape
    board[x:x+piece_height, y:y+piece_width] -= piece
    return board

def date_goal(board_in, month, day):
    board = board_in.copy()

    month_x = (month - 1) % 6 + 1
    month_y = (month - 1) // 6
    board[month_y, month_x] = 0
    
    day_x = (day - 1) % 7
    day_y = (day - 1) // 7 + 2
    board[day_y, day_x] = 0

    return board

def solve(board, pieces, stack):
    stack = [(board, pieces, [])]

    # Iterative version of the backtracking function
    while stack:
        board, pieces, path = stack.pop()
        num_rot = 4
        flip_list = [0, 1]
        # num_rot = 2 if len(pieces) == 8 else 4
        # flip_list = [0] if len(pieces) == 8 else [0, 1]

        piece = pieces[0]
        # Get the list of empty cells on the board
        empty_cells = list(zip(*np.where(board == 1)))
        for _ in range(num_rot):
            piece = np.rot90(piece)
            for flip_state in flip_list:
                if flip_state == 1:
                    piece = np.fliplr(piece)
                # Get the list of occupied cells in the piece
                x_piece, y_piece = list(zip(*np.where(piece == 1)))[0]

                for x_board, y_board in empty_cells:
                    x = x_board - x_piece
                    y = y_board - y_piece
                    if fit(board, piece, x, y):
                        new_board = place(board.copy(), piece, x, y)
                        new_path = path + [(piece, x, y)]
                        if not pieces[1:]:
                          return (new_board.copy(), new_path)
                        stack.append((new_board, pieces[1:], new_path))
        if counter % 5000 == 0:
            print(counter)
    return []

date_board = date_goal(board, 1, 1)
print(date_board)
solutions = solve(date_board, pieces)

print(f"{len(solutions)} solution(s) found!")
print(solutions[0][0])
for path in solutions[0][1]:
    print(path)