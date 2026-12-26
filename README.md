# LLM Cost Optimization Study

## Project Overview

This project compares Google Gemini models for invoice Order ID extraction.

The objective is to evaluate model accuracy, response latency, token usage, and estimated API cost to identify a suitable model for this task.

## Models Evaluated

- Gemini 3.5 Flash-Lite
- Gemini 3.1 Flash-Lite
- Gemini 3.5 Flash

## Methodology

- Five synthetic invoice test cases were used for each model.
- Model responses were compared with expected Order IDs.
- Input tokens, output tokens, latency, and estimated costs were recorded.
- API errors were recorded separately.

## Experimental Results

| Model | Completion Rate | Accuracy on Successful Requests | Average Latency |
|---|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 100% | 100% | 0.895 sec |
| Gemini 3.1 Flash-Lite | 100% | 100% | 25.357 sec |
| Gemini 3.5 Flash | 20% | 100% | 63.975 sec |

Note: Gemini 3.5 Flash had four quota-related failures. Its accuracy figure applies only to its one successful request.

## Estimated Cost

- Gemini 3.5 Flash-Lite: $0.0001698
- Gemini 3.1 Flash-Lite: $0.0001240
- Gemini 3.5 Flash: $0.0001485 for one successful request

These are estimates based on assumed API prices, not confirmed billing charges. The Flash result is not directly comparable because four requests failed.

## Key Findings

- Both Flash-Lite models completed all five requests correctly.
- Gemini 3.1 Flash-Lite had the lowest estimated total cost.
- Gemini 3.5 Flash-Lite had the lowest average latency.
- Gemini 3.5 Flash experienced API quota limitations.

## Limitations

- Only five invoice test cases were evaluated per model.
- Latency can vary due to network and API conditions.
- Cost estimates depend on assumed pricing.
- Larger datasets and repeated experiments are needed.

## Technologies Used

- Python
- Google GenAI SDK
- Gemini API
- CSV
- Git and GitHub

## Project Deliverables

The `Final_Submission` folder contains:

- PDF report
- Text report
- PowerPoint presentation

## Author

Yarvayasaswini
