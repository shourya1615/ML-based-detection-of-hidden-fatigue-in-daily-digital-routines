import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def set_slide_background(slide, color_rgb=(255, 255, 255)):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(*color_rgb)

def add_title_slide(prs, title_text, subtitle_text):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = title_text
    subtitle.text = subtitle_text
    return slide

def add_bullet_slide(prs, title_text, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title_text
    tf = slide.placeholders[1].text_frame
    tf.text = bullets[0] if bullets else ""
    for bullet in bullets[1:]:
        p = tf.add_paragraph()
        p.text = bullet
        p.level = 0
    return slide

def create_review_0():
    prs = Presentation()
    add_title_slide(prs, "NeuroSync: Zeroth Review", "Project Idea & Initiation\nFinal Year Prototype")
    
    add_bullet_slide(prs, "1. Project Overview", [
        "Project Name: NeuroSync",
        "Domain: Machine Learning & Human-Computer Interaction",
        "Core Goal: Non-intrusive fatigue detection",
        "Platform: Desktop Application (Python-based)"
    ])
    
    add_bullet_slide(prs, "2. Problem Statement", [
        "Long working hours lead to unseen cognitive fatigue.",
        "Manual tracking is biased and often ignored.",
        "Existing solutions use cameras (privacy concern) or wearables (expensive).",
        "Need: A silent, privacy-focused software solution."
    ])
    
    add_bullet_slide(prs, "3. Proposed Solution", [
        "Monitor keyboard and mouse behavior in the background.",
        "Use Machine Learning to detect patterns of tiredness.",
        "Provide a real-time dashboard for user feedback.",
        "No cameras or microphones used—100% privacy."
    ])
    
    add_bullet_slide(prs, "4. Literature Survey", [
        "Studied Keystroke Dynamics for authentication.",
        "Analyzed existing fatigue detection via eye-tracking.",
        "Research shows typing speed and error rates correlate with exhaustion.",
        "Gap: Lack of integrated behavioral-only detection tools."
    ])
    
    add_bullet_slide(prs, "5. Tech Stack (Prototype)", [
        "Language: Python 3.x",
        "Backend: FastAPI (for high-speed data handling)",
        "Tracking: pynput (for mouse/keyboard events)",
        "ML: Scikit-Learn (Random Forest Classifier)",
        "Frontend: HTML5, CSS, JS (Glassmorphism UI)"
    ])
    
    add_bullet_slide(prs, "6. Methodology (Plan)", [
        "Step 1: Background data collection agent",
        "Step 2: Feature extraction (19 behavioral metrics)",
        "Step 3: ML Model Training (Random Forest)",
        "Step 4: Real-time UI Dashboard"
    ])
    
    add_bullet_slide(prs, "7. System Block Diagram", [
        "[User Interaction] -> [Data Collector]",
        "[Data Collector] -> [Feature Extractor]",
        "[Feature Extractor] -> [ML Model]",
        "[ML Model] -> [Frontend Dashboard]"
    ])
    
    add_bullet_slide(prs, "8. Expected Outcomes", [
        "A working prototype that runs in the background.",
        "A 0-100% fatigue score visualization.",
        "Privacy-preserving behavioral tracking.",
        "Foundation for future mental health tools."
    ])
    
    prs.save('Review_0_Initiation.pptx')

def create_review_1():
    prs = Presentation()
    add_title_slide(prs, "NeuroSync: First Review", "Design & Implementation Progress\nFinal Year Prototype")
    
    add_bullet_slide(prs, "1. Progress Summary", [
        "Completed background data collection agent.",
        "Defined 19 unique behavioral features.",
        "Developed frontend dashboard with Chart.js.",
        "Integrated FastAPI server for real-time updates."
    ])
    
    add_bullet_slide(prs, "2. Data Collection (pynput)", [
        "Capturing key press/release events.",
        "Capturing mouse coordinates and clicks.",
        "Measuring idle periods and session duration.",
        "Data is stored locally in CSV format."
    ])
    
    add_bullet_slide(prs, "3. Feature Extraction Logic", [
        "Keystroke: Typing speed, Dwell time, Backspace rate.",
        "Mouse: Velocity, Scroll frequency, Smoothness.",
        "Session: Active ratio, Pause counts, Time of day.",
        "Total 19 features processed per snapshot."
    ])
    
    add_bullet_slide(prs, "4. ML Model: Random Forest", [
        "Chosen for robustness and handling non-linear data.",
        "Current Model: 200 Decision Trees.",
        "Classification: Normal, Mild, High Fatigue.",
        "Saves as .pkl file for fast inference."
    ])
    
    add_bullet_slide(prs, "5. Database & Logging", [
        "Local CSV-based data storage for training data.",
        "WebSocket-based communication for UI updates.",
        "Feature logging for explainability ('Why this score?')."
    ])
    
    add_bullet_slide(prs, "6. UI/UX Design", [
        "Modern glassmorphism aesthetics.",
        "Responsive Gauge for fatigue percentage.",
        "Real-time graphs for typing and mouse speed.",
        "Clean, distraction-free monitoring."
    ])
    
    add_bullet_slide(prs, "7. Implementation Challenges", [
        "Challenge: Distinguishing 'Thinking' from 'Exhaustion'.",
        "Solution: Using Idle Ratios and Movement Smoothness.",
        "Challenge: Low sample size for early training.",
        "Solution: Using Synthetic Data Generation."
    ])
    
    add_bullet_slide(prs, "8. Plan for Final Review", [
        "Refine ML model accuracy with more user data.",
        "Finalize automated alerting system.",
        "Optimize background performance (Low CPU usage).",
        "Complete final project documentation."
    ])
    
    prs.save('Review_1_Implementation.pptx')

def create_review_2():
    prs = Presentation()
    add_title_slide(prs, "NeuroSync: Second Review", "Final Prototype & Testing Results\nFinal Year Project")
    
    add_bullet_slide(prs, "1. Final System Overview", [
        "Complete End-to-End Fatigue Detection System.",
        "Successfully integrated Python Backend + Web Frontend.",
        "Achieved real-time non-intrusive monitoring.",
        "Fully functional 'Manual' and 'Auto' modes."
    ])
    
    add_bullet_slide(prs, "2. Key Features Implemented", [
        "Real-time Fatigue Gauge (0-100%).",
        "Live Keystroke & Mouse Velocity Analytics.",
        "XAI: Automated explanations for fatigue alerts.",
        "Historical data viewer and CSV downloader."
    ])
    
    add_bullet_slide(prs, "3. ML Testing Results", [
        "Model: Random Forest Classifier.",
        "Accuracy: Demonstrated stable prediction across sessions.",
        "Success in detecting 'Mild' fatigue before user notice.",
        "Cross-validation proves model reliability."
    ])
    
    add_bullet_slide(prs, "4. Explainable AI (XAI)", [
        "System highlights top features causing fatigue.",
        "Example: 'High backspace rate' or 'Low typing speed'.",
        "Gives actionable advice (e.g., 'Take a break')."
    ])
    
    add_bullet_slide(prs, "5. Performance Metrics", [
        "Backend latency: < 50ms per update.",
        "CPU Load: Minimal background footprint (< 1%).",
        "RAM Usage: Efficient memory management."
    ])
    
    add_bullet_slide(prs, "6. Comparative Analysis", [
        "Traditional: Requires camera/expensive sensors.",
        "NeuroSync: Uses existing hardware (Keyboard/Mouse).",
        "Result: High accessibility with low implementation cost."
    ])
    
    add_bullet_slide(prs, "7. Conclusion", [
        "Successfully proved that computer behavior indicates fatigue.",
        "Met all project objectives (Passive, Private, Accurate).",
        "Practical prototype ready for real-world usage."
    ])
    
    add_bullet_slide(prs, "8. Future Scope", [
        "Integration with corporate wellness apps.",
        "Mobile companion app for multi-device sync.",
        "Personalized AI that learns individual user baselines.",
        "Browser extension version."
    ])
    
    prs.save('Review_2_Final.pptx')

if __name__ == '__main__':
    create_review_0()
    create_review_1()
    create_review_2()
    print("Generated 3 Review PPTs successfully.")
