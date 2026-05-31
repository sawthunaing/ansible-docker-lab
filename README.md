# Ansible + Docker Lab — Managing Multiple Ubuntu Nodes

A self-contained infrastructure lab that provisions **three Ubuntu servers** and a
dedicated **Ansible control node**, all as Docker containers, then configures the
servers with an idempotent Ansible playbook. The entire environment spins up with a
single command — no VMs, no cloud account, no native Ansible install.

Built and tested on **Docker Desktop (Windows 11)**.

---

## What this project demonstrates

- **Infrastructure as Code** — the whole environment is defined in version-controlled files.
- **Docker Compose** — multi-container orchestration on a private bridge network.
- **Ansible fundamentals** — inventory, configuration, playbooks, and core modules.
- **Agentless management over SSH** — the control node configures the others remotely.
- **Idempotency** — re-running the playbook makes no changes when the system already matches the desired state.

---

## Architecture

```
 ┌──────────────┐        SSH (user: ansible)
 │   control    │ ───────────────┬───────────────┬───────────────┐
 │  (Ansible)   │                ▼               ▼               ▼
 └──────────────┘            ┌───────┐       ┌───────┐       ┌───────┐
                             │ node1 │       │ node2 │       │ node3 │
                             └───────┘       └───────┘       └───────┘

           all containers share the Docker network "labnet"
           — hostnames resolve via DNS, so no IPs are hard-coded
```

The control container connects to `node1`, `node2`, and `node3` by name over the
internal network, so there are no published ports and no host IPs in the inventory.

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose v2)

---

## Quick start

```bash
# 1. Build and start all four containers
docker compose up -d --build

# 2. Confirm Ansible can reach every node
docker compose exec control ansible ubuntu -m ping

# 3. Run the playbook
docker compose exec control ansible-playbook playbook.yml

# 4. Tear it all down
docker compose down
```

Run step 3 a second time and watch every task report **ok** instead of **changed** —
that is Ansible's idempotency in action.

---

## Project structure

```
ansible-lab/
├── docker-compose.yml   # 3 Ubuntu nodes + 1 Ansible control node (build defs inline)
├── ansible.cfg          # Ansible configuration (inventory path, SSH settings)
├── inventory.ini        # the three managed hosts and connection variables
├── playbook.yml         # the configuration tasks
└── README.md
```

---

## The playbook

`playbook.yml` walks through four core Ansible modules:

| Module    | Purpose                                | In this lab                          |
|-----------|----------------------------------------|--------------------------------------|
| `ping`    | Tests SSH connectivity + Python        | Confirms each node is reachable      |
| `command` | Runs a simple command                  | Reads each node's hostname           |
| `apt`     | Installs/removes Debian/Ubuntu packages| Installs `nginx`                     |
| `service` | Starts/stops/restarts services         | Ensures `nginx` is running           |

---

## Possible next steps

- Replace password auth with SSH key pairs.
- Use the `copy` / `template` modules to deploy a custom `nginx` config.
- Split the playbook into reusable **roles**.
- Add a `handlers` section to restart services only when configs change.
- Group nodes (e.g. `web` vs `db`) and apply different roles to each.

---

## License

Released under the MIT License — see [LICENSE](LICENSE).
