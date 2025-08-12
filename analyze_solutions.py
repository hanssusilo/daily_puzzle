import os
import pickle
import numpy as np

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

# Initialize a dictionary to store the heatmaps
heatmaps = {i: np.zeros_like(board) for i in range(len(pieces))}

# Iterate over all solution files
for filename in os.listdir('solutions'):
    if filename.endswith('.pkl'):
        # Load the solution
        with open(f'solutions/{filename}', 'rb') as f:
            solution_board, path = pickle.load(f)
        if solution_board[:2,:].sum() != 1 and solution_board[2:,:].sum() != 1:
          # print(solution_board)
          continue
        # Update the heatmaps
        for piece_index in range(len(path)):
            rotation, x, y = path[piece_index]
            piece = pieces[piece_index]
            # Rotate the piece
            for _ in range(rotation+1):
                piece = np.rot90(piece)
            if rotation >= 4:
                piece =  np.fliplr(piece)
            # Update the heatmap for the piece
            heatmaps[piece_index][x:x+piece.shape[0], y:y+piece.shape[1]] += piece

with open(f'heatmap.txt', 'wb') as f:
  pickle.dump(heatmaps, f)

# # Plot the heatmaps
# for piece_index, heatmap in heatmaps.items():
#     plt.figure()
#     plt.imshow(heatmap, cmap='hot', interpolation='nearest')
#     plt.title(f"Heatmap for piece {piece_index}")
#     plt.colorbar()
#     plt.show()