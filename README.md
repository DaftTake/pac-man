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
| `make package` | Build the playable Linux game in `dist/release/`. |

### Build the Linux package

For the school PCs, run `make package` on a school Ubuntu machine.
A build from a newer Linux system can require newer system libraries.
uv uses the locked dependencies. PyInstaller generates [PacMan.spec](PacMan.spec)
and bundles Python, the game, libraries and images in one executable.
We put `config.json` and [instructions.txt](instructions.txt) beside the executable.

To publish on itch.io, compress the contents of `dist/release/` into a ZIP.
Upload the ZIP as a Linux download.
Extract the full archive into a writable directory to test it.
Run `./PacMan` from that directory. Keep all files and folders together.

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

In our game, a **movement tick** is the moment when the engine checks
whether a character can move to the next cell. A **frame** is one image
we draw on the screen.

For example, Pac-Man takes 0.25 seconds to cross one cell. At 60 frames
per second, we draw about 15 frames during that move. Each frame shows
Pac-Man a little farther along. At the next movement tick, the engine
checks which way he can go next.

Our first engine used one shared movement timer. On each tick, Pac-Man
and all four ghosts could move one cell. This made the first version easy
to test. But if Pac-Man stopped just after a tick, the player could press
a key and still have to wait for the next tick.

We kept one game loop and gave Pac-Man and the ghosts **independent
movement timers**. All four ghosts share the second timer. Each frame,
the [engine](src/game/engine.py) uses the time since the previous frame
(**delta time**, or `dt`) to advance the timers.

| Who moves | Time to cross one cell |
|---|---:|
| Pac-Man | 0.25 seconds |
| Normal ghost | 0.50 seconds |
| Frightened ghost | 1 second |

A stopped player can now start a valid move as soon as we receive the key
press. We also use **input buffering**. If you press Up just before a
corner, we remember that request. Pac-Man keeps moving straight and takes
the turn when the passage opens.

### How we draw smooth movement

The maze uses whole cells. If we draw Pac-Man only at the new cell on
each tick, he appears to jump. We keep both the start cell and the
destination so we can draw the positions between them.

We use **linear interpolation** (often called **lerp**). We divide the
elapsed movement time by the time for one move. The result tells us what
fraction of the distance to draw.

For example, Pac-Man moves right from `(2, 3)` to `(3, 3)`.

| Time since the move started | Progress | Position we draw, in cells |
|---|---:|---|
| 0 seconds | 0% | (2, 3) |
| 0.10 seconds | 40% | (2.4, 3) |
| 0.25 seconds | 100% | (3, 3) |

The [renderer](src/ui/renderer.py) converts the two cells to pixels and
uses this progress to draw each frame. We collect a pellet at 100%.
When we collected it as soon as we chose the destination, it disappeared
before Pac-Man reached it.

### How each ghost picks a target

We gave the four [ghosts](src/entities/ghosts.py) the same movement rules.
Each ghost has its own rule for choosing a **target tile**. The target
gives the ghost a point to aim for. It can even be outside the maze.
The next move must still be legal.

For the first three seconds of a level or after a respawn from player
death, each ghost aims for its own corner. We call this **scatter mode**.
The ghosts then enter **chase mode** and use these rules.

| Ghost | How we calculate the chase target |
|---|---|
| Blinky | Use Pac-Man's current grid position. |
| Pinky | Start at Pac-Man's cell and move the target four cells in his direction. |
| Inky | Find the point two cells ahead of Pac-Man. From Blinky, go to that point and repeat the same displacement once more. |
| Clyde | Aim at Pac-Man if he is at least eight cells away. Otherwise, aim at Clyde's corner. |

For example, suppose Pac-Man is at `(5, 4)` and moves right. Blinky is
at `(3, 2)`. The point two cells ahead is `(7, 4)`. From Blinky, that is
four cells right and two down. Inky adds the same offset to `(7, 4)`
and aims at `(11, 6)`.

We save Blinky's position before any ghost moves. This way, Inky gets
the same information regardless of which ghost we update first.

### How a ghost scores its next move

We use a **greedy** rule. The ghost compares the cells it can enter in
one move. It does not search for the shortest route through the maze.

1. Check up, left, down and right, in that order.
2. Reject cells outside the maze and cells with all four walls closed.
3. Check both sides of the passage. For a move to the right, the current
   cell's east wall and the next cell's west wall must both be open.
4. Remove the reverse direction if another move is possible.
5. Give each remaining cell a temporary score based on its distance to
   the target. Choose the lowest score.

We use **squared Euclidean distance**. We square the horizontal and
vertical gaps and add them. A square root would give the same ranking.
We calculate these scores again at each step. They do not affect the
player's points.

Suppose a ghost is at `(4, 4)`, moving right toward a target at `(7, 3)`.
A wall blocks the passage to the right.

| Direction | Next cell | Result |
|---|---|---|
| Up | (4, 3) | 3² + 0² = **9** |
| Left | (3, 4) | Excluded because it turns back |
| Down | (4, 5) | 3² + 2² = **13** |
| Right | (5, 4) | Blocked by a wall, so it gets no score |

The ghost moves **up**. If we open the right passage, that cell scores
2² + 1² = **5**, so the ghost moves **right** instead.

If two scores are equal, the first direction in the check order wins.
This is our **tie-breaking rule**. A ghost can turn back at a dead end.
A mode change or a power pellet can also request a single reversal.
We still check the wall before we allow that move.

### How we detect contact between characters

At first, we compared grid positions. This could cost the player a life
too early because the engine already held the destination cell.
Waiting for the two centers to meet made the sprites overlap too much.

We now use **circular hitboxes**. We calculate the position of each
character with the same progress we use for drawing. We then measure the
gap between their centers in cells. The two hitboxes touch when this gap
is **0.65 cells or less**. That limit represents the two radiuses added
together.

We use the same squared distance calculation as the ghosts. Here we
compare it with `0.65²`. For example, centers at `(2.4, 3)` and `(3, 3)`
are 0.6 cells apart. That counts as contact even between movement ticks.

We split a frame into smaller time steps of at most 1/128 of a second.
This technique is called **substepping**. It reduces the risk of two
characters passing through each other between contact checks.

### Power pellets and ghost speed

A power pellet makes active ghosts edible for six seconds. A frightened
ghost scores legal moves against Pac-Man's position and chooses the
**highest** score to move away. In the example above, it would move down
if Pac-Man were at the target and no reversal was pending.

We first slowed ghosts by skipping every other tick. They visibly stopped
between moves. Now we double the time for each move and keep the fraction
already covered. A ghost halfway across a cell stays halfway across when
its speed changes.

When you catch a ghost, it returns to its corner and waits five seconds.
Each ghost has its own return timer. If the power effect is still active
when the ghost returns, you can catch it again.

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

We used AI to help with testing the code, explain why Pac-Man jumped between
cells instead of moving smoothly, and summarize our GitHub issue discussions
for the project management notes.


