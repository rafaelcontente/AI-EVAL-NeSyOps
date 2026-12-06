"""CLI para build, test, serve do AI-EVAL-NeSyOps."""
import typer
from rich.console import Console

app = typer.Typer(help="AI-EVAL-NeSyOps — CLI de desenvolvimento")
console = Console()

@app.command()
def build(release: bool = typer.Option(False, "--release", "-r"), parallel: int = typer.Option(4, "--parallel", "-j")) -> None:
    import subprocess
    mode = "Release" if release else "Debug"
    console.print(f"[bold blue]Building C++ ({mode}, -j{parallel})...[/bold blue]")
    subprocess.run(["cmake", "-B", "build", f"-DCMAKE_BUILD_TYPE={mode}", "-DCMAKE_CXX_STANDARD=20", "-G", "Ninja"], check=True)
    subprocess.run(["cmake", "--build", "build", f"--parallel={parallel}"], check=True)
    console.print("[green]✅ Build completo.[/green]")

@app.command()
def test(marker: str = typer.Option("", "--marker", "-m"), verbose: bool = typer.Option(False, "--verbose", "-v")) -> None:
    import subprocess
    cmd = ["uv", "run", "pytest"]
    if marker: cmd.extend(["-m", marker])
    if verbose: cmd.append("-v")
    subprocess.run(cmd, check=True)

@app.command()
def serve(host: str = "0.0.0.0", port: int = 8000, workers: int = 4) -> None:
    import subprocess
    console.print(f"[bold green]AI-EVAL a correr em http://{host}:{port}[/bold green]")
    subprocess.run(["uv", "run", "uvicorn", "ai_eval.main:app", "--host", host, "--port", str(port), "--workers", str(workers)])

@app.command()
def lint() -> None:
    import subprocess
    subprocess.run(["uv", "run", "ruff", "check", "src/python/", "tests/"], check=True)
    subprocess.run(["uv", "run", "ruff", "format", "--check", "src/python/", "tests/"], check=True)
    subprocess.run(["uv", "run", "mypy", "src/python/ai_eval/", "--ignore-missing-imports"], check=True)
    console.print("[green]✅ Lint clean.[/green]")

if __name__ == "__main__":
    app()
