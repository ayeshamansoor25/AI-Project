# Smart Campus Navigator

The Smart Campus Navigator is an AI-driven desktop application that helps students and faculty find optimal routes across a university campus. It models the campus as a graph and uses classical search algorithms (DFS and A*) to compute paths based on actual distance data. The system is built using Python with a simple GUI for user interaction.

---

## Features

- AI-powered route computation using Depth-First Search (DFS) and A* algorithms
- Interactive GUI built with Tkinter
- Real map display and routing with tkintermapview
- Travel time estimation based on selected travel mode (walking, biking, or driving)
- Offline functionality using preloaded CSV files
- Visual display of both shortest and all possible paths

---

## Project Structure

campus-navigator/
│
├── Campus_map.py
├── NavigationGUI.py
├── PathFinding.py
├── Util.py
├── Test.py //Unnecessary, just used for personal tests and runs
├── campus.csv
├── campus_coords.csv
├── README.md
└── report.pdf (Optional detailed project report)

---

## How to Run

1. Clone or download this repository.
2. Make sure you have Python 3.11+ installed.
3. Install required libraries.

Run the main script:

NavigationGUI.py
Note: It may take a few seconds for the campus map to fully load when the application starts — please be patient.

Requirements
The following Python libraries must be installed:

tkinter
tkintermapview
networkx
csv
math
heapq
(If tkinter is not pre-installed, install using your system’s package manager or use a Python distribution that includes it.)

To install tkintermapview:
pip install tkintermapview

To install networkx:
pip install networkx

---

## Limitations
The system works offline and uses static data — any campus layout changes must be updated manually in CSV files.
It supports only one campus map at a time.
No real-time GPS or constraint handling (e.g., stairs, building closures).
Travel time is estimated based on fixed average speeds.

---

## Future Enhancements
Multi-campus or scalable design
Real-time path updates
Mobile deployment
Integration with live GPS tracking

---

## Author's Note:
This project was created as a personal learning experience, however it has the potential to be extended to be used in real-world applications. Some applications include using the idea for navigation maps in malls or big office buildings or as a tool for emergency responders to navigate through a campus or building quickly.
For any questions or to collaborate, please reach out to me at my Gmail. I'd be happy to discuss further!