<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,50:00d4ff,100:0d1117&height=300&section=header&text=NETPROBE&fontSize=90&fontColor=00d4ff&fontAlignY=35&desc=Network%20Intelligence%20Platform&descColor=58a6ff&descAlignY=55&animation=fadeIn" width="100%"/>

<br/>

<a href="https://git.io/typing-svg">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=22&duration=3000&pause=1000&color=00D4FF&background=0D111700&center=true&vCenter=true&multiline=true&repeat=true&width=700&height=120&lines=Real-time+Network+Monitoring;Service+Discovery+%26+Fingerprinting;Latency+Analysis+%26+Anomaly+Detection;Topology+Visualization" alt="Typing SVG" />
</a>

<br/><br/>

<table>
<tr>
<td>

```
 ╔══════════════════════════════════════════════════════════════╗
 ║                                                              ║
 ║   ███╗   ██╗███████╗████████╗██████╗ ██████╗  ██████╗ ██████╗║
 ║   ████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██╔══██╗██╔═══██╗██╔══╝║
 ║   ██╔██╗ ██║█████╗     ██║   ██████╔╝██████╔╝██║   ██║██████╗║
 ║   ██║╚██╗██║██╔══╝     ██║   ██╔═══╝ ██╔══██╗██║   ██║██╔══╝║
 ║   ██║ ╚████║███████╗   ██║   ██║     ██║  ██║╚██████╔╝██████╗║
 ║   ╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═════╝║
 ║                                                              ║
 ║              [ NETWORK INTELLIGENCE PLATFORM ]               ║
 ║                                                              ║
 ╚══════════════════════════════════════════════════════════════╝
```

</td>
</tr>
</table>

<br/>

<img src="https://img.shields.io/badge/Python-3.12-14354C?style=for-the-badge&logo=python&logoColor=white&color=0d1117&labelColor=306998" alt="Python"/>
<img src="https://img.shields.io/badge/FastAPI-0.109-009688?style=for-the-badge&logo=fastapi&logoColor=white&color=0d1117&labelColor=009688" alt="FastAPI"/>
<img src="https://img.shields.io/badge/Vue.js-3.4-4FC08D?style=for-the-badge&logo=vue.js&logoColor=white&color=0d1117&labelColor=4FC08D" alt="Vue.js"/>
<img src="https://img.shields.io/badge/TypeScript-5.3-3178C6?style=for-the-badge&logo=typescript&logoColor=white&color=0d1117&labelColor=3178C6" alt="TypeScript"/>
<img src="https://img.shields.io/badge/D3.js-7.8-F9A03C?style=for-the-badge&logo=d3.js&logoColor=white&color=0d1117&labelColor=F9A03C" alt="D3.js"/>
<img src="https://img.shields.io/badge/SQLite-3.44-003B57?style=for-the-badge&logo=sqlite&logoColor=white&color=0d1117&labelColor=003B57" alt="SQLite"/>
<img src="https://img.shields.io/badge/Docker-24.0-2496ED?style=for-the-badge&logo=docker&logoColor=white&color=0d1117&labelColor=2496ED" alt="Docker"/>
<img src="https://img.shields.io/badge/Chart.js-4.4-FF6384?style=for-the-badge&logo=chart.js&logoColor=white&color=0d1117&labelColor=FF6384" alt="Chart.js"/>

<br/><br/>

<table>
<tr>
<td align="center" style="background: #0d1117; padding: 20px;">

<h3 style="color: #00d4ff;">SYSTEM METRICS</h3>

| <img src="https://img.shields.io/badge/API_Endpoints-55+-00d4ff?style=flat-square&labelColor=161b22" /> | <img src="https://img.shields.io/badge/Vue_Components-40+-58a6ff?style=flat-square&labelColor=161b22" /> | <img src="https://img.shields.io/badge/Service_Types-7-00d4ff?style=flat-square&labelColor=161b22" /> | <img src="https://img.shields.io/badge/Alert_Channels-3-58a6ff?style=flat-square&labelColor=161b22" /> | <img src="https://img.shields.io/badge/Lines_of_Code-7500+-00d4ff?style=flat-square&labelColor=161b22" /> |
|---|---|---|---|---|

</td>
</tr>
</table>

</div>

---

<div align="center">

```
╔═══════════════════════════════╗
║    > TABLE OF CONTENTS _      ║
╚═══════════════════════════════╝
```

</div>

<table align="center">
<tr>
<td width="33%" valign="top">

