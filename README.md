# Linux System Health Dashboard

A lightweight, self-hosted Linux system monitoring dashboard built with FastAPI, React, and PostgreSQL.

Monitor system resources through a browser-based dashboard on your local machine or trusted local network.

## Features

- **CPU monitoring** — current CPU utilization.
- **Memory monitoring** — total, used, available, and percentage.
- **Disk monitoring** — total, used, free, and percentage.
- **Temperature monitoring** — system temperature when supported by available hardware sensors.
- **Network monitoring** — network traffic and packet statistics.
- **Process monitoring** — view top processes by CPU usage.
- **System information** — uptime and load averages.
- **Historical metrics** — store and view CPU, memory, and disk usage history in PostgreSQL.
- **Authentication** — username and password login with securely hashed passwords.
- **LAN access** — access the dashboard from authorized devices on your local network.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| System monitoring | psutil |
| Database | PostgreSQL |
| Database driver | psycopg |
| Frontend | React 19 |
| Build tool | Vite 8 |
| Authentication | PBKDF2-HMAC-SHA256 |
| Session handling | Starlette SessionMiddleware |

## Architecture

```mermaid
flowchart TD
    A[Browser - Local or LAN] --> B[FastAPI Backend]
    B --> C[Authentication]
    B --> D[psutil System Monitoring]
    B --> E[PostgreSQL]
    B --> F[React Production Build]
    D --> B
    E --> B
    F --> A
```

The backend collects live system information using psutil. Historical CPU, memory, and disk snapshots are stored in PostgreSQL. FastAPI also serves the built React frontend.

## Requirements

- Linux system (developed on Linux Mint 22.2).
- Python 3.
- Node.js and npm.
- PostgreSQL.
- Git.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/linux-system-health-dashboard.git

cd linux-system-health-dashboard
```

### 2. Configure the backend environment

Create and activate a Python virtual environment:

```bash
python3 -m venv backend/.venv

source backend/.venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

Create the environment configuration:

```bash
cp .env.example .env
```

Edit `.env` and configure the database connection details and application settings.

Keep `.env` private. Never commit it to Git.

### 3. Configure PostgreSQL

Open the PostgreSQL shell:

```bash
sudo -u postgres psql
```

Create the application database user:

```sql
CREATE ROLE health_dashboard WITH LOGIN;
```

Set its password:

```sql
\password health_dashboard
```

Create the database:

```sql
CREATE DATABASE health_dashboard OWNER health_dashboard;
```

Exit:

```sql
\q
```

Configure the matching database values in `.env`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=health_dashboard
DB_USER=health_dashboard
DB_PASSWORD=YOUR_DATABASE_PASSWORD
```

The application automatically creates the `metrics_history` table during startup.

### 4. Configure authentication

Run the authentication setup utility:

```bash
python backend/app/setup_auth.py
```

Enter a username and password when prompted.

The utility:
- Hashes the password using PBKDF2-HMAC-SHA256.
- Uses a randomly generated salt.
- Generates a session secret when one is not already configured.
- Updates the local `.env` file.

No public registration functionality is provided.

### 5. Install frontend dependencies

Open another terminal:

```bash
cd linux-system-health-dashboard/frontend
```

Install dependencies:

```bash
npm install
```

### 6. Build the frontend

From the `frontend` directory:

```bash
npm run build
```

This generates the production frontend in `frontend/dist`.

FastAPI serves the production frontend, so the dashboard can run through a single backend port.

## Running the Application

From the project root:

```bash
cd linux-system-health-dashboard

source backend/.venv/bin/activate

uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

Open the dashboard on the Linux host:

```text
http://localhost:8000
```

Other authorized devices on the same LAN can access it using:

```text
http://LINUX_HOST_IP:8000
```

Replace `LINUX_HOST_IP` with the Linux machine's local network address.

Log in using the credentials configured through the authentication setup utility.

## Security

This project is intended for private local-network use.

- Username and password authentication protects dashboard API endpoints.
- Passwords are stored as PBKDF2-HMAC-SHA256 hashes, not plaintext.
- Session cookies are used for authenticated requests.
- PostgreSQL is intended to remain accessible only from the local machine.
- UFW should restrict port 8000 to the trusted LAN subnet.
- `.env` and local environment files are excluded from Git.
- Public registration is not available.

Example UFW configuration:

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from YOUR_LAN_SUBNET to any port 8000 proto tcp
sudo ufw enable
```

Use your own trusted LAN subnet in place of `YOUR_LAN_SUBNET`.

**Important:** This project is designed for a trusted LAN, not direct public internet exposure. Do not configure router port forwarding or expose the application publicly. The current HTTP setup does not encrypt traffic between devices.

## Project Structure

```text
linux-system-health-dashboard/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── monitor.py
│   │   ├── database.py
│   │   ├── password_utils.py
│   │   └── setup_auth.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md
```

## Limitations

- Temperature readings depend on hardware and available Linux sensor support.
- Historical database records currently cover CPU, memory, and disk utilization.
- The dashboard is intended for a single Linux host and its trusted LAN users.
- The application is not designed as a public multi-user monitoring service.

## License

Choose and add a license before redistributing this project under specific reuse terms.