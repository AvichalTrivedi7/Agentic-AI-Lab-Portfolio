"""StudentAnalysisService: a service wrapper around a Semantic Kernel instance.

The wrapper owns the kernel and the plugin, and gives the rest of the program three simple methods:
    list_functions()        what is registered
    run_function(name, ..)  run one function through the kernel, with error handling
    run_chain(steps, ..)    run several functions in order, passing each output to the next step
"""
import json
from pathlib import Path

from semantic_kernel import Kernel

from plugins import StudentDataPlugin

PLUGIN_NAME = "StudentData"


class ChainError(Exception):
    """Raised when a function in the chain fails; says which step and why."""


class StudentAnalysisService:
    def __init__(self, output_dir: str | Path = "outputs"):
        self.kernel = Kernel()
        self.kernel.add_plugin(StudentDataPlugin(), plugin_name=PLUGIN_NAME)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def list_functions(self) -> list[str]:
        return list(self.kernel.get_plugin(PLUGIN_NAME).functions)

    async def run_function(self, name: str, **arguments) -> str:
        """Run one plugin function through the kernel and return its text result."""
        if name not in self.list_functions():
            raise ChainError(f"unknown function '{name}'; registered: {self.list_functions()}")
        try:
            result = await self.kernel.invoke(plugin_name=PLUGIN_NAME, function_name=name, **arguments)
        except Exception as e:
            # Semantic Kernel wraps the error raised inside my function; show the original message.
            cause = e.__cause__ or e
            raise ChainError(f"{name} failed: {cause}") from e
        return str(result.value)

    async def run_chain(self, steps: list[str], first_arguments: dict, run_name: str, verbose: bool = True) -> str:
        """Run the steps in order. The first step gets first_arguments; every later step gets
        the previous step's output as its `data` argument. Each output is saved to outputs/."""
        value = None
        for number, step in enumerate(steps, start=1):
            arguments = first_arguments if number == 1 else {"data": value}
            value = await self.run_function(step, **arguments)
            self._save(run_name, number, step, value)
            if verbose:
                print(f"  step {number}/{len(steps)} {step:<18} -> {self._preview(value)}")
        return value

    def _save(self, run_name: str, number: int, step: str, value: str):
        is_json = value.startswith("{")
        path = self.output_dir / f"{run_name}_{number}_{step}.{'json' if is_json else 'txt'}"
        text = json.dumps(json.loads(value), indent=2) if is_json else value
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def _preview(value: str) -> str:
        """A one-line description of what a step produced."""
        if not value.startswith("{"):
            return f"text report, {len(value.splitlines())} lines"
        payload = json.loads(value)
        return f"{len(payload['records'])} records, last log: {payload['log'][-1]}"
