# Security-of-Databases_DEMS
## Introduction
This is a group project to create a graph database for the class _Security of Databases_ at the University of Luxembourg. The database should help with asset management, session control, and investigating security incidents.\
We are using Apache HugeGraph as an underlying DBMS, and implement a simple RBAC scheme on top of this.

![Picture of the graph schema](pngs/graph_scheme.png "Graph schema")

The purpose of this graph database is the analysis of devices, sessions and incidents. 
- For device management, it gives an overview over shared networks, IP addresses being reused, people using the same device, and reachable attack paths over devices.
- For session management, the database allows for more oversight, and possibly notice one account creating a large amount of sessions, a device being used from different accounts, or sessions being created for sessions with invalid accounts.
- For incident management, it allows for a quick analysis of security events, and analysis of any patterns evolving in the data, such as one user being involved in security incidents repeatedly.

By combining these three focuses into one database, we can give a more complete overview over different security measures. Being a graph database, we can efficiently traverse the data, model connections, find outliers, and create strong queries to analyse our system.

## Setup
To set up the database, you need **`python3`**, **`Docker`** and **`mkcert`** installed.
### Script setup
You can use `./full_setup.sh` to create the environment, create the docker, and then set up the DB. The steps are also broken down into:
- `scripts/setup_environment.sh`
- `scripts/create_docker.sh`
- `scripts/setup_db.sh`

Once done, the final line of the script will do a curl request, and if you see the version number, the DB is up and available to be used.

If you wish to reset everything, as running `./full_setup.sh` does not delete data, you can call `./full_setup.sh --reset` to wipe all the data. You can also equally call `./scripts/create_docker.sh --reset` if you are only running the separate create docker script. This does not create a new `.env` file unless the previous one is deleted.

Do not forget to make the script executable, using `chmod +x FILENAME`

#### Stop docker via script
The script `scripts/stop_docker.sh` will stop the docker image and turn the HugeGraph server off.

### Manual setup
To set up the database, you need **python3** and **Docker** already installed.

We start by creating the .env file. This file stores important local parameters: the graph url, admin username and password, and a secret token needed for Docker. We can set the .env file up with the `create_env.py` script>. This will prompt you to enter an admin username and password, as well as passwords for each of the test users. If you those later, they will use default passwords.
```bash
$ pip install -r scripts/requirements.txt
$ python3 scripts/create_env.py
```
Reminder: The `.env` file is a hidden file, so you can verify its creation with `ls -a`

Next, we need to set up the docker container. To avoid conflicts with other instances of this program, you can change the container name after `-p` to something that has not yet been used.
```bash
$ docker compose \
  --env-file .env \
  -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  up -d --wait
```
You can now check if the server is running:
```
$ curl http://localhost:8080/versions
```
The Hubble interface should be reachable with any browser on `http://localhost:8088`.

We will now set up the actual graph. We start by creating the graph scheme.
```bash
$ python3 scripts/setup_schema.py
$ python3 scripts/setup_rbac.py
```

### Example data
`scripts/setup_db.sh` also runs `scripts/generate_data.py`, which creates example data.
It generates people with random names. 
Each person is assigned to one of 5 departments and gets an account, a laptop and the roles of their department.
Then 100 sessions are generated, 8 of which deliberately use a service the account has no permission for. The script skips if data already exists.

``` bash
$ .venv/bin/python scripts/generate_data.py --replace            # wipe and regenerate
$ .venv/bin/python scripts/generate_data.py --people 30 --sessions 200 --violations 15 --seed 7
```
The planted violations are written to `data/expected_violations.json`.

### Encrypted personal identifiable information (PII)
Each `person` has a `pii` property holding their favourite animal, encrypted with Fernet (AES + HMAC) in Python before it is sent to HugeGraph; the database only stores ciphertext.
The key is `PII_ENCRYPTION_KEY` in `.env`, created by `setup_environment.sh`. Losing the key makes the values unreadable.
```bash
$ .venv/bin/python scripts/pii.py show # Show the PII of each person
```

### Each person has a safe_word
Each `person` has a `safe-word` property holding a key word only they know. It has been salted and hashed with scrypt in Python before it is sent to HugeGraph; the database only stores hashed value.

To check the value, you can use the following in the `pii.py` script:
```bash
$ python scripts/pii.py verify "<person_name>" [safe_word] #check a safe word
```
This will return either a 0 for correct, or 1 for incorrect (Standard `SystemExit` format)

## How to use
The Hubble DBMS interface is reachable on `https://localhost:8088`.
The HugeGraph UI is reachable on `https://localhost:8443`.
There are multiple ways to interact using the interface. 
- The graph scheme is shown on Graph-Overview > hugegraph
- Gremlin Queries can be executed in Graph Query > GQL Traversal

**IMPORTANT**: The Hubble interface shows all past Gremlin queries of all users that were entered through Hubble. As such, the Gremlin interface should not be used to add sensitive data, as unauthorised users could see the query. For sensitive data, use the API calls listed in `curl_api_reference`.

## Network security
TLS terminates at the Caddy docker, and traffic behind it is plain HTTP on trusted interfaces only.

| Port | Service | Protocol | Bound to | Purpose |
|------|---------|----------|----------|---------|
| 8443 | Caddy → Hubble | HTTPS | `127.0.0.1` | Web UI |
| 8088 | Caddy | HTTP | `127.0.0.1` | Redirects to 8443 only |
| 8080 | HugeGraph server | HTTP | `127.0.0.1` | REST API used by the `scripts/` |

