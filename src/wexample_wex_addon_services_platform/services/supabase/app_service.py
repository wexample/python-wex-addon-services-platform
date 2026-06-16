from __future__ import annotations

from wexample_filestate.const.disk import DiskItemType
from wexample_wex_addon_app.service.app_service import AppService as BaseAppService

_D = DiskItemType.DIRECTORY


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        return {
            "children": [
                {
                    "name": "supabase",
                    "type": _D,
                    "should_exist": True,
                    "children": [
                        {
                            "name": "db",
                            "type": _D,
                            "should_exist": True,
                            "children": [
                                # PGDATA: postgres in the supabase/postgres image
                                # runs as uid 105:106 and requires mode 700.
                                # Declared here so app/start's rectify protects
                                # the dir against accidental chown (e.g. own/this).
                                {
                                    "name": "data",
                                    "type": _D,
                                    "should_exist": True,
                                    "mode": {
                                        "owner": "105:106",
                                        "permissions": "700",
                                        "recursive": True,
                                    },
                                },
                                {"name": "config", "type": _D, "should_exist": True},
                            ],
                        },
                        {"name": "storage", "type": _D, "should_exist": True},
                        {"name": "functions", "type": _D, "should_exist": True},
                        {"name": "snippets", "type": _D, "should_exist": True},
                        {
                            "name": "config",
                            "type": _D,
                            "should_exist": True,
                            "children": [
                                {"name": "api", "type": _D, "should_exist": True},
                                {"name": "db", "type": _D, "should_exist": True},
                                {"name": "logs", "type": _D, "should_exist": True},
                                {"name": "pooler", "type": _D, "should_exist": True},
                            ],
                        },
                    ],
                },
            ]
        }
