# How we planned and built the game

We used Notion to sketch the project before we had working code. We used
GitHub Projects to divide the work. When one of us needed something from
the other, we put the question in the [issue thread](https://github.com/DaftTake/pac-man/issues?q=is%3Aissue).
We often used the same thread to share a test result or change the plan.

## How we divided the work

We are wabbad (DaftTake on GitHub) and msbayihi (MOUSSA330 on GitHub).
We split the work according to what we could build and test at the time.
We both made changes when we connected the parts.

| Stage | wabbad | msbayihi |
|---|---|---|
| First maze | Built and tested the adapter | Built the config loader, reviewed the adapter and added navigation |
| Characters | Worked on the four ghosts | Built the player and the pellet collection |
| Gameplay | Connected movement, timers, scoring and contact in the engine | Built the viewer, renderer and information panel |
| Full game | Prepared the score manager and explained how to use it | Connected the menus, levels and score manager in the app |

We made one of these decisions in [the discussion about the characters](https://github.com/DaftTake/pac-man/issues/8).
Once the [player and pellets were ready](https://github.com/DaftTake/pac-man/issues/8#issuecomment-6559698877), we still needed
the ghosts. We [agreed that wabbad would finish them](https://github.com/DaftTake/pac-man/issues/8#issuecomment-6573020144).
In the meantime, msbayihi could [start the score and cheat modules](https://github.com/DaftTake/pac-man/issues/8#issuecomment-6575330487).
Neither task needed the final ghost classes. When the [ghosts were ready for tests](https://github.com/DaftTake/pac-man/issues/8#issuecomment-6738275326),
we could start putting the engine together.

## What we planned in Notion

Our first notes included a directory tree and tables of what each method
should do. For the config loader, we listed reading the file, removing
comments, checking values and filling in missing settings. That gave us a
way to discuss the input to the maze generator before the game could run.

We kept updating those notes. For example, we [updated the Notion page
when the cheat controls were ready](https://github.com/DaftTake/pac-man/issues/9#issuecomment-6602451747).

| Our early plan | What we kept or changed |
|---|---|
| Split the work into five folders | We kept configuration, mazes, entities, game rules and the interface in [src](../src/). |
| List dependencies in `requirements.txt` | We used [pyproject.toml](../pyproject.toml) and [uv.lock](../uv.lock) so we could install the same versions on both machines. |
| Give the score its own class | We built the class, but the engine now adds points directly. We use a separate manager for scores that must survive a restart. |
| Replace the temporary viewer with the app | The launcher now starts the app. We kept [viewer.py](../viewer.py) for a quick test of the first level. |

## How we built the first playable maze

### We agreed on what the adapter needed from the parser

We used [issue #3](https://github.com/DaftTake/pac-man/issues/3) to coordinate the first integration. Once we had
[the parser output](https://github.com/DaftTake/pac-man/issues/3#issuecomment-6289141466), we could test the adapter with real
level settings. We [shared the result](https://github.com/DaftTake/pac-man/issues/3#issuecomment-6391300220) and
[arranged a review](https://github.com/DaftTake/pac-man/issues/3#issuecomment-6410601942).

We kept the size checks in the [loader](../src/config/loader.py).
The [adapter](../src/maze/adapter.py) receives a `LevelConfig` with a width
and a height. It can call the assigned generator without reading the JSON
file again. We install the generator from the supplied wheel so we can
replace the package without editing its source.

### We changed our minds about the number of pellets

At first, we wanted a `pacgum` setting for each level. We noticed that
someone could [request more pellets than the maze had cells](https://github.com/DaftTake/pac-man/issues/4).
We tried to [calculate the count from the area](https://github.com/DaftTake/pac-man/issues/5).

That still left a problem. An 11 × 11 grid has 121 cells, but some cells
can be closed. We also need space for the player and the power pellets.
We only know which cells we can use after we generate the maze.

We [removed the fixed count](https://github.com/DaftTake/pac-man/issues/1#issuecomment-6773309080) and
[changed the placement rule](https://github.com/DaftTake/pac-man/issues/1#issuecomment-6773920489). We reserve four different
cells for the power pellets, then pick the player's starting cell.
Every other open cell gets a regular pellet. This also gives us the
actual number of pellets to use when we set the timer.

### We separated placement from movement

During the [adapter review](https://github.com/DaftTake/pac-man/issues/7), we added the four ghost positions to
the maze data. We use the same corner positions for the ghosts and power
pellets. If a corner is blocked, we use the nearest available cell.

We also found that knowing a cell is open does not tell us whether we can
enter it from the left. A wall can still separate two open cells.
We [added shared movement checks](https://github.com/DaftTake/pac-man/issues/7#issuecomment-6467443716) in
[navigation.py](../src/maze/navigation.py). Pac-Man and the ghosts now
check both sides of each passage in the same way.

### We made the first maze easy to reproduce

When either of us found a problem, we needed a way to see the same layout.
We use the configured seed for the first maze. We [reserved zero](https://github.com/DaftTake/pac-man/issues/7#issuecomment-6467443716)
as an internal request for a random seed on later levels.

This distinction also affected the [configuration checks](../src/config/loader.py).
If a player puts zero in the config, we warn them and use 42 for level one.
The app can still request random layouts for the rest of the game.

## How we connected the engine and the display

### We used a temporary viewer so we could work in parallel

We could already [draw the maze and pellets](https://github.com/DaftTake/pac-man/issues/10) while the engine was
still in progress. We used the viewer to check the images and movement.
The early viewer had its own movement timers. Seeing a ghost move there
told us the drawing worked. We still had to test contact and scoring with
the real engine.

We used [issue #11](https://github.com/DaftTake/pac-man/issues/11) to agree on what the display needed. We shared
an [engine checklist](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7008093300), a [guide to the engine data](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7163462842)
and [feedback from a test run](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7187609556).

### We fixed two different problems with one change to the timers

Sometimes Pac-Man had already stopped, but we still had to wait for the
next movement step after pressing a key. We also wanted frightened ghosts
to move at half speed. Our [first attempt](https://github.com/DaftTake/pac-man/commit/00fb8e1c77a2548c9fb4b821594397bdc0139ed2) skipped every
other ghost move. The speed was right, but the ghosts kept stopping.

We [split the movement timers](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7377199749) and
[discussed the effect on the renderer](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7377663078). A stopped player
can now start a valid move immediately. A frightened ghost takes twice as
long to cross a cell. If it was halfway across when the speed changed,
we keep it halfway across.

This meant we had to [update the display too](https://github.com/DaftTake/pac-man/commit/afba73740ff01e558788c9a4b66eaf377446d1ea).
The app now sends separate movement progress values for the player and
the ghosts. The renderer uses both values in the same frame.

### We treated a pellet and a ghost differently

We [reported two timing problems together](https://github.com/DaftTake/pac-man/issues/10#issuecomment-7255079337). A pellet
could disappear while Pac-Man was still approaching it. A ghost could
also cost us a life before the two characters appeared to touch.

Both problems came from using the destination cell too early. We chose
different rules because the player expects different things to happen.

- **Pellets.** We collect a pellet when Pac-Man reaches its cell. We apply
  the power effect before checking contact at that instant.
- **Ghosts.** Waiting for both characters to reach the same cell made them
  overlap too much. We [added a contact distance](https://github.com/DaftTake/pac-man/issues/11#issuecomment-7418751510) and
  compare their positions between cells. This also catches a head-on
  meeting when they cross paths.

### We changed how we draw the maze

When we [compared Pygame with MLX](https://github.com/DaftTake/pac-man/issues/10#issuecomment-7078263528), we looked at how we
could resize sprites ourselves. We now select the source pixel for each
pixel in the new image. We keep the result so we can use it again.

Drawing every wall pixel for every frame would repeat a lot of work.
We [discussed the cost](https://github.com/DaftTake/pac-man/issues/16#issuecomment-7441926321) and [changed the renderer](https://github.com/DaftTake/pac-man/issues/16#issuecomment-7441936449).
We draw the walls once per level and prepare two pellet images. We can
then remove a single pellet without rebuilding the maze image.

### We tried three positions for the information panel

We first described a [bar below the maze](https://github.com/DaftTake/pac-man/issues/13). We then considered a
[300-pixel panel on the left](https://github.com/DaftTake/pac-man/issues/13#issuecomment-7308854952). We ended up with a
[bar above the maze](https://github.com/DaftTake/pac-man/issues/13#issuecomment-7380979126). We gave the score, lives, level
and timer one column each. The renderer leaves space for the bar before
it calculates the cell size.

## How we connected a full game

### We agreed on what the menus should return

We needed a way to use the same menu controls for Start, Resume and Exit.
We [agreed that each screen would return an action](https://github.com/DaftTake/pac-man/issues/12#issuecomment-7459095024).
For example, the pause menu returns `resume`. The app then resumes the
engine and switches back to play.

We [finished the screens](https://github.com/DaftTake/pac-man/issues/12#issuecomment-7585541754) before we
[connected them in the app](https://github.com/DaftTake/pac-man/issues/14#issuecomment-7633712572). This let us use one window
for the full game. We create a new engine for each level. Before we
replace it, we copy the score and remaining lives so the next level
starts with the right totals.

### We decided who should handle the score file

When we [planned name entry](https://github.com/DaftTake/pac-man/issues/12#issuecomment-7306694320), we needed more than the
direction keys. We had to accept letters, digits and spaces, and handle
Backspace and Enter separately. We also needed the menu to display scores
without opening a file each time we drew the screen.

We already used JSON in earlier projects and in our configuration.
We chose the same format for scores. We [agreed on the order of operations](https://github.com/DaftTake/pac-man/issues/15#issuecomment-7419336168).
We load the list at startup, add the submitted name and score after a win
or loss, and save the ten highest scores.

We treat a missing file and a damaged file differently. A missing file
is normal on the first run. If we cannot read an existing file, we leave
it alone so an empty list cannot replace the player's scores.

### We made the last level easier to test

We wanted to check the victory screen without playing through ten mazes
after every menu change. We [connected the cheat keys to the display](https://github.com/DaftTake/pac-man/issues/17).
The panel shows when cheats are active, so we can tell whether protection
from ghosts is on during a test.

We keep protection active across levels. A skip works differently.
The engine clears the request as soon as it reads it. One press of N
therefore takes us to the next level without skipping the rest of the game.

### We adjusted the time after playing larger mazes

On a maze with 358 pellets, Pac-Man needs at least 89.5 seconds just to
visit those cells at four moves per second. With a fixed 90-second timer,
we had almost no time to turn back or avoid a ghost.

We [changed the timer and ghost speed](https://github.com/DaftTake/pac-man/commit/50559c7e9faaae74a750dae92092d6860d3127e6). We keep the base
time for up to 200 pellets. Above that, we give the player more time in
proportion to the starting pellet count. We also [changed the level sizes](https://github.com/DaftTake/pac-man/commit/6a8ac434f8707d1596dd9dcbea5e6b49cb0c8593)
so the first maze starts at 15 × 15 and the last one reaches 31 × 29.

## What we check together

We use our [playtest checklist](README.md#our-final-checklist) when a change
affects more than one part of the game. For example, after a change to
score saving, we enter a name, close the game and open it again. Seeing
the name after a restart tells us that we actually wrote the file.
