import os
import glob

for p in glob.glob("scratch/*docx*.py") + glob.glob("scratch/*extract*.py"):
    print(p)
