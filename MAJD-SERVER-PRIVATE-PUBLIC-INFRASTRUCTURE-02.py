#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MAJD SERVER
MAJD-SERVER-PRIVATE-PUBLIC-INFRASTRUCTURE-02.py
================================================

MAJD PRIVATE + PUBLIC + CLOUD INFRASTRUCTURE

Official repository:
majdstoresa2-coder/MAJD-SERVER

ROLE
----
This is primary sovereign file 02/03.

File 01:
    Sovereign Mastermind / authority / discovery / health.

File 02:
    Private infrastructure
    Public infrastructure
    Sovereign Gateway
    Resource isolation
    Commercial cloud foundation
    Tenant isolation
    Server provisioning control
    European region model
    Europe + Middle East service routing
    Network security policy
    Wallet / ledger foundation
    Moyasar integration boundary
    Subscription lifecycle foundation

File 03:
    Autonomous runtime / AI operations / deployment /
    self-repair / expansion / service boot.

IMPORTANT
---------
This file models and controls REAL infrastructure state.

It does not claim a VPS, dedicated server, firewall rule,
network route, payment, or cloud resource exists unless a
real provider/adapter verifies it.

OWNER is always the highest authority.

MAJD sovereign/private resources MUST NOT be rented,
assigned, sold, or exposed to customers.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import logging
import os
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import uuid

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ============================================================
# IDENTITY
# ============================================================

APP_NAME = "MAJD-SERVER"
COMPONENT_NAME = "MAJD-SERVER-PRIVATE-PUBLIC-INFRASTRUCTURE-02"
VERSION = "1.0.0"

OWNER_ROLE = "OWNER"
OWNER_AUTHORITY = 100

MAJD_AI_ROLE = "MAJD_AI_INFRASTRUCTURE"
MAJD_AI_AUTHORITY = 80

SYSTEM_ROLE = "MAJD_SYSTEM"
SYSTEM_AUTHORITY = 70

CUSTOMER_ROLE = "CUSTOMER"
CUSTOMER_AUTHORITY = 10


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(
    os.getenv(
        "MAJD_SERVER_HOME",
        str(Path(__file__).resolve().parent),
    )
).resolve()

DATA_DIR = BASE_DIR / "data"
STATE_DIR = BASE_DIR / "state"
LOG_DIR = BASE_DIR / "logs"
BACKUP_DIR = BASE_DIR / "backups"
TENANT_DIR = BASE_DIR / "tenants"
QUARANTINE_DIR = BASE_DIR / "quarantine"

DB_PATH = DATA_DIR / "majd_server_infrastructure.sqlite3"
STATE_PATH = STATE_DIR / "infrastructure-state.json"
NETWORK_STATE_PATH = STATE_DIR / "network-state.json"
CLOUD_STATE_PATH = STATE_DIR / "cloud-state.json"

for directory in (
    DATA_DIR,
    STATE_DIR,
    LOG_DIR,
    BACKUP_DIR,
    TENANT_DIR,
    QUARANTINE_DIR,
):
    directory.mkdir(
        parents=True,
        exist_ok=True,
    )


# ============================================================
# CONFIGURATION
# ============================================================

PRIMARY_REGION = os.getenv(
    "MAJD_PRIMARY_REGION",
    "EUROPE",
).strip().upper()

SERVICE_MARKETS = [
    value.strip().upper()
    for value in os.getenv(
        "MAJD_SERVICE_MARKETS",
        "EUROPE,MIDDLE_EAST",
    ).split(",")
    if value.strip()
]

PRIVATE_NETWORK = os.getenv(
    "MAJD_PRIVATE_NETWORK",
    "10.40.0.0/16",
).strip()

PUBLIC_NETWORK = os.getenv(
    "MAJD_PUBLIC_NETWORK",
    "10.50.0.0/16",
).strip()

MANAGEMENT_NETWORK = os.getenv(
    "MAJD_MANAGEMENT_NETWORK",
    "10.60.0.0/24",
).strip()

BACKUP_NETWORK = os.getenv(
    "MAJD_BACKUP_NETWORK",
    "10.70.0.0/24",
).strip()

TENANT_NETWORK = os.getenv(
    "MAJD_TENANT_NETWORK",
    "10.80.0.0/16",
).strip()

GATEWAY_NETWORK = os.getenv(
    "MAJD_GATEWAY_NETWORK",
    "10.90.0.0/24",
).strip()

CURRENCY = os.getenv(
    "MAJD_CURRENCY",
    "SAR",
).strip().upper()

PAYMENT_PROVIDER = os.getenv(
    "MAJD_PAYMENT_PROVIDER",
    "moyasar",
).strip().lower()

MOYASAR_API_BASE = os.getenv(
    "MOYASAR_API_BASE",
    "https://api.moyasar.com/v1",
).rstrip("/")

MOYASAR_SECRET_KEY = os.getenv(
    "MOYASAR_SECRET_KEY",
    "",
).strip()

MOYASAR_PUBLISHABLE_KEY = os.getenv(
    "MOYASAR_PUBLISHABLE_KEY",
    "",
).strip()

ALLOW_REAL_PROVISIONING = (
    os.getenv(
        "MAJD_ALLOW_REAL_PROVISIONING",
        "0",
    ).strip() == "1"
)

ALLOW_NETWORK_APPLY = (
    os.getenv(
        "MAJD_ALLOW_NETWORK_APPLY",
        "0",
    ).strip() == "1"
)

ALLOW_CUSTOMER_RENTAL = (
    os.getenv(
        "MAJD_ALLOW_CUSTOMER_RENTAL",
        "1",
    ).strip() == "1"
)

ALLOW_AUTORENEW = (
    os.getenv(
        "MAJD_ALLOW_AUTORENEW",
        "1",
    ).strip() == "1"
)

REQUIRE_PAYMENT_VERIFICATION = (
    os.getenv(
        "MAJD_REQUIRE_PAYMENT_VERIFICATION",
        "1",
    ).strip() == "1"
)

RESERVE_CPU_PERCENT = min(
    90,
    max(
        10,
        int(
            os.getenv(
                "MAJD_SOVEREIGN_CPU_RESERVE_PERCENT",
                "30",
            )
        ),
    ),
)

