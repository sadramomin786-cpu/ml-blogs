# K-Nearest Neighbors Interactive Blog — Project Report

## 1. Aim
To explain the K-Nearest Neighbors (KNN) classification algorithm using a small interactive website with a hands-on example, a game, a quiz, and live data from a public weather API.

## 2. Introduction
KNN is a supervised machine-learning method used for classification and regression. For classification, it compares a new sample with stored labeled samples and predicts a label based on the labels of its nearest neighbors.

## 3. Working principle
1. Store examples with known labels.
2. Calculate the distance from the query point to each training example. This project uses Euclidean distance.
3. Sort by distance and select the K nearest examples.
4. Use majority voting to determine the predicted class.

## 4. Interactive example
The playground classifies a mystery fruit using two illustrative numeric features: sweetness and crunchiness. The user can change either feature and the K value. The visualization highlights nearby examples and displays the nearest-neighbor distances and class votes. These values are synthetic teaching examples and should not be treated as scientific fruit measurements.

## 5. Game and quiz
The Neighbor Detective game contains five shuffled rounds. Players choose the predicted class and receive feedback explaining the majority vote. A separate five-question concept quiz checks understanding of K, distance, voting, feature scaling and neighborhood size; questions and answer choices are shuffled on replay.

## 6. Live data
The live-data section fetches current conditions and hourly weather forecasts for selected Indian cities through the Open-Meteo Forecast API. The website reports temperature, humidity, wind speed and hourly forecast values. This is an API integration demonstration; the live weather values are not presented as KNN training labels.

## 7. Tools used
- HTML, CSS and JavaScript for the interactive static website
- Python standard library for the standalone KNN example and tests
- Open-Meteo Forecast API for live weather values

## 8. Advantages
- Simple and visual approach to classification
- Easy to adjust K and observe how predictions change
- No training phase is required for the basic KNN algorithm
- Multiple examples allow the user to inspect individual neighbor distances

## 9. Limitations
- Predictions depend on the distance metric, chosen features and K value
- Features with different scales may need preprocessing
- A small illustrative dataset cannot represent all real-world cases
- Live weather requires internet access and an available external API

## 10. Conclusion
The project demonstrates KNN classification through an interactive visualization and a beginner-level Python implementation. It also demonstrates how an application can fetch and display current external data while handling request failures clearly.
