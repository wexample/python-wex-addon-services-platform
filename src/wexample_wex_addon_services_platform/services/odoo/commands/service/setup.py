from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Seed odoo.conf with credentials and master admin_passwd",
    tags=[
        DomainTag.PLATFORM,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def odoo__service__setup(
    context: ExecutionContext,
    service: AppService,
) -> None:
    # odoo.conf carries the DB credentials and the master admin_passwd used by
    # the UI to create/duplicate/drop databases. It is not versioned (contains
    # secrets), so we re-seed it from config.yml on each start if missing —
    # typically right after a fresh prod clone. Subsequent runs are no-op:
    # rotating master_passwd would lock out the existing UI sessions and any
    # tooling that uses it.
    conf_path = service.app_workdir.get_path() / "odoo" / "config" / "odoo.conf"
    if conf_path.exists():
        return

    runtime = service.app_workdir.get_runtime_config()
    pg_host = runtime.search("service.postgres.host").get_str_or_default("postgres")
    pg_port = runtime.search("service.postgres.port").get_int_or_default(5432)
    pg_user = runtime.search("service.postgres.user").get_str_or_default("postgres")
    pg_password = runtime.search("service.postgres.password").get_str_or_none() or ""
    svc_name = service.name
    db_name = runtime.search(f"service.{svc_name}.db_name").get_str()
    master_passwd = runtime.search(f"service.{svc_name}.master_passwd").get_str()

    conf_lines = [
        "[options]",
        f"admin_passwd = {master_passwd}",
        f"db_host = {pg_host}",
        f"db_port = {pg_port}",
        f"db_user = {pg_user}",
        f"db_password = {pg_password}",
        f"db_name = {db_name}",
        "list_db = True",
        "proxy_mode = True",
        "addons_path = /mnt/extra-addons,/usr/lib/python3/dist-packages/odoo/addons",
    ]

    conf_path.parent.mkdir(parents=True, exist_ok=True)
    conf_path.write_text("\n".join(conf_lines) + "\n")

    context.io.log(f"Seeded {conf_path.name}")
