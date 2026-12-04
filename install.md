# Installation

Install the [DCC MCP CLI](https://github.com/dcc-mcp/dcc-mcp-cli#install) first.
Its `dccmcp` command is the standard discovery and enablement path for this
adapter and its bundled skill; `dcc-mcp-cli` remains a compatibility alias.
Review the official installer before running it:

```sh
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
dccmcp --version
```

On Windows use the maintained PowerShell installer or the published package:

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
winget install --id DccMcp.DccMcpCli --exact
```

Check `dccmcp --help` before using a command in a new CLI version. After the
adapter service below is running, discover it from that CLI:

```sh
dccmcp search --query "inspect KiCad PCB boards" --dcc-type kicad
dccmcp load-skill kicad-board --dcc-type kicad
```

## Python environment

The standard automated Install SOP install/status/verify/uninstall/upgrade
surface, receipts and host-complete transactions remain unimplemented. This
manual environment is a supplement for the KiCad `pcbnew` ABI, not a second
installation source. Prerequisites: KiCad 9 including pcbnew and kicad-cli, the
matching Python ABI, and Python 3.10 or later. KiCad 9.0.2, Linux and Python
3.13.5 were used for earlier native acceptance; other operating systems and
KiCad builds are not yet host-qualified. KiCad 10 and Python 3.7 are outside
the declared profile. Read the [runtime upgrade and rollback
record](docs/RUNTIME_UPGRADE_0_20_41.md) before adopting this shared runtime;
subsequent runtime changes require fresh native acceptance. Windows native-host,
full authentication, embedded-fallback and Install SOP gates remain unqualified.

Create a virtual environment from the interpreter that already imports pcbnew.
Using --system-site-packages is often needed for packaged Linux pcbnew; do not
copy a binary pcbnew extension into an unrelated interpreter. Install this
repository with the declared Core and server floors, then check
`python -c 'import pcbnew; print(pcbnew.GetBuildVersion())'`.

Set an explicit existing workspace and start the service:

```sh
DCC_MCP_GATEWAY_PORT=0 dcc-mcp-kicad --workspace /absolute/board-workspace --port 8919
```

Connect a direct MCP client to http://127.0.0.1:8919/mcp. When leaving the port
dynamic, read `mcp_url` from the CLI's JSON readiness line. Do not assume gateway
registry discovery in the default direct-only mode. The CLI keeps Core gateway disabled; a programmatic gateway_port opt-in must
review Core's own bind and access-control configuration; the adapter does not modify security settings.
Use writable XDG_CONFIG_HOME, XDG_CACHE_HOME and XDG_DATA_HOME for disposable
environments. No editor or board should be open under the assumption that this
adapter is connected to it: it is an independent file process.

If startup fails, check Python ABI, pcbnew import/version, workspace permissions,
Core version, and available port. CLI not found is reported by status and export
returns cli_unavailable. A discovered CLI must match the pcbnew KiCad 9 major/minor
version; unsupported host versions and mismatched CLI versions fail closed. No dependency
or host installation is attempted by runtime code.

## Dependency floors

The package requires `dcc-mcp-core>=0.22.2,<1.0.0` and
`dcc-mcp-server>=0.22.2,<1.0.0`. Package resolution will not select a Core or
server older than 0.22.2. Build and install into a new environment; retain any
previous working environment and wheel until the new runtime passes native and
real MCP acceptance. Stop the candidate process before returning to that
preserved environment. Do not reuse an already stopped server object or replace
the user's existing KiCad install.
