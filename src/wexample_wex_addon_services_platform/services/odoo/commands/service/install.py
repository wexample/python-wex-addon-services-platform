from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Configure odoo service in app config",
)
def odoo__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.string import string_random_token

    app_name = service.app_workdir.get_config().search("global.name").get_str()
    config_file = service.app_workdir.get_config_file()
    config = config_file.read_config()

    db_name = (
        config.search(f"service.{service.name}.db_name").get_str_or_none() or app_name
    )
    master_passwd = (
        config.search(f"service.{service.name}.master_passwd").get_str_or_none()
        or string_random_token()
    )

    config.set_by_path(f"service.{service.name}.db_name", db_name)
    config.set_by_path(f"service.{service.name}.master_passwd", master_passwd)

    # Odoo's official image refuses to connect as the postgres superuser
    # (`Using the database user 'postgres' is a security risk, aborting.`),
    # so override the postgres service to bootstrap its data dir with an
    # `odoo` superuser instead. Effective only if odoo is installed before
    # postgres' first start — once postgres' data/ is initialized, the env
    # var is ignored by the image.
    config.set_by_path("service.postgres.user", "odoo")

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    # Seed odoo.conf once. It carries the DB credentials and the master
    # admin_passwd used by the UI to create/duplicate/drop databases.
    # Subsequent runs must not regenerate it — rotating master_passwd would
    # lock out the existing UI sessions and any tooling that uses it.
    conf_path = service.app_workdir.get_path() / "odoo" / "config" / "odoo.conf"
    if not conf_path.exists():
        runtime = service.app_workdir.get_runtime_config()
        pg_host = runtime.search("service.postgres.host").get_str_or_default("postgres")
        pg_port = runtime.search("service.postgres.port").get_int_or_default(5432)
        pg_user = runtime.search("service.postgres.user").get_str_or_default("postgres")
        pg_password = (
            runtime.search("service.postgres.password").get_str_or_none() or ""
        )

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

    context.io.log(f"Configured odoo service for app '{app_name}' (db: {db_name})")
