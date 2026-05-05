import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()
    
    # Custom styling parameters
    TITLE_SLIDE_LAYOUT = 0
    BULLET_SLIDE_LAYOUT = 1
    BLANK_SLIDE_LAYOUT = 6

    # ==========================================
    # Slide 1: Title Slide
    # ==========================================
    slide_layout = prs.slide_layouts[TITLE_SLIDE_LAYOUT]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "ML-Based Detection of Hidden Fatigue Signals\nin Daily Digital Routines"
    subtitle.text = "A real-time behavioral monitoring system\n\nDeveloped for Modern Digital Users"
    
    # ==========================================
    # Slide 2: Problem Statement
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    title = slide.shapes.title
    body = slide.placeholders[1]
    
    title.text = "Problem Statement"
    tf = body.text_frame
    tf.text = "Prolonged System Usage Causes Cognitive Fatigue"
    
    p = tf.add_paragraph()
    p.text = "Fatigue is often hidden and unreported."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Leads to reduced productivity, frequent errors, and overall health decline."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Objective: Automatically detect unseen fatigue using behavioral data and provide timely interventions."
    p.level = 0
    
    # ==========================================
    # Slide 3: Core Idea
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    title.text = "Core Idea"
    slide.shapes.title.text = "Core Idea"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "Passive Continuous Monitoring"
    p = tf.add_paragraph()
    p.text = "Capture user interaction patterns (typing, system usage) silently in the background."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Process telemetry data using Machine Learning (Random Forest Classifier)."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Estimate cognitive fatigue continuously and classify into levels: Low, Medium, High."
    p.level = 1

    # ==========================================
    # Slide 4: Input Signals (Image Slide - Typing Analysis)
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BLANK_SLIDE_LAYOUT])
    txbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    txbox.text_frame.text = "Input Signals & Data Sources"
    txbox.text_frame.paragraphs[0].font.size = Pt(36)
    txbox.text_frame.paragraphs[0].font.bold = True
    
    # Text block
    txbox2 = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4.5), Inches(5))
    tf2 = txbox2.text_frame
    tf2.text = "Typing Behavior:\n• Speed (WPM)\n• Error Rate\n• Pause Durations\n\nInteraction Patterns:\n• Idle Time\n• Task Switching Frequency"
    
    img_path = "/Users/vss/.gemini/antigravity/brain/1df68979-3bb8-4601-aff2-673c0af309bf/typing_analysis.png"
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(5.2), Inches(2.0), width=Inches(4.5))

    # ==========================================
    # Slide 5: System Metrics (Image Slide - System Monitoring)
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BLANK_SLIDE_LAYOUT])
    txbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    txbox.text_frame.text = "System Environment Metrics"
    txbox.text_frame.paragraphs[0].font.size = Pt(36)
    txbox.text_frame.paragraphs[0].font.bold = True
    
    txbox2 = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4.5), Inches(5))
    tf2 = txbox2.text_frame
    tf2.text = "Tracking Cognitive Load through OS Stats:\n\n• CPU Usage Over Time\n• Number of Active Applications\n• Context Switching Burden"
    
    img_path = "/Users/vss/.gemini/antigravity/brain/1df68979-3bb8-4601-aff2-673c0af309bf/system_monitoring.png"
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(5.2), Inches(2.0), width=Inches(4.5))
        
    # ==========================================
    # Slide 6: Feature Engineering
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    slide.shapes.title.text = "Feature Engineering"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "Transforming Raw Signals to Indicators"
    
    p = tf.add_paragraph()
    p.text = "Deviation Features: Drops in speed, increase in errors/pauses"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Derived Metrics: Variability and trend analysis for precise prediction"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Composite Instability Score"
    p.level = 1

    # ==========================================
    # Slide 7: ML Architecture (Image Slide - ML Workflow)
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BLANK_SLIDE_LAYOUT])
    txbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    txbox.text_frame.text = "Machine Learning Architecture"
    txbox.text_frame.paragraphs[0].font.size = Pt(36)
    txbox.text_frame.paragraphs[0].font.bold = True
    
    img_path = "/Users/vss/.gemini/antigravity/brain/1df68979-3bb8-4601-aff2-673c0af309bf/ml_workflow.png"
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(1.5), Inches(2.0), width=Inches(7.0))
        
    txbox2 = slide.shapes.add_textbox(Inches(0.5), Inches(6.0), Inches(9), Inches(1))
    txbox2.text_frame.text = "User Interaction → Data Processing → Feature Extraction → Random Forest Model → Prediction"

    # ==========================================
    # Slide 8: Random Forest Classifer
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    slide.shapes.title.text = "Model Specifications"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "Algorithm: Random Forest Classifier"
    p = tf.add_paragraph()
    p.text = "Why? Robust against noise, handles non-linear behavioral relationships well."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Output Classes: Low, Medium, High Fatigue"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Additional Output: Fatigue Percentage (0–100%) based on class probabilities"
    p.level = 1

    # ==========================================
    # Slide 9: The Interactive Dashboard (Image Slide - Dashboard Mockup)
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BLANK_SLIDE_LAYOUT])
    txbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    txbox.text_frame.text = "Real-Time Monitoring Dashboard"
    txbox.text_frame.paragraphs[0].font.size = Pt(36)
    txbox.text_frame.paragraphs[0].font.bold = True
    
    img_path = "/Users/vss/.gemini/antigravity/brain/1df68979-3bb8-4601-aff2-673c0af309bf/dashboard_mockup.png"
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(1.5), Inches(2.0), width=Inches(7.0))
        
    txbox2 = slide.shapes.add_textbox(Inches(0.5), Inches(6.0), Inches(9), Inches(1))
    txbox2.text_frame.text = "Live Streamlit application displaying Trend Analysis, Error Logs, and CPU Tracking"

    # ==========================================
    # Slide 10: Smart Alerts & Interventions
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    slide.shapes.title.text = "Proactive Feedback System"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "Threshold-based Alerting"
    
    p = tf.add_paragraph()
    p.text = "Low Fatigue (0-33%): 'Stable State - Optimal flow'"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Medium Fatigue (34-66%): 'Elevated Fatigue - Slow down or hydrate'"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "High Fatigue (67-100%): 'Critical Fatigue - Take a break immediately'"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Visual dashboard triggers and notifications designed to intervene before burnout."
    p.level = 0

    # ==========================================
    # Slide 11: Future Scope & Enhancements
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    slide.shapes.title.text = "Future Scope"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "Integrating Multimodal Sensors"
    
    p = tf.add_paragraph()
    p.text = "Webcam integration (Eye tracking, blink rate)"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Wearable device data (Heart rate, stress via smartwatches)"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Personalized Baselines"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Continuous learning per individual user for dynamic thresholding"
    p.level = 2

    # ==========================================
    # Slide 12: Conclusion & Summary
    # ==========================================
    slide = prs.slides.add_slide(prs.slide_layouts[BULLET_SLIDE_LAYOUT])
    slide.shapes.title.text = "Conclusion"
    tf = slide.placeholders[1].text_frame
    
    tf.text = "A modern solution to a modern problem."
    
    p = tf.add_paragraph()
    p.text = "Innovation: Detects hidden fatigue automatically without manual user input."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Focuses on behavior over physiological metrics for privacy and ease of use."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Applications: Productivity tools, e-learning platforms, and corporate wellness programs."
    p.level = 1
    
    prs.save('fatigue_detection_presentation.pptx')
    print("Presentation generated successfully: fatigue_detection_presentation.pptx")

if __name__ == '__main__':
    create_presentation()
