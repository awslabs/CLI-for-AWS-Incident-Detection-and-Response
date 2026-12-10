import os
from contextlib import contextmanager
from typing import (
    Any,
    Callable,
    Dict,
    Generic,
    Iterator,
    List,
    Optional,
    Tuple,
    TypeVar,
    cast,
)

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskID,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.prompt import Confirm
from rich.text import Text

T = TypeVar("T")


class InteractiveUI(Generic[T]):
    """Enhanced UI components for interactive workflows."""

    def __init__(self) -> None:
        self.console = Console()
        self._silent_mode = False

    def set_silent_mode(self, silent: bool) -> None:
        """Enable/disable silent mode."""
        self._silent_mode = silent

    def display_header(self, title: str, description: Optional[str] = None) -> None:
        """Display a consistent header."""
        if self._silent_mode:
            return
        self.console.print(f"\n[bold]{title}[/bold]")
        if description:
            self.console.print(description)
        self.console.print("─" * (len(description or title)))

    def display_info(self, message: str, style: str = "green") -> None:
        if self._silent_mode:
            return
        self.console.print(f"\n[{style}]{message}[/{style}]")

    def display_text(self, text: Text, style: str = "green") -> None:
        """Display text as written, without Rich markup or emoji codes."""
        if self._silent_mode:
            return
        self.console.print()
        self.console.print(text, style=style)

    def display_warning(self, message: str) -> None:
        if self._silent_mode:
            return
        self.console.print(f"\n[bold yellow]⚠️  {message}[/bold yellow]")

    def display_error(self, message: str) -> None:
        if self._silent_mode:
            return
        self.console.print(f"\n[bold red]❌ {message}[/bold red]")

    def ask_select(
        self, message: str, choices: List[str], default: Optional[str] = None
    ) -> str:
        return cast(
            str,
            questionary.select(
                f"{message}", choices=choices, default=default, qmark="→"
            ).unsafe_ask(),
        )

    def ask_text(self, message: str, qmark: str = "→") -> str:
        return cast(str, questionary.text(f"{message}:", qmark=qmark).unsafe_ask())

    def prompt_input(
        self,
        message: str,
        default: Optional[str] = None,
        choices: Optional[List[str]] = None,
    ) -> str:
        if choices:
            return self.ask_select(message, choices, default)
        else:
            if default:
                self.console.print(f"→ {message} [cyan]({default})[/cyan]", end="")
                result = self.ask_text("", qmark="")
            else:
                result = self.ask_text(message)

            return result or default or ""

    @staticmethod
    def prompt_confirm(message: str, default: bool = True) -> bool:
        """Prompt confirmation."""
        return Confirm.ask(f"→ {message}", default=default)

    def select_option(
        self,
        options: List[str],
        message: str = "Select an option",
        explicit_index: bool = False,
        max_choice_number: Optional[int] = None,
    ) -> int:
        """
        Select from numbered options.
        explicit_index: if index is coming as part of option itself
        """
        self.console.print(f"\n{message}:")

        for i, option in enumerate(options, 1):
            if explicit_index:
                self.console.print(f"  {option}")
            else:
                self.console.print(f"  {i}. {option}")

        max_choice = max_choice_number if max_choice_number else len(options)

        while True:
            try:
                choice_range = f"1-{max_choice}"
                choice = int(self.prompt_input("Enter your choice", choice_range))
                if 1 <= choice <= max_choice:
                    return choice - 1
            except ValueError:
                pass

            self.console.print("[red]Invalid selection. Try again.[/red]")

    def select_multiple_with_ranges(
        self,
        options: List[str],
        message: str = "Select resources",
        explicit_index: bool = False,
        max_choice_number: Optional[int] = None,
        exclusive_choices: Optional[set[int]] = None,
    ) -> set[int]:
        """
        Select from numbered options. Support range input and bulk selection.
        explicit_index: if index is coming as part of option itself
        exclusive_choices: list of 1-based indices that can only be selected alone
        """
        self.console.print(f"\n{message}:")

        for i, option in enumerate(options, 1):
            if explicit_index:
                self.console.print(f"  {option}")
            else:
                self.console.print(f"  {i}. {option}")

        max_choice = max_choice_number if max_choice_number else len(options)
        exclusive_set = set(exclusive_choices or [])

        while True:
            try:
                choice_range = f"1,3 or 1-3 or 1,3-5, select range: 1-{max_choice}"
                choice = (
                    self.prompt_input("Enter your choice", choice_range).strip().lower()
                )

                # Parse numeric selection
                selected_indices = self.parse_numeric_selection(choice)

                # Validate
                invalid = [i for i in selected_indices if i < 1 or i > max_choice]
                if invalid:
                    self.display_error(f"Invalid: {invalid}. Use 1-{max_choice}")
                    continue

                if not selected_indices:
                    self.display_error("Select at least one resource")
                    continue

                # Check exclusive choices
                selected_exclusive = selected_indices & exclusive_set
                if selected_exclusive and len(selected_indices) > 1:
                    self.display_error(
                        f"Choice {list(selected_exclusive)} can only be selected alone"
                    )
                    continue

                selected_resource_indexes = {i - 1 for i in sorted(selected_indices)}
                return selected_resource_indexes
            except ValueError:
                pass

            self.console.print("[red]Invalid format. Use: 1,3 or 1-3. Try again.[/red]")

    def display_resource_summary(self, resources: List[Dict[str, Any]]) -> None:
        """Display resource summary by service."""
        if not resources:
            self.console.print("\nNo resources found.")
            return

        # Group by service
        by_service: Dict[str, List[Dict[str, Any]]] = {}
        for r in resources:
            service = r["service"]
            if service not in by_service:
                by_service[service] = []
            by_service[service].append(r)

        # Display summary
        self.console.print(f"\nFound {len(resources)} resources:")

        for service, items in by_service.items():
            self.console.print(f"\n[bold]{service}[/bold] ({len(items)})")

            for item in items[:5]:  # Show first 5 per service
                self.console.print(
                    f"  • {item['name']} • {item['type']} • {item['status']}"
                )

            if len(items) > 5:
                self.console.print(f"  • ... and {len(items) - 5} more")

    @staticmethod
    def progress_bar(message: str, total: int = 100) -> Tuple[Progress, TaskID]:
        """Create a progress bar."""
        progress = Progress()
        task = progress.add_task(message, total=total)
        return progress, task

    @contextmanager
    def progress_for(self, message: str, total: int) -> Iterator[Callable[[], None]]:
        """Render a progress bar for a known-total loop, yielding an advance callback.

        Usage:
            with self.ui.progress_for("Analyzing resources", total=N) as advance:
                for item in items:
                    ...
                    advance()

        In silent mode, yields a no-op callable so callers don't need to branch.

        Also disabled when IDR_DISABLE_PROGRESS=1 is set in the environment —
        the integration test harness sets this so pexpect's byte-stream matcher
        isn't fed Live-mode cursor-up/clear-line escape sequences.
        """
        if self._silent_mode or os.environ.get("IDR_DISABLE_PROGRESS") == "1":
            yield lambda: None
            return

        progress = Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=self.console,
        )
        with progress:
            task_id = progress.add_task(message, total=total)
            yield lambda: progress.update(task_id, advance=1)

    def display_result(self, title: str, data: Dict[str, Any]) -> None:
        """Display operation result."""
        if self._silent_mode:
            return
        panel = Panel(
            "\n".join(f"{k}: {v}" for k, v in data.items()),
            title=title,
            border_style="green",
        )
        self.console.print(panel)

    @contextmanager
    def unsilenced_output(self) -> Iterator[None]:
        """Temporarily disable silent mode for output."""
        self.set_silent_mode(False)
        try:
            yield
        finally:
            self.set_silent_mode(True)

    @staticmethod
    def parse_numeric_selection(selection: str) -> set[int]:
        """Parse numeric selection like '1,3-5,7' into set of indices."""
        selected_indices: set[int] = set()
        for part in selection.split(","):
            part = part.strip()
            if "-" in part:
                start, end = map(int, part.split("-"))
                if start > end:
                    raise ValueError(
                        f"Invalid range '{part}': start {start} cannot be greater than end {end}"
                    )
                selected_indices.update(range(start, end + 1))
            else:
                selected_indices.add(int(part))
        return selected_indices
