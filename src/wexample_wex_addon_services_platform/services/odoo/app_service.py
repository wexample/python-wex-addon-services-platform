from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    # Cache for the static workdir contribution dict (workdir arg is never used).
    _workdir_contribution_cache: dict | None = None

    def get_workdir_contribution(self, workdir) -> dict:
        if AppService._workdir_contribution_cache is not None:
            return AppService._workdir_contribution_cache

        from wexample_filestate.const.disk import DiskItemType

        # odoo container runs as uid 100 / gid 101 (user `odoo` in the official
        # image — yes, uid and gid differ).
        # odoo.conf is generated once at service::install time with credentials
        # and the master admin_passwd — do not regenerate it on subsequent runs.
        AppService._workdir_contribution_cache = {
            "children": [
                {
                    "name": "odoo",
                    "type": DiskItemType.DIRECTORY,
                    "should_exist": True,
                    "mode": {
                        "owner": "100:101",
                        "permissions": "750",
                        "recursive": True,
                    },
                    "children": [
                        {
                            "name": ".gitignore",
                            "type": DiskItemType.FILE,
                            "should_exist": True,
                            "should_contain_lines": [
                                "/data/",
                                "/config/odoo.conf",
                            ],
                        },
                        {
                            "name": "data",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                        },
                        {
                            "name": "addons",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                        },
                        {
                            "name": "config",
                            "type": DiskItemType.DIRECTORY,
                            "should_exist": True,
                        },
                    ],
                },
            ]
        }
        return AppService._workdir_contribution_cache
