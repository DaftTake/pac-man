# How we worked together

We are wabbad and msbayihi. We worked on the game logic and the display
at the same time. We used a temporary viewer so we could test the display
while we were still building the engine.

We outlined the project in Notion and organized our tasks in GitHub Projects.
We used the [issue threads](https://github.com/DaftTake/pac-man/issues?q=is%3Aissue)
to share progress and review each other's work. We kept the code and
commit history in our [GitHub repository](https://github.com/DaftTake/pac-man).

Our [team notes](team-decisions.md) explain how we split the work and
why we changed parts of our original plan.

| Stage | What we worked out together |
|---|---|
| [Planning](team-decisions.md#what-we-planned-in-notion) | Which parts we could build in parallel and what each part needed. |
| [First maze](team-decisions.md#how-we-built-the-first-playable-maze) | How to use the parser output, place pellets and check walls. |
| [Engine and display](team-decisions.md#how-we-connected-the-engine-and-the-display) | How to match what we saw on screen with what happened in the game. |
| [Full game](team-decisions.md#how-we-connected-a-full-game) | How to move between screens, carry progress and save scores. |

## What we noticed during play

| What we saw | What we changed | How we can test it again |
|---|---|---|
| Pellets disappeared too soon. | We moved collection to the end of each move. | Watch a pellet as Pac-Man approaches it. |
| Ghosts could hit us too early. | We used the positions we draw on screen to check contact. | Approach a ghost head on, then pass one in the next corridor. |
| Frightened ghosts stopped between moves. | We doubled the time per move. | Eat a power pellet and watch the ghosts slow down. |
| We ran out of time on larger mazes. | We based the timer on the starting pellet count. | Compare the starting times on levels 1 and 10. |

## Our final checklist

- Start a game. Pause it and check that the timer stops.
- Resume the game. Check that the score and lives stay the same.
- Use C and N to advance through the levels. Check the victory screen.
- Lose the last life. Check the final score and enter a name.
- Restart the game. Check that the score is still in the list.
- Change a setting in a copy of the configuration file. Check the warning
  for an invalid value.
