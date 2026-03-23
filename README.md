# City Explorer - Docker Compose Capstone

> **Put it all together**: Deploy a complete three-tier application with Flask, MongoDB, and Nginx using Docker Compose. Minimal guidance - this is your chance to prove you've got it.

![City Explorer Screenshot](docs/screenshot.png)

## What You'll Demonstrate

- [ ] Writing a Dockerfile for a Python backend
- [ ] Configuring Nginx as a reverse proxy
- [ ] Creating a complete `docker-compose.yml` from scratch
- [ ] Connecting three services with proper networking
- [ ] Data persistence with MongoDB volumes
- [ ] Service dependencies and startup order

## Prerequisites

- Docker and Docker Compose installed
- Completed the previous exercises (counter, weather dashboard)

## Getting Started

```bash
git clone https://github.com/CarmitHaas/docker-compose-city-explorer.git
cd docker-compose-city-explorer
```

## The App

City Explorer displays an interactive map of San Francisco with points of interest. Users can filter locations by type (Parks, Historic Sites, Tourist Attractions, Neighborhoods) and click markers to see details.

**Three components:**

- `frontend/` - Static HTML/CSS/JS with Leaflet.js maps
- `backend/` - Flask API that serves location data from MongoDB
- MongoDB - Stores location data (the backend seeds it on first start)

**Your job:** Make it all work together with Docker Compose.

## Your Mission

1. **Create `backend/Dockerfile`** - Containerize the Flask API
2. **Create `nginx.conf`** in the `nginx/` directory - Serve the frontend and proxy `/api/` to the backend
3. **Create `docker-compose.yml`** - Wire all three services together with proper networking and persistence

### What the final setup should look like:

```
                     exposed to host
                          |
Browser -----> Nginx (:80) ----> Flask API ----> MongoDB
               [frontend]        [backend]       [database]

               <-- frontend network -->
                                  <-- backend network -->
```

- Only Nginx is exposed to the host (port 80) - no other service has published ports
- Flask and MongoDB communicate internally within the container network
- The backend connects to MongoDB using the `MONGO_URI` environment variable
- MongoDB data persists in a named volume
- Network isolation: frontend network (Nginx + backend) and backend network (backend + MongoDB)

### Things to figure out:

- Check `backend/app.py` for the environment variable the app uses to connect to MongoDB
- Check `backend/requirements.txt` for the Python dependencies
- The backend runs on port 5000
- MongoDB's default port is 27017
- The backend has a `/api/health` endpoint you can use to verify it's running

## Verify It Works

1. `docker compose up -d` starts all three services
2. `docker compose ps` shows three healthy containers
3. http://localhost shows the map with location markers
4. Clicking filter buttons (Parks, Historic Sites, etc.) works
5. After `docker compose down && docker compose up -d`, data is still there

## Troubleshooting

<details>
<summary>Backend can't connect to MongoDB</summary>

Check that:
- The MongoDB service name in `docker-compose.yml` matches what's in the `MONGO_URI` connection string
- Both services are on the same network
- The backend `depends_on` the database service

</details>

<details>
<summary>Nginx returns 502 Bad Gateway</summary>

This means Nginx can't reach the backend:
- Check the `proxy_pass` hostname matches the backend service name in `docker-compose.yml`
- Make sure Nginx and the backend share a network

</details>

<details>
<summary>Frontend loads but the map is empty</summary>

The backend might not have seeded the database yet:
- Check `docker compose logs backend` for errors
- The backend automatically adds sample locations on first connection

</details>

## Solution

```bash
git checkout solution
```

There's also a more advanced solution with restart policies and logging:

```bash
git checkout solution-advanced
```

---

*[Carmit Haas](https://github.com/CarmitHaas) | DevOps Engineer & Lead Instructor*
