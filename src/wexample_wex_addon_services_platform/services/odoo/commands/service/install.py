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
    description="Configure odoo service in app config",
    tags=[
        DomainTag.PLATFORM,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def odoo__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.string import string_random_token

    svc_name = service.name
    svc_prefix = f"service.{svc_name}"
    app_workdir = service.app_workdir

    app_name = app_workdir.get_config().search("global.name").get_str()
    config_file = app_workdir.get_config_file()
    config = config_file.read_config()

    db_name = (
        config.search(f"{svc_prefix}.db_name").get_str_or_none() or app_name
    )
    master_passwd = (
        config.search(f"{svc_prefix}.master_passwd").get_str_or_none()
        or string_random_token()
    )

    config.set_by_path(f"{svc_prefix}.db_name", db_name)
    config.set_by_path(f"{svc_prefix}.master_passwd", master_passwd)

    # Odoo's official image refuses to connect as the postgres superuser
    # (`Using the database user 'postgres' is a security risk, aborting.`),
    # so override the postgres service to bootstrap its data dir with an
    # `odoo` superuser instead. Effective only if odoo is installed before
    # postgres' first start — once postgres' data/ is initialized, the env
    # var is ignored by the image.
    config.set_by_path("service.postgres.user", "odoo")

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured odoo service for app '{app_name}' (db: {db_name})")
