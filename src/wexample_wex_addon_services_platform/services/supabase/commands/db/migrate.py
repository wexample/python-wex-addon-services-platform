from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE
from wexample_wex_core.decorator.attach import ATTACH_POSITION_BEFORE, attach

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


# Same deploy pattern as @laravel::db/migrate: apply pending migrations right
# before the app exits maintenance mode. Only fires in apps that declare the
# supabase service (kernel checks via ServiceCommandResolver.is_attachment_active).
@attach(position=ATTACH_POSITION_BEFORE, command="app::maintenance/disable")
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Apply pending SQL migrations via the official Supabase CLI (supabase db push)",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        DomainTag.PLATFORM,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def supabase__db__migrate(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_wex_addon_app.app_addon_manager import AppAddonManager

    io = context.io
    app_addon = AppAddonManager.from_kernel(context.kernel)

    # The supabase_cli container mounts the app's supabase/ dir at its
    # working_dir and carries SUPABASE_DB_URL pointing at supabase_db.
    # The CLI tracks applied migrations in supabase_migrations.schema_migrations.
    output = app_addon.docker_exec(
        "supabase_cli",
        ["sh", "-c", 'supabase db push --yes --db-url "$SUPABASE_DB_URL"'],
    )
    stripped = output.strip()
    if stripped:
        io.log(stripped)
    io.success(message="Migrations up to date.")
