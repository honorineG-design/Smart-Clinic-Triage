import json, random, csv, os, math
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.model_selection import train_test_split

random.seed(42)
np.random.seed(42)

diseases = {
    'Common Cold': {'fever':0.3,'cough':0.9,'headache':0.5,'body_ache':0.3,'fatigue':0.4,'sore_throat':0.9,'nausea':0.1,'runny_nose':0.9,'sneezing':0.8,'chest_pain':0.0},
    'Flu': {'fever':0.9,'cough':0.8,'headache':0.8,'body_ache':0.9,'fatigue':0.9,'sore_throat':0.6,'nausea':0.3,'runny_nose':0.4,'sneezing':0.2,'chills':0.9},
    'Malaria': {'fever':0.95,'headache':0.8,'body_ache':0.7,'fatigue':0.8,'nausea':0.5,'chills':0.9,'sweating':0.8,'dizziness':0.4,'vomiting':0.3},
    'Typhoid': {'fever':0.9,'headache':0.7,'fatigue':0.8,'abdominal_pain':0.7,'nausea':0.5,'constipation':0.4,'loss_appetite':0.8,'weakness':0.7},
    'Dengue': {'fever':0.95,'headache':0.9,'body_ache':0.8,'fatigue':0.8,'nausea':0.4,'rash':0.5,'eye_pain':0.8,'bleeding':0.2,'vomiting':0.4},
    'Hypertension': {'headache':0.6,'dizziness':0.6,'chest_pain':0.3,'blurred_vision':0.4,'nausea':0.2,'fatigue':0.4,'bp_high':0.95},
    'Diabetes': {'fatigue':0.7,'frequent_urination':0.8,'excessive_thirst':0.8,'blurred_vision':0.5,'numbness':0.4,'slow_healing':0.5,'glucose_high':0.95},
    'Gastroenteritis': {'nausea':0.9,'vomiting':0.8,'diarrhea':0.9,'abdominal_pain':0.9,'fever':0.4,'dehydration':0.6,'loss_appetite':0.6},
    'Pneumonia': {'fever':0.8,'cough':0.9,'chest_pain':0.8,'fatigue':0.7,'shortness_breath':0.8,'sputum':0.7,'chills':0.7},
    'Migraine': {'headache':0.95,'nausea':0.6,'vomiting':0.3,'light_sensitivity':0.8,'sound_sensitivity':0.7,'blurred_vision':0.5,'dizziness':0.5},
    'URTI': {'cough':0.8,'sore_throat':0.8,'runny_nose':0.7,'sneezing':0.6,'fever':0.3,'fatigue':0.3,'nasal_congestion':0.7},
    'Food Poisoning': {'nausea':0.9,'vomiting':0.8,'diarrhea':0.8,'abdominal_pain':0.8,'fever':0.4,'dehydration':0.5,'weakness':0.6},
}

all_symptoms = sorted(set(s for d in diseases for s in diseases[d]))
symptom_list = all_symptoms

def simulate_patient(disease, noise=0.1):
    probs = diseases[disease]
    row = {}
    for s in symptom_list:
        p = probs.get(s, 0.02)
        p += np.random.uniform(-noise, noise)
        p = max(0, min(1, p))
        row[s] = 1 if random.random() < p else 0

    row['temperature'] = round(np.random.normal(36.5, 0.4), 1)
    if disease in ['Malaria','Dengue','Typhoid','Flu','Pneumonia']:
        row['temperature'] = round(np.random.normal(39.0, 0.8), 1)

    bp_vals = ['Low','Normal','High']
    bp_probs = [0.1, 0.8, 0.1]
    if disease == 'Hypertension': bp_probs = [0.0, 0.1, 0.9]
    row['blood_pressure'] = np.random.choice(bp_vals, p=bp_probs)

    glu_probs = [0.1, 0.8, 0.1]
    if disease == 'Diabetes': glu_probs = [0.0, 0.2, 0.8]
    row['glucose'] = np.random.choice(['Low','Normal','High'], p=glu_probs)

    row['heart_rate'] = int(np.random.normal(78, 12))
    row['age'] = random.randint(5, 85)
    row['gender'] = random.choice(['Male','Female'])
    row['duration_days'] = random.randint(1, 14)
    row['disease'] = disease
    return row