- **The REST API is loopback-only by design.** Port 8080 is published as `127.0.0.1:8080`, so it cannot be reached from other hosts. Loopback traffic never leaves the machine, and sniffing it requires root on the host, which already gives access to `.env` and the Docker volumes.
- **Caddy only proxies to Hubble.** The REST API is not exposed through Caddy, so `BASE_URL` must point at `http://localhost:8080`, not `8443`.
- **Container traffic is unencrypted.** Hubble talks to the server over plain HTTP inside the `hg-net` Docker network, which only contains the project's own containers.

Accepted risks and constraints:
- Any local user or process on the host can reach port 8080. It still has to authenticate.
- The scripts use HTTP Basic Auth, so credentials are sent with every request. This is safe only because the traffic stays on loopback.
- For a shared or deployed setup, remove the 8080 host mapping and expose the API only through an extra TLS site in Caddy (e.g. `https://localhost:8444 → server:8080`).

Issue with setup was caused by an invalid CORS request, as Caddy thought the request from https://localhost:8443 was invalid as it came from http://localhost:8080, which it rejected. Had to update Caddy to `X-Forwarded-Port 8443` as it assumed the original port would be the default HTTPS port of 443.

## RBAC
We use the built-in RBAC options in Apache HugeGraph and set up the following roles:

| Role | Permission | Explanation|
| -------- | ------- | ------- |
| Project Admin | READ, WRITE, DELETE, EXECUTE on the entire graph and schema | The project admin gets full access to everything in the graph (except user management). |
| Contributor | READ, WRITE, DELETE, EXECUTE on the entire graph | Contributor can fully modify all data in the graph, but cannot change the graph schema. |
| Session User | READ and EXECUTE on all nodes and edges connected to sessions, WRITE only on sessions and the edges connected to sessions | The session user should only be able to interact with the data relevant for tracking services. We do the differentiation between READ and WRITE rights, so that they f.ex. see the account involved in a session, but not change any data about that account. |
| Viewer | READ, EXECUTE on the entire graph | Can observe the entire graph, useful for analysis and auditing | 

The permissions are enforced even for Gremlin queries, so a viewer could not use Gremlin queries to modify the graph.

## Encryption
We recommend using disk-encryption to protect data at rest. This can be done with FileVault on macOS, BitLocker on Windows, and dm-crypt on Linux. We are encrypting the pii field of `person` to show that individual field encryption is possible, but we do not recommend it for any data that should be used for querying, as it would prevent searching for that property. Finally, we are using HTTPS for Hubble, while the API is only available on localhost, giving us encryption in transit.

## Backup and recovery
The project uses **full cold physical backups** of the HugeGraph data volume, including graph data, schema and access control information. Backups are compressed, encrypted with GPG and protected by a signed SHA-256 manifest. The component supports manual and scheduled backups, configurable retention, secondary SFTP storage and recovery into a separate Docker project. See [backup/README.md](backup/README.md) for architecture, configuration, usage and limitations.

## Tests
RBAC testing can be done with the command
```
pytest scripts/tests/
```
Note: The test adds and removes vertices to the graph. The `person` and `service` vertices being added and removed all start with "00Test-", while the `session` vertices all have dates starting with 1111-11-11, so actual vertices with the same name might be affected if they have the same properties.

## Logging
Logs are exported to `logs/`. The main logfile is `logs/slow_query.log`, which logs all interactions with the database. This file initially logged all actions that take longer than a threshold time, but we lowered this threshold to 10ms, leading to complete logging of all actions. The file is exported from the Docker Container. The file `logs/audit-hugegraph-server.log` logs successful logins, and internal verifications of permissions. \
The log folder can be exported to a different location by modifying the following lines in `hugegraph/docker/docker-compose.yml`:
```bash
services:
  server:
    # ...
    volumes:
      - ../../logs:/hugegraph-server/logs   # <-- Change ../../logs to target directory
```

## Sample Queries
`Sample_queries.md` contains example queries to find suspicious data that was generated. This may serve as motivation to show some use-cases of the database.

## AI Disclosure
Throughout the project, LLMs have been used to assist with coding, and to work through the HugeGraphs documentation to set up the database. All architectural decisions were taken without AI assistance, including choice of DBMS, schema, backup methods, and types of encryption. The LLMs were then used to help with the implementation. The exact use cases are the following:
- CLI commands to set up the initial database.
- Initial coding assistance in `scripts/setup_schema.py` and `scripts/setup_rbac.py`, but both files were later fully rewritten by hand.
- Identification that slow queries are logged in the `slow-query.log` file inside docker, but realisation of reducing the threshold to 10ms to log all actions our own.
- Help with bug-fixing throughout the project.
- Initial shape of data for the files in `json/`, although all the data and the general schema was filled in with hand.
- `curl_api_reference.md`, containing examples of API calls. The file was created with ChatGPT, but tested and corrected by hand to verify that all commands work.
- Gremlin queries in `Sample_queries.md`: Used an LLM to translate our descriptions into correct Gremlin queries.
- Assistance with scripts to create random data generation and insert some special use cases
- Assistance with pii.py and creating suitable function for encrypting and hashing data
- Assistance with activating HTTPS for the UI, including setup of personal certificates inside the `setup_environment.sh`