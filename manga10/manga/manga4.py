import threading

import time



done = False



def worker():

    global done

    count = 0

    while not done:

        time.sleep(2)

        count += 1

        print(f"Worker: {count}")



                         

t = threading.Thread(target=worker)

t.start()



input("Press Enter to stop the worker...\n")                       

done = True



t.join()

print("Worker stopped.")



