const TRIAGE = {
  allSymptoms: ['fever','cough','headache','body_ache','fatigue','sore_throat','nausea','runny_nose','sneezing','chills','sweating','dizziness','vomiting','abdominal_pain','constipation','loss_appetite','weakness','rash','eye_pain','bleeding','chest_pain','blurred_vision','frequent_urination','excessive_thirst','numbness','slow_healing','diarrhea','dehydration','shortness_breath','sputum','light_sensitivity','sound_sensitivity','nasal_congestion'],

  encode(form) {
    const f = {}; MODEL_DATA.features.forEach(feat => { f[feat] = 0; });
    this.allSymptoms.forEach(s => { f[`symp_${s}`] = parseInt(form[`symp_${s}`]) || 0; });
    f['temperature'] = parseFloat(form.temperature) || 36.5;
    f['heart_rate'] = parseInt(form.heart_rate) || 78;
    f['age'] = parseInt(form.age) || 30;
    f['duration_days'] = parseInt(form.duration_days) || 1;
    f['gender_Male'] = form.gender === 'Male' ? 1 : 0;
    f['bp_Normal'] = form.blood_pressure === 'Normal' ? 1 : 0;
    f['bp_High'] = form.blood_pressure === 'High' ? 1 : 0;
    f['bp_Low'] = form.blood_pressure === 'Low' ? 1 : 0;
    f['glu_Normal'] = form.glucose === 'Normal' ? 1 : 0;
    f['glu_High'] = form.glucose === 'High' ? 1 : 0;
    f['glu_Low'] = form.glucose === 'Low' ? 1 : 0;
    return f;
  },

  diagnose(form) {
    const enc = this.encode(form);
    const features = MODEL_DATA.features;
    const mean = MODEL_DATA.scaler_mean, std = MODEL_DATA.scaler_std;
    const diseases = MODEL_DATA.disease_list;
    const classProbas = MODEL_DATA.class_probas;

    const vec = features.map((feat, i) => std[i] > 0 ? (enc[feat] - mean[i]) / std[i] : 0);

    const scores = {};
    diseases.forEach(disease => {
      const proto = classProbas[disease];
      let sim = 0;
      let normA = 0, normB = 0;
      for (let i = 0; i < vec.length; i++) {
        sim += vec[i] * proto[i];
        normA += vec[i] * vec[i];
        normB += proto[i] * proto[i];
      }
      const denom = Math.sqrt(normA) * Math.sqrt(normB);
      const cosSim = denom > 0 ? sim / denom : 0;
      const rawSim = Math.max(0, (cosSim + 1) / 2);
      scores[disease] = Math.round(rawSim * 10000) / 100;
    });

    const sorted = Object.entries(scores).sort((a, b) => b[1] - a[1]);
    const top = sorted[0];
    const topDisease = top[0];
    const topScore = top[1];
    const runnerUp = sorted.length > 1 ? sorted[1] : null;

    const activeSymptoms = this.allSymptoms.filter(s => parseInt(form[`symp_${s}`]) === 1);
    const diseaseSymptoms = MODEL_DATA.class_feature_importance[topDisease] || [];
    const matchedSymptoms = diseaseSymptoms.filter(s => activeSymptoms.includes(s.replace('symp_','')));

    let urgency = 'Low';
    let urgencyColor = '#3fb950';
    if (topDisease === 'Pneumonia' || topDisease === 'Hypertension' || (topDisease === 'Dengue' && activeSymptoms.includes('bleeding'))) {
      urgency = 'High'; urgencyColor = '#f85149';
    } else if (topDisease === 'Malaria' || topDisease === 'Typhoid' || topScore < 50) {
      urgency = 'Medium'; urgencyColor = '#d29922';
    }

    return {
      primaryDiagnosis: topDisease,
      confidence: topScore,
      runnerUp: runnerUp ? { disease: runnerUp[0], confidence: runnerUp[1] } : null,
      allScores: sorted.slice(0, 5),
      matchingSymptoms: matchedSymptoms,
      activeSymptomCount: activeSymptoms.length,
      urgency: urgency,
      urgencyColor: urgencyColor,
      temperature: form.temperature,
      heartRate: form.heart_rate
    };
  }
};
