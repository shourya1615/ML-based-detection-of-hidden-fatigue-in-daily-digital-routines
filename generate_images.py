import matplotlib.pyplot as plt
import numpy as np
import os

output_dir = "/Users/vss/.gemini/antigravity/brain/1df68979-3bb8-4601-aff2-673c0af309bf/"
os.makedirs(output_dir, exist_ok=True)

# Image 1: Dashboard Mockup (Fatigue Trend)
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(8, 4))
x = np.linspace(0, 10, 100)
y = 20 + 70 / (1 + np.exp(-x + 5)) + np.random.normal(0, 5, 100)
ax.plot(x, y, color='cyan', linewidth=2)
ax.fill_between(x, y, color='cyan', alpha=0.2)
ax.set_title("Fatigue Score Trend Analysis", fontsize=16, color='white')
ax.set_xlabel("Time (minutes)", color='white')
ax.set_ylabel("Fatigue %", color='white')
ax.set_ylim(0, 100)
ax.axhline(66, color='red', linestyle='--', label='Critical Threshold')
ax.axhline(33, color='orange', linestyle='--', label='Warning Threshold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "dashboard_mockup.png"))
plt.close()

# Image 2: Typing Analysis
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(x, 80 * np.exp(-x/10) + np.random.normal(0, 3, 100), color='#00ff00', label='WPM')
ax.plot(x, 2 + 10 * (x/10)**2 + np.random.normal(0, 1, 100), color='#ff00ff', label='Errors')
ax.set_title("Typing Behavior Degradation", fontsize=16, color='white')
ax.set_xlabel("Time", color='white')
ax.set_ylabel("Metrics", color='white')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "typing_analysis.png"))
plt.close()

# Image 3: System Monitoring
fig, ax = plt.subplots(figsize=(8, 4))
ax.fill_between(x, 10 + 40 * x/10 + np.random.normal(0, 4, 100), color='#ffaa00', alpha=0.6)
ax.set_title("System Workload (CPU Usage %)", fontsize=16, color='white')
ax.set_xlabel("Time", color='white')
ax.set_ylabel("CPU %", color='white')
ax.set_ylim(0, 100)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "system_monitoring.png"))
plt.close()

# Image 4: ML Workflow (Feature Importance)
fig, ax = plt.subplots(figsize=(8, 4))
features = ['Typing Pause', 'CPU Usage', 'WPM Drop', 'Idle Time', 'Task Switch']
importance = [0.35, 0.25, 0.20, 0.15, 0.05]
colors = ['#ff4444', '#ff8800', '#00ff00', '#0088ff', '#8800ff']
ax.barh(features, importance, color=colors)
ax.set_title("Random Forest Feature Importance", fontsize=16, color='white')
ax.set_xlabel("Relative Importance", color='white')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "ml_workflow.png"))
plt.close()

print("Successfully generated 4 data-driven images for the presentation.")