RESERVE_MEMORY_PERCENT = min(
    90,
    max(
        10,
        int(
            os.getenv(
                "MAJD_SOVEREIGN_MEMORY_RESERVE_PERCENT",
                "30",
            )
        ),
    ),
)

RESERVE_STORAGE_PERCENT = min(
    90,
    max(
        10,
        int(
            os.getenv(
                "MAJD_SOVEREIGN_STORAGE_RESERVE_PERCENT",
                "25",
            )
        ),
    ),
)


# ============================================================
# LOGGING
# ============================================================

LOG_FILE = LOG_DIR / "majd-server-infrastructure.log"

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8",
        ),
    ],
)

logger = logging.getLogger(
    COMPONENT_NAME
)


# ============================================================
# UTILITIES
# ============================================================

def utc_now() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def json_dumps(
    data: Any,
) -> str:
    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        default=str,
    )


def atomic_json(
    path: Path,
    data: Any,
) -> None:
    temp = path.with_suffix(
        path.suffix + ".tmp"
    )

    temp.write_text(
        json_dumps(data),
        encoding="utf-8",
    )

    os.replace(
        temp,
        path,
    )


def command_exists(
    command: str,
) -> bool:
    return shutil.which(
        command
    ) is not None


def safe_run(
    command: List[str],
    timeout: int = 30,
) -> Tuple[int, str, str]:
    try:
        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )

        return (
            process.returncode,
            process.stdout.strip(),
            process.stderr.strip(),
        )

    except Exception as exc:
        return (
            1,
            "",
            str(exc),
        )


def money(
    value: Any,
) -> Decimal:
    try:
        amount = Decimal(
            str(value)
        )

    except InvalidOperation:
        raise ValueError(
            "Invalid monetary value"
        )

    return amount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def money_string(
    value: Any,
) -> str:
    return format(
        money(value),
        ".2f",
    )


def secure_token() -> str:
    return secrets.token_urlsafe(
        32
    )


def hash_value(
    value: str,
) -> str:
    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


# ============================================================
# MODELS
# ============================================================

@dataclass
class AuthorityContext:
    actor: str
    role: str
    authority: int
    request_id: str = field(
        default_factory=lambda: str(
            uuid.uuid4()
        )
    )

    def is_owner(self) -> bool:
        return (
            self.role == OWNER_ROLE
            and self.authority
            >= OWNER_AUTHORITY
        )


@dataclass
class NetworkZone:
    name: str
    cidr: str
    classification: str
    internet_exposed: bool
    customer_access: bool
    rentable: bool
    description: str


@dataclass
class ResourcePool:
    pool_id: str
    name: str
    classification: str
    rentable: bool
    sovereign: bool
    region: str
    enabled: bool


@dataclass
class CloudPlan:
    plan_id: str
    name: str
    vcpu: int
    memory_mb: int
    storage_gb: int
    bandwidth_gb: int
    monthly_price: str
    currency: str
    active: bool = True


@dataclass
class ProvisionRequest:
    request_id: str
    customer_id: str
    plan_id: str
    region: str
    hostname: str
    created_at: str = field(
        default_factory=utc_now
    )


@dataclass
class HealthResult:
    component: str
    healthy: bool
    detail: str
    checked_at: str = field(
        default_factory=utc_now
    )


# ============================================================
# DATABASE
# ============================================================

