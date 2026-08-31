#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MAJD SERVER
MAJD-SERVER-SOVEREIGN-MASTERMIND-01.py
======================================

MAJD SOVEREIGN GLOBAL SERVER
Sovereign Autonomous AI Infrastructure

Official repository:
majdstoresa2-coder/MAJD-SERVER

PURPOSE
-------
This file is the sovereign infrastructure mastermind for MAJD SERVER.

MAJD SERVER is designed as an independent European-first infrastructure
platform serving Europe and the Middle East.

Core architecture:

    OWNER
      |
      v
    MAJD SOVEREIGN CONTROL
      |
      v
    MAJD AI INFRASTRUCTURE BRAIN
      |
      +-------------------------------+
      |                               |
      v                               v
    PRIVATE CORE                PUBLIC / CLOUD
      |                               |
      +---------- GATEWAY ------------+
                      |
                      v
               GLOBAL NETWORK

PRIMARY PRINCIPLES
------------------
1. OWNER is the highest authority.
2. AI automation cannot elevate itself above OWNER.
3. Private sovereign infrastructure is never rented to customers.
4. Public/commercial resources are isolated from sovereign resources.
5. Secrets must never be hard-coded.
6. No capability is reported operational without verification.
7. Routine infrastructure operations should be automated.
8. Destructive/high-risk actions require explicit policy authorization.
9. Automatic repair must verify success after repair.
10. Failed deployments must support rollback.
11. Infrastructure must be observable and auditable.
12. European infrastructure is the initial primary region.
13. Europe + Middle East are the initial service markets.
14. Architecture must remain expandable to multi-region/global operation.
15. Payment-card sensitive data must never be stored by this runtime.

INITIAL PROJECT BUILD POLICY
----------------------------
The owner manually establishes a maximum of three primary project files.

After the third primary file, MAJD automation/AI is responsible for
controlled expansion, generation, testing and maintenance of additional
runtime components.

This file does NOT pretend that infrastructure exists.
It discovers and verifies the real host before declaring readiness.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import platform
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
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ============================================================
# VERSION / IDENTITY
# ============================================================

APP_NAME = "MAJD-SERVER"
COMPONENT_NAME = "MAJD-SERVER-SOVEREIGN-MASTERMIND-01"
VERSION = "1.0.0"

OWNER_ROLE = "OWNER"
OWNER_AUTHORITY = 100

AI_ROLE = "MAJD_AI_INFRASTRUCTURE"
AI_AUTHORITY = 80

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
GENERATED_DIR = BASE_DIR / "generated"
STAGING_DIR = BASE_DIR / "staging"
QUARANTINE_DIR = BASE_DIR / "quarantine"

DB_PATH = DATA_DIR / "majd_server_mastermind.sqlite3"
STATE_PATH = STATE_DIR / "mastermind-state.json"
HEALTH_PATH = STATE_DIR / "health.json"
INVENTORY_PATH = STATE_DIR / "inventory.json"
LOCK_PATH = STATE_DIR / "mastermind.lock"

PRIMARY_FILES_LIMIT = 3


# ============================================================
# ENVIRONMENT / POLICY
# ============================================================

PRIMARY_REGION = os.getenv(
    "MAJD_PRIMARY_REGION",
    "EUROPE",
).strip().upper()

SERVICE_MARKETS = [
    x.strip().upper()
    for x in os.getenv(
        "MAJD_SERVICE_MARKETS",
        "EUROPE,MIDDLE_EAST",
    ).split(",")
    if x.strip()
]

AI_PROVIDER = os.getenv(
    "MAJD_AI_PROVIDER",
    "ollama",
).strip().lower()

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434",
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b",
).strip()

AUTO_REPAIR_ENABLED = (
    os.getenv("MAJD_AUTO_REPAIR", "1").strip() == "1"
)

AUTO_GENERATION_ENABLED = (
    os.getenv("MAJD_AUTO_GENERATION", "1").strip() == "1"
)

ALLOW_PACKAGE_INSTALL = (
    os.getenv("MAJD_ALLOW_PACKAGE_INSTALL", "0").strip() == "1"
)

ALLOW_SERVICE_RESTART = (
    os.getenv("MAJD_ALLOW_SERVICE_RESTART", "1").strip() == "1"
)

