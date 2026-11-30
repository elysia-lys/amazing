# mazegen: logic fixes

The 4 fixes made to yeliew's original `generate_maze.py` logic:

| #   | What changed                                                                                    | File           | Subject rule it fixes                                                                               |
| --- | ----------------------------------------------------------------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------- |
| 1   | The outer border stays closed at the entry and exit                                             | `generator.py` | *"there must be walls at the external borders"*                                                     |
| 2   | The "42" is centred on the centre cell, with a free ring around it (minimum 9x7 instead of 7x5) | `generator.py` | *"the four corners and the centre are open corridors"*, *"full connectivity and no isolated cells"* |
| 3   | `seed=None` picks a seed **and stores it**                                                      | `generator.py` | *"reproducibility via a seed is required"*                                                          |
| 4   | Entry or exit on a "42" cell raises `ValueError`                                                | `generator.py` | *"Entry and exit exist … inside the maze bounds"*, *"must always provide a clear error message"*    |
