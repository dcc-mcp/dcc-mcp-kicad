from pathlib import Path

import yaml

import dcc_mcp_kicad

SKILL = Path(dcc_mcp_kicad.__file__).resolve().parent / "skills/kicad-board"


def test_skill_contract():
    skill = SKILL
    tools = yaml.safe_load((skill / "tools.yaml").read_text())["tools"]
    assert len(tools) == 13
    for tool in tools:
        assert (skill / tool["source_file"]).is_file()
        assert tool["affinity"] == "main"
        assert tool["requires_in_process"]
        assert tool["input_schema"]["additionalProperties"] is False
        assert all(
            isinstance(tool["annotations"][key], bool)
            for key in ["read_only_hint", "destructive_hint", "idempotent_hint", "open_world_hint"]
        )
        if tool["name"] in {
            "save_board",
            "open_board",
            "export_svg",
            "run_drc",
            "export_gerbers",
            "export_drill",
            "export_pos",
            "export_step",
        }:
            assert tool["execution"] == "async"


def test_native_import_is_lazy():
    from dcc_mcp_kicad import KicadMcpServer

    assert KicadMcpServer.__name__ == "KicadMcpServer"


def test_input_output_schemas_are_valid_and_bounded():
    from jsonschema import Draft202012Validator

    tools = yaml.safe_load((SKILL / "tools.yaml").read_text())["tools"]
    for tool in tools:
        Draft202012Validator.check_schema(tool["input_schema"])
        Draft202012Validator.check_schema(tool["output_schema"])
        schema = tool["output_schema"]
        variants = schema.get("anyOf", [schema])
        assert all(variant["additionalProperties"] is False for variant in variants)
        for name in ("path", "output_path"):
            if name in tool["input_schema"]["properties"]:
                assert tool["input_schema"]["properties"][name]["maxLength"] == 4096
        if tool["name"] not in {"status", "inspect_board"}:
            assert tool["input_schema"]["properties"]["expected_revision"]["type"] == "integer"
        if tool["name"] in {"export_gerbers", "export_drill", "export_pos", "export_step"}:
            assert len(tool["output_schema"]["anyOf"]) == 2
            terminal = tool["output_schema"]["anyOf"][0]
            assert terminal["allOf"][0]["then"]["properties"]["context"]["required"]
            assert terminal["properties"]["context"]["properties"]["format"]["const"] == tool["name"].removeprefix(
                "export_"
            )
            from jsonschema import validate

            context = {
                "path": "output",
                "format": tool["name"].removeprefix("export_"),
                "revision": 1,
                "certification": False,
                "scope": "engineering export",
            }
            if tool["name"] in {"export_gerbers", "export_drill"}:
                context["artifacts"] = [{"path": "board.gbr", "bytes": 1, "sha256": "0" * 64}]
            else:
                context.update({"bytes": 1, "sha256": "0" * 64})
            validate(
                {"success": True, "message": "ok", "error": None, "prompt": None, "context": context},
                tool["output_schema"],
            )
            validate(
                {"success": False, "message": "failed", "error": "cli_failed", "prompt": None, "context": {}},
                tool["output_schema"],
            )
            validate(
                {
                    "job_id": "job",
                    "core_job_id": "job",
                    "job_id_owner": "core",
                    "status": "pending",
                    "core_poll": {
                        "owner": "core",
                        "tool": "jobs_get_status",
                        "arguments": {"job_id": "job", "include_result": True},
                    },
                },
                tool["output_schema"],
            )
