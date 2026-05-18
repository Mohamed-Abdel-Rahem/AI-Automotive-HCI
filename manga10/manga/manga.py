import threading

import time



done = False               



def worker():

    global done                              

    count = 0

    while not done:

        time.sleep(1)

        count += 1

        print(count)



                  

t = threading.Thread(target=worker)

t.start()



                                  

time.sleep(5)



                           

done = True



                               

t.join()

print("Worker stopped.")

