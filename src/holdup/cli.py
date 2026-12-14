"""Command-line interface for holdup."""

from importlib.metadata import version as package_version
from typing import Annotated

import typer

app = typer.Typer(no_args_is_help=True, add_completion=False)


def _print_version(value: bool) -> None:
    """Print the package version and exit if value is true."""
    if value:
        typer.echo(package_version("holdup"))
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version", callback=_print_version, is_eager=True, help="Print the version and exit."
        ),
    ] = False,
) -> None:
    """Verify predictive modeling in clinical research."""
