# Pac-Man

The level size should be at least 3 cells wide and 3 cells high.

Install dependencies with `make install`. Run the game with `make run` or supply another JSON configuration file with `make run CONFIG=other.json`.

The assigned `mazegenerator` 2.1.0 wheel is in `wheels/`. The maze adapter calls it with `perfect=False` and reports generation errors without a traceback.

The `highscore_filename` setting names a JSON file beside the configuration file. The default is `highscores.json`. Names can contain up to 10 ASCII letters, numbers, or spaces. Scores are non-negative integers, and the best ten are kept.

```json
{"highscores": [{"name": "PLAYER 1", "score": 100}]}
```

The viewer loads scores at startup. The menu still needs to collect a name when a run ends, save the score, and display the scores.
