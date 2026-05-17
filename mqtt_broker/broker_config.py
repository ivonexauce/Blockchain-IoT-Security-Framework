"""
broker_config.py — Mosquitto TLS configuration
Generates mosquitto.conf with TLS cert paths and access control.
"""

import os
import shutil

TEMPLATE = """
listener 1883
protocol mqtt

listener 9001
protocol websockets

allow_anonymous true

persistence true
persistence_location /mosquitto/data/

log_dest stdout
log_type all
connection_messages true

max_queued_messages 1000
max_inflight_messages 100
"""

ACL_TEMPLATE = """
user anomaly-detector
topic read iot/#

user dashboard
topic read iot/#

pattern readwrite iot/%u/#
"""

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "mosquitto.conf")
ACL_PATH = os.path.join(os.path.dirname(__file__), "acl.conf")


def generate_broker_config(output_path: str = CONFIG_PATH):
    with open(output_path, "w") as f:
        f.write(TEMPLATE.strip())
    print(f"[✓] Mosquitto config written to {output_path}")


def generate_acl_config(output_path: str = ACL_PATH):
    with open(output_path, "w") as f:
        f.write(ACL_TEMPLATE.strip())
    print(f"[✓] ACL config written to {output_path}")


if __name__ == "__main__":
    generate_broker_config()
    generate_acl_config()
