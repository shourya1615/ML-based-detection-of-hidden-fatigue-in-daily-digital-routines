import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

from data_generator import FatigueDataGenerator

class FatigueModel:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.features = [
            'wpm', 'wpm_drop', 'errors', 'error_inc', 
            'pause_duration', 'pause_inc', 'idle_time', 'idle_inc', 
            'task_switches', 'switch_inc', 'cpu_usage', 'active_apps', 'variability'
        ]
        self.is_trained = False

    def train(self, df):
        X = df[self.features]
        y = df['true_fatigue_label']
        self.model.fit(X, y)
        self.is_trained = True
    
    def predict(self, point_dict):
        if not self.is_trained:
            raise Exception("Model is not trained yet!")
        
        X = pd.DataFrame([point_dict], columns=self.features)
        
        # Preds
        pred_label = self.model.predict(X)[0]
        pred_proba = self.model.predict_proba(X)[0]
        
        classes = self.model.classes_
        proba_dict = dict(zip(classes, pred_proba))
        
        # Calculate a fatigue score from 0 to 100 based on probabilities
        # Logic: Low is 0-33, Medium is 33-66, High is 66-100
        score = (proba_dict.get('Low', 0) * 0.15 + 
                 proba_dict.get('Medium', 0) * 0.5 + 
                 proba_dict.get('High', 0) * 0.85) * 100
                 
        # Adjust score mildly by the predicted label bounds to guarantee consistency
        if pred_label == 'High' and score < 66:
            score = 66 + (score % 34)
        elif pred_label == 'Medium' and (score < 33 or score > 66):
            score = 33 + (score % 33)
        elif pred_label == 'Low' and score > 33:
            score = score % 33

        return pred_label, min(100.0, max(0.0, score)), proba_dict

if __name__ == "__main__":
    gen = FatigueDataGenerator()
    train_df = gen.generate_training_data(2000)
    
    fm = FatigueModel()
    fm.train(train_df)
    
    test_pt = gen.generate_point(inject_fatigue=0.9)
    label, score, probas = fm.predict(test_pt)
    print(f"Predicted Label: {label}, Score: {score:.1f}%, Probas: {probas}")