def encode(row):
    f = {}
    for s in symptom_list: f[f'symp_{s}'] = row.get(s, 0)
    f['temperature'] = row['temperature']
    f['heart_rate'] = row['heart_rate']
    f['age'] = row['age']
    f['duration_days'] = row['duration_days']
    f['gender_Male'] = 1 if row['gender'] == 'Male' else 0
    f['bp_Normal'] = 1 if row['blood_pressure'] == 'Normal' else 0
    f['bp_High'] = 1 if row['blood_pressure'] == 'High' else 0
    f['bp_Low'] = 1 if row['blood_pressure'] == 'Low' else 0
    f['glu_Normal'] = 1 if row['glucose'] == 'Normal' else 0
    f['glu_High'] = 1 if row['glucose'] == 'High' else 0
    f['glu_Low'] = 1 if row['glucose'] == 'Low' else 0
    return f

def feature_names():
    n = [f'symp_{s}' for s in symptom_list] + ['temperature','heart_rate','age','duration_days','gender_Male','bp_Normal','bp_High','bp_Low','glu_Normal','glu_High','glu_Low']
    return n

disease_list = sorted(diseases.keys())

def train_and_export():
    data = []
    for disease in disease_list:
        for _ in range(200):
            data.append(simulate_patient(disease, 0.12))

    os.makedirs('data', exist_ok=True)
    with open('data/symptom_dataset.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)

    features = feature_names()
    X, y = [], []
    for row in data:
        enc = encode(row)
        X.append([enc[f] for f in features])
        y.append(row['disease'])

    X = np.array(X)
    label_map = {d: i for i, d in enumerate(disease_list)}
    y_num = np.array([label_map[d] for d in y])
    y_labels = disease_list

    X_train, X_test, y_train, y_test = train_test_split(X, y_num, test_size=0.2, random_state=42, stratify=y_num)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    rf = RandomForestClassifier(n_estimators=200, max_depth=20, random_state=42, n_jobs=-1)
    rf.fit(X_train_s, y_train)
    yp = rf.predict(X_test_s)
    acc = accuracy_score(y_test, yp)
    f1 = f1_score(y_test, yp, average='weighted')
    print(f"Random Forest: Acc={acc:.4f}, F1={f1:.4f}")

    # Also extract feature importance per class for decision explanation
    class_feature_importance = {}
    for i, disease in enumerate(disease_list):
        # Get top symptoms for each disease
        imps = [(features[j], rf.feature_importances_[j]) for j in range(len(features))]
        imps.sort(key=lambda x: -x[1])
        top_symptoms = [s for s, v in imps[:8] if v > 0.01]
        class_feature_importance[disease] = top_symptoms

    # Use simpler model for client-side: pick top important features
    importances = rf.feature_importances_
    top_indices = sorted(range(len(importances)), key=lambda i: importances[i], reverse=True)[:60]

    # Train smaller model on top features only
    X_train_top = X_train_s[:, top_indices]
    X_test_top = X_test_s[:, top_indices]
    rf_small = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
    rf_small.fit(X_train_top, y_train)
    yp_small = rf_small.predict(X_test_top)
    acc_small = accuracy_score(y_test, yp_small)
    print(f"Small RF (top 60 features): Acc={acc_small:.4f}")

    export = {
        'features': [features[i] for i in top_indices],
        'disease_list': disease_list,
        'tree_estimators': [],
        'scaler_mean': [scaler.mean_[i] for i in top_indices],
        'scaler_std': [scaler.scale_[i] for i in top_indices],
        'class_feature_importance': class_feature_importance,
        'top_feature_indices': top_indices
    }

    # Export mean feature patterns for each class
    export['class_probas'] = {}
    for disease in disease_list:
        rows = [encode(r) for r in data if r['disease'] == disease]
        means = []
        for fi in top_indices:
            feat_name = features[fi]
            vals = [r[feat_name] for r in rows]
            means.append(sum(vals)/len(vals))
        export['class_probas'][disease] = means

    with open('js/model_data.js', 'w', encoding='utf-8') as f:
        f.write('const MODEL_DATA = ')
        json.dump(export, f)
        f.write(';\n')

    print(f"\nExported {len(top_indices)} features for {len(disease_list)} diseases")
    print(f"Diseases: {', '.join(disease_list)}")

if __name__ == '__main__':
    train_and_export()
