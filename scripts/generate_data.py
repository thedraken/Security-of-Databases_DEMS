"""
Usage:
    python scripts/generate_data.py [--sessions 100]
                                    [--violations 8] [--seed 42] [--replace]
"""
import argparse
import json
import random
import sys
import unicodedata
from datetime import datetime, timedelta, timezone

from faker import Faker

import common
import pii

BATCH_SIZE = 500

#Path to store the list of violation data, e.g. users accessing services they
# should not be able to
EXPECTED_VIOLATIONS_PATH = common.ROOT_DIR / "data" / "expected_violations.json"
#Path to store the list of hashed safe words, so we can check the hashing
# worked
EXPECTED_SAFE_WORDS_PATH = (common.ROOT_DIR / "data" /
                            "expected_safe_words.json")

#Every vertex label this script creates
DATA_LABELS = [
    "security_event", "session", "account", "person", "permission", "role",
    "service", "device", "ip_address", "network", "department",
]

#service name : (description, hosting server)
SERVICES = {
    "email":           ("Company e-mail",                   "srv-mail"),
    "wiki":            ("Internal documentation wiki",      "srv-web"),
    "gitlab":          ("Source code repositories",         "srv-dev"),
    "ci_pipeline":     ("Build and deployment pipeline",    "srv-dev"),
    "accounting_erp":  ("Accounting and invoicing system",  "srv-fin"),
    "payroll":         ("Salary and payroll processing",    "srv-fin"),
    "hr_portal":       ("Employee records and contracts",   "srv-hr"),
    "crm":             ("Customer relationship management", "srv-web"),
    "sales_dashboard": ("Sales figures and forecasts",      "srv-web"),
    "admin_console":   ("Infrastructure administration",    "srv-ops"),
    "backup_server":   ("Backup and restore",               "srv-ops"),
}

#role name : (privilege level, [(action, service), ... etc.])
ROLES = {
    "employee":       ("low",    [("read", "wiki"), ("write", "email")]),
    "developer":      ("medium", [("write", "gitlab"), ("write", "ci_pipeline"),
                                  ("write", "wiki")]),
    "accountant":     ("medium", [("write", "accounting_erp"), ("read", "payroll")]),
    "hr_officer":     ("medium", [("write", "hr_portal"), ("write", "payroll")]),
    "sales_rep":      ("medium", [("write", "crm"), ("read", "sales_dashboard")]),
    "sysadmin":       ("high",   [("admin", "admin_console"), ("admin", "backup_server"),
                                  ("read", "gitlab"), ("read", "ci_pipeline")]),
}

#department : (roles the department gives, office network)
DEPARTMENTS = {
    "Engineering":     (["employee", "developer"],  "10.10.1.0/24"),
    "Finance":         (["employee", "accountant"], "10.10.2.0/24"),
    "Human Resources": (["employee", "hr_officer"], "10.10.3.0/24"),
    "Sales":           (["employee", "sales_rep"],  "10.10.4.0/24"),
    "IT Operations":   (["employee", "sysadmin"],   "10.10.5.0/24"),
}

#department : [Job titles]
JOB_TITLES = {
    "Engineering":     ["Software Engineer", "Senior Software Engineer", "QA Engineer"],
    "Finance":         ["Accountant", "Financial Analyst", "Controller"],
    "Human Resources": ["HR Officer", "Recruiter", "HR Manager"],
    "Sales":           ["Sales Representative", "Account Manager", "Sales Manager"],
    "IT Operations":   ["System Administrator", "Network Engineer", "IT Support"],
}

#Animal names to be used as PII and be encrypted
ANIMALS = ["cat", "dog", "horse", "rabbit", "owl", "fox", "dolphin", "penguin",
           "elephant", "tiger", "panda", "wolf", "otter", "hedgehog", "parrot"]

#Safe word values to be hashed, for checking our hash value check
SAFE_WORDS = ["mum", "dad", "son", "daughter", "pineapple", "orange"]

