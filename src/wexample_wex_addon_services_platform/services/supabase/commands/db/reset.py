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
    description="Reset Supabase via the official CLI: drop schemas, re-run migrations, apply seed",
    tags=[
        DomainTag.DB,
        DomainTag.DB_POSTGRES,
        DomainTag.PLATFORM,
        EffectTag.DESTRUCTIVE,
        EffectTag.WRITE,
        AudienceTag.DANGEROUS,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def supabase__db__reset(
    context: ExecutionContext,
    service: AppService,
) -> None:
    from wexample_wex_addon_app.app_addon_manager import AppAddonManager

    io = context.io
    app_addon = AppAddonManager.from_kernel(context.kernel)

    # `supabase db reset --db-url` drops user schemas, replays everything in
    # supabase/migrations/ and applies supabase/seed.sql — the CLI owns the
    # whole lifecycle, including its supabase_migrations.schema_migrations
    # tracking table.
    output = app_addon.docker_exec(
        "supabase_cli",
        ["sh", "-c", 'supabase db reset --yes --db-url "$SUPABASE_DB_URL"'],
    )
    stripped = output.strip()
    if stripped:
        io.log(stripped)
    io.success(message="Database reset.")
