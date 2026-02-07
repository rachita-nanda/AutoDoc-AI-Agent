import json
import os

#this class is used to store intermediate results like summaries
#it saves everything into a json file so data is not lost on refresh
class Memory:
    def __init__(self, file_path="memory.json"):
        self.file_path = file_path

        #if memory file already exists thn will load old data
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                self.data = json.load(f)
        else:
            #otherwise start with empty memory
            self.data = {}

    #add a new step result into memory
    def add(self, key, value):
        self.data[key] = value
        self.save()

    #return all stored data
    def get_all(self):
        return self.data

    #save memory data into json file
    def save(self):
        with open(self.file_path, "w") as f:
            json.dump(self.data, f, indent=4)
