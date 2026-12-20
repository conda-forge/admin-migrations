import subprocess
from collections.abc import Mapping

from ruamel.yaml import YAML

from .base import Migrator


class CondaForgeYAMLCleanup(Migrator):
    """Clean up conda-forge.yml."""

    continual = True

    def migrate(self, feedstock, branch):
        with open("conda-forge.yml") as fp:
            meta_yaml = fp.read()

        if meta_yaml.strip() == "[]" or meta_yaml.strip() == "[ ]":
            cfg = {}
        else:
            yaml = YAML()
            cfg = yaml.load(meta_yaml)

        print("    config:", cfg, flush=True)

        make_commit = False

        if "test_on_native_only" in cfg:
            print("    removed test_on_native_only", flush=True)
            make_commit = True

            value = cfg["test_on_native_only"]
            del cfg["test_on_native_only"]
            if str(value) in ["True", "true"] and "test" not in cfg:
                cfg["test"] = "native_and_emulated"

        if (
            "bot" in cfg
            and isinstance(cfg["bot"], Mapping)
            and "inspection" in cfg["bot"]
        ):
            curr_insp_value = cfg["bot"]["inspection"]

            if curr_insp_value is None:
                new_insp_value = "disabled"
            elif isinstance(curr_insp_value, bool):
                if curr_insp_value is True:
                    new_insp_value = "hint"
                else:
                    new_insp_value = "disabled"
            else:
                if curr_insp_value.startswith("update"):
                    new_insp_value = "update"
                elif curr_insp_value.startswith("hint"):
                    new_insp_value = "hint"
                else:
                    new_insp_value = curr_insp_value

            print(
                f"    migrated bot.inspection '{curr_insp_value}'"
                f" -> '{new_insp_value}'",
                flush=True,
            )

            if new_insp_value != curr_insp_value:
                print(
                    f"    migrated bot.inspection '{curr_insp_value}'"
                    f" -> '{new_insp_value}'",
                    flush=True,
                )
                make_commit = True
                cfg["bot"]["inspection"] = new_insp_value

        if make_commit:
            with open("conda-forge.yml", "w") as fp:
                yaml.dump(cfg, fp)

            subprocess.run(
                ["git", "add", "conda-forge.yml"],
                check=True,
            )

        # did migration, make a commit, no api calls
        # return True, True, False
        # this migrator is never done
        return False, make_commit, False
