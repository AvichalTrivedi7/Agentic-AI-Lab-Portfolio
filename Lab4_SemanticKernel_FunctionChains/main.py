"""Lab 4: Semantic Kernel service wrapper with a function chain.

Run everything:      python main.py
Run one part only:   python main.py single | chain | compare | errors
"""
import asyncio
import json
import logging
import sys
import time
from pathlib import Path

from plugins import StudentDataPlugin
from service_wrapper import ChainError, StudentAnalysisService

HERE = Path(__file__).parent
DATA = HERE / "data"
CHAIN = ["load_data", "clean_data", "calculate_results", "generate_summary"]

# Semantic Kernel logs every failed function to the console as well; my own error messages are enough.
logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)


def heading(text):
    print("\n" + "=" * 70 + f"\n{text}\n" + "=" * 70)


async def part_single(service):
    heading("1. Registered functions, and each function run on its own")
    print("Functions in the StudentData plugin:", service.list_functions())

    loaded = await service.run_function("load_data", file_path=str(DATA / "students_small.csv"))
    print("\nload_data ->", json.loads(loaded)["log"][-1])
    first = json.loads(loaded)["records"][0]
    print("  first record (all values are still text):", first)

    cleaned = await service.run_function("clean_data", data=loaded)
    print("\nclean_data ->", json.loads(cleaned)["log"][-1])
    print("  first record (marks are now numbers):", json.loads(cleaned)["records"][0])

    results = await service.run_function("calculate_results", data=cleaned)
    r = json.loads(results)
    print("\ncalculate_results -> class summary:", r["class_summary"])
    one = r["records"][0]
    print(f"  first student: {one['name']}, average {one['average']}, {one['category']}, weakest: {one['weakest_subject']}")


async def part_chain(service):
    heading("2. The full chain on the messy file (students_raw.csv)")
    print(" -> ".join(CHAIN))
    report = await service.run_chain(CHAIN, {"file_path": str(DATA / "students_raw.csv")}, run_name="raw")
    print("\n" + report)
    print("\nEvery step's output is saved in outputs/ (raw_1_load_data.json ... raw_4_generate_summary.txt)")

    heading("2b. The same chain on a different, clean file (students_small.csv)")
    report = await service.run_chain(CHAIN, {"file_path": str(DATA / "students_small.csv")}, run_name="small")
    print("\n" + "\n".join(report.splitlines()[:12]) + "\n  ...")


async def part_compare(service):
    heading("3. Manual execution versus the function chain")
    path = str(DATA / "students_raw.csv")

    start = time.perf_counter()
    p = StudentDataPlugin()  # calling the four methods myself, one by one, without the kernel
    manual = p.generate_summary(p.calculate_results(p.clean_data(p.load_data(path))))
    manual_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    chained = await service.run_chain(CHAIN, {"file_path": path}, run_name="compare", verbose=False)
    chain_ms = (time.perf_counter() - start) * 1000

    print(f"Manual calls:   {manual_ms:7.1f} ms")
    print(f"Function chain: {chain_ms:7.1f} ms")
    print("Same report from both:", manual == chained)


async def part_errors(service):
    heading("4. Testing missing, incorrect and unexpected inputs")
    cases = [
        ("file does not exist", CHAIN, {"file_path": str(DATA / "no_such_file.csv")}),
        ("not a CSV file", CHAIN, {"file_path": str(HERE / "README.md")}),
        ("CSV with wrong columns", CHAIN, {"file_path": str(DATA / "wrong_columns.csv")}),
        ("CSV with a header only", CHAIN, {"file_path": str(DATA / "header_only.csv")}),
        ("steps in the wrong order", ["load_data", "calculate_results"], {"file_path": str(DATA / "students_raw.csv")}),
        ("summary before results", ["load_data", "clean_data", "generate_summary"], {"file_path": str(DATA / "students_raw.csv")}),
        ("plain text instead of JSON", ["clean_data"], {"data": "marks: 70, 80, 90"}),
        ("function that does not exist", ["load_data", "predict_grades"], {"file_path": str(DATA / "students_raw.csv")}),
    ]
    for name, steps, arguments in cases:
        try:
            await service.run_chain(steps, arguments, run_name="error_test", verbose=False)
            print(f"[{name}] no error (unexpected)")
        except ChainError as e:
            print(f"[{name}] stopped: {e}")
    for leftover in service.output_dir.glob("error_test_*"):
        leftover.unlink()  # partial outputs from the failed runs are not needed


async def main():
    service = StudentAnalysisService(HERE / "outputs")
    parts = {"single": part_single, "chain": part_chain, "compare": part_compare, "errors": part_errors}
    chosen = sys.argv[1:] or list(parts)
    for name in chosen:
        if name not in parts:
            print(f"unknown part '{name}'; choose from {list(parts)}")
            return
        await parts[name](service)


if __name__ == "__main__":
    asyncio.run(main())
