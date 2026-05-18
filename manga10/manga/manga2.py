import threading

import time



done = False               



def worker(name):

    global done

    count = 0

    while not done:

        time.sleep(1)

        count += 1

        print(f"Worker {name}: {count}")



                              

t1 = threading.Thread(target=worker, args=("A",))

t2 = threading.Thread(target=worker, args=("B",))



t1.start()

t2.start()



time.sleep(5)                                      



done = True                     

t1.join()

t2.join()



print("Workers stopped.")