DATACENTER_NETWORK = "10.20.0.0/24"
SERVERS = ["srv-mail", "srv-web", "srv-dev", "srv-fin", "srv-hr", "srv-ops"]

#Start on a Monday
START_DATE = datetime(2026, 11, 2, tzinfo=timezone.utc)
DAYS = 19


class GraphBuilder:
    """
    Our class for generating the vertices and edges
    """
    def __init__(self):
        """
        Init. the list of vertices and edges
        """
        self.vertices: list[dict] = []  # {"label", "properties"}
        self.edges: list[
            tuple[str, int, int]] = []  # (label, out_index, in_index)

    def vertex(self, label: str, **properties: dict | str | bool)-> int :
        """
        Create a vertex and append it to the list, return the position of
        it in the list
        Args:
            label (str): The label of the vertex
            properties (dict|str|bool): A collection of keyword arguments,
            that becomes properties, to append to the vertex
        Returns:
            int: The current position of the vertex
        """
        self.vertices.append({"label": label, "properties": properties})
        return len(self.vertices) - 1

    def edge(self, label:str, out_index:int, in_index:int):
        """
        Creates an edge between two vertexes at position out_index and
            in_index, leaving the out_vertex
        Args:
             label (str): The label of the edge
             out_index (int): The index of the vertex, in self.vertices from
                which the edge leaves
            in_index (int): The index of the vertex, in self.vertices from
                which the edge enters
        """
        self.edges.append((label, out_index, in_index))

    def insert(self):
        """
        Function to insert values into the graph using the edges and
        vertices already set in self.vertices and self.edges
        Returns:
            list: List of new vertex ids returned by the request to the graph
            DB to create the entries
        """
        ids = []
        for i in range(0, len(self.vertices), BATCH_SIZE):
            ids += common.request(common.GRAPH_URL, "POST", "/graph/vertices/batch",
                                  self.vertices[i:i + BATCH_SIZE])
        if len(ids) != len(self.vertices):
            raise RuntimeError("HugeGraph returned an unexpected number of vertex ids")

        edges = [{
            "label": label,
            "outV": ids[out_index],
            "inV": ids[in_index],
            "outVLabel": self.vertices[out_index]["label"],
            "inVLabel": self.vertices[in_index]["label"],
            "properties": {},
        } for label, out_index, in_index in self.edges]

        for i in range(0, len(edges), BATCH_SIZE):
            common.request(common.GRAPH_URL, "POST", "/graph/edges/batch",
                           edges[i:i + BATCH_SIZE])
        return ids


def iso(moment:datetime)->str:
    """
    Returns a datetime object in the iso format, for use in the graph DB
    Args:
        moment (datetime): The datetime object to convert
    Returns:
        str: The ISO formatted datetime object
    """
    return moment.strftime(common.DATE_FORMAT)


def ascii_slug(text: str):
    """
    Converts a string to an ascii slug
    Args:
        text (str): The string to convert
    Returns:
        str: The converted string
    """
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "".join(c for c in text.lower() if c.isalnum())


def generate_people(count: int, seed:int = 42) -> list[str]:
    """
        Generates <count> fake names
        Args:
            count (int): The number of fake names to generate
            seed (int, optional): The random seed for the fake names
        Returns:
            list[str]: A list of fake names generated

    """
    Faker.seed(seed)
    fake = Faker("en_US")
    return [fake.name() for _ in range(count)]


def graph_has_data():
    """
    Checks if the current graph URL already has created vertices
    Returns:
        bool: True if the graph URL already has data
    """
    found = common.request(common.GRAPH_URL, "GET", "/graph/vertices?label=person&limit=1")
    return bool(found and found.get("vertices"))


def delete_generated_data():
    """
    Delete every vertex (and with it every edge) of the data labels.
    """
    for label in DATA_LABELS:
        result = common.request(common.BASE_URL, "POST", "/gremlin", {
            "gremlin": f"g.V().hasLabel('{label}').drop()",
            "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
        })
        if result["status"]["code"] not in (200, 204):
            raise RuntimeError(f"Could not delete {label} vertices: {result}")
        print(f"Deleted all {label} vertices")

