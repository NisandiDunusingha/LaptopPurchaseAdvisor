
# Laptop Purchase Advisor

Laptop Purchase Advisor is a Prolog-based expert system that recommends suitable laptop hardware specifications based on the user's primary usage, budget and portability preferences.

The system combines a SWI-Prolog recommendation engine with a modern Python CustomTkinter graphical user interface.

## Features

- Modern graphical user interface
- Dark, Light and System appearance modes
- Personalized laptop specification recommendations
- Budget classification and input validation
- Processor, RAM, storage and graphics recommendation cards
- Rule-based recommendation explanations
- Insufficient budget warnings
- Reset functionality
- Responsive layout
- Original application graphics and icons

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| CustomTkinter | Graphical user interface |
| Pillow | Image and graphic handling |
| SWI-Prolog | Knowledge base and inference engine |
| JSON | Communication between Python and Prolog |
| Git and GitHub | Version control and collaboration |

## Supported Laptop Classes

- Basic
- Balanced
- Portable
- Business
- Creator
- Gaming

## Budget Classification

| Budget Category | Amount |
|---|---|
| Low | Below 150,000 |
| Medium | 150,000 to 299,999 |
| High | 300,000 and above |

The budget must be a positive integer.

## System Architecture

1. The user enters their preferences in the Python interface.
2. Python validates the inputs.
3. Python sends a query to the SWI-Prolog expert system.
4. Prolog evaluates the recommendation rules.
5. The expert system returns its result in JSON format.
6. Python displays the recommended hardware specifications and matching rule.

## Main Project Files

- app.py — Graphical user interface
- prolog_bridge.py — Python and Prolog integration
- advisor.pl — Expert system recommendation rules
- specification.pl — Laptop hardware specifications
- requirements.txt — Python dependencies
- assets/ — Application graphics and icons
- tests/ — Existing project tests
- test_prolog_bridge.py — Python integration helper tests
- test_ui_helpers.py — Interface helper tests
- documentation/screenshots/ — Application screenshots

## Installation

### Prerequisites

Install the following software:

- Python
- SWI-Prolog
- Git

### Install Python Dependencies

Open the project folder in a terminal and run:

```bash
python -m pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

### Verify SWI-Prolog

```bash
swipl --version
```

## Running Tests

```bash
python -m unittest test_prolog_bridge test_ui_helpers -v
```

### Python Test Results

- Total tests executed: 14
- Tests passed: 14
- Tests failed: 0

The automated tests cover input validation, preference mapping, result formatting and simulated Prolog responses.

Live recommendation testing is performed through the running application.

## Developer Contributions

### Developer 1 — Expert System

- Prolog knowledge base
- Budget classification
- Recommendation rules
- Hardware specification facts
- Expert system testing
- JSON recommendation output

### Developer 2 — User Interface and Integration

- Python graphical user interface
- Advanced CustomTkinter dashboard
- Dark and light appearance modes
- Application logo, graphics and hardware icons
- User input validation
- Python–Prolog integration
- Recommendation result presentation
- Responsive layout improvements
- Python helper testing
- Interface documentation

## Screenshots

Application screenshots are located in the documentation/screenshots directory.

## Project Purpose

This project demonstrates how a rule-based expert system can support laptop purchasing decisions through an interactive graphical user interface.
