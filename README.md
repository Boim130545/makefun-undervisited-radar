# Undervisited Radar Forecaster

A Python 3.13 robust forecaster for the make.fun "Undervisited Radar: Rank the Next Roblox Breakout" competition.

## What it does
Reads a game snapshot from `/input/<id>.in`, estimates platform growth drift (week kind), filters eligible games (`visits < 25000`), scores them using recent visit growth trends, staying power modifiers (favorites ratio and session length), and release recency, and outputs a ranked list of up to 10 breakout candidates to `/output/<id>.out`.

## How to run
```bash
python3 main.py <input.in>
```
