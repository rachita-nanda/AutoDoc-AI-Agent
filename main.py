from planner import TaskPlanner
from executor import Executor
from memory import Memory
from aggregator import Aggregator
import os

#initializing components
planner = TaskPlanner()
executor = Executor(max_retries=2)
memory = Memory()
aggregator = Aggregator()

#clear memory at start so previous run does not interfere
if os.path.exists("memory.json"):
    open("memory.json", "w").write("{}")

#ask user for the task they want to perform
task = input("enter your task: ")

#getting steps planned by planner
steps = planner.plan(task)

print("\nplanned steps:")
for i, step in enumerate(steps, 1):
    print(f"{i}. {step}")

#execute each step and save result in memory
for i, step in enumerate(steps, 1):
    result = executor.execute(step)
    memory.add(step, result)
    print(f"✔ step {i} done")

#combining all outputs from memory into raw report
raw_output = aggregator.combine(memory.get_all())

print("\n=== raw report ===")
print(raw_output)

#will polish report using llm for better readability
print("\n polishing report with llm...")
polished_output = executor.polish_report(raw_output)

print("\n=== final polished report ===")
print(polished_output)

#save polished report into pdf and docx
polished_memory = {"Final Polished Report": polished_output}
aggregator.export_pdf(polished_memory, "final_polished_report.pdf")
aggregator.export_docx(polished_memory, "final_polished_report.docx")
