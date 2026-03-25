# cooldown_buffer.py

import time

recently_seen = {}  # plate_number: last_seen_time
COOLDOWN_SECONDS = 10

def is_plate_allowed(plate_number):
    current_time = time.time()
    last_seen = recently_seen.get(plate_number, 0)
    if current_time - last_seen >= COOLDOWN_SECONDS:
        recently_seen[plate_number] = current_time
        return True
    return False
