# Clinical Text to Standard Codes Mapper (using MetaMapLite)

## Overview

This project is a clinical text processing tool that extracts medical conditions and medications from free-text clinical notes and maps them to standardized biomedical concepts using **MetaMapLite** and **UMLS terminologies**.

The project provides two interfaces:
1.  **Command Line Interface (CLI):** For processing text files in a terminal environment.
2.  **Graphical User Interface (GUI):** A user-friendly desktop application for interactive text entry and visualization.

The tool:
- Identifies **clinical conditions** using **SNOMED CT**
- Identifies **medications** using **RxNorm**
- Detects **negation** of clinical conditions using rule-based lexical cues
- Outputs structured, deduplicated results

This project was developed for a **medical informatics course** and focuses on transparency, reproducibility, and explainable rule-based NLP.

## Features

- **Dual Interfaces:** Choose between a scriptable CLI or an interactive GUI.
- **Standardized Mapping:** Maps free text to UMLS concepts (SNOMED CT & RxNorm).
- **Negation Detection:** Distinguishes positive vs. negative conditions (e.g., "No history of diabetes").
- **Visual Feedback (GUI):** Color-coded results to easily distinguish between medications, positive conditions, and negated conditions.
- **Privacy-Focused:** Runs entirely locally; no data is sent to external cloud APIs or LLMs.

## Project Structure

```bash
├── app/
│   ├── gui.py                  # Entry point for the GUI application
│   ├── mapper.py               # Entry point for the CLI tool
│   ├── metamaplite_client.py   # Wrapper for calling the MetaMapLite engine
│   ├── parser.py               # Logic for parsing JSON output and detecting negation
│   ├── requirements.txt
│   ├── sample1.txt
├── public_mm_lite/             # MetaMapLite installation directory
└── README.md
```

## ⚙️ Prerequisites

- Linux (or Windows via WSL2)
- Python 3.9+
- Java 8+
- MetaMap Lite 3.6.x
- UMLS 2022AA or 2022AB USAbase dataset (Level 0+4+9)

## Setup

### 1. Install MetaMapLite

Download and extract:
- `public_mm_lite_3.6.2rc8_binaryonly.zip`
- A compatible UMLS dataset (e.g., 2022AA or 2022AB)

Extract **both** into the same directory:

```bash
unzip public_mm_lite_3.6.2rc8_binaryonly.zip
unzip public_mm_data_lite_usabase_2022AA.zip
```

Ensure the final structure looks like:
```bash
public_mm_lite/
├── metamaplite.sh
├── data/
│   └── ivf/
│       └── 2022AA/
│           └── USAbase/
```

## How to Run

### Option 1: Graphical User Interface (GUI)

The GUI provides an interactive window where you can type or paste clinical text and see results instantly.

To launch the GUI:

```bash
python3 ./app/gui.py
```

Using the GUI:

    Input: Type or paste clinical notes into the "Clinical Text Input" box.

    Process: Click the Submit button (or press Enter).

    View Results: The tool will process the text in the background and display the results in the bottom pane.

Color Legend:

    <span style="color:green">Green</span>: Medications (RxNorm)

    Black: Positive Conditions (SNOMED CT)

    <span style="color:gray">Grey</span>: Negated Conditions (e.g., "No history of...")

### Option 2: Command Line Interface (CLI)

The CLI is ideal for processing existing text files or for integration into batch workflows.

To run the CLI:

```bash
python3 ./app/mapper.py <path/to/txt>
```

Example:

```bash
python3 ./app/mapper.py ./samples/sample3_negation.txt
```

CLI Output:

Conditions (SNOMED CT):<br />
\- Diabetes Mellitus (CUI: C0011849) [negative]

Medications (RxNorm):<br />
\- atorvastatin (CUI: C0286651)

## How It Works

### 1. Concept Extraction

The tool uses **MetaMapLite** to identify biomedical concepts in text and map them to UMLS Concept Unique Identifiers (CUIs).

- Conditions are selected from **SNOMED CT**
- Medications are selected from **RxNorm**
- Concepts are filtered using UMLS semantic types

### 2. Negation Detection

Negation is handled using **rule-based sentence-level detection**.

A condition is marked as **negative** if one of the following phrases appears earlier in the same sentence:

- `no history of`
- `denies`
- `without`
- `negative for`
- `free of`
- `absence of`

If no negation phrase is detected, the condition is marked as **positive**.

This approach prioritizes **precision** and interpretability over completeness.

### 3. Deduplication

Extracted concepts are deduplicated by **CUI**, ensuring each concept appears only once in the output.


## Limitations

- Negation detection is rule-based and not exhaustive
- Temporal information (historical vs current) is not modeled
- Section detection (e.g., PMH, Assessment) is not implemented

## License and Data Use

This project uses:

- MetaMapLite (NLM)
- UMLS terminologies (SNOMED CT, RxNorm)

Use of UMLS resources requires an approved UMLS license from the U.S. National Library of Medicine.

## Author

Enes Ağaoğlu (Medical Informatics Term Project)