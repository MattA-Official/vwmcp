# Fix common problems

Start with `vwmcp doctor` in a terminal, or ask Claude to check the Vectorworks connection. Then find the message below.

## "Vectorworks is not running"

Start Vectorworks. vwmcp looks for a running `Vectorworks*.exe` belonging to your user.

## "A Vectorworks dialog is open"

A modal dialog (a settings window, a save prompt) is blocking Vectorworks. Close it and try again. vwmcp closes Vectorworks' *script error* dialogs itself, but never other dialogs, in case you're working in them.

## "vwmcp sent Ctrl+Shift+B to Vectorworks but the vwmcp menu command did not run"

vwmcp sent the keystroke, but nothing in Vectorworks ran the vwmcp command. Usually the shortcut isn't assigned to the command, or another command uses it.

- If you've only just installed through **Install Partner Products**, make sure Vectorworks restarted afterwards.
- Run `vwmcp doctor` in a terminal. When the shortcut doesn't reach the command, it asks you to click **vwmcp** in its menu once by hand, and uses that run to assign the shortcut. The command is usually in **Tools › Utilities** or **Tools › Third-party** (in German: **Extras › Partnerprodukte**).
- If the command doesn't appear in any menu, run `vwmcp setup` again, or [set it up by hand](register-manually.md).
- If doctor reports that another command also uses the shortcut, remove it from that command, or [pick another shortcut](change-shortcut.md).
- To assign the shortcut by hand: **Tools › Workspaces › Edit Current Workspace › Menus**, select **vwmcp** in the **right-hand** list (the workspace's menus, not the list of all commands) and set the shortcut there.

Each time vwmcp's setup script runs in Vectorworks, it records what it did in `%LOCALAPPDATA%\vwmcp\ipc\workspace.json`. Attach that file to a bug report if the shortcut still won't stick.

## Vectorworks is minimised

vwmcp restores it behind your other windows to run the job, then minimises it again a few seconds after the last job.

## A "Script Errors" dialog appears

A script hit a Vectorworks engine error. vwmcp closes these dialogs itself and reports the error to Claude, which usually corrects the script and retries. If one stays open, click **OK**. If the same error keeps appearing, tell Claude what the dialog says.

## "The script is still running…"

Long scripts outlive the tool call's wait (2 minutes by default). Claude can collect the result later with `job_result`, or pass a longer `timeout_s`. Vectorworks stays busy until the script finishes.

## `vs_lookup` / `vs_docs` fail on first use

They download Vectorworks' public API reference from GitHub once and cache it. Check your internet connection or proxy. After the first download they work offline.

## Logs

vwmcp logs to stderr; set `VWMCP_LOG=debug` for more. Claude Desktop shows MCP server logs under **Settings › Developer**.
