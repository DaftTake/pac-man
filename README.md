*This project has been created as part of the 42 curriculum by wabbad, msbayihi.*

# Pac-Man

## Description

We built a maze game in Python for two reasons. We wanted to learn how to
control movement in real time and how to make four ghosts behave differently.

You control Pac-Man. Collect all the pellets in a maze to start the next
level. A power pellet lets you catch ghosts for six seconds.

You start with three lives. You lose one life when a dangerous ghost
touches you or when the timer reaches zero. You win when you complete the
last level. You lose when you have no lives left.

## Instructions

### Install and start the game

You need Python 3.12 or later, Make and [uv](https://docs.astral.sh/uv/).

1. Open a terminal in the directory that contains the Makefile.
2. Install the dependencies, including Pygame and the maze generator.

   ```sh
   make install
   ```

3. Start the game.

   ```sh
   make run
   ```

4. Select **Start** and press Enter.

### Use a different configuration file

Give the launcher exactly one argument. This argument is the path to a JSON
file. To use Make with your own file, run this command.

```sh
make run CONFIG=custom.json
```

If the project environment is active, you can also start the game directly.

```sh
python3 pac-man.py config.json
```

### Makefile commands

| Command | Function |
|---|---|
| `make install` | Install the packages listed in the project. |
| `make run` | Start the game with `config.json`. |
| `make debug` | Start the game in the Python debugger. |
| `make lint` | Run Flake8 and mypy. |
| `make clean` | Remove Python and mypy caches. |

### Controls

| Key | Action |
|---|---|
| Arrow keys, WASD or ZQSD | Move Pac-Man. |
| Up or Down | Move the menu cursor. |
| Enter or Space | Select a menu item. |
| P or Escape | Pause or resume the game. |
| Backspace | Delete the last character of your name. |
| Enter | Save your score after you enter your name. |

The panel above the maze shows your score, lives, level and remaining time.
Use the pause menu to return to the main menu. This ends the current game.

### Cheat mode

We added cheat mode so a reviewer can test later levels and the victory screen.

1. Press **C** during play to enable cheat mode.
2. Press **I** to turn protection from ghosts on or off.
3. Press **N** to complete the current level.
4. Press **C** again to disable cheat mode.

The panel shows which cheats are active. You can still lose a life when
the timer reaches zero.

## Configuration

The game reads [config.json](config.json) at startup. Each level has a
width and a height in cells. The order of the entries sets the order of play.

### Example configuration

This example starts with a 15 × 15 maze. The loader adds nine more levels.

```json
{
  "highscore_filename": "highscores.json",
  "seed": 42,
  "lives": 3,
  "level_max_time": 90,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "levels": [
    { "width": 15, "height": 15 }
  ]
}
```

You can add comments to the configuration file. Start each comment on a
separate line with `#` or `//`. A comment after a value causes a JSON error.

### Default values and limits

| Key | Default | Accepted values |
|---|---|---|
| `highscore_filename` | `highscores.json` | A separate JSON filename without a directory |
| `seed` | 42 | Positive integer for the first maze |
| `lives` | 3 | Positive integer |
| `level_max_time` | 90 | Positive integer in seconds |
| `points_per_pacgum` | 10 | Integer of zero or more |
| `points_per_super_pacgum` | 50 | Integer of zero or more |
| `points_per_ghost` | 200 | Integer of zero or more |
| `levels` | 10 mazes | List of maze sizes |
| `width` | 21 | Integer from 11 to 31 |
| `height` | 21 | Integer from 11 to 29 |

The [default levels](src/config/defaults.py) start at 21 × 21 and end
at 31 × 29. The loader adds default levels until the list has ten entries.
If you supply more than ten valid levels, the game uses all of them.

### Configuration errors

The loader checks each setting separately. If a value is missing or invalid,
the loader shows a warning and uses the default for that setting.

For example, a width of 15 and a height of 150 give a 15 × 21 maze.
The loader keeps the valid width and replaces the height.

If the file is missing or the JSON is invalid, the game uses all the
default settings. The loader ignores unknown keys. It leaves your file
unchanged.

## Highscore

### Why we chose JSON

We used JSON in previous projects. We also use it for the configuration
file in this project. We already knew how to read and write JSON with
Python. We could also open both files in a text editor to check the data.

We only need to store ten names and scores. One small JSON file is enough.

### How to save and view a score

1. Complete the last level or lose your last life.
2. Check your final score on the victory or game over screen.
3. Enter a name with 3 to 10 characters. Use English letters, digits and spaces.
4. Press Enter to save the score.
5. Select **Highscores** in the main menu to see the ten best scores.

The game keeps the scores in order from highest to lowest. It saves the
file in the same directory as the configuration file.

```json
{
  "highscores": [
    { "name": "PLAYER 1", "score": 12500 },
    { "name": "PLAYER 2", "score": 9800 }
  ]
}
```

At startup, the game reads the file and checks each entry. The file reader
accepts names of 1 to 10 characters. A name cannot contain only spaces.
Scores must be integers of zero or more.

The game skips invalid entries. If the file is missing, the game starts
with an empty list. If the file is unreadable or has the wrong structure,
the game disables saving to protect the existing data.

## Maze Generation

We use the assigned A-Maze-ing package without changes. The
[wheels directory](wheels/) contains version 2.1.0 of `mazegenerator`.

We wrote an [adapter](src/maze/adapter.py) to keep the package details in
one place. The engine receives a grid and a list of positions for each
type of object.

1. The adapter sends the maze size and seed to the generator.
2. It sets `perfect=False` to allow more than one route through the maze.
3. It checks the grid, wall values, entrance and exit.
4. It places one ghost and one power pellet near each corner.
5. It places Pac-Man near the center and fills the other open cells with pellets.

If a corner or the center is blocked, the adapter finds the nearest free
cell. It uses [Manhattan distance](https://mathworld.wolfram.com/TaxicabMetric.html)
to compare cells. It adds the absolute differences in the two coordinates.
Walls between the cells do not affect this calculation.

The first level uses a fixed seed. The same size and seed give the same
layout. For later levels, the app sends zero to the adapter. The adapter
then selects a random seed.

If the generator fails, the app shows an error in the terminal and returns
to the main menu.

## Implementation

### Game loop and movement

The app reads the keys, updates the engine and draws one frame.
The engine uses the elapsed time between frames to control movement.

Pac-Man takes 0.25 seconds to move one cell. A ghost takes 0.27 seconds.
Separate timers let us change the speed of the ghosts without changing
the speed of Pac-Man.

We store the requested turn separately from the current direction.
If you press a key before a corner, Pac-Man continues straight until the
turn is possible. If Pac-Man has stopped, a valid move starts immediately.

### Pellet collection and contact

The engine selects the destination cell before the sprite arrives.
At first, the pellet disappeared as soon as the engine selected that cell.
We moved pellet collection to the end of the move.

The same timing problem affected contact with ghosts. We now calculate
where each sprite is between its start cell and its destination.

For example, halfway from cell (2, 3) to cell (3, 3), the player is at
(2.5, 3). The engine uses this position to check for contact.

The contact limit is 0.65 cells between the centers of the sprites.
We compare squared distances to avoid a square root calculation.

### Ghost movement

All four ghosts use the same rules for walls and turns. Each ghost has
a different method to select a target.

| Ghost | How the ghost selects a target |
|---|---|
| Blinky | Aims at the player's cell. |
| Pinky | Aims four cells ahead of the player. |
| Inky | Finds a point two cells ahead of the player. It doubles the distance from Blinky to that point in the same direction. |
| Clyde | Chases the player from eight cells away or more. At shorter distances, it heads for its corner. |

The ghosts start in scatter mode for three seconds. They head toward their
corners to give the player time to move. Then they chase the player.
The same sequence starts again after the player loses a life.

Each ghost checks the cells it can enter next. It selects the cell closest
to its target. This lets the ghost make a decision at each turn without
a search through the full maze.

A ghost can turn back at a dead end. A change of mode or a power pellet
can also cause a turn back.

### Power pellets

A power pellet makes active ghosts edible for six seconds. Each frightened
ghost selects the next available cell farthest from the player.

At first, we made the ghosts skip every other move. They appeared to stop
between moves. We changed the time for one move from 0.27 to 0.54 seconds.
The ghosts now move at half speed with a continuous animation.

When you catch a ghost, it returns to its corner and waits five seconds.
If the power effect is still active, the ghost is edible when it returns.

### Level timer and progress

A larger maze has more pellets. With a fixed timer, some mazes took longer
to clear than the time available.

The engine counts the pellets at the start of the level. For 200 pellets
or fewer, it uses the base time. For larger mazes, it uses this calculation.

```python
time_limit = round(base_time * pellet_count / 200)
```

For example, 400 pellets give you 180 seconds with a base time of 90 seconds.

If time runs out, you lose one life. If you have a life left, the timer
restarts. You keep your score. The pellets you collected stay off the board.

When you complete a level, you keep your score and remaining lives.

### Display

The renderer converts cell positions to screen pixels. It draws the walls
once per level and stores the image. Each frame uses that image again.

The renderer draws the remaining pellets first and the characters last.
The canvas stores images by filename and size to avoid repeated file reads.

## General Software Architecture

The [launcher](pac-man.py) loads the settings and starts `App`.
One `App` controls the window for the full game. It creates a new
`GameEngine` for each level.

```mermaid
flowchart TD
    Launcher[pac-man.py] --> ConfigLoader
    Launcher --> App
    App --> Adapter[Maze adapter]
    Adapter --> MazeGenerator
    App --> GameEngine
    GameEngine --> Player
    GameEngine --> Ghost
    GameEngine --> Pellets
    GameEngine --> CheatMode
    App --> HighscoreManager
    App --> Renderer
    App --> HUD
    App --> Menus
    Renderer --> Canvas
    HUD --> Canvas
    Menus --> Canvas
```

| Source file | Responsibility |
|---|---|
| [loader.py](src/config/loader.py) | Read the settings and check their values. |
| [app.py](src/game/app.py) | Control screens, input and level changes. |
| [engine.py](src/game/engine.py) | Apply the rules for movement, time, contact and points. |
| [cheat.py](src/game/cheat.py) | Store cheat settings and requests to skip a level. |
| [highscores.py](src/game/highscores.py) | Read, check, sort and save scores. |
| [adapter.py](src/maze/adapter.py) | Prepare the maze and starting positions. |
| [navigation.py](src/maze/navigation.py) | Check the walls between two cells. |
| [player.py](src/entities/player.py) | Store lives, movement and the next requested turn. |
| [ghosts.py](src/entities/ghosts.py) | Select ghost targets and directions. |
| [pacgum.py](src/entities/pacgum.py) | Track the pellets that remain in the maze. |
| [renderer.py](src/ui/renderer.py) | Manage the window and draw each frame. |
| [hud.py](src/ui/hud.py) | Show the score, lives, level, timer and cheats. |
| [menu.py](src/ui/menu.py) | Show menus, instructions, results and name entry. |

## Project Management

We used Git and GitHub to share changes and track problems.
We worked on the engine and display in parallel. A temporary viewer let us
test the display while we developed the engine.

When we connected the two parts, we compared what the player saw with
what the engine recorded. These checks helped us correct the timing of
pellet collection and contact with ghosts.

The [project management directory](project_management/) contains our
decisions and a list of checks for the game.

## Resources



### Use of AI