- [Architecture](#architecture)
- [Features](#features)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)

</td>
<td width="33%" valign="top">

- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Configuration](#configuration)
- [Development](#development)

</td>
<td width="33%" valign="top">

- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

</td>
</tr>
</table>

---

<h2 id="architecture">
<img src="https://img.shields.io/badge/>>-ARCHITECTURE-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<details open>
<summary><b>System Topology Diagram</b></summary>
<br/>

```mermaid
graph TB
    subgraph FRONTEND["<b>FRONTEND</b> | Vue.js + TypeScript"]
        UI[Dashboard UI]
        TOPO[Topology View]
        CHARTS[Charts & Graphs]
        ALERTS_UI[Alert Panel]
    end

    subgraph GATEWAY["<b>API GATEWAY</b> | Nginx"]
        PROXY[Reverse Proxy]
        STATIC[Static Assets]
    end

    subgraph BACKEND["<b>BACKEND</b> | FastAPI"]
        API[REST API]
        subgraph SERVICES["Core Services"]
            SCANNER[Network Scanner]
            PROBER[Service Prober]
            LATENCY[Latency Analyzer]
            ALERT_ENG[Alert Engine]
            SSL_MON[SSL Monitor]
            TOPO_SVC[Topology Builder]
        end
    end

    subgraph DATA["<b>DATA LAYER</b> | SQLite + aiosqlite"]
        DB[(Database)]
    end

    UI --> PROXY
    TOPO --> PROXY
    CHARTS --> PROXY
    ALERTS_UI --> PROXY
    PROXY --> API
    STATIC --> UI
    API --> SCANNER
    API --> PROBER
    API --> LATENCY
    API --> ALERT_ENG
    API --> SSL_MON
    API --> TOPO_SVC
    SCANNER --> DB
    PROBER --> DB
    LATENCY --> DB
    ALERT_ENG --> DB
    SSL_MON --> DB
    TOPO_SVC --> DB

    style FRONTEND fill:#0d1117,stroke:#00d4ff,stroke-width:2px,color:#58a6ff
    style GATEWAY fill:#0d1117,stroke:#58a6ff,stroke-width:2px,color:#58a6ff
    style BACKEND fill:#0d1117,stroke:#00d4ff,stroke-width:2px,color:#58a6ff
    style SERVICES fill:#161b22,stroke:#00d4ff,stroke-width:1px,color:#00d4ff
    style DATA fill:#0d1117,stroke:#58a6ff,stroke-width:2px,color:#58a6ff
```

</details>

---

<h2 id="features">
<img src="https://img.shields.io/badge/>>-FEATURES-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td width="50%" valign="top">

<h3>Network Scanner</h3>

<table>
<tr><td>TCP/UDP port scanning with service detection</td></tr>
<tr><td>Operating system fingerprinting</td></tr>
<tr><td>Banner grabbing and version identification</td></tr>
<tr><td>CIDR range and subnet discovery</td></tr>
<tr><td>Scheduled and on-demand scan modes</td></tr>
</table>

<h3>Latency Analysis</h3>

<table>
<tr><td>Real-time latency monitoring per host</td></tr>
<tr><td>Jitter calculation and trend analysis</td></tr>
<tr><td>Anomaly detection with statistical baselines</td></tr>
<tr><td>Historical latency graphs via Chart.js</td></tr>
<tr><td>Packet loss percentage tracking</td></tr>
</table>

<h3>SSL/TLS Monitoring</h3>

<table>
<tr><td>Certificate expiration tracking</td></tr>
<tr><td>Chain validation and trust verification</td></tr>
<tr><td>Cipher suite analysis</td></tr>
<tr><td>Automated renewal reminders</td></tr>
</table>

</td>
<td width="50%" valign="top">

<h3>Service Prober</h3>

<table>
<tr><td>HTTP/HTTPS health checks with status codes</td></tr>
<tr><td>DNS resolution monitoring</td></tr>
<tr><td>SMTP/IMAP/POP3 mail server probes</td></tr>
<tr><td>Database connectivity checks</td></tr>
<tr><td>Custom TCP protocol probes</td></tr>
</table>

<h3>Alert Engine</h3>

<table>
<tr><td>Threshold-based alerting rules</td></tr>
<tr><td>Webhook notifications (Slack, Discord)</td></tr>
<tr><td>SMTP email alerts</td></tr>
<tr><td>Alert escalation policies</td></tr>
<tr><td>Incident timeline and acknowledgment</td></tr>
</table>

<h3>Topology Mapping</h3>

<table>
<tr><td>Automatic network topology discovery</td></tr>
<tr><td>Interactive D3.js force-directed graph</td></tr>
<tr><td>Traceroute path visualization</td></tr>
<tr><td>Node grouping by subnet and VLAN</td></tr>
</table>

</td>
</tr>
</table>

---

<h2 id="quick-start">
<img src="https://img.shields.io/badge/>>-QUICK_START-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td>

```bash
# Clone the repository
git clone https://github.com/N3XT3R1337/netprobe.git && cd netprobe

# Configure environment
cp .env.example .env

# Launch with Docker
docker compose up --build -d
```

</td>
</tr>
</table>

<table>
<tr>
<td align="center" width="33%">
<img src="https://img.shields.io/badge/1-CLONE-00d4ff?style=for-the-badge&labelColor=0d1117"/>
<br/><sub>Pull the source</sub>
</td>
<td align="center" width="33%">
<img src="https://img.shields.io/badge/2-CONFIGURE-58a6ff?style=for-the-badge&labelColor=0d1117"/>
<br/><sub>Set environment variables</sub>
</td>
<td align="center" width="33%">
<img src="https://img.shields.io/badge/3-LAUNCH-00d4ff?style=for-the-badge&labelColor=0d1117"/>
<br/><sub>Spin up containers</sub>
</td>
</tr>
</table>

<div align="center">

| Service | URL |
|---|---|
| Frontend Dashboard | `http://localhost:3000` |
| Backend API | `http://localhost:8000` |
| API Documentation | `http://localhost:8000/docs` |

</div>

---

<h2 id="api-reference">
<img src="https://img.shields.io/badge/>>-API_REFERENCE-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<div align="center">

| Endpoint Group | Base Path | Methods | Description |
|---|---|---|---|
| Health | `/` | `GET` | Service health and version info |
| Hosts | `/api/v1/hosts` | `GET` `POST` `PUT` `DELETE` | Host inventory management |
| Scans | `/api/v1/scans` | `GET` `POST` | Port scanning and discovery |
| Probes | `/api/v1/probes` | `GET` `POST` `PUT` `DELETE` | Service probe configuration |
| Latency | `/api/v1/latency` | `GET` | Latency metrics and history |
| Alerts | `/api/v1/alerts` | `GET` `POST` `PUT` `DELETE` | Alert rules and incidents |
| Topology | `/api/v1/topology` | `GET` | Network topology graph data |
| SSL | `/api/v1/ssl` | `GET` `POST` | SSL certificate monitoring |
| Dashboard | `/api/v1/dashboard` | `GET` | Aggregated dashboard metrics |
| Traceroute | `/api/v1/traceroute` | `GET` `POST` | Traceroute path analysis |

</div>

---

<h2 id="screenshots">
<img src="https://img.shields.io/badge/>>-SCREENSHOTS-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td width="50%">

<div align="center">

```
┌──────────────────────────────────┐
│  NETPROBE > Dashboard            │
│──────────────────────────────────│
│                                  │
│   ┌─────┐  ┌─────┐  ┌─────┐    │
│   │ 142 │  │  98 │  │  12 │    │
│   │hosts│  │  up │  │down │    │
│   └─────┘  └─────┘  └─────┘    │
│                                  │
│   ▁▂▃▅▆▇█▇▆▅▃▂▁▂▃▅▆▇           │
│   latency (ms) over 24h         │
│                                  │
│   [ALERTS]  [TOPOLOGY]  [SCAN]  │
│                                  │
└──────────────────────────────────┘
```

<sub>Main dashboard with real-time metrics</sub>

</div>

</td>
<td width="50%">

<div align="center">

```
┌──────────────────────────────────┐
│  NETPROBE > Topology             │
│──────────────────────────────────│
│                                  │
│        ○───○                     │
│       /│   │\                    │
│      ○ ○   ○ ○                   │
│     /|     |\                    │
│    ○ ○     ○ ○                   │
│      |       |                   │
│      ○───────○                   │
│                                  │
│   [ZOOM]  [FILTER]  [EXPORT]    │
│                                  │
└──────────────────────────────────┘
```

<sub>Interactive network topology map</sub>

</div>

</td>
</tr>
<tr>
<td width="50%">

<div align="center">

```
┌──────────────────────────────────┐
│  NETPROBE > Host Detail          │
│──────────────────────────────────│
│                                  │
│  IP:  192.168.1.100              │
│  OS:  Ubuntu 22.04 LTS          │
│  UP:  47d 12h 33m               │
│                                  │
│  PORT   STATE   SERVICE          │
│  22     open    ssh              │
│  80     open    nginx/1.24       │
│  443    open    nginx/1.24       │
│  5432   open    postgresql       │
│                                  │
│  [SCAN]  [PROBE]  [TRACE]       │
│                                  │
└──────────────────────────────────┘
```

<sub>Host detail with open ports and services</sub>

</div>

</td>
<td width="50%">

<div align="center">

```
┌──────────────────────────────────┐
│  NETPROBE > Alerts               │
│──────────────────────────────────│
│                                  │
│  [!] CRITICAL  host-07 down     │
│      03:22:14  packet loss 100% │
│                                  │
│  [~] WARNING   host-12 latency  │
│      03:18:01  avg 340ms > 200ms│
│                                  │
│  [i] INFO      ssl-cert expiry  │
│      02:55:00  api.local 14d    │
│                                  │
│  [ACKNOWLEDGE]  [SILENCE]        │
│                                  │
└──────────────────────────────────┘
```

<sub>Alert feed with severity levels</sub>

</div>

</td>
</tr>
</table>

---

<h2 id="tech-stack">
<img src="https://img.shields.io/badge/>>-TECH_STACK-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table align="center">
<tr>
<th align="center">Layer</th>
<th align="center">Technology</th>
<th align="center">Purpose</th>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-FRONTEND-58a6ff?style=flat-square&labelColor=0d1117"/></td>
<td>Vue.js 3 + TypeScript</td>
<td>Reactive UI with Composition API</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-FRONTEND-58a6ff?style=flat-square&labelColor=0d1117"/></td>
<td>D3.js</td>
<td>Network topology visualization</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-FRONTEND-58a6ff?style=flat-square&labelColor=0d1117"/></td>
<td>Chart.js</td>
<td>Latency graphs and dashboards</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-FRONTEND-58a6ff?style=flat-square&labelColor=0d1117"/></td>
<td>Vite</td>
<td>Build tooling and HMR</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-BACKEND-00d4ff?style=flat-square&labelColor=0d1117"/></td>
<td>Python 3.12</td>
<td>Core runtime</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-BACKEND-00d4ff?style=flat-square&labelColor=0d1117"/></td>
<td>FastAPI</td>
<td>Async REST API framework</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-BACKEND-00d4ff?style=flat-square&labelColor=0d1117"/></td>
<td>SQLAlchemy 2.0</td>
<td>Async ORM with aiosqlite</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-BACKEND-00d4ff?style=flat-square&labelColor=0d1117"/></td>
<td>Pydantic v2</td>
<td>Data validation and settings</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-INFRA-8b949e?style=flat-square&labelColor=0d1117"/></td>
<td>Docker + Compose</td>
<td>Container orchestration</td>
</tr>
<tr>
<td><img src="https://img.shields.io/badge/-INFRA-8b949e?style=flat-square&labelColor=0d1117"/></td>
<td>Nginx</td>
<td>Reverse proxy and static serving</td>
</tr>
</table>

---

<h2 id="configuration">
<img src="https://img.shields.io/badge/>>-CONFIGURATION-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td>

| Variable | Default | Description |
|---|---|---|
| `DEBUG` | `false` | Enable debug mode and verbose logging |
| `HOST` | `0.0.0.0` | API server bind address |
| `PORT` | `8000` | API server port |
| `DATABASE_URL` | `sqlite+aiosqlite:///./netprobe.db` | Database connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis URL for caching |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Allowed CORS origins |
| `SCAN_TIMEOUT` | `5` | Port scan timeout in seconds |
| `PROBE_INTERVAL` | `60` | Service probe interval in seconds |
| `ALERT_CHECK_INTERVAL` | `30` | Alert evaluation interval in seconds |
| `SMTP_HOST` | ` ` | SMTP server for email alerts |
| `SMTP_PORT` | `587` | SMTP server port |
| `ALERT_WEBHOOK_URL` | ` ` | Webhook URL for alert notifications |

</td>
</tr>
</table>

---

<h2 id="development">
<img src="https://img.shields.io/badge/>>-DEVELOPMENT-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td width="50%">

<h3>Backend</h3>

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

</td>
<td width="50%">

<h3>Frontend</h3>

```bash
cd frontend
npm install
npm run dev
```

</td>
</tr>
</table>

---

<h2 id="testing">
<img src="https://img.shields.io/badge/>>-TESTING-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

<table>
<tr>
<td>

```bash
cd backend
pytest -v
```

</td>
</tr>
</table>

Tests use an isolated SQLite database and async fixtures for full endpoint coverage.

---

<h2 id="deployment">
<img src="https://img.shields.io/badge/>>-DEPLOYMENT-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

```bash
docker compose up --build -d
```

| Container | Port | Health Check |
|---|---|---|
| `netprobe-backend` | `8000` | `GET /` |
| `netprobe-frontend` | `3000` | `GET /` |

---

<h2 id="contributing">
<img src="https://img.shields.io/badge/>>-CONTRIBUTING-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

1. Fork the repository
2. Create a feature branch from `main`
3. Write tests for new functionality
4. Ensure all tests pass with `pytest -v`
5. Submit a pull request

---

<h2 id="license">
<img src="https://img.shields.io/badge/>>-LICENSE-00d4ff?style=flat-square&labelColor=0d1117" height="30"/>
</h2>

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,50:00d4ff,100:0d1117&height=120&section=footer" width="100%"/>

<br/>

<sub>Built with precision by <b>panaceya</b></sub>
<br/>
<a href="https://github.com/N3XT3R1337">
<img src="https://img.shields.io/badge/GitHub-N3XT3R1337-00d4ff?style=flat-square&logo=github&logoColor=white&labelColor=0d1117"/>
</a>

</div>
