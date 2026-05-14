import threading
import time

done = False  # Shared flag

def worker():
    global done  # To modify 'done' if needed
    count = 0
    while not done:
        time.sleep(1)
        count += 1
        print(count)

# Start the thread
t = threading.Thread(target=worker)
t.start()

# Let the thread run for 5 seconds
time.sleep(5)

# Signal the worker to stop
done = True

# Wait for the thread to finish
t.join()
print("Worker stopped.")
