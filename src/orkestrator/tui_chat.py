"""Full-screen chat TUI (Textual) — conversational presentation only.

Flow: User → this skin → CLI (run_cli) → Runtime → adapters.
Never imports Runtime or provider adapters.
"""

from __future__ import annotations

from pathlib import Path

from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.widgets import Footer, Header, Input, RichLog, Static

from orkestrator.helpers import enable_practice_workshop, load_helpers
from orkestrator.tui import DEFAULT_WORKSPACE, parse_line, readiness_summary, run_cli
from orkestrator.tui_intent import (
    _request_from_argv,
    live_agent_line,
    present_result,
    readiness_checks,
    stage_status,
    status_footer,
)


class OrkestratorChatApp(App[int]):
    """Conversational WarBoss skin around the CLI."""

    TITLE = "Orkestrator"
    SUB_TITLE = "helpers propose · Runtime decides"
    CSS = """
    Screen {
        layout: vertical;
    }
    #topbar {
        height: 3;
        dock: top;
        background: $surface;
        color: $text;
        padding: 0 1;
    }
    #mode {
        width: 28;
        color: $accent;
        text-style: bold;
    }
    #hint {
        color: $text-muted;
    }
    #chat {
        height: 1fr;
        border: tall $primary;
        padding: 0 1;
        scrollbar-gutter: stable;
    }
    #status {
        height: 1;
        dock: bottom;
        background: $surface;
        color: $text-muted;
        padding: 0 1;
    }
    Input {
        dock: bottom;
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit_app", "Quit", show=True),
        Binding("ctrl+d", "quit_app", "Quit", show=False),
        Binding("f1", "show_help", "Help", show=True),
    ]

    def __init__(self, workspace: Path | None = None) -> None:
        super().__init__()
        self.workspace = workspace
        self.live = False
        self.want_json = False
        self._busy = False
        self.exit_code = 0
        self._fields: dict[str, str] = {}
        self._helper_label = "No Helper Configured"

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="topbar"):
            yield Static("No Helper", id="mode")
            yield Static(
                "Talk naturally · /connect · /help · /quit",
                id="hint",
            )
        yield RichLog(id="chat", highlight=False, markup=True, wrap=True, auto_scroll=True)
        yield Input(
            placeholder="Message Orkestrator…  (health check · /connect · Job text)",
            id="prompt",
        )
        yield Static("Ready.", id="status")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#prompt", Input).focus()
        log = self.query_one("#chat", RichLog)
        log.write("[bold]Orkestrator[/]")
        log.write("[dim]Helpers propose. Runtime validates and saves.[/]")
        log.write("")
        self._fields = readiness_summary(self.workspace)
        self._reload_helper()
        for line in readiness_checks(self._fields, helper_label=self._helper_label).splitlines():
            log.write(line)
        log.write("")
        if "Connected Helper" in self._helper_label:
            log.write(f"[green]{self._helper_label}[/] — describe a Job to begin.")
        elif "Practice Workshop" in self._helper_label:
            log.write("[cyan]Practice Workshop[/] — describe a Job, or /connect for OpenCode.")
        else:
            log.write(
                "[bold]No Helper Configured.[/] "
                "Type [bold]/connect[/] (opencode|claude-code|cursor|…)."
            )
        self._refresh_status()

    def _ws(self) -> Path:
        return self.workspace or DEFAULT_WORKSPACE

    def _reload_helper(self) -> None:
        try:
            self._helper_label = load_helpers(self._ws()).label()
        except (OSError, ValueError):
            self._helper_label = "No Helper Configured"
        self.live = "Connected Helper" in self._helper_label
        mode = self.query_one("#mode", Static)
        if "Connected Helper" in self._helper_label:
            mode.update("[bold green]Connected[/]")
        elif "Practice Workshop" in self._helper_label:
            mode.update("[bold cyan]Workshop[/]")
        else:
            mode.update("[bold]No Helper[/]")

    def _refresh_status(self) -> None:
        jobs = self._fields.get("Jobs", "?")
        if jobs != "?" and not str(jobs).endswith("saved"):
            jobs = f"{jobs} saved"
        self.query_one("#status", Static).update(
            status_footer(
                self._fields,
                live=self.live,
                jobs_hint=str(jobs),
                helper_label=self._helper_label,
            )
        )

    def action_quit_app(self) -> None:
        self.exit_code = 0
        self.exit(0)

    def action_show_help(self) -> None:
        self._handle_line("/palette")

    @on(Input.Submitted, "#prompt")
    def on_submit(self, event: Input.Submitted) -> None:
        line = event.value
        event.input.clear()
        if self._busy:
            self.query_one("#chat", RichLog).write(
                "[yellow]Busy — wait for the current request to finish.[/]"
            )
            return
        self._handle_line(line)

    def _handle_line(self, line: str) -> None:
        log = self.query_one("#chat", RichLog)
        raw = line.strip()
        if not raw:
            log.write("[dim]Next: health check · /connect · /help · /quit[/]")
            return

        cmd = parse_line(line, want_json=self.want_json, live=self.live)
        if cmd is None:
            log.write("[dim]Session closed.[/]")
            self.exit(0)
            return
        if cmd == []:
            return

        if not raw.startswith("/"):
            log.write(f"[bold cyan]you[/]  {raw}")

        if cmd[0] == "__help__":
            from orkestrator.tui import _HELP

            log.write(_HELP)
            return
        if cmd[0] == "__onboard__":
            from orkestrator.onboard import build_onboard_text

            log.write(build_onboard_text(self.workspace))
            return
        if cmd[0] == "__settings__":
            from orkestrator.tui import _SETTINGS

            log.write(_SETTINGS)
            return
        if cmd[0] == "__clarify__":
            log.write(cmd[1])
            return
        if cmd[0] == "__status__":
            self._fields = readiness_summary(self.workspace)
            self._reload_helper()
            for line in readiness_checks(self._fields, helper_label=self._helper_label).splitlines():
                log.write(line)
            log.write(f"Helper: {self._helper_label}")
            self._refresh_status()
            return
        if cmd[0] == "__mode__":
            self._reload_helper()
            log.write(self._helper_label)
            return
        if cmd[0] == "__connect__":
            argv = ["connect"]
            if self.workspace is not None:
                argv = ["--workspace", str(self.workspace), *argv]
            log.write("[dim]→ ork connect[/]")
            self._busy = True
            self.run_job(argv)
            return
        if cmd[0] == "__practice_ws__":
            enable_practice_workshop(self._ws())
            self._reload_helper()
            log.write("[cyan]Practice Workshop[/] — workshop helpers for offline Jobs.")
            log.write("[dim]/connect for Connected Helper anytime.[/]")
            self._refresh_status()
            return
        if cmd[0] == "__json__":
            arg = cmd[1] if len(cmd) > 1 else ""
            if arg in {"on", "1", "true"}:
                self.want_json = True
                log.write("Technical JSON: on")
            elif arg in {"off", "0", "false"}:
                self.want_json = False
                log.write("Technical JSON: off")
            else:
                log.write("Usage: /json on|off")
            return
        if cmd[0] == "__err__":
            log.write(f"[red]{cmd[1]}[/]")
            return

        argv = list(cmd)
        if self.workspace is not None:
            argv = ["--workspace", str(self.workspace), *argv]
        log.write(f"[dim]→ ork {' '.join(argv)}[/]")
        self._busy = True
        self.query_one("#status", Static).update("working…")
        self.run_job(argv)

    def _agent_log(self, text: str, *, stage: str | None = None) -> None:
        from rich.markup import escape

        log = self.query_one("#chat", RichLog)
        log.write(f"[dim]agent[/]  {escape(text)}")
        if stage:
            active = text if text.startswith("(") else None
            self.query_one("#status", Static).update(
                stage_status(stage, active=active)
            )

    def _agent_err(self, text: str) -> None:
        from rich.markup import escape

        s = text.strip()
        if not s:
            return
        self.query_one("#chat", RichLog).write(f"[red]agent[/]  {escape(s)}")

    @work(thread=True)
    def run_job(self, argv: list[str]) -> None:
        from orkestrator.tui_intent import _cmd_name

        request_box = [_request_from_argv(argv)]
        is_job = _cmd_name(argv) in {"run", "practice", "demo", "retry", "resume"}
        if is_job:
            self.call_from_thread(
                self.query_one("#chat", RichLog).write,
                "[dim]── Agent log ──[/]",
            )

        seen_result = {"v": False}

        def on_out(line: str) -> None:
            if seen_result["v"]:
                return
            if line.strip().startswith("Request: "):
                request_box[0] = line.strip()[len("Request: ") :] or request_box[0]
            display, stage = live_agent_line(line, request=request_box[0])
            if stage == "result":
                seen_result["v"] = True
                self.call_from_thread(
                    self._agent_log, "Finishing — packing result…", stage="result"
                )
                return
            if display is None:
                return
            self.call_from_thread(self._agent_log, display, stage=stage)

        def on_err(line: str) -> None:
            self.call_from_thread(self._agent_err, line)

        code, captured, err = run_cli(
            argv,
            on_stdout_line=on_out if is_job else None,
            on_stderr_line=on_err if is_job else None,
        )
        self.call_from_thread(
            self._job_done, argv, code, captured, err, seen_result["v"]
        )

    def _job_done(
        self,
        argv: list[str],
        code: int,
        captured: str,
        err: str,
        streamed: bool = False,
    ) -> None:
        from rich.markup import escape

        log = self.query_one("#chat", RichLog)
        text = present_result(
            argv,
            code,
            captured,
            err,
            want_json=self.want_json,
            skip_progress=streamed,
        )
        for line in text.rstrip().splitlines():
            log.write(escape(line))
        if code != 0:
            self.exit_code = code
        if "doctor" in argv or "connect" in argv:
            self._fields = readiness_summary(self.workspace)
        self._reload_helper()
        self._busy = False
        self._refresh_status()
        self.query_one("#prompt", Input).focus()


def run_chat_tui(workspace: Path | None = None) -> int:
    app = OrkestratorChatApp(workspace=workspace)
    app.run()
    return int(getattr(app, "exit_code", 0) or 0)
