









import threading

import time

from modules.state_manager import state

from utils.constants import (

    MODE_IDLE, MODE_ACTIVE, GESTURE_NONE, GESTURE_LEFT,

    GENDER_UNKNOWN, GENDER_MALE, EMOTION_UNKNOWN, VIEW_FRONT

)





def test_all_fields_exist():



    print("Testing: All required fields exist with correct defaults...")

    

                        

    assert hasattr(state, 'running')

    assert state.running == True

    assert hasattr(state, 'mode')

    assert state.mode == MODE_IDLE

    

                   

    assert hasattr(state, 'latest_frame')

    assert state.latest_frame is None

    assert hasattr(state, 'frame_count')

    assert state.frame_count == 0

    assert hasattr(state, 'fps')

    assert state.fps == 0.0

    

                    

    assert hasattr(state, 'last_gesture')

    assert state.last_gesture == GESTURE_NONE

    assert hasattr(state, 'gesture_confidence')

    assert state.gesture_confidence == 0.0

    assert hasattr(state, 'gesture_time')

    assert state.gesture_time == 0.0

    assert hasattr(state, 'pose_detected')

    assert state.pose_detected == False

    assert hasattr(state, 'hold_active')

    assert state.hold_active == False

    

                    

    assert hasattr(state, 'gender')

    assert state.gender == GENDER_UNKNOWN

    assert hasattr(state, 'emotion')

    assert state.emotion == EMOTION_UNKNOWN

    assert hasattr(state, 'face_detected')

    assert state.face_detected == False

    assert hasattr(state, 'user_distance')

    assert state.user_distance == "unknown"

    assert hasattr(state, 'attention')

    assert state.attention == False

    

                       

    assert hasattr(state, 'current_view')

    assert state.current_view == VIEW_FRONT

    assert hasattr(state, 'photo_index')

    assert state.photo_index == 0

    assert hasattr(state, 'playing_ad')

    assert state.playing_ad == False

    

                          

    assert hasattr(state, 'menu_open')

    assert state.menu_open == False

    assert hasattr(state, 'menu_selected')

    assert state.menu_selected == 0

    assert hasattr(state, 'menu_anim_angle')

    assert state.menu_anim_angle == 0.0

    

                   

    assert hasattr(state, 'socket_connected')

    assert state.socket_connected == False

    assert hasattr(state, 'last_socket_msg')

    assert state.last_socket_msg == ""

    

                  

    assert hasattr(state, 'thread_status')

    assert isinstance(state.thread_status, dict)

    assert len(state.thread_status) == 0

    

    print("✓ All fields exist with correct defaults")





def test_thread_safe_methods():



    print("\nTesting: Thread-safe methods (get, set, update, snapshot)...")

    

                

    running = state.get('running')

    assert running == True

    

                

    state.set('mode', MODE_ACTIVE)

    assert state.get('mode') == MODE_ACTIVE

    

                                        

    state.update(

        last_gesture=GESTURE_LEFT,

        gesture_confidence=0.85,

        pose_detected=True

    )

    assert state.get('last_gesture') == GESTURE_LEFT

    assert state.get('gesture_confidence') == 0.85

    assert state.get('pose_detected') == True

    

                     

    snap = state.snapshot()

    assert isinstance(snap, dict)

    assert 'running' in snap

    assert 'mode' in snap

    assert '_lock' not in snap                                            

    

    print("✓ All thread-safe methods work correctly")





def test_direct_attribute_access():



    print("\nTesting: Direct attribute access alongside typed methods...")

    

                  

    state.gender = GENDER_MALE

                     

    assert state.get('gender') == GENDER_MALE

    

                      

    state.set('emotion', 'happy')

                 

    assert state.emotion == 'happy'

    

    print("✓ Direct attribute access works alongside typed methods")





def test_concurrent_access():



    print("\nTesting: Concurrent access from multiple threads...")

    

    results = []

    errors = []

    

    def writer_thread(value):

        try:

            for i in range(100):

                state.set('frame_count', value * 1000 + i)

                time.sleep(0.0001)

        except Exception as e:

            errors.append(e)

    

    def reader_thread():

        try:

            for i in range(100):

                count = state.get('frame_count')

                results.append(count)

                time.sleep(0.0001)

        except Exception as e:

            errors.append(e)

    

                       

    state.set('frame_count', 0)

    

                            

    threads = []

    threads.append(threading.Thread(target=writer_thread, args=(1,)))

    threads.append(threading.Thread(target=writer_thread, args=(2,)))

    threads.append(threading.Thread(target=reader_thread))

    threads.append(threading.Thread(target=reader_thread))

    

    for t in threads:

        t.start()

    

    for t in threads:

        t.join()

    

                               

    assert len(errors) == 0, f"Errors occurred during concurrent access: {errors}"

    

                                                 

    assert len(results) > 0

    for val in results:

        assert isinstance(val, int)

    

    print("✓ Concurrent access is thread-safe")





def test_running_flag_visibility():



    print("\nTesting: running flag visibility across threads...")

    

                        

    state.set('running', True)

    

    poll_results = []

    

    def polling_thread():



        while state.get('running'):

            time.sleep(0.01)

        poll_results.append('stopped')

    

                          

    t = threading.Thread(target=polling_thread)

    t.start()

    

                                   

    time.sleep(0.05)

    

                          

    state.set('running', False)

    

                                        

    t.join(timeout=1.0)

    

                           

    assert not t.is_alive(), "Thread did not stop when running was set to False"

    assert len(poll_results) == 1

    assert poll_results[0] == 'stopped'

    

    print("✓ running flag is visible to all polling threads")





def main():



    print("=" * 70)

    print("AppState Implementation Verification")

    print("=" * 70)

    

    try:

        test_all_fields_exist()

        test_thread_safe_methods()

        test_direct_attribute_access()

        test_concurrent_access()

        test_running_flag_visibility()

        

        print("\n" + "=" * 70)

        print("✓ ALL TESTS PASSED - AppState implementation is correct!")

        print("=" * 70)

        return True

        

    except AssertionError as e:

        print(f"\n✗ TEST FAILED: {e}")

        return False

    except Exception as e:

        print(f"\n✗ UNEXPECTED ERROR: {e}")

        import traceback

        traceback.print_exc()

        return False





if __name__ == "__main__":

    success = main()

    exit(0 if success else 1)

