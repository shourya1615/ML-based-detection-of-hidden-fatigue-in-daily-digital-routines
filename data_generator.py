import numpy as np
import pandas as pd
import random
import time

class FatigueDataGenerator:
    def __init__(self):
        self.time_seconds = 0
        # Baselines
        self.base_wpm = 70
        self.base_errors = 2   # per minute
        self.base_pause = 0.5  # seconds
        self.base_idle = 5     # seconds per minute
        self.base_switch = 1   # switches per minute
        self.base_cpu = 20     # percentage
        self.base_apps = 3

        # State tracking
        self.fatigue_factor = 0.0 # 0.0 to 1.0 multiplier

    def generate_point(self, inject_fatigue=None):
        if inject_fatigue is not None:
            self.fatigue_factor = inject_fatigue
        else:
            # Gradually increase fatigue over time if not forced
            self.fatigue_factor += 0.01
            self.fatigue_factor = min(self.fatigue_factor, 1.0)
            
        noise = lambda x: random.uniform(-x, x)
        
        # Calculate Current values affected by fatigue
        current_wpm = self.base_wpm * (1 - 0.5 * self.fatigue_factor) + noise(5)
        current_errors = self.base_errors + (8 * self.fatigue_factor) + noise(1)
        current_pause = self.base_pause + (1.5 * self.fatigue_factor) + noise(0.2)
        
        current_idle = self.base_idle + (20 * self.fatigue_factor) + noise(2)
        current_switch = self.base_switch + (5 * self.fatigue_factor) + noise(1)
        
        current_cpu = self.base_cpu + (40 * self.fatigue_factor) + noise(10)
        current_apps = self.base_apps + int(5 * self.fatigue_factor) + int(noise(1))

        # Deviations (vs base)
        wpm_dev = self.base_wpm - current_wpm
        error_dev = max(0, current_errors - self.base_errors)
        pause_dev = max(0, current_pause - self.base_pause)
        idle_dev = max(0, current_idle - self.base_idle)
        switch_dev = max(0, current_switch - self.base_switch)

        # Ensure valid ranges
        current_wpm = max(10, current_wpm)
        current_errors = max(0, current_errors)
        current_pause = max(0.1, current_pause)
        current_idle = max(0, current_idle)
        current_switch = max(0, current_switch)
        current_cpu = np.clip(current_cpu, 0, 100)
        current_apps = max(1, current_apps)

        # Composite instability/variability approximation
        variability = np.std([wpm_dev, error_dev * 5, pause_dev * 10, idle_dev, switch_dev * 5])

        point = {
            'timestamp': int(time.time()),
            'time_rel': self.time_seconds,
            'wpm': current_wpm,
            'wpm_drop': wpm_dev,
            'errors': current_errors,
            'error_inc': error_dev,
            'pause_duration': current_pause,
            'pause_inc': pause_dev,
            'idle_time': current_idle,
            'idle_inc': idle_dev,
            'task_switches': current_switch,
            'switch_inc': switch_dev,
            'cpu_usage': current_cpu,
            'active_apps': current_apps,
            'variability': variability,
            'true_fatigue_label': 'High' if self.fatigue_factor > 0.66 else 'Medium' if self.fatigue_factor > 0.33 else 'Low'
        }

        self.time_seconds += 5
        return point

    def generate_training_data(self, samples=1000):
        data = []
        for _ in range(samples):
            f_factor = random.uniform(0, 1)
            data.append(self.generate_point(inject_fatigue=f_factor))
        return pd.DataFrame(data)

if __name__ == "__main__":
    gen = FatigueDataGenerator()
    df = gen.generate_training_data(10)
    print(df.head())
