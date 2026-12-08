# Grocery pipeline

A price-comparison pipeline: search a few stores for a weekly list, line the prices up in a matrix, and pick the cheapest single store or pair of stores. The result feeds Home Assistant shopping lists.

## What's in this folder

| File | What it does |
| --- | --- |
| `search.py` | Searches two kinds of store site (a JSON search API and a server-rendered shop). Base URLs come from the `STORE_A_BASE` / `STORE_B_BASE` environment variables; nothing real is hard-coded. |
| `matrix.py` | Builds the price matrix and works out the cheapest single store and pair of stores. The item list in the repo is **sample data**; real shopping lists stay private. |
| `view.py` | Prints filtered search results for a quick look |

Raw search dumps and personal shopping lists are not included. Wiring this through to the Home Assistant todo lists as a tidy packaged pipeline is **code coming**.