def build(people: list[str], n_sessions: int, n_violations: int, seed: int) \
        -> tuple[GraphBuilder, list, dict]:
    """
    Takes variables and seed to create a version of the GraphBuilder and
    also return the list of violations and the dictionary of name->safe_word
    Args:
        people (list[str]): A list of people's names to create as vertices
        n_sessions (int): The number of sessions to build into the graph
        n_violations (int): The number of violations to build into the graph
        seed (int): The random seed used for random generation of values used
    Returns:
        tuple[GraphBuilder, list, dict]: The GraphBuilder instance to build,
        the list of violations created, and the dictionary of
        name->safe_word values
    """
    #Generae out random seed
    rng = random.Random(seed)

    #Graph builder class, we will insert data shortly
    g = GraphBuilder()

    #Insert some network vertexes used in our service use
    networks = {cidr: g.vertex("network", cidr=cidr)
                for cidr in [DATACENTER_NETWORK] + [net for _, net in DEPARTMENTS.values()]}
    internet = g.vertex("network", cidr="0.0.0.0/0")

    #Create a switch and add some ip addresses for the switch, add the
    # joining edge
    core_switch = g.vertex("device", name="core-switch", asset_id="NET-001",
                           status="active", type="switch")
    ip_ = g.vertex("ip_address", address="10.20.0.1", is_public=False)
    g.edge("has_ip", core_switch, ip_)
    g.edge("in_network", ip_, networks[DATACENTER_NETWORK])

    #Create the servers that people will gain access to, starting with 11
    # and keep increasing the number
    servers = {}
    for n, server in enumerate(SERVERS, start=1):
        servers[server] = g.vertex("device", name=server, asset_id=f"SRV-{n:03d}",
                                   status="active", type="server")
        ip_ = g.vertex("ip_address", address=f"10.20.0.{10 + n}", is_public=False)
        g.edge("has_ip", servers[server], ip_)
        g.edge("in_network", ip_, networks[DATACENTER_NETWORK])
        g.edge("connected_to_device", servers[server], core_switch)

    #Create the services, adding which server it is hosted on
    services = {}
    for name, (description, server) in SERVICES.items():
        services[name] = g.vertex("service", name=name, description=description,
                                  status="online")
        g.edge("hosts", servers[server], services[name])

    #Create our role vertices, adding the permissions the role grants
    roles, permissions, allowed_by_role = {}, {}, {}
    for role_name, (privilege, grants) in ROLES.items():
        roles[role_name] = g.vertex("role", name=role_name, privilege_level=privilege)
        allowed_by_role[role_name] = set()
        for action, service in grants:
            key = (action, service)
            if key not in permissions:
                permissions[key] = g.vertex("permission", action=action,
                                            scope=f"service:{service}")
                g.edge("applies_to", permissions[key], services[service])
            g.edge("grants_permission", roles[role_name], permissions[key])
            allowed_by_role[role_name].add(service)

    #Same for creating departments, adding the role the department grants
    departments = {}
    for dept, (dept_roles, _) in DEPARTMENTS.items():
        departments[dept] = g.vertex("department", name=dept)
        for role_name in dept_roles:
            g.edge("gives_role", departments[dept], roles[role_name])

    #Assign those departments to people
    dept_names = list(DEPARTMENTS)
    assignment = [dept_names[i % len(dept_names)] for i in range(len(people))]
    rng.shuffle(assignment)

    # Separate generator so adding PII does not change the rest of the dataset.
    animal_rng = random.Random(f"{seed}-animals")
    safe_word_rng = random.Random(f"{seed}-safe-words")

    #Used for checking later what the word was
    safe_words = {}

    # Used to connect devices
    all_laptops = []

    # Used later to add devices with multiple accounts
    all_accounts = []

    #Now to create some people,  assigning them a department
    # and add things like the safe words, job title, and the PII
    users, used_usernames, host_counter = [], set(), {}
    for n, (name, dept) in enumerate(zip(people, assignment), start=1):
        dept_roles, office_net = DEPARTMENTS[dept]
        word = safe_word_rng.choice(SAFE_WORDS)
        safe_words[name] = word
        person = g.vertex("person", name=f"{name}".strip(),
                          job_title=rng.choice(JOB_TITLES[dept]),
                          pii=pii.encrypt(animal_rng.choice(ANIMALS)),
                          safe_word=pii.hash_secret(word))
        g.edge("works_in_department", person, departments[dept])


        # Normalise and join first and last name by dots to create usernames
        # i.e. Jöhn Doe -> john.doe
        name_parts = name.split()
        base = ".".join(p for p in (ascii_slug(part) for part in name_parts) if p) or f"user{n}"
        username, suffix = base, 2
        while username in used_usernames:
            username, suffix = f"{base}{suffix}", suffix + 1
        used_usernames.add(username)

        #Add the privilege and account details for the person
        privilege = max((ROLES[r][0] for r in dept_roles),
                        key=["low", "medium", "high"].index)
        account = g.vertex("account", account_id=f"ACC-{n:04d}", username=username,
                           type="employee", is_active=True, privilege_level=privilege)
        all_accounts.append(account)
        g.edge("has_account", person, account)
        for role_name in dept_roles:
            g.edge("has_role", account, roles[role_name])

        #Create a laptop
        laptop = g.vertex("device", name=f"lt-{username}", asset_id=f"LT-{n:04d}",
                          status="active", type="laptop")
        all_laptops.append(laptop)
        #Give the person access to the laptop
        g.edge("uses_device", person, laptop)
        #Assign that device an IP address
        host_counter[office_net] = host_counter.get(office_net, 9) + 1
        address = office_net.rsplit(".", 1)[0] + f".{host_counter[office_net]}"
        ip_ = g.vertex("ip_address", address=address, is_public=False)
        g.edge("has_ip", laptop, ip_)
        g.edge("in_network", ip_, networks[office_net])

        #Time to add the roles and what they can access to the person
        allowed = set().union(*(allowed_by_role[r] for r in dept_roles))
        users.append({"person": person, "account": account, "laptop": laptop,
                      "ip": ip_, "username": username, "department": dept,
                      "allowed": sorted(allowed),
                      "forbidden": sorted(set(SERVICES) - allowed)})

    # Add edge between a laptop and a device
    if servers and all_laptops:
        g.edge("connected_to_device", all_laptops[0], servers[SERVERS[0]])

    # Add connections between laptops
    for i in range(len(all_laptops)-6):
        child1, child2 = 2*i+1, 2*i+2
        if child1 < len(all_laptops)-6:
            g.edge("connected_to_device", all_laptops[i], all_laptops[child1])

            if child2 < len(all_laptops)-6:
                g.edge("connected_to_device", all_laptops[i], all_laptops[child2])

    for i in range(len(all_laptops)-6, len(all_laptops)-2):
        for j in range(i+1, len(all_laptops)-2):
            g.edge("connected_to_device", all_laptops[i], all_laptops[j])


    # Add users that have sessions with services that they don't have access to
    violating = set(rng.sample(range(n_sessions), n_violations))
    used_pairs, expected = set(), []
    for n in range(n_sessions):
        user = rng.choice(users)
        unauthorized = n in violating
        service = rng.choice(user["forbidden"] if unauthorized else user["allowed"])

        opened = (START_DATE + timedelta(days=rng.randrange(DAYS),
                                         hours=rng.randint(7, 18),
                                         minutes=rng.randrange(60),
                                         seconds=rng.randrange(60)))
        closed = opened + timedelta(minutes=rng.randint(2, 240))
        session = g.vertex("session", date_opened=iso(opened), date_closed=iso(closed))
        g.edge("session_created_by", session, user["account"])
        g.edge("session_used_service", session, services[service])
        g.edge("session_from_device", session, user["laptop"])

        if (user["person"], service) not in used_pairs:  # edge frequency is SINGLE
            used_pairs.add((user["person"], service))
            g.edge("uses_service", user["person"], services[service])

        if unauthorized:
            expected.append({"username": user["username"], "service": service,
                             "date_opened": iso(opened)})

    for n in range(1, 13):
        user = rng.choice(users)
        moment = START_DATE + timedelta(days=rng.randrange(DAYS),
                                        hours=rng.randint(0, 23), minutes=rng.randrange(60))
        event = g.vertex("security_event", event_id=f"EV-{n:04d}",
                         event_type="login_failed", timestamp=iso(moment),
                         outcome="failure", severity_level="low")
        g.edge("causes_event", user["account"], event)
        g.edge("originated_from", event, user["ip"])
        g.edge("targeted", event, services[rng.choice(user["allowed"])])


    ## Have devices with sessions for 3 or more accounts
    violating_devices = rng.sample(range(len(all_laptops)), 2)
    for laptop_id in violating_devices:
        # Create 3-5 sessions from different accounts from the device
        num_sessions = rng.randint(3,5)
        selected_accounts = rng.sample(all_accounts, num_sessions) 

        # All sessions should have same service
        service = rng.choice(list(SERVICES.keys()))

        for account_vertex in selected_accounts:

            opened = (START_DATE + timedelta(days=rng.randrange(28),
                                                hours=rng.randint(7, 18),
                                                minutes=rng.randrange(60),
                                                seconds=rng.randrange(60)))
            closed = opened + timedelta(minutes=rng.randint(2, 240))

            session = g.vertex("session", date_opened=iso(opened), date_closed=iso(closed))


            g.edge("session_created_by", session, account_vertex)
            g.edge("session_used_service", session, services[service])
            g.edge("session_from_device", session, all_laptops[laptop_id])


    #Create our outward facing IP address
    public_ip = g.vertex("ip_address", address="203.0.113.50", is_public=True)
    g.edge("in_network", public_ip, internet)

    expected.sort(key=lambda v: v["date_opened"])

    #Return our data, the graphBuilder, the violations, and also the
    # safe_words for us to print out later to check
    return g, expected, safe_words


