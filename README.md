# Real-Time Trivia Master

A dynamic, multiple-choice trivia game built with Python and Flet. This application fetches fresh data from a public API to provide a seamless, educational, and fun gaming experience on your desktop.

## Features

* **Live API Integration:** Connects to the [Open Trivia Database (OpenTDB)](https://opentdb.com/) to fetch 10 random questions per session without requiring API keys.
* **Game Customization:** Users can select categories.
* **Interactive Feedback:** Real-time visual validation of answers using green and red highlighting.
* **State Management:** Efficiently tracks score, question indexing, and screen transitions using a centralized state dictionary.
* **Data Sanitization:** Automatically decodes HTML entities like `&quot;` from API responses for professional text rendering.

## Privacy & Security

* **Keyless Architecture:** No secret tokens or user accounts are needed.
* **No Local Tracking:** The application does not store cookies, local files, or user history.
* **Safe Exploration:** All code is open-source and relies on a public, non-commercial education API.

## Prerequisites

* **Python 3.8+**
* **Flet** library
* **Requests** library

Install dependencies:
```bash
pip install flet requests
