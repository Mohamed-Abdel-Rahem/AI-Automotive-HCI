import threading
import time

done = False

def worker():
    global done
    count = 0
    while not done:
        time.sleep(1)
        count += 1
        print(f"Background worker: {count}")

# Start the worker thread
t = threading.Thread(target=worker, daemon=True)  # Set as a daemon thread
t.start()

# Main program continues running
for i in range(3):
    print(f"Main program doing work {i+1}")
    time.sleep(2)

done = True
print("Main program finished.")
