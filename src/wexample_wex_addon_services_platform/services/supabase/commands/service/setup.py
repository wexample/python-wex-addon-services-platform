from __future__ import annotations

import secrets
from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService

_CONF_FILES = ("wal-g.conf", "read-replica.conf", "supautils.conf")


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Create required filesystem config for supabase/postgres container",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        DomainTag.PLATFORM,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def supabase__service__setup(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_helpers.helpers.file import (
        file_chown_as_real_user,
        file_mkdir_as_real_user,
    )

    db_config_path = service.app_workdir.get_path() / "supabase" / "db" / "config"
    file_mkdir_as_real_user(db_config_path)

    for conf_file in _CONF_FILES:
        conf_path = db_config_path / conf_file
        if not conf_path.exists():
            conf_path.touch()
            file_chown_as_real_user(conf_path)
            context.io.log(f"  ✓ db/config/{conf_file}")

    pgsodium_key_path = db_config_path / "pgsodium_root.key"
    if not pgsodium_key_path.exists():
        pgsodium_key_path.write_text(secrets.token_hex(32))
        file_chown_as_real_user(pgsodium_key_path)
        context.io.log("  ✓ db/config/pgsodium_root.key")
