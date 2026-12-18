# AtomGuard Twin

AtomGuard Twin is a digital-twin dashboard for nuclear power plant safety monitoring. A Flask back end replays a stream of simulated sensor readings (temperature, radiation, humidity and pressure), a rule-based risk engine scores each reading, and a browser dashboard shows live gauges, an alert feed and an inspection robot that moves to the zone at risk.

The project was built for the HackAtom Egypt 2026 competition. All sensor data is synthetic.

## Features

- **Live sensor stream:** the server replays `data.csv` one row per second through `/api/stream`.
- **Risk engine:** fixed warning and critical thresholds per sensor give a risk level (Low, Medium, High, Critical), a failure probability and a maintenance flag.
- **Alert feed:** the ten most recent alerts, with repeated alerts suppressed for ten seconds.
- **Robot simulation:** the inspection robot moves to the Reactor, Cooling System, Waste Storage or Corridors depending on which sensor is out of range.
- **Manual overrides:** dashboard buttons inject warning or critical values for each sensor, and Reset returns to normal operation.

## Project structure

```
atomguard-twin/
├── app.py                    # Flask app, risk engine (AILogicEngine) and data replay (DataGenerator)
├── generate_nuclear_data.py  # Builds the synthetic data.csv (100,000 rows, one per minute)
├── data.csv                  # Synthetic sensor data replayed by the app
├── templates/index.html      # Dashboard page
├── static/css/styles.css     # Dashboard styles
├── static/js/main.js         # Polling loop, charts, robot animation and override buttons
├── tests/test_app.py         # API and risk-engine tests
├── requirements.txt          # Runtime dependencies
└── requirements-dev.txt      # Runtime dependencies plus pytest
```

## Getting started

Requires Python 3.10 or later.

```bash
git clone https://github.com/ahmedtayel714/atomguard-twin.git
cd atomguard-twin
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in a browser. To run with Flask's debugger and auto-reload, start it with `FLASK_DEBUG=1 python app.py`. Set `PORT` to use another port.

The dashboard loads Chart.js, Font Awesome and the Inter font from public CDNs, so the browser needs internet access for the charts and icons.

## Regenerating the data

```bash
python generate_nuclear_data.py
```

This rewrites `data.csv` next to the script with a fixed random seed. `ANOMALY_RATE` at the top of the script is `0.0` by default, so the stream starts in a normal state and anomalies come from the dashboard buttons. Set it to, for example, `0.05` to mix anomaly rows into the data.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stream` | Next sensor reading with its risk analysis |
| GET | `/api/thresholds` | Warning and critical thresholds per sensor |
| POST | `/api/scenario/<name>` | Switch scenario: `normal`, `radiation`, `temperature` or `humidity`. Clears manual overrides |
| POST | `/api/set_sensor` | JSON body `{"sensor": "pressure", "value": 130}` overrides one sensor; an empty value removes the override |

## Thresholds

| Sensor | Warning above | Critical above |
|---|---|---|
| Temperature (°C) | 315 | 350 |
| Radiation (mSv/h) | 1.5 | 5.0 |
| Humidity (%) | 65 | 75 |
| Pressure (kPa) | 115 | 125 |

A warning adds 1 to the risk score and a critical reading adds 3. A total of 1 is Medium, 2 to 3 is High, and 4 or more is Critical.

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## License

No license has been chosen yet, so all rights are reserved by the author.
