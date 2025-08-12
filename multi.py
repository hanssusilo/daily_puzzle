from multiprocessing import current_process, Pool
import numpy as np
import pickle
import os
import re
import resource

def limit_memory(maxsize = 5 * 1024**3):
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (maxsize, hard))

# The board and pieces configurations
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

def date_goal(month, day):
  goal = board.copy()

  month_y = (month - 1) // 6
  month_x = (month - 1) % 6 + 1
  goal[month_y, month_x] = 1

  day_y = (day - 1) // 7 + 2
  day_x = (day - 1) % 7
  
  goal[day_y, day_x] = 1
  return goal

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


# Counter for the number of solutions
solution_counter = 0
counter = 0

# Iterative version of the backtracking function
def solve(queue):
    global solution_counter, counter
    p = current_process()

    def find_largest_suffix(directory, prefix):
        # List all files in the directory
        files = os.listdir(directory)

        # Filter files based on the prefix and extract the numeric suffix
        suffixes = [int(re.search(f'{prefix}_(\d+)', file).group(1)) for file in files if re.match(f'{prefix}_\d+.pkl', file)]

        # Find the file with the largest suffix
        if suffixes:
            max_suffix = max(suffixes)
            return max_suffix
        else:
            return None

    # Usage
    directory = 'new_solutions'  # replace with your directory
    prefix = f'solution_{p._identity[0]}'
    solution_counter = find_largest_suffix(directory, prefix)
    print(solution_counter)

    while queue:
        if counter % 10000 == 0:
            # Save the progress into a file
            with open(f'new_progress/progress_{p._identity[0]}.pkl', 'wb') as f:
                pickle.dump(queue, f)
                
        state = queue.pop()
        board, path = state
        piece_idx = len(path)

        # Get the list of empty cells on the board
        empty_cells = list(zip(*np.where(board == 1)))
        if piece_idx == 8:
            # Save the solution into a file
            # with open(f'solutions/solution_{p._identity[0]}_{solution_counter}.txt', 'w') as f:
            #     f.write(str(board))
            #     f.write("\n")
            #     f.write("\n")
            #     for path_piece, path_x, path_y in path:
            #         f.write(str(path_piece))
            #         f.write("\n")
            #         f.write(str((path_x, path_y)))
            #         f.write("\n")
            with open(f'new_solutions/solution_{p._identity[0]}_{solution_counter}.pkl', 'wb') as f:
                pickle.dump((board, path), f)
            solution_counter += 1
        else:
            piece = pieces[piece_idx]
            for r in range(8):
                piece = np.rot90(piece)
                if r == 4:
                    piece =  np.fliplr(piece)
                # Get the list of occupied cells in the piece
                first_occ_piece = np.where(piece == 1)
                x_piece = first_occ_piece[1][0]
                y_piece = first_occ_piece[0][0]
                for x_board, y_board in empty_cells:
                    x = x_board - x_piece
                    y = y_board - y_piece
                    if fit(board, piece, x, y):
                        new_board = place(board.copy(), piece, x, y)
                        new_path = path + [(r, x, y)]
                        queue.append((new_board, new_path))
        counter += 1
    return solution_counter


load = False
if load:
    queues = []
    # Check if there is a saved progress
    if os.path.exists('progress/progress_1.pkl'):
        with open('progress/progress_1.pkl', 'rb') as f:
            queues.append(pickle.load(f))
    if os.path.exists('progress/progress_2.pkl'):
        with open('progress/progress_2.pkl', 'rb') as f:
            queues.append(pickle.load(f))
    if os.path.exists('progress/progress_3.pkl'):
        with open('progress/progress_3.pkl', 'rb') as f:
            queues.append(pickle.load(f))
    if os.path.exists('progress/progress_4.pkl'):
        with open('progress/progress_4.pkl', 'rb') as f:
            queues.append(pickle.load(f))
else:
    # Initialize the stack with the initial states
    stack = []

    piece = pieces[0] 
    empty_cells = list(zip(*np.where(board == 1)))
    for r in range(2):
        piece = np.rot90(piece)
        for x, y in empty_cells:
            if fit(board, piece, x, y):
                new_board = place(board.copy(), piece, x, y)
                stack.append((new_board, [(r, x, y)]))

    queues = [stack[i::4] for i in range(4)]

# Create a pool of 4 worker processes
with Pool(4) as p:
    p.apply(limit_memory)
    # Map the solve function to the states in the stack and collect the results
    results = p.map(solve, queues)

result = sum(results)
print(f"{result} solution(s) found!")