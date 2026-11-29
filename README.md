# 🛡️ SafeHaven: Disaster Management & Emergency Response Optimization

**SafeHaven** is a decision-support and optimization platform engineered for municipal emergency operation centers, civil defense forces, and relief taskforces. It transforms disaster response from reactive scrambling to proactive, mathematically optimal, and equitable decision-making.

---

## 🎯 Sustainable Development Goals (SDGs) Compliance

SafeHaven directly implements and advances:
- **SDG 11: Sustainable Cities & Communities (Target 11.5)**
  - *Goal:* Substantially decrease the number of deaths and people affected, and substantially decrease economic losses caused by disasters.
  - *SafeHaven Implementation:* Capacity-constrained dynamic evacuation routing and vulnerability-first shelter matching prioritize elderly, informal waterfront settlements, and children while preventing corridor crush bottlenecks.
- **SDG 13: Climate Action (Target 13.1)**
  - *Goal:* Strengthen resilience and adaptive capacity to climate-related hazards and natural disasters.
  - *SafeHaven Implementation:* Compound advection-diffusion wave simulation models flood surges and wildland-urban interface hazards over time, predicting hourly displaced evacuee waves before infrastructure collapses.

---

## ⚡ Core Operational Modules

1. **Adaptive Evacuation Routing & Hazard Avoidance (`core/dm_engine.py`)**
   - Implements multi-objective Dijkstra and min-cost flow routing that dynamically penalizes corridors with rising flood inundation or debris risk.
   - Balances physical road distance against risk penalties to ensure evacuees are never routed into compromised choke-points.

2. **Vulnerability-Weighted Shelter Allocation**
   - Fair matching algorithm that maps endangered population zones to fortified safe sanctuaries.
   - Strictly enforces capacity limits while minimizing aggregate person-kilometer transit displacement.

3. **Multi-Dimensional Aerial Logistics Knapsack**
   - Solves emergency airdrop payload optimization under dual weight and volumetric payload constraints.
   - Maximizes survival utility (trauma kits, potable water, MREs, emergency communications).

4. **Climate Inundation Surge & Influx Wave Simulator**
   - 2D grid advection-diffusion propagation under prevailing wind and topographical vectors.
   - Influx recurrence forecasting hourly displaced citizens across the emergency horizon.

5. **Multi-Agency Byzantine-Resilient Dispatch Verification**
   - Chinese Remainder Theorem (CRT) secret reconstruction requires consensus across Civil Defense, Armed Forces, and Municipal Authorities before dispatching convoys over damaged radio channels.
   - Formal loop invariant and proposition checkers prevent overcapacity and hazardous dispatches.

---

## 🚀 Running SafeHaven

### 1. Interactive Web Dashboard (Streamlit Mission Control)
Run the web application:
```powershell
python -m streamlit run ui/app.py
```
Open your browser at `http://localhost:8501`.

### 2. Interactive Terminal CLI
```powershell
python cli_demo.py
```

### 3. Automated Test Suite
```powershell
python -m unittest discover -s tests
```

### 4. Windows One-Click Launcher
Double-click `run_safehaven.bat` to launch the interactive menu.
