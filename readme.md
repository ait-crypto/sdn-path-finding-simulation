SDN key relay for QKDN simulation<!-- omit in toc -->
==

- [1. Overview](#1-overview)
- [2. Usage](#2-usage)
  - [2.1. Install](#21-install)
  - [2.2. Usage](#22-usage)
- [3. Related publications](#3-related-publications)
- [4. Acknowledgements](#4-acknowledgements)

# 1. Overview

This repository contains a small simulation tool for comparing different key relay path algorithms.

![Example network](doc/images/Example.png)

Out of the box the tool provides:

- Random QKD Network generation, saving and loading of any size.
- Relay path calculation between any source and destination node.
- 3 different path calculation algorithms:
  - Dijkstra with a fractional weighting function
  - Dijkstra with a linear weighting function
  - Max/min (bottleneck) algorithm with a linear weighing function
- Automatic consecutive execution simulating consecutive increased demand

# 2. Usage

## 2.1. Install

The tool is written in python. So:

**Step 1:** Install Python

In Ubuntu do:
```shell
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

**Step 2:** Create virtual environment:

```shell
python3 -m venv .venv
```

**Step 3** activate virtual environment (Linux):

```shell
source .venv/bin/activate
```

**Step 4** install dependencies:

```shell
pip install --upgrade pip
pip install -r requirements.txt
```

## 2.2. Usage

Start the config tool with:

```shell
python3 main.py
```

The tool then guides you with commandline inputs through the simulation setup.

For example re-creating the example results from the paper:

```text
--- Graph Selection ---
1. Generate new random graph
2. Load a saved graph
3. Quit
Select an option: 2
```

```text
--- Graph Selection ---
1. example_graph.graphml
Select graph to load: 1
```

```text
Loaded graph: example_graph.graphml

--- Path Selection ---
1. Choose source and destination
2. Auto generate N
3. Save graph
4. Regenerate graph
5. Quit
Choose an option: 2
```

```text
Source node (0–4): 0
Destination node (0–4): 4

--- Algorithm Selection ---
1. Dijkstra (Fractional)
2. Dijkstra (Linear)
3. Max–Min Algorithm
Select first algorithm (1–3): 2
Select second algorithm (1–3): 3
Selected algorithms: Dijkstra (Linear) (li), Max–Min Algorithm (mm)
How many repetitions (N): 10
Enter output directory where PNGs will be stored: ./tmp
```

# 3. Related publications

This repository complements research presented in the following publications:

- TODO when published.

# 4. Acknowledgements

Different aspects of this work were enabled by Co-funding:

From the Österreichische Forschungsförderungsgesellschaft mbH (FFG) research program "Breitband Austria 2030: GigaApp 2. Ausschreibung" under Project Number: FO999917949 ("Q-Crit Austria").
From Digital Europe Program under project numbers 101091642 ("QCI-CAT"), 101091588 ("QUARTER"), and 101091564 ("eCausis").
From European Union’s Horizon Europe research and innovation program under Grant Agreement No. 101114043 ("QSNP").

<img src="https://www.eacea.ec.europa.eu/sites/default/files/styles/embed_large_2x/public/2022-11/EN%20Co-Funded%20by%20the%20EU_POS.png" width="400"> <img src="doc/images/FFG_Logo_EN_RGB_1500px.png" width="250">