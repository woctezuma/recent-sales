# Data visualization for recently released Steam games

[![Build status][build-image]][build]
[![Code coverage][codecov-image]][codecov]
[![Code Quality][codacy-image]][codacy]

This repository contains the following code:
-   [`main.py`](main.py) to compute & visualize histograms for recently released Steam games,
-   [`list_daily_releases.py`](list_daily_releases.py) to evaluate release-week sales and revenue (see the [historical 2017 output](output.txt)).

Release-week snapshot loading lives in [`snapshots.py`](snapshots.py), calculations in [`release_analysis.py`](release_analysis.py), and ranking output in [`release_reporting.py`](release_reporting.py). The original `list_daily_releases.py` imports and entry point remain available.

## Requirements

-   Install [Python 3.11 or later](https://www.python.org/downloads/).

-   Install the project and its dependencies:

```bash
python -m pip install .
```

-   Download SteamSpy data every day to build a time series. Set up an automated task to run the following daily:

```python
import steamspypi

steamspypi.load()
```

## Usage

Run the default revenue histogram for games added during the past 48 days:

```bash
recent-sales
```

Select the time window and feature, and save the histogram instead of displaying it:

```bash
recent-sales --window-days 30 --feature Price --output price.png
```

Use `--window-days 0` to include the whole catalog. Available features are `Revenue`, `Price`, `Steam Score`, `#players`, `Average playtime`, and `Cumulated playtime`.

Snapshots are read from `data/` by default. Use `--data-dir` to select another directory and `--date YYYYMMDD` to process a specific current snapshot. Run `recent-sales --help` for all options.

For release-week sales and revenue rankings, run:

```bash
recent-sales-analysis --window-days 30 --sales-lag 7 --num-ranks 20
```

The analysis CLI also accepts `--date YYYYMMDD`, `--data-dir`, and `--dict-filename` to configure the analysis date, snapshot directory, and appID cache path. Run `recent-sales-analysis --help` for all options.

The script forms `python main.py` and `python list_daily_releases.py` remain available when running from a source checkout.

Example input data downloaded from October through December 2017 is available [in this repository](https://github.com/woctezuma/recent-sales-data).

Output includes distributions of:
-   revenue (product of price and number of players),
-   price,
-   number of players,
-   user score,
-   average playtime,
-   cumulated playtime (for all players).

The histograms below are historical examples generated from that 2017 dataset, not current Steam charts.

![revenue](https://i.imgur.com/h14Zr9W.png)

![price](https://i.imgur.com/iNZBAio.png)

![number of players](https://i.imgur.com/L7Wme1D.png)

![user score](https://i.imgur.com/ikhiOSt.png)

![average playtime](https://i.imgur.com/NYTMqGH.png)

## Historical rankings from the 2017 dataset

The rankings in this section are frozen examples from the original 2017 sample. They are not current Steam charts.

### Most profitable games in the sample

1.    Grand Theft Auto V
2.    Counter-Strike: Global Offensive
3.    Left 4 Dead 2
4.    PLAYERUNKNOWN'S BATTLEGROUNDS
5.    ARK: Survival Evolved
6.    Counter-Strike: Source
7.    Sid Meier's Civilization V
8.    The Elder Scrolls V: Skyrim
9.    Portal 2
10.   Call of Duty: Black Ops II

Note: This does not take into account F2P games, as the revenue is based on the game price listed on the Steam store.

### Most profitable recent releases in the sample (48-day window)

1.    F1 2017
2.    Car Mechanic Simulator 2018
3.    Foxhole
4.    Sine Mora EX
5.    Citadel: Forged with Fire
6.    Interplanetary: Enhanced Edition
7.    Fate/EXTELLA
8.    Halcyon 6: Lightspeed Edition
9.    Quake Champions
10.   West of Loathing
11.   The Legend of Heroes: Trails of Cold Steel
12.   \>observer_
13.   Super ComboMan: Smash Edition
14.   Battlestar Galactica Deadlock
15.   Startup Company

Note: Games with "Enhanced Edition" or "Lightspeed Edition" are likely remastered versions of older games, so they might not be the most profitable in practice. Indeed, their userbase likely consists of owners of the older game, which have been freely upgraded to the new game and artificially inflates the revenue computed on this page.

## References

-   Steam Blog post: ["Top Steam Releases of April 2019"](https://steamcommunity.com/games/593110/announcements/detail/2565275416677184326)
-   Steam Blog post: ["Data Deep Dive: How are new releases on Steam performing?"](https://steamcommunity.com/groups/steamworks/announcements/detail/2117195691992645419)
-   Steam Research appendix: ["Research notes: What we studied and why"](https://partner.steamgames.com/doc/blog/2020/new_releases)

<!-- Definitions -->

[build]: <https://github.com/woctezuma/recent-sales/actions>
[build-image]: <https://github.com/woctezuma/recent-sales/workflows/Python package/badge.svg?branch=master>

[codecov]: <https://codecov.io/gh/woctezuma/recent-sales>
[codecov-image]: <https://codecov.io/gh/woctezuma/recent-sales/branch/master/graph/badge.svg>

[codacy]: <https://www.codacy.com/app/woctezuma/recent-sales>
[codacy-image]: <https://api.codacy.com/project/badge/Grade/9f6e0b8724f74ce890b2216bc53aa5a9>
