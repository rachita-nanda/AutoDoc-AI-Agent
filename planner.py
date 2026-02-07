import os
#our this cls decides what steps should be executed bsed on the user task
class TaskPlanner:
    def plan(self, task):
        steps = []

        #lst all pdf files from data folder
        pdfs = [f for f in os.listdir("data") if f.lower().endswith(".pdf")]

        #create one summarize step for each pdf file
        for pdf in sorted(set(pdfs)):
            steps.append(f"Summarize {pdf}")

        #final step is always to combine everything
        steps.append("Combine all summaries into a report")
        return steps