class Database:
    def __init__(
        self,
        path: Path,
    ):
        self.path = path

        self.lock = threading.RLock()

        self.connection = sqlite3.connect(
            str(path),
            check_same_thread=False,
        )

        self.connection.row_factory = (
            sqlite3.Row
        )

        self.initialize()

    def initialize(self) -> None:
        with self.lock:
            cursor = (
                self.connection.cursor()
            )

            cursor.executescript(
                """
                PRAGMA journal_mode=WAL;
                PRAGMA foreign_keys=ON;

                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    role TEXT NOT NULL,
                    authority INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    target TEXT,
                    success INTEGER NOT NULL,
                    details TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS network_zones (
                    name TEXT PRIMARY KEY,
                    cidr TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    internet_exposed INTEGER NOT NULL,
                    customer_access INTEGER NOT NULL,
                    rentable INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS resource_pools (
                    pool_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    rentable INTEGER NOT NULL,
                    sovereign INTEGER NOT NULL,
                    region TEXT NOT NULL,
                    enabled INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS cloud_plans (
                    plan_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    vcpu INTEGER NOT NULL,
                    memory_mb INTEGER NOT NULL,
                    storage_gb INTEGER NOT NULL,
                    bandwidth_gb INTEGER NOT NULL,
                    monthly_price TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    active INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS customers (
                    customer_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    external_reference TEXT,
                    metadata TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS instances (
                    instance_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    plan_id TEXT NOT NULL,
                    pool_id TEXT NOT NULL,
                    provider TEXT,
                    provider_instance_id TEXT,
                    hostname TEXT NOT NULL,
                    region TEXT NOT NULL,
                    status TEXT NOT NULL,
                    verified INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(customer_id)
                        REFERENCES customers(customer_id),
                    FOREIGN KEY(plan_id)
                        REFERENCES cloud_plans(plan_id),
                    FOREIGN KEY(pool_id)
                        REFERENCES resource_pools(pool_id)
                );

                CREATE TABLE IF NOT EXISTS provisioning_requests (
                    request_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    plan_id TEXT NOT NULL,
                    region TEXT NOT NULL,
                    hostname TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS wallet_accounts (
                    wallet_id TEXT PRIMARY KEY,
                    owner_type TEXT NOT NULL,
                    owner_id TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(owner_type, owner_id, currency)
                );

                CREATE TABLE IF NOT EXISTS ledger_entries (
                    entry_id TEXT PRIMARY KEY,
                    wallet_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    reference_type TEXT,
                    reference_id TEXT,
                    description TEXT NOT NULL,
                    metadata TEXT NOT NULL,
                    FOREIGN KEY(wallet_id)
                        REFERENCES wallet_accounts(wallet_id)
                );

                CREATE UNIQUE INDEX IF NOT EXISTS
                    idx_ledger_reference
                ON ledger_entries (
                    wallet_id,
                    kind,
                    reference_type,
                    reference_id,
                    direction
                )
                WHERE reference_id IS NOT NULL;

                CREATE TABLE IF NOT EXISTS payments (
                    payment_id TEXT PRIMARY KEY,
                    provider TEXT NOT NULL,
                    provider_payment_id TEXT,
                    customer_id TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    status TEXT NOT NULL,
                    verified INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    metadata TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS subscriptions (
                    subscription_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    instance_id TEXT,
                    plan_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    auto_renew INTEGER NOT NULL,
                    renewal_authorized INTEGER NOT NULL,
                    provider_token_reference TEXT,
                    next_billing_at TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS infrastructure_providers (
                    provider_id TEXT PRIMARY KEY,
                    provider_type TEXT NOT NULL,
                    name TEXT NOT NULL,
                    endpoint TEXT,
                    region TEXT,
                    status TEXT NOT NULL,
                    verified INTEGER NOT NULL,
                    metadata TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )

            self.connection.commit()

    def execute(
        self,
        sql: str,
        params: Tuple[Any, ...] = (),
    ) -> None:
        with self.lock:
            self.connection.execute(
                sql,
                params,
            )

            self.connection.commit()

    def fetchone(
        self,
        sql: str,
        params: Tuple[Any, ...] = (),
    ) -> Optional[sqlite3.Row]:
        with self.lock:
            cursor = (
                self.connection.execute(
                    sql,
                    params,
                )
            )

            return cursor.fetchone()

    def fetchall(
        self,
        sql: str,
        params: Tuple[Any, ...] = (),
    ) -> List[sqlite3.Row]:
        with self.lock:
            cursor = (
                self.connection.execute(
                    sql,
                    params,
                )
            )

            return list(
                cursor.fetchall()
            )


# ============================================================
# AUTHORITY
# ============================================================

class SovereignAuthority:

    @staticmethod
    def require(
        context: AuthorityContext,
        minimum: int,
    ) -> None:
        if context.authority < minimum:
            raise PermissionError(
                "Insufficient authority"
            )

    @staticmethod
    def require_owner(
        context: AuthorityContext,
    ) -> None:
        if not context.is_owner():
            raise PermissionError(
                "OWNER authorization required"
            )

    @staticmethod
    def protect_sovereign_pool(
        pool: ResourcePool,
    ) -> None:
        if pool.sovereign:
            if pool.rentable:
                raise RuntimeError(
                    "Sovereign resource pool "
                    "cannot be rentable"
                )


# ============================================================
# AUDIT
# ============================================================

class Audit:
    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def record(
        self,
        context: AuthorityContext,
        action: str,
        target: str,
        success: bool,
        details: Dict[str, Any],
    ) -> None:
        self.database.execute(
            """
            INSERT INTO audit_events (
                event_id,
                created_at,
                actor,
                role,
                authority,
                action,
                target,
                success,
                details
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                utc_now(),
                context.actor,
                context.role,
                context.authority,
                action,
                target,
                1 if success else 0,
                json_dumps(details),
            ),
        )


# ============================================================
# NETWORK ARCHITECTURE
# ============================================================

class NetworkArchitecture:

    def __init__(
        self,
        database: Database,
        audit: Audit,
    ):
        self.database = database
        self.audit = audit

    def zones(
        self,
    ) -> List[NetworkZone]:
        return [
            NetworkZone(
                name="MAJD_PRIVATE_CORE",
                cidr=PRIVATE_NETWORK,
                classification="SOVEREIGN_PRIVATE",
                internet_exposed=False,
                customer_access=False,
                rentable=False,
                description=(
                    "Sovereign MAJD private core."
                ),
            ),
            NetworkZone(
                name="MAJD_PUBLIC",
                cidr=PUBLIC_NETWORK,
                classification="PUBLIC_SERVICE",
                internet_exposed=True,
                customer_access=False,
                rentable=False,
                description=(
                    "Public MAJD services."
                ),
            ),
            NetworkZone(
                name="MAJD_MANAGEMENT",
                cidr=MANAGEMENT_NETWORK,
                classification="SOVEREIGN_MANAGEMENT",
                internet_exposed=False,
                customer_access=False,
                rentable=False,
                description=(
                    "Owner and infrastructure "
                    "management network."
                ),
            ),
            NetworkZone(
                name="MAJD_BACKUP",
                cidr=BACKUP_NETWORK,
                classification="SOVEREIGN_BACKUP",
                internet_exposed=False,
                customer_access=False,
                rentable=False,
                description=(
                    "Isolated backup network."
                ),
            ),
            NetworkZone(
                name="MAJD_TENANTS",
                cidr=TENANT_NETWORK,
                classification="COMMERCIAL_TENANT",
                internet_exposed=True,
                customer_access=True,
                rentable=True,
                description=(
                    "Commercial customer "
                    "resource network."
                ),
            ),
            NetworkZone(
                name="MAJD_SOVEREIGN_GATEWAY",
                cidr=GATEWAY_NETWORK,
                classification="CONTROLLED_GATEWAY",
                internet_exposed=False,
                customer_access=False,
                rentable=False,
                description=(
                    "Controlled boundary between "
                    "public and sovereign layers."
                ),
            ),
        ]

    def validate(
        self,
    ) -> List[HealthResult]:
        results: List[
            HealthResult
        ] = []

        parsed: Dict[
            str,
            ipaddress._BaseNetwork,
        ] = {}

        for zone in self.zones():
            try:
                network = (
                    ipaddress.ip_network(
                        zone.cidr,
                        strict=False,
                    )
                )

                parsed[
                    zone.name
                ] = network

                results.append(
                    HealthResult(
                        component=(
                            "network:"
                            + zone.name
                        ),
                        healthy=True,
                        detail=str(
                            network
                        ),
                    )
                )

            except Exception as exc:
                results.append(
                    HealthResult(
                        component=(
                            "network:"
                            + zone.name
                        ),
                        healthy=False,
                        detail=str(exc),
                    )
                )

        names = list(
            parsed.keys()
        )

        for index, left_name in enumerate(
            names
        ):
            for right_name in names[
                index + 1:
            ]:
                left = parsed[
                    left_name
                ]

                right = parsed[
                    right_name
                ]

                overlap = (
                    left.overlaps(right)
                )

                results.append(
                    HealthResult(
                        component=(
                            "network-isolation:"
                            + left_name
                            + ":"
                            + right_name
                        ),
                        healthy=not overlap,
                        detail=(
                            "isolated"
                            if not overlap
                            else "CIDR overlap"
                        ),
                    )
                )

        return results

    def persist(
        self,
    ) -> None:
        for zone in self.zones():
            self.database.execute(
                """
                INSERT INTO network_zones (
                    name,
                    cidr,
                    classification,
                    internet_exposed,
                    customer_access,
                    rentable,
                    description,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(name)
                DO UPDATE SET
                    cidr=excluded.cidr,
                    classification=excluded.classification,
                    internet_exposed=excluded.internet_exposed,
                    customer_access=excluded.customer_access,
                    rentable=excluded.rentable,
                    description=excluded.description,
                    updated_at=excluded.updated_at
                """,
                (
                    zone.name,
                    zone.cidr,
                    zone.classification,
                    1 if zone.internet_exposed else 0,
                    1 if zone.customer_access else 0,
                    1 if zone.rentable else 0,
                    zone.description,
                    utc_now(),
                ),
            )

        atomic_json(
            NETWORK_STATE_PATH,
            {
                "generated_at": utc_now(),
                "zones": [
                    asdict(zone)
                    for zone
                    in self.zones()
                ],
                "validation": [
                    asdict(item)
                    for item
                    in self.validate()
                ],
            },
        )


