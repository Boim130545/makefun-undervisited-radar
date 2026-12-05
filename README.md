# Undervisited Radar: Logistic Regression Forecaster

This program is a logistic regression forecaster designed to identify up-and-coming games on Roblox by predicting their breakout probability.

## Functionality
The program analyzes a snapshot of game records to rank potential breakout hits. It identifies eligible games (those with total visits < 25,000) and ranks them by their likelihood of reaching 100,000 visits within 30 days, outputting the top 10 IDs.

## Forecasting Approach
The forecaster uses a three-stage approach:
1. **Platform-Drift Gate**: It first assesses the platform's overall growth. If the platform is not showing sufficient growth (the gate is "none-week"), the forecaster returns an empty list.
2. **Feature Extraction**: For each eligible game, it computes 12 features, including visit metrics (log visits, recent 3-day and 7-day sums), growth rates, favorites ratio, and session length.
3. **Logistic Regression Model**: The extracted features are standardized using mean and standard deviation values stored in `weights.json`. The model then applies a logistic regression formula (a weighted sum with a bias, followed by a sigmoid function) to predict the breakout probability.

The model was trained offline on the kit's 12 practice snapshots using balanced class weights and light L2 regularization.

## How to Run
The program is designed to run in an environment that provides input snapshots in the `/input` directory and expects outputs in the `/output` directory.
- **Language**: Python 3.13
- **Environment**: Standard library only.
- **Usage**: The program reads `/input/<id>.in` and writes the ranked list of game IDs as `{"ranked": [...]}` to `/output/<id>.out`.

## Performance
In local testing against the public example snapshots, this v2 forecaster passes 6 of the 13 public examples (44 of 100 points).
