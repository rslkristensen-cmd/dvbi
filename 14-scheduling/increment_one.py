from datetime import datetime
from pathlib import Path

count_file = Path("data/count.txt")

if count_file.exists():
    count = int(count_file.read_text()) + 1
else:
    count = 1 # first time it will add 1 since it is els, 
                # and efter that next time it will plus one with the if function

count_file.write_text(str(count))

now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print(f"{now}: count is {count}")