# ============================================================
# RESOURCE POOLS
# ============================================================

class ResourcePoolManager:

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def defaults(
        self,
    ) -> List[ResourcePool]:
        return [
            ResourcePool(
                pool_id="sovereign-core",
                name="MAJD Sovereign Core",
                classification="PRIVATE",
                rentable=False,
                sovereign=True,
                region=PRIMARY_REGION,
                enabled=True,
            ),
            ResourcePool(
                pool_id="sovereign-ai",
                name="MAJD Sovereign AI",
                classification="PRIVATE_AI",
                rentable=False,
                sovereign=True,
                region=PRIMARY_REGION,
                enabled=True,
            ),
            ResourcePool(
                pool_id="public-services",
                name="MAJD Public Services",
                classification="PUBLIC",
                rentable=False,
                sovereign=True,
                region=PRIMARY_REGION,
                enabled=True,
            ),
            ResourcePool(
                pool_id="commercial-cloud",
                name="MAJD Commercial Cloud",
                classification="COMMERCIAL",
                rentable=True,
                sovereign=False,
                region=PRIMARY_REGION,
                enabled=True,
            ),
        ]

    def initialize(
        self,
    ) -> None:
        for pool in self.defaults():
            SovereignAuthority.protect_sovereign_pool(
                pool
            )

            self.database.execute(
                """
                INSERT INTO resource_pools (
                    pool_id,
                    name,
                    classification,
                    rentable,
                    sovereign,
                    region,
                    enabled,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(pool_id)
                DO UPDATE SET
                    name=excluded.name,
                    classification=excluded.classification,
                    rentable=excluded.rentable,
                    sovereign=excluded.sovereign,
                    region=excluded.region,
                    enabled=excluded.enabled
                """,
                (
                    pool.pool_id,
                    pool.name,
                    pool.classification,
                    1 if pool.rentable else 0,
                    1 if pool.sovereign else 0,
                    pool.region,
                    1 if pool.enabled else 0,
                    utc_now(),
                ),
            )

    def commercial_pool(
        self,
    ) -> Optional[
        sqlite3.Row
    ]:
        return self.database.fetchone(
            """
            SELECT *
            FROM resource_pools
            WHERE rentable=1
              AND sovereign=0
              AND enabled=1
            ORDER BY pool_id
            LIMIT 1
            """
        )


# ============================================================
# CLOUD PLANS
# ============================================================

class CloudPlanManager:

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def defaults(
        self,
    ) -> List[CloudPlan]:
        return [
            CloudPlan(
                plan_id="majd-cloud-s",
                name="MAJD Cloud S",
                vcpu=1,
                memory_mb=2048,
                storage_gb=40,
                bandwidth_gb=1000,
                monthly_price="29.00",
                currency=CURRENCY,
            ),
            CloudPlan(
                plan_id="majd-cloud-m",
                name="MAJD Cloud M",
                vcpu=2,
                memory_mb=4096,
                storage_gb=80,
                bandwidth_gb=2000,
                monthly_price="59.00",
                currency=CURRENCY,
            ),
            CloudPlan(
                plan_id="majd-cloud-l",
                name="MAJD Cloud L",
                vcpu=4,
                memory_mb=8192,
                storage_gb=160,
                bandwidth_gb=4000,
                monthly_price="119.00",
                currency=CURRENCY,
            ),
        ]

    def initialize(
        self,
    ) -> None:
        for plan in self.defaults():
            now = utc_now()

            self.database.execute(
                """
                INSERT INTO cloud_plans (
                    plan_id,
                    name,
                    vcpu,
                    memory_mb,
                    storage_gb,
                    bandwidth_gb,
                    monthly_price,
                    currency,
                    active,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(plan_id)
                DO UPDATE SET
                    name=excluded.name,
                    vcpu=excluded.vcpu,
                    memory_mb=excluded.memory_mb,
                    storage_gb=excluded.storage_gb,
                    bandwidth_gb=excluded.bandwidth_gb,
                    monthly_price=excluded.monthly_price,
                    currency=excluded.currency,
                    active=excluded.active,
                    updated_at=excluded.updated_at
                """,
                (
                    plan.plan_id,
                    plan.name,
                    plan.vcpu,
                    plan.memory_mb,
                    plan.storage_gb,
                    plan.bandwidth_gb,
                    plan.monthly_price,
                    plan.currency,
                    1 if plan.active else 0,
                    now,
                    now,
                ),
            )


