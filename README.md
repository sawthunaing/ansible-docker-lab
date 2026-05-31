# Ansible + Docker Lab — Managing Multiple Ubuntu Nodes

A self-contained infrastructure lab that provisions **three Ubuntu servers** and a
dedicated **Ansible control node**, all as Docker containers, then configures the
servers with an idempotent Ansible playbook — and ships a small **web dashboard**
for live node status and one-click playbook runs. The entire environment spins up
with a single command: no VMs, no cloud account, no native Ansible install.

Built and tested on **Docker Desktop (Windows 11)**.

---

## What this project demonstrates

- **Infrastructure as Code** — the whole environment is defined in version-controlled files.
- **Docker Compose** — multi-container orchestration on a private bridge network.
- **Ansible fundamentals** — inventory, configuration, playbooks, and core modules.
- **Agentless management over SSH** — the control node configures the others remotely.
- **Idempotency** — re-running the playbook makes no changes when state already matches.
- **A Flask control dashboard** — live node health and one-click playbook execution from the browser.

---

## Architecture

```
        http://localhost:5000  (dashboard)
                  │
 ┌──────────────┐ │      SSH (user: ansible)
 │   control    │─┴──────────────┬───────────────┬───────────────┐
 │ Ansible+Flask│                ▼               ▼               ▼
 └──────────────┘            ┌───────┐       ┌───────┐       ┌───────┐
                             │ node1 │       │ node2 │       │ node3 │
                             └───────┘       └───────┘       └───────┘

           all containers share the Docker network "labnet"
           — hostnames resolve via DNS, so no IPs are hard-coded
```

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose v2)

---

## Quick start

```bash
# Build and start all four containers
docker compose up -d --build

# Open the dashboard
#   -> http://localhost:5000

# ...or drive it from the CLI:
docker compose exec control ansible ubuntu -m ping
docker compose exec control ansible-playbook playbook.yml

# Tear it all down
docker compose down
```

Run the playbook twice and watch every task flip from **changed** to **ok** —
that is Ansible's idempotency in action.

---

## The dashboard

A small Flask app (`app.py`) runs inside the control container. It shells out to
the same `ansible` / `ansible-playbook` commands the CLI uses, so the web UI and
the command line never drift apart.

- **Live node cards** — green/pulsing when reachable, red when down; auto-refreshes.
- **Refresh status** — runs the `ping` module against every node.
- **System info** — runs the `command` module (`uname -a`).
- **Run playbook** — runs `playbook.yml` and streams the output to the console.

> Lab tool only: no authentication, intended for `localhost`.

<!-- Add a screenshot here once you've captured one:
![Dashboard](docs/dashboard.png)
-->

---

## Project structure

```
ansible-lab/
├── docker-compose.yml   # 3 Ubuntu nodes + 1 Ansible/Flask control node
├── app.py               # the web dashboard (Flask)
├── ansible.cfg          # Ansible configuration
├── inventory.ini        # the three managed hosts
├── playbook.yml         # ping / command / apt / service tasks
└── README.md
```

---

## The playbook

| Module    | Purpose                                 | In this lab                     |
|-----------|-----------------------------------------|---------------------------------|
| `ping`    | Tests SSH connectivity + Python         | Confirms each node is reachable |
| `command` | Runs a simple command                   | Reads each node's hostname      |
| `apt`     | Installs/removes Debian/Ubuntu packages | Installs `nginx`                |
| `service` | Starts/stops/restarts services          | Ensures `nginx` is running      |

---

## Possible next steps

- Replace password auth with SSH key pairs.
- Use `copy` / `template` to deploy a custom `nginx` config.
- Split the playbook into reusable **roles** with **handlers**.
- Add authentication to the dashboard and stream playbook output live.

---

## License

Released under the MIT License — see [LICENSE](LICENSE).
