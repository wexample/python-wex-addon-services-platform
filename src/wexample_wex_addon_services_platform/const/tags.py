"""Domain tags exposed by this addon — one entry per `domain:*` value its commands use."""

from __future__ import annotations


class DomainTag:
    """Functional domain this addon's commands touch."""

    AI = "domain:ai"
    AUTOMATION = "domain:automation"
    CI = "domain:ci"
    COLLAB = "domain:collab"
    DB = "domain:db"
    DB_POSTGRES = "domain:db-postgres"
    GIT = "domain:git"
    PLATFORM = "domain:platform"
    SERVICE = "domain:service"
