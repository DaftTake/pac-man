# Project notes

## Team and integration

wabbad and msbayihi worked on the game logic and the display in parallel.
A temporary viewer let us test the display before the engine was ready.
We then connected the renderer to the engine and used one movement clock
for the player and another for the ghosts.

## Problems and decisions

| Problem | Decision | How to check the result |
|---|---|---|
| A pellet disappeared before the player reached it. | Collect it on arrival. | Move toward a pellet and watch when it disappears. |
| A ghost could hit the player too early. | Check the visible positions of both characters. | Approach a ghost head on, then pass one in a parallel corridor. |
| Frightened ghosts stopped between moves. | Give each move twice as much time. | Collect a power pellet and watch the ghosts slow down. |
| Large mazes took too long to clear. | Use the initial pellet count to set the timer. | Compare the start times of levels 1 and 10. |

## Checks before delivery

- Start a game. Pause it and check that the timer stops.
- Resume the game. Check that the score and lives stay the same.
- Use C and N to advance through the levels. Check the victory screen.
- Lose the last life. Check the final score and enter a name.
- Restart the game. Check that the score is still in the list.
- Change a setting in a copy of the configuration file. Check the warning
  for an invalid value.