ALLOW_NETWORK_CHANGES = (
    os.getenv("MAJD_ALLOW_NETWORK_CHANGES", "0").strip() == "1"
)

ALLOW_FIREWALL_CHANGES = (
    os.getenv("MAJD_ALLOW_FIREWALL_CHANGES", "0").strip() == "1"
)

ALLOW_DESTRUCTIVE_ACTIONS = (
    os.getenv("MAJD_ALLOW_DESTRUCTIVE_ACTIONS", "0").strip() == "1"
)

HEALTH_INTERVAL_SECONDS = max(
    15,
    int(os.getenv("MAJD_HEALTH_INTERVAL", "60")),
)

MAX_REPAIR_ATTEMPTS = max(
    1,
    int(os.getenv("MAJD_MAX_REPAIR_ATTEMPTS", "3")),
)


# ============================================================
# DIRECTORIES
# ============================================================

for directory in (
    DATA_DIR,
    STATE_DIR,
    LOG_DIR,
    BACKUP_DIR,
    GENERATED_DIR,
    STAGING_DIR,
    QUARANTINE_DIR,
):
    directory.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOGGING
# ============================================================

LOG_FILE = LOG_DIR / "majd-server-mastermind.log"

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

logger = logging.getLogger(COMPONENT_NAME)


# ============================================================
# UTILITIES
# ============================================================

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_dumps(data: Any) -> str:
    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        default=str,
    )


def atomic_write_json(path: Path, data: Any) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json_dumps(data),
        encoding="utf-8",
    )
    os.replace(temp, path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)

    return digest.hexdigest()


def command_exists(command: str) -> bool:
    return shutil.which(command) is not None


def safe_run(
    command: List[str],
    timeout: int = 30,
) -> Tuple[int, str, str]:
    try:
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )

        return (
            completed.returncode,
            completed.stdout.strip(),
            completed.stderr.strip(),
        )

    except Exception as exc:
        return 1, "", str(exc)


def read_first_line(path: Path) -> Optional[str]:
    try:
        return path.read_text(
            encoding="utf-8",
            errors="ignore",
        ).splitlines()[0].strip()
    except Exception:
        return None


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class AuthorityContext:
    actor: str
    role: str
    authority: int
    request_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )

    def is_owner(self) -> bool:
        return (
            self.role == OWNER_ROLE
            and self.authority >= OWNER_AUTHORITY
        )


@dataclass
class HealthCheck:
    name: str
    healthy: bool
    detail: str
    checked_at: str = field(default_factory=utc_now)


@dataclass
class HostInventory:
    hostname: str
    fqdn: str
    os_name: str
    os_release: str
    kernel: str
    architecture: str
    python: str
    cpu_count: int
    memory_total_bytes: Optional[int]
    disk_total_bytes: Optional[int]
    disk_free_bytes: Optional[int]
    virtualization: Optional[str]
    containerized: bool
    ipv4_addresses: List[str]
    ipv6_addresses: List[str]
    commands: Dict[str, bool]
    primary_region: str
    service_markets: List[str]
    discovered_at: str = field(default_factory=utc_now)


@dataclass
class RepairResult:
    target: str
    attempted: bool
    success: bool
    action: str
    verification: str
    timestamp: str = field(default_factory=utc_now)


# ============================================================
# DATABASE
# ============================================================