# ============================================================
# CUSTOMER REGISTRY
# ============================================================

class CustomerRegistry:

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def create(
        self,
        external_reference: Optional[str] = None,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> str:
        customer_id = (
            "cus_"
            + uuid.uuid4().hex
        )

        self.database.execute(
            """
            INSERT INTO customers (
                customer_id,
                created_at,
                status,
                external_reference,
                metadata
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                utc_now(),
                "ACTIVE",
                external_reference,
                json_dumps(
                    metadata or {}
                ),
            ),
        )

        return customer_id


# ============================================================
# WALLET / LEDGER
# ============================================================

class WalletLedger:
    """
    Accounting ledger.

    This is NOT a bank and does not hold card credentials.

    Actual funds remain with regulated payment/banking
    providers. MAJD stores accounting records and references.
    """

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def ensure_wallet(
        self,
        owner_type: str,
        owner_id: str,
        currency: str = CURRENCY,
    ) -> str:
        row = self.database.fetchone(
            """
            SELECT wallet_id
            FROM wallet_accounts
            WHERE owner_type=?
              AND owner_id=?
              AND currency=?
            """,
            (
                owner_type,
                owner_id,
                currency,
            ),
        )

        if row:
            return str(
                row["wallet_id"]
            )

        wallet_id = (
            "wal_"
            + uuid.uuid4().hex
        )

        self.database.execute(
            """
            INSERT INTO wallet_accounts (
                wallet_id,
                owner_type,
                owner_id,
                currency,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                wallet_id,
                owner_type,
                owner_id,
                currency,
                "ACTIVE",
                utc_now(),
            ),
        )

        return wallet_id

    def post(
        self,
        wallet_id: str,
        direction: str,
        amount: Any,
        kind: str,
        description: str,
        reference_type: Optional[str] = None,
        reference_id: Optional[str] = None,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> str:
        direction = (
            direction.strip().upper()
        )

        if direction not in {
            "CREDIT",
            "DEBIT",
        }:
            raise ValueError(
                "Invalid ledger direction"
            )

        amount_string = (
            money_string(amount)
        )

        if money(amount_string) <= 0:
            raise ValueError(
                "Amount must be positive"
            )

        entry_id = (
            "led_"
            + uuid.uuid4().hex
        )

        self.database.execute(
            """
            INSERT INTO ledger_entries (
                entry_id,
                wallet_id,
                created_at,
                direction,
                amount,
                currency,
                kind,
                reference_type,
                reference_id,
                description,
                metadata
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry_id,
                wallet_id,
                utc_now(),
                direction,
                amount_string,
                CURRENCY,
                kind,
                reference_type,
                reference_id,
                description,
                json_dumps(
                    metadata or {}
                ),
            ),
        )

        return entry_id

    def balance(
        self,
        wallet_id: str,
    ) -> Decimal:
        rows = self.database.fetchall(
            """
            SELECT direction, amount
            FROM ledger_entries
            WHERE wallet_id=?
            """,
            (wallet_id,),
        )

        total = Decimal("0.00")

        for row in rows:
            amount = money(
                row["amount"]
            )

            if (
                row["direction"]
                == "CREDIT"
            ):
                total += amount
            else:
                total -= amount

        return money(total)


# ============================================================
# PAYMENT PROVIDER
# ============================================================

class MoyasarBoundary:
    """
    Safe integration boundary.

    No card number or CVV is stored here.

    A payment is considered successful only after
    provider-side verification.

    Real HTTP/payment operations are delegated to the
    autonomous runtime/provider adapter in file 03.
    """

    def configured(
        self,
    ) -> bool:
        return bool(
            MOYASAR_SECRET_KEY
        )

    def health(
        self,
    ) -> HealthResult:
        if (
            PAYMENT_PROVIDER
            != "moyasar"
        ):
            return HealthResult(
                component="payment:moyasar",
                healthy=False,
                detail=(
                    "Moyasar is not "
                    "configured provider"
                ),
            )

        if not self.configured():
            return HealthResult(
                component="payment:moyasar",
                healthy=False,
                detail=(
                    "MOYASAR_SECRET_KEY "
                    "not configured"
                ),
            )

        return HealthResult(
            component="payment:moyasar",
            healthy=True,
            detail=(
                "credentials configured; "
                "provider verification "
                "still required"
            ),
        )

    @staticmethod
    def safe_metadata(
        metadata: Dict[
            str,
            Any,
        ],
    ) -> Dict[str, Any]:
        forbidden = {
            "card_number",
            "number",
            "cvv",
            "cvc",
            "pin",
            "password",
            "secret_key",
        }

        clean: Dict[
            str,
            Any,
        ] = {}

        for key, value in metadata.items():
            if (
                key.strip().lower()
                in forbidden
            ):
                continue

            clean[key] = value

        return clean


# ============================================================
# PAYMENT SERVICE
# ============================================================

class PaymentService:

    def __init__(
        self,
        database: Database,
        ledger: WalletLedger,
    ):
        self.database = database
        self.ledger = ledger
        self.provider = MoyasarBoundary()

    def register_pending(
        self,
        customer_id: str,
        amount: Any,
        provider_payment_id: Optional[str],
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> str:
        payment_id = (
            "pay_"
            + uuid.uuid4().hex
        )

        safe_metadata = (
            self.provider.safe_metadata(
                metadata or {}
            )
        )

        now = utc_now()

        self.database.execute(
            """
            INSERT INTO payments (
                payment_id,
                provider,
                provider_payment_id,
                customer_id,
                amount,
                currency,
                status,
                verified,
                created_at,
                updated_at,
                metadata
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payment_id,
                PAYMENT_PROVIDER,
                provider_payment_id,
                customer_id,
                money_string(amount),
                CURRENCY,
                "PENDING",
                0,
                now,
                now,
                json_dumps(
                    safe_metadata
                ),
            ),
        )

        return payment_id

    def mark_verified(
        self,
        context: AuthorityContext,
        payment_id: str,
        provider_status: str,
        provider_evidence: Dict[
            str,
            Any,
        ],
    ) -> None:
        SovereignAuthority.require(
            context,
            MAJD_AI_AUTHORITY,
        )

        if (
            provider_status.strip().lower()
            not in {
                "paid",
                "captured",
            }
        ):
            raise ValueError(
                "Provider did not verify payment"
            )

        payment = (
            self.database.fetchone(
                """
                SELECT *
                FROM payments
                WHERE payment_id=?
                """,
                (payment_id,),
            )
        )

        if not payment:
            raise KeyError(
                payment_id
            )

        if int(
            payment["verified"]
        ) == 1:
            return

        self.database.execute(
            """
            UPDATE payments
            SET status='PAID',
                verified=1,
                updated_at=?
            WHERE payment_id=?
            """,
            (
                utc_now(),
                payment_id,
            ),
        )

        wallet_id = (
            self.ledger.ensure_wallet(
                owner_type="MAJD",
                owner_id="PLATFORM",
                currency=CURRENCY,
            )
        )

        try:
            self.ledger.post(
                wallet_id=wallet_id,
                direction="CREDIT",
                amount=payment["amount"],
                kind="CUSTOMER_PAYMENT",
                reference_type="PAYMENT",
                reference_id=payment_id,
                description=(
                    "Verified customer "
                    "payment"
                ),
                metadata=(
                    MoyasarBoundary.safe_metadata(
                        provider_evidence
                    )
                ),
            )
        except sqlite3.IntegrityError:
            # Idempotent payment accounting.
            pass


# ============================================================
# SUBSCRIPTIONS
# ============================================================

class SubscriptionManager:

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def create(
        self,
        customer_id: str,
        plan_id: str,
        instance_id: Optional[str],
        auto_renew: bool,
        renewal_authorized: bool,
        provider_token_reference: Optional[
            str
        ] = None,
    ) -> str:
        if (
            auto_renew
            and not renewal_authorized
        ):
            raise PermissionError(
                "Auto-renew requires "
                "prior authorization"
            )

        if (
            auto_renew
            and not ALLOW_AUTORENEW
        ):
            raise PermissionError(
                "Auto-renew disabled "
                "by platform policy"
            )

        subscription_id = (
            "sub_"
            + uuid.uuid4().hex
        )

        now = utc_now()

        self.database.execute(
            """
            INSERT INTO subscriptions (
                subscription_id,
                customer_id,
                instance_id,
                plan_id,
                status,
                auto_renew,
                renewal_authorized,
                provider_token_reference,
                next_billing_at,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                subscription_id,
                customer_id,
                instance_id,
                plan_id,
                "ACTIVE",
                1 if auto_renew else 0,
                (
                    1
                    if renewal_authorized
                    else 0
                ),
                provider_token_reference,
                None,
                now,
                now,
            ),
        )

        return subscription_id


# ============================================================
# PROVIDER REGISTRY
# ============================================================

class ProviderRegistry:

    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def register(
        self,
        provider_id: str,
        provider_type: str,
        name: str,
        endpoint: Optional[str],
        region: Optional[str],
        verified: bool,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> None:
        self.database.execute(
            """
            INSERT INTO infrastructure_providers (
                provider_id,
                provider_type,
                name,
                endpoint,
                region,
                status,
                verified,
                metadata,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(provider_id)
            DO UPDATE SET
                provider_type=excluded.provider_type,
                name=excluded.name,
                endpoint=excluded.endpoint,
                region=excluded.region,
                status=excluded.status,
                verified=excluded.verified,
                metadata=excluded.metadata,
                updated_at=excluded.updated_at
            """,
            (
                provider_id,
                provider_type,
                name,
                endpoint,
                region,
                (
                    "READY"
                    if verified
                    else "UNVERIFIED"
                ),
                1 if verified else 0,
                json_dumps(
                    metadata or {}
                ),
                utc_now(),
            ),
        )

    def verified_compute_provider(
        self,
    ) -> Optional[
        sqlite3.Row
    ]:
        return self.database.fetchone(
            """
            SELECT *
            FROM infrastructure_providers
            WHERE provider_type='COMPUTE'
              AND verified=1
              AND status='READY'
            ORDER BY provider_id
            LIMIT 1
            """
        )


# ============================================================
# CLOUD PROVISIONING
# ============================================================

class CloudProvisioner:

    def __init__(
        self,
        database: Database,
        pools: ResourcePoolManager,
        providers: ProviderRegistry,
        audit: Audit,
    ):
        self.database = database
        self.pools = pools
        self.providers = providers
        self.audit = audit

    def request(
        self,
        context: AuthorityContext,
        customer_id: str,
        plan_id: str,
        hostname: str,
        region: str = PRIMARY_REGION,
    ) -> ProvisionRequest:
        SovereignAuthority.require(
            context,
            SYSTEM_AUTHORITY,
        )

        if not ALLOW_CUSTOMER_RENTAL:
            raise PermissionError(
                "Customer rental disabled"
            )

        customer = (
            self.database.fetchone(
                """
                SELECT *
                FROM customers
                WHERE customer_id=?
                  AND status='ACTIVE'
                """,
                (customer_id,),
            )
        )

        if not customer:
            raise ValueError(
                "Active customer not found"
            )

        plan = (
            self.database.fetchone(
                """
                SELECT *
                FROM cloud_plans
                WHERE plan_id=?
                  AND active=1
                """,
                (plan_id,),
            )
        )

        if not plan:
            raise ValueError(
                "Active cloud plan not found"
            )

        pool = (
            self.pools.commercial_pool()
        )

        if not pool:
            raise RuntimeError(
                "Commercial resource "
                "pool unavailable"
            )

        if int(
            pool["sovereign"]
        ) == 1:
            raise RuntimeError(
                "Sovereign pool cannot "
                "serve customer"
            )

        request = ProvisionRequest(
            request_id=(
                "req_"
                + uuid.uuid4().hex
            ),
            customer_id=customer_id,
            plan_id=plan_id,
            region=region,
            hostname=hostname,
        )

        self.database.execute(
            """
            INSERT INTO provisioning_requests (
                request_id,
                customer_id,
                plan_id,
                region,
                hostname,
                status,
                result,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request.request_id,
                request.customer_id,
                request.plan_id,
                request.region,
                request.hostname,
                "PENDING",
                None,
                request.created_at,
                request.created_at,
            ),
        )

        self.audit.record(
            context=context,
            action="cloud_provision_request",
            target=request.request_id,
            success=True,
            details=asdict(
                request
            ),
        )

        return request

    def execute(
        self,
        context: AuthorityContext,
        request_id: str,
    ) -> Dict[str, Any]:
        SovereignAuthority.require(
            context,
            MAJD_AI_AUTHORITY,
        )

        request = (
            self.database.fetchone(
                """
                SELECT *
                FROM provisioning_requests
                WHERE request_id=?
                """,
                (request_id,),
            )
        )

        if not request:
            raise KeyError(
                request_id
            )

        provider = (
            self.providers.verified_compute_provider()
        )

        if not provider:
            result = {
                "success": False,
                "status": "WAITING_PROVIDER",
                "detail": (
                    "No verified compute "
                    "provider configured"
                ),
            }

            self.database.execute(
                """
                UPDATE provisioning_requests
                SET status=?,
                    result=?,
                    updated_at=?
                WHERE request_id=?
                """,
                (
                    "WAITING_PROVIDER",
                    json_dumps(result),
                    utc_now(),
                    request_id,
                ),
            )

            return result

        if not ALLOW_REAL_PROVISIONING:
            result = {
                "success": False,
                "status": "POLICY_BLOCKED",
                "detail": (
                    "Verified provider exists, "
                    "but real provisioning is "
                    "disabled by policy"
                ),
                "provider": provider[
                    "provider_id"
                ],
            }

            self.database.execute(
                """
                UPDATE provisioning_requests
                SET status=?,
                    result=?,
                    updated_at=?
                WHERE request_id=?
                """,
                (
                    "POLICY_BLOCKED",
                    json_dumps(result),
                    utc_now(),
                    request_id,
                ),
            )

            return result

        # Real provider API execution is intentionally
        # performed by file 03 adapters.
        #
        # This prevents this layer from fabricating a
        # successful server creation.

        result = {
            "success": False,
            "status": "ADAPTER_REQUIRED",
            "detail": (
                "Provider verified. "
                "Runtime provider adapter "
                "must perform and verify "
                "real provisioning."
            ),
            "provider": provider[
                "provider_id"
            ],
        }

        self.database.execute(
            """
            UPDATE provisioning_requests
            SET status=?,
                result=?,
                updated_at=?
            WHERE request_id=?
            """,
            (
                "ADAPTER_REQUIRED",
                json_dumps(result),
                utc_now(),
                request_id,
            ),
        )

        return result


# ============================================================
# RESOURCE RESERVATION
# ============================================================

class SovereignResourceReserve:

    @staticmethod
    def host_memory_bytes(
    ) -> Optional[int]:
        try:
            for line in Path(
                "/proc/meminfo"
            ).read_text(
                encoding="utf-8",
                errors="ignore",
            ).splitlines():
                if line.startswith(
                    "MemTotal:"
                ):
                    return (
                        int(
                            line.split()[1]
                        )
                        * 1024
                    )

        except Exception:
            pass

        return None

    @staticmethod
    def calculate(
    ) -> Dict[str, Any]:
        cpu_total = (
            os.cpu_count()
            or 1
        )

        memory_total = (
            SovereignResourceReserve
            .host_memory_bytes()
        )

        try:
            disk = shutil.disk_usage(
                BASE_DIR
            )

            disk_total = disk.total

        except Exception:
            disk_total = None

        cpu_reserved = max(
            1,
            int(
                cpu_total
                * RESERVE_CPU_PERCENT
                / 100
            ),
        )

        memory_reserved = (
            int(
                memory_total
                * RESERVE_MEMORY_PERCENT
                / 100
            )
            if memory_total
            else None
        )

        disk_reserved = (
            int(
                disk_total
                * RESERVE_STORAGE_PERCENT
                / 100
            )
            if disk_total
            else None
        )

        return {
            "cpu": {
                "total": cpu_total,
                "reserved_for_majd":
                    cpu_reserved,
                "reserve_percent":
                    RESERVE_CPU_PERCENT,
            },
            "memory": {
                "total_bytes":
                    memory_total,
                "reserved_bytes":
                    memory_reserved,
                "reserve_percent":
                    RESERVE_MEMORY_PERCENT,
            },
            "storage": {
                "total_bytes":
                    disk_total,
                "reserved_bytes":
                    disk_reserved,
                "reserve_percent":
                    RESERVE_STORAGE_PERCENT,
            },
        }


# ============================================================
# SECURITY INSPECTION
# ============================================================

class SecurityInspector:

    @staticmethod
    def inspect(
    ) -> List[HealthResult]:
        results: List[
            HealthResult
        ] = []

        firewall = any(
            command_exists(
                item
            )
            for item in (
                "nft",
                "ufw",
                "iptables",
            )
        )

        results.append(
            HealthResult(
                component=(
                    "security:firewall-tool"
                ),
                healthy=firewall,
                detail=(
                    "available"
                    if firewall
                    else "not detected"
                ),
            )
        )

        results.append(
            HealthResult(
                component="security:ssh",
                healthy=command_exists(
                    "ssh"
                ),
                detail=(
                    "available"
                    if command_exists(
                        "ssh"
                    )
                    else "not detected"
                ),
            )
        )

        results.append(
            HealthResult(
                component="security:openssl",
                healthy=command_exists(
                    "openssl"
                ),
                detail=(
                    "available"
                    if command_exists(
                        "openssl"
                    )
                    else "not detected"
                ),
            )
        )

        return results


# ============================================================
# INFRASTRUCTURE HEALTH
# ============================================================

class InfrastructureHealth:

    def __init__(
        self,
        network: NetworkArchitecture,
        payment: PaymentService,
    ):
        self.network = network
        self.payment = payment

    def run(
        self,
    ) -> Dict[str, Any]:
        network_checks = (
            self.network.validate()
        )

        security_checks = (
            SecurityInspector.inspect()
        )

        payment_check = (
            self.payment.provider.health()
        )

        critical = (
            network_checks
            + security_checks
        )

        return {
            "timestamp": utc_now(),
            "healthy": all(
                item.healthy
                for item in critical
            ),
            "payment_ready": (
                payment_check.healthy
            ),
            "checks": [
                asdict(item)
                for item in (
                    critical
                    + [payment_check]
                )
            ],
        }


# ============================================================
# MAJD INFRASTRUCTURE
# ============================================================

class MajdInfrastructure:

    def __init__(
        self,
    ):
        self.database = Database(
            DB_PATH
        )

        self.audit = Audit(
            self.database
        )

        self.network = (
            NetworkArchitecture(
                self.database,
                self.audit,
            )
        )

        self.pools = (
            ResourcePoolManager(
                self.database
            )
        )

        self.plans = (
            CloudPlanManager(
                self.database
            )
        )

        self.customers = (
            CustomerRegistry(
                self.database
            )
        )

        self.ledger = (
            WalletLedger(
                self.database
            )
        )

        self.payments = (
            PaymentService(
                self.database,
                self.ledger,
            )
        )

        self.subscriptions = (
            SubscriptionManager(
                self.database
            )
        )

        self.providers = (
            ProviderRegistry(
                self.database
            )
        )

        self.provisioner = (
            CloudProvisioner(
                self.database,
                self.pools,
                self.providers,
                self.audit,
            )
        )

        self.health = (
            InfrastructureHealth(
                self.network,
                self.payments,
            )
        )

        self.system_context = (
            AuthorityContext(
                actor=COMPONENT_NAME,
                role=MAJD_AI_ROLE,
                authority=(
                    MAJD_AI_AUTHORITY
                ),
            )
        )

    def initialize(
        self,
    ) -> Dict[str, Any]:
        logger.info(
            "Initializing %s",
            COMPONENT_NAME,
        )

        self.network.persist()
        self.pools.initialize()
        self.plans.initialize()

        platform_wallet = (
            self.ledger.ensure_wallet(
                owner_type="MAJD",
                owner_id="PLATFORM",
                currency=CURRENCY,
            )
        )

        health = (
            self.health.run()
        )

        state = {
            "application": APP_NAME,
            "component": COMPONENT_NAME,
            "version": VERSION,
            "updated_at": utc_now(),

            "region": {
                "primary":
                    PRIMARY_REGION,
                "service_markets":
                    SERVICE_MARKETS,
            },

            "architecture": {
                "private_server": True,
                "public_server": True,
                "commercial_cloud": True,
                "sovereign_gateway": True,
                "tenant_isolation": True,
                "private_core_rentable":
                    False,
            },

            "resource_policy": {
                "sovereign_reserve":
                    SovereignResourceReserve
                    .calculate(),
                "commercial_pool":
                    "separate",
            },

            "payments": {
                "provider":
                    PAYMENT_PROVIDER,
                "wallet":
                    platform_wallet,
                "card_data_storage":
                    False,
                "cvv_storage":
                    False,
                "verification_required":
                    REQUIRE_PAYMENT_VERIFICATION,
                "auto_renew_allowed":
                    ALLOW_AUTORENEW,
            },

            "execution_policy": {
                "real_provisioning":
                    ALLOW_REAL_PROVISIONING,
                "network_apply":
                    ALLOW_NETWORK_APPLY,
                "customer_rental":
                    ALLOW_CUSTOMER_RENTAL,
            },

            "health": health,
        }

        atomic_json(
            STATE_PATH,
            state,
        )

        atomic_json(
            CLOUD_STATE_PATH,
            {
                "updated_at":
                    utc_now(),
                "plans": [
                    dict(row)
                    for row
                    in self.database.fetchall(
                        """
                        SELECT *
                        FROM cloud_plans
                        ORDER BY monthly_price
                        """
                    )
                ],
                "resource_pools": [
                    dict(row)
                    for row
                    in self.database.fetchall(
                        """
                        SELECT *
                        FROM resource_pools
                        ORDER BY pool_id
                        """
                    )
                ],
            },
        )

        self.audit.record(
            context=(
                self.system_context
            ),
            action=(
                "infrastructure_initialize"
            ),
            target=APP_NAME,
            success=bool(
                health["healthy"]
            ),
            details={
                "version": VERSION,
                "primary_region":
                    PRIMARY_REGION,
            },
        )

        return state

    def status(
        self,
    ) -> Dict[str, Any]:
        return self.initialize()


# ============================================================
# CLI
# ============================================================

def usage() -> str:
    filename = Path(
        __file__
    ).name

    return (
        "Usage:\n"
        f"  python3 {filename} status\n"
        f"  python3 {filename} network\n"
        f"  python3 {filename} plans\n"
        f"  python3 {filename} reserve\n"
    )


def main() -> int:
    infrastructure = (
        MajdInfrastructure()
    )

    command = (
        sys.argv[1]
        .strip()
        .lower()
        if len(sys.argv) > 1
        else "status"
    )

    if command == "status":
        state = (
            infrastructure.status()
        )

        print(
            json_dumps(state)
        )

        return (
            0
            if state[
                "health"
            ]["healthy"]
            else 1
        )

    if command == "network":
        infrastructure.network.persist()

        print(
            json_dumps(
                {
                    "zones": [
                        asdict(zone)
                        for zone
                        in infrastructure
                        .network
                        .zones()
                    ],
                    "validation": [
                        asdict(item)
                        for item
                        in infrastructure
                        .network
                        .validate()
                    ],
                }
            )
        )

        return 0

    if command == "plans":
        infrastructure.plans.initialize()

        rows = (
            infrastructure.database
            .fetchall(
                """
                SELECT *
                FROM cloud_plans
                ORDER BY monthly_price
                """
            )
        )

        print(
            json_dumps(
                [
                    dict(row)
                    for row in rows
                ]
            )
        )

        return 0

    if command == "reserve":
        print(
            json_dumps(
                SovereignResourceReserve
                .calculate()
            )
        )

        return 0

    print(
        usage()
    )

    return 2


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
