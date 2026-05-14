import threading
import time

done = False  # Shared flag

def worker(name):
    global done
    count = 0
    while not done:
        time.sleep(1)
        count += 1
        print(f"Worker {name}: {count}")

# Create and start two threads
t1 = threading.Thread(target=worker, args=("A",))
t2 = threading.Thread(target=worker, args=("B",))

t1.start()
t2.start()

time.sleep(5)  # Let both threads run for 5 seconds

done = True  # Stop both workers
t1.join()
t2.join()

print("Workers stopped.")