def main():
    """
    Main function that generates the GraphBuilder to then insert the data
    into the graph database by using GraphBuilder.insert()
    Afterwards, it generates files with list of violations and safe_words,
    so it can be verified later
    """
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--people", type=int, default=20, help="number of people")
    parser.add_argument("--sessions", type=int, default=100)
    parser.add_argument("--violations", type=int, default=8,
                        help="number of sessions that use a service without permission")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--replace", action="store_true",
                        help="delete previously generated data first")
    args = parser.parse_args()

    if not 0 <= args.violations <= args.sessions:
        parser.error("--violations must be between 0 and --sessions")

    if graph_has_data():
        if not args.replace:
            print("Graph already contains data; skipping (use --replace to regenerate).")
            return
        delete_generated_data()

    people = generate_people(args.people, args.seed)
    graph, expected, safe_words = build(people, args.sessions,
                                        args.violations, args.seed)
    graph.insert()

    EXPECTED_VIOLATIONS_PATH.parent.mkdir(exist_ok=True)
    EXPECTED_VIOLATIONS_PATH.write_text(json.dumps(expected, indent=2), encoding="utf-8")

    EXPECTED_SAFE_WORDS_PATH.parent.mkdir(exist_ok=True)
    EXPECTED_SAFE_WORDS_PATH.write_text(json.dumps(safe_words, indent=2),
                                        encoding="utf-8")

    print(f"Inserted {len(graph.vertices)} vertices and {len(graph.edges)} edges "
          f"({args.people} people, {args.sessions} sessions, "
          f"{args.violations} unauthorized).")
    print(f"Expected violations written to {EXPECTED_VIOLATIONS_PATH.relative_to(common.ROOT_DIR)}")


if __name__ == "__main__":
    """
    Runs the main() function when entering this file and holds a general 
    try catch all for logging purposes
    """
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