class Database:
    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.RLock()
        self.connection = sqlite3.connect(
            str(path),
            check_same_thread=False,
        )
        self.connection.row_factory = sqlite3.Row
        self._initialize()

    def _initialize(self) -> None:
        with self.lock:
            cursor = self.connection.cursor()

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

                CREATE TABLE IF NOT EXISTS health_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    component TEXT NOT NULL,
                    healthy INTEGER NOT NULL,
                    detail TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS repair_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    target TEXT NOT NULL,
                    attempted INTEGER NOT NULL,
                    success INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    verification TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS generated_components (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    component_id TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL,
                    name TEXT NOT NULL,
                    path TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    status TEXT NOT NULL,
                    metadata TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS infrastructure_inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    inventory_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS owner_commands (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command_id TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL,
                    command TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT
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
            self.connection.execute(sql, params)
            self.connection.commit()

    def fetchone(
        self,
        sql: str,
        params: Tuple[Any, ...] = (),
    ) -> Optional[sqlite3.Row]:
        with self.lock:
            cursor = self.connection.execute(
                sql,
                params,
            )
            return cursor.fetchone()


# ============================================================
# AUDIT
# ============================================================

class AuditLog:
    def __init__(self, database: Database):
        self.database = database

    def record(
        self,
        context: AuthorityContext,
        action: str,
        target: str,
        success: bool,
        details: Dict[str, Any],
    ) -> None:
        event_id = str(uuid.uuid4())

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
                event_id,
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
# AUTHORITY
# ============================================================

class SovereignAuthority:
    """
    OWNER remains the highest authority.

    AI cannot:
    - change OWNER authority,
    - promote itself to OWNER,
    - disable OWNER protections,
    - authorize destructive operations unless policy permits them.
    """

    @staticmethod
    def require(
        context: AuthorityContext,
        minimum: int,
    ) -> None:
        if context.authority < minimum:
            raise PermissionError(
                f"Authority {context.authority} "
                f"is below required {minimum}"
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
    def destructive_allowed(
        context: AuthorityContext,
    ) -> bool:
        return (
            context.is_owner()
            and ALLOW_DESTRUCTIVE_ACTIONS
        )


# ============================================================
# HOST DISCOVERY
# ============================================================

class HostDiscovery:
    @staticmethod
    def memory_total() -> Optional[int]:
        try:
            with Path("/proc/meminfo").open(
                "r",
                encoding="utf-8",
            ) as handle:
                for line in handle:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        return kb * 1024
        except Exception:
            return None

        return None

    @staticmethod
    def disk_info() -> Tuple[Optional[int], Optional[int]]:
        try:
            usage = shutil.disk_usage(BASE_DIR)
            return usage.total, usage.free
        except Exception:
            return None, None

    @staticmethod
    def virtualization() -> Optional[str]:
        if not command_exists("systemd-detect-virt"):
            return None

        code, stdout, _ = safe_run(
            ["systemd-detect-virt"],
            timeout=5,
        )

        if code == 0 and stdout:
            return stdout

        return None

    @staticmethod
    def containerized() -> bool:
        indicators = [
            Path("/.dockerenv").exists(),
            Path("/run/.containerenv").exists(),
        ]

        if any(indicators):
            return True

        try:
            cgroup = Path("/proc/1/cgroup").read_text(
                encoding="utf-8",
                errors="ignore",
            ).lower()

            return any(
                token in cgroup
                for token in (
                    "docker",
                    "containerd",
                    "kubepods",
                    "lxc",
                )
            )
        except Exception:
            return False

    @staticmethod
    def addresses() -> Tuple[List[str], List[str]]:
        ipv4: List[str] = []
        ipv6: List[str] = []

        try:
            infos = socket.getaddrinfo(
                socket.gethostname(),
                None,
            )

            for info in infos:
                family = info[0]
                address = info[4][0]

                if family == socket.AF_INET:
                    if address not in ipv4:
                        ipv4.append(address)

                elif family == socket.AF_INET6:
                    if address not in ipv6:
                        ipv6.append(address)

        except Exception:
            pass

        return ipv4, ipv6

    def discover(self) -> HostInventory:
        disk_total, disk_free = self.disk_info()
        ipv4, ipv6 = self.addresses()

        commands = {
            command: command_exists(command)
            for command in (
                "systemctl",
                "journalctl",
                "git",
                "curl",
                "openssl",
                "ssh",
                "nft",
                "ufw",
                "iptables",
                "ip",
                "ss",
                "docker",
                "podman",
                "nginx",
                "caddy",
                "fail2ban-client",
            )
        }

        return HostInventory(
            hostname=socket.gethostname(),
            fqdn=socket.getfqdn(),
            os_name=platform.system(),
            os_release=platform.release(),
            kernel=platform.version(),
            architecture=platform.machine(),
            python=sys.version.split()[0],
            cpu_count=os.cpu_count() or 1,
            memory_total_bytes=self.memory_total(),
            disk_total_bytes=disk_total,
            disk_free_bytes=disk_free,
            virtualization=self.virtualization(),
            containerized=self.containerized(),
            ipv4_addresses=ipv4,
            ipv6_addresses=ipv6,
            commands=commands,
            primary_region=PRIMARY_REGION,
            service_markets=SERVICE_MARKETS,
        )


# ============================================================
# HEALTH ENGINE
# ============================================================

class HealthEngine:
    def __init__(
        self,
        database: Database,
    ):
        self.database = database

    def _store(self, check: HealthCheck) -> None:
        self.database.execute(
            """
            INSERT INTO health_events (
                created_at,
                component,
                healthy,
                detail
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                check.checked_at,
                check.name,
                1 if check.healthy else 0,
                check.detail,
            ),
        )

    def check_python(self) -> HealthCheck:
        healthy = sys.version_info >= (3, 10)

        return HealthCheck(
            name="python",
            healthy=healthy,
            detail=sys.version.split()[0],
        )

    def check_database(
        self,
    ) -> HealthCheck:
        try:
            row = self.database.fetchone(
                "SELECT 1 AS ok"
            )

            healthy = (
                row is not None
                and row["ok"] == 1
            )

            return HealthCheck(
                name="database",
                healthy=healthy,
                detail="sqlite operational",
            )

        except Exception as exc:
            return HealthCheck(
                name="database",
                healthy=False,
                detail=str(exc),
            )

    def check_disk(self) -> HealthCheck:
        try:
            usage = shutil.disk_usage(BASE_DIR)

            free_ratio = (
                usage.free / usage.total
                if usage.total
                else 0
            )

            healthy = free_ratio >= 0.10

            return HealthCheck(
                name="disk",
                healthy=healthy,
                detail=(
                    f"free_ratio={free_ratio:.4f}"
                ),
            )

        except Exception as exc:
            return HealthCheck(
                name="disk",
                healthy=False,
                detail=str(exc),
            )

    def check_memory(self) -> HealthCheck:
        total = HostDiscovery.memory_total()

        if total is None:
            return HealthCheck(
                name="memory",
                healthy=True,
                detail="memory metric unavailable",
            )

        return HealthCheck(
            name="memory",
            healthy=total > 0,
            detail=f"total_bytes={total}",
        )

    def check_systemd(self) -> HealthCheck:
        available = command_exists("systemctl")

        return HealthCheck(
            name="systemd",
            healthy=available,
            detail=(
                "systemctl available"
                if available
                else "systemctl unavailable"
            ),
        )

    def run_all(self) -> List[HealthCheck]:
        checks = [
            self.check_python(),
            self.check_database(),
            self.check_disk(),
            self.check_memory(),
            self.check_systemd(),
        ]

        for check in checks:
            self._store(check)

        atomic_write_json(
            HEALTH_PATH,
            {
                "generated_at": utc_now(),
                "healthy": all(
                    check.healthy
                    for check in checks
                ),
                "checks": [
                    asdict(check)
                    for check in checks
                ],
            },
        )

        return checks


# ============================================================
# SERVICE CONTROL
# ============================================================

class ServiceController:
    def __init__(
        self,
        audit: AuditLog,
    ):
        self.audit = audit

    def status(
        self,
        service: str,
    ) -> HealthCheck:
        if not command_exists("systemctl"):
            return HealthCheck(
                name=f"service:{service}",
                healthy=False,
                detail="systemctl unavailable",
            )

        code, stdout, stderr = safe_run(
            [
                "systemctl",
                "is-active",
                service,
            ],
            timeout=10,
        )

        return HealthCheck(
            name=f"service:{service}",
            healthy=(
                code == 0
                and stdout == "active"
            ),
            detail=stdout or stderr,
        )

    def restart(
        self,
        context: AuthorityContext,
        service: str,
    ) -> RepairResult:
        SovereignAuthority.require(
            context,
            AI_AUTHORITY,
        )

        if not ALLOW_SERVICE_RESTART:
            return RepairResult(
                target=service,
                attempted=False,
                success=False,
                action="restart blocked by policy",
                verification="not attempted",
            )

        code, stdout, stderr = safe_run(
            [
                "systemctl",
                "restart",
                service,
            ],
            timeout=60,
        )

        verification = self.status(service)

        success = (
            code == 0
            and verification.healthy
        )

        result = RepairResult(
            target=service,
            attempted=True,
            success=success,
            action=stdout or stderr or "restart",
            verification=verification.detail,
        )

        self.audit.record(
            context=context,
            action="service_restart",
            target=service,
            success=success,
            details=asdict(result),
        )

        return result


# ============================================================
# BACKUP ENGINE
# ============================================================

class BackupEngine:
    def create_file_backup(
        self,
        context: AuthorityContext,
        source: Path,
    ) -> Optional[Path]:
        SovereignAuthority.require(
            context,
            AI_AUTHORITY,
        )

        source = source.resolve()

        if not source.exists():
            return None

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%dT%H%M%SZ")

        destination = (
            BACKUP_DIR
            / f"{source.name}.{timestamp}.bak"
        )

        shutil.copy2(
            source,
            destination,
        )

        return destination


# ============================================================
# AI PROVIDER
# ============================================================

class AIProvider:
    """
    Provider discovery only.

    This component never reports AI as operational unless
    the configured provider passes a real health check.
    """

    def __init__(self):
        self.provider = AI_PROVIDER

    def health(self) -> HealthCheck:
        if self.provider != "ollama":
            return HealthCheck(
                name="ai_provider",
                healthy=False,
                detail=(
                    f"unsupported provider: "
                    f"{self.provider}"
                ),
            )

        if not command_exists("curl"):
            return HealthCheck(
                name="ai_provider",
                healthy=False,
                detail="curl unavailable",
            )

        endpoint = (
            OLLAMA_BASE_URL
            + "/api/tags"
        )

        code, stdout, stderr = safe_run(
            [
                "curl",
                "-fsS",
                "--max-time",
                "5",
                endpoint,
            ],
            timeout=10,
        )

        healthy = (
            code == 0
            and bool(stdout)
        )

        return HealthCheck(
            name="ai_provider",
            healthy=healthy,
            detail=(
                f"ollama reachable: "
                f"{OLLAMA_BASE_URL}"
                if healthy
                else (
                    stderr
                    or "ollama unavailable"
                )
            ),
        )


# ============================================================
# COMPONENT GENERATION CONTROL
# ============================================================

class ComponentFactory:
    """
    Controlled post-bootstrap expansion.

    It does not silently overwrite primary sovereign files.
    Generated components are staged first and recorded with hashes.
    """

    def __init__(
        self,
        database: Database,
        audit: AuditLog,
    ):
        self.database = database
        self.audit = audit

    def primary_files(self) -> List[Path]:
        patterns = (
            "MAJD-SERVER-*-01.py",
            "MAJD-SERVER-*-02.py",
            "MAJD-SERVER-*-03.py",
        )

        files: List[Path] = []

        for pattern in patterns:
            for path in BASE_DIR.glob(pattern):
                if path.is_file() and path not in files:
                    files.append(path)

        return sorted(files)

    def manual_limit_reached(self) -> bool:
        return (
            len(self.primary_files())
            >= PRIMARY_FILES_LIMIT
        )

    def register_generated_component(
        self,
        context: AuthorityContext,
        path: Path,
        metadata: Dict[str, Any],
    ) -> str:
        SovereignAuthority.require(
            context,
            AI_AUTHORITY,
        )

        if not AUTO_GENERATION_ENABLED:
            raise PermissionError(
                "Automatic generation disabled"
            )

        path = path.resolve()

        if not path.exists():
            raise FileNotFoundError(path)

        component_id = str(uuid.uuid4())
        digest = sha256_file(path)

        self.database.execute(
            """
            INSERT INTO generated_components (
                component_id,
                created_at,
                name,
                path,
                sha256,
                status,
                metadata
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                component_id,
                utc_now(),
                path.name,
                str(path),
                digest,
                "STAGED",
                json_dumps(metadata),
            ),
        )

        self.audit.record(
            context=context,
            action="register_generated_component",
            target=str(path),
            success=True,
            details={
                "component_id": component_id,
                "sha256": digest,
            },
        )

        return component_id


# ============================================================
# SECURITY BASELINE
# ============================================================

class SecurityBaseline:
    """
    Passive baseline inspection.

    File 01 does not automatically modify firewall/network policy.
    Those changes require the infrastructure/runtime layer and
    explicit policy.
    """

    @staticmethod
    def inspect() -> List[HealthCheck]:
        checks: List[HealthCheck] = []

        checks.append(
            HealthCheck(
                name="security:ssh",
                healthy=command_exists("ssh"),
                detail=(
                    "ssh client available"
                    if command_exists("ssh")
                    else "ssh unavailable"
                ),
            )
        )

        firewall_available = any(
            command_exists(command)
            for command in (
                "nft",
                "ufw",
                "iptables",
            )
        )

        checks.append(
            HealthCheck(
                name="security:firewall_tool",
                healthy=firewall_available,
                detail=(
                    "firewall tooling detected"
                    if firewall_available
                    else "no firewall tooling detected"
                ),
            )
        )

        checks.append(
            HealthCheck(
                name="security:openssl",
                healthy=command_exists("openssl"),
                detail=(
                    "openssl available"
                    if command_exists("openssl")
                    else "openssl unavailable"
                ),
            )
        )

        return checks


# ============================================================
# SOVEREIGN MASTERMIND
# ============================================================

class MajdServerMastermind:
    def __init__(self):
        self.database = Database(DB_PATH)
        self.audit = AuditLog(self.database)
        self.discovery = HostDiscovery()
        self.health = HealthEngine(self.database)
        self.services = ServiceController(self.audit)
        self.backups = BackupEngine()
        self.ai = AIProvider()
        self.factory = ComponentFactory(
            self.database,
            self.audit,
        )

        self.stop_event = threading.Event()

        self.system_context = AuthorityContext(
            actor=COMPONENT_NAME,
            role=AI_ROLE,
            authority=AI_AUTHORITY,
        )

    def inventory(self) -> HostInventory:
        inventory = self.discovery.discover()

        atomic_write_json(
            INVENTORY_PATH,
            asdict(inventory),
        )

        self.database.execute(
            """
            INSERT INTO infrastructure_inventory (
                created_at,
                inventory_json
            )
            VALUES (?, ?)
            """,
            (
                utc_now(),
                json_dumps(
                    asdict(inventory)
                ),
            ),
        )

        return inventory

    def complete_health(self) -> Dict[str, Any]:
        base_checks = self.health.run_all()

        ai_check = self.ai.health()

        security_checks = (
            SecurityBaseline.inspect()
        )

        checks = (
            base_checks
            + [ai_check]
            + security_checks
        )

        result = {
            "application": APP_NAME,
            "component": COMPONENT_NAME,
            "version": VERSION,
            "timestamp": utc_now(),
            "primary_region": PRIMARY_REGION,
            "service_markets": SERVICE_MARKETS,
            "healthy": all(
                check.healthy
                for check in base_checks
            ),
            "ai_operational": ai_check.healthy,
            "checks": [
                asdict(check)
                for check in checks
            ],
        }

        atomic_write_json(
            HEALTH_PATH,
            result,
        )

        return result

    def write_state(
        self,
        inventory: HostInventory,
        health: Dict[str, Any],
    ) -> None:
        primary_files = [
            str(path.name)
            for path in self.factory.primary_files()
        ]

        state = {
            "application": APP_NAME,
            "component": COMPONENT_NAME,
            "version": VERSION,
            "updated_at": utc_now(),

            "authority": {
                "owner": OWNER_AUTHORITY,
                "ai": AI_AUTHORITY,
                "owner_is_supreme": True,
                "ai_self_elevation": False,
            },

            "architecture": {
                "primary_region": PRIMARY_REGION,
                "service_markets": SERVICE_MARKETS,
                "private_core": True,
                "public_cloud": True,
                "sovereign_gateway": True,
                "private_resources_rentable": False,
                "commercial_pool_separate": True,
            },

            "automation": {
                "auto_repair": AUTO_REPAIR_ENABLED,
                "auto_generation": AUTO_GENERATION_ENABLED,
                "package_install": ALLOW_PACKAGE_INSTALL,
                "service_restart": ALLOW_SERVICE_RESTART,
                "network_changes": ALLOW_NETWORK_CHANGES,
                "firewall_changes": ALLOW_FIREWALL_CHANGES,
                "destructive_actions": ALLOW_DESTRUCTIVE_ACTIONS,
            },

            "bootstrap_policy": {
                "manual_primary_file_limit":
                    PRIMARY_FILES_LIMIT,
                "primary_files_detected":
                    primary_files,
                "manual_limit_reached":
                    self.factory.manual_limit_reached(),
            },

            "inventory": asdict(inventory),
            "health": health,
        }

        atomic_write_json(
            STATE_PATH,
            state,
        )

    def bootstrap(self) -> Dict[str, Any]:
        logger.info(
            "Bootstrapping %s %s",
            APP_NAME,
            VERSION,
        )

        inventory = self.inventory()
        health = self.complete_health()

        self.write_state(
            inventory,
            health,
        )

        self.audit.record(
            context=self.system_context,
            action="bootstrap",
            target=APP_NAME,
            success=bool(
                health.get("healthy")
            ),
            details={
                "version": VERSION,
                "primary_region":
                    PRIMARY_REGION,
                "service_markets":
                    SERVICE_MARKETS,
            },
        )

        return {
            "inventory": asdict(inventory),
            "health": health,
        }

    def monitoring_cycle(self) -> None:
        try:
            inventory = self.inventory()
            health = self.complete_health()

            self.write_state(
                inventory,
                health,
            )

            unhealthy = [
                check
                for check in health["checks"]
                if not check["healthy"]
            ]

            if unhealthy:
                logger.warning(
                    "Health cycle detected %d "
                    "non-healthy checks",
                    len(unhealthy),
                )
            else:
                logger.info(
                    "Health cycle successful"
                )

        except Exception:
            logger.exception(
                "Monitoring cycle failed"
            )

    def run_forever(self) -> None:
        self.bootstrap()

        logger.info(
            "%s is running",
            COMPONENT_NAME,
        )

        while not self.stop_event.wait(
            HEALTH_INTERVAL_SECONDS
        ):
            self.monitoring_cycle()

    def stop(self) -> None:
        self.stop_event.set()


# ============================================================
# PROCESS LOCK
# ============================================================

class ProcessLock:
    def __init__(self, path: Path):
        self.path = path
        self.acquired = False

    def acquire(self) -> None:
        if self.path.exists():
            try:
                pid_text = self.path.read_text(
                    encoding="utf-8"
                ).strip()

                pid = int(pid_text)

                os.kill(pid, 0)

                raise RuntimeError(
                    f"{COMPONENT_NAME} already "
                    f"running with PID {pid}"
                )

            except ProcessLookupError:
                self.path.unlink(
                    missing_ok=True
                )

            except ValueError:
                self.path.unlink(
                    missing_ok=True
                )

            except PermissionError:
                raise RuntimeError(
                    "Existing process lock cannot "
                    "be verified"
                )

        self.path.write_text(
            str(os.getpid()),
            encoding="utf-8",
        )

        self.acquired = True

    def release(self) -> None:
        if self.acquired:
            self.path.unlink(
                missing_ok=True
            )
            self.acquired = False


# ============================================================
# CLI
# ============================================================

def print_status(
    mastermind: MajdServerMastermind,
) -> int:
    result = mastermind.bootstrap()

    print(
        json_dumps(result)
    )

    return (
        0
        if result["health"]["healthy"]
        else 1
    )


def main() -> int:
    command = (
        sys.argv[1].strip().lower()
        if len(sys.argv) > 1
        else "run"
    )

    mastermind = MajdServerMastermind()

    if command in {
        "status",
        "health",
        "check",
    }:
        return print_status(mastermind)

    if command == "inventory":
        print(
            json_dumps(
                asdict(
                    mastermind.inventory()
                )
            )
        )
        return 0

    if command != "run":
        print(
            "Usage:\n"
            f"  python3 {Path(__file__).name} run\n"
            f"  python3 {Path(__file__).name} status\n"
            f"  python3 {Path(__file__).name} inventory"
        )
        return 2

    lock = ProcessLock(LOCK_PATH)

    try:
        lock.acquire()
        mastermind.run_forever()
        return 0

    except KeyboardInterrupt:
        logger.info(
            "Shutdown requested"
        )
        mastermind.stop()
        return 0

    except Exception:
        logger.exception(
            "Fatal mastermind error"
        )
        return 1

    finally:
        lock.release()


if __name__ == "__main__":
    raise SystemExit(main())
