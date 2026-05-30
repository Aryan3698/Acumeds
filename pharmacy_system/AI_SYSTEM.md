# AI Recommendation System Documentation

## Overview

The AcuMeds AI Recommendation System is a rule-based medicine recommendation engine that suggests appropriate medications based on user-entered symptoms. It implements a keyword-matching algorithm with confidence scoring.

## How It Works

### Architecture

```
User Input (Symptoms)
        ↓
    Preprocessing (lowercase, trim)
        ↓
    Keyword Matching (against symptom map)
        ↓
    Medicine Retrieval (from symptom map)
        ↓
    Ranking (by relevance score)
        ↓
    Confidence Calculation
        ↓
    Results with Recommendations
```

## Algorithm Details

### 1. Symptom-Medicine Mapping

The system maintains a dictionary mapping symptom keywords to medicines:

```python
SYMPTOM_MEDICINE_MAP = {
    'cold': [
        {'name': 'Cough Syrup', 'reason': 'Helps suppress cough'},
        {'name': 'Decongestant', 'reason': 'Relieves nasal congestion'},
        {'name': 'Vitamin C', 'reason': 'Boosts immune system'}
    ],
    'fever': [
        {'name': 'Paracetamol', 'reason': 'Fever reducer'},
        {'name': 'Ibuprofen', 'reason': 'Anti-inflammatory fever reducer'}
    ]
}
```

### 2. Keyword Extraction

When a user enters symptoms, the system:
- Converts input to lowercase
- Checks if any symptom keyword appears in the input
- Records matched symptoms

Example:
- Input: "I have a bad cold and high fever"
- Matched keywords: ['cold', 'fever']

### 3. Medicine Recommendation

For each matched symptom, the system:
- Retrieves associated medicines
- Avoids duplicates (tracks by medicine name)
- Counts how many symptoms match each medicine
- Stores reasons for each recommendation

### 4. Ranking

Medicines are ranked by:
- **Match Count**: How many symptoms match this medicine (higher = more relevant)
- **Primary Symptom**: Medicines for more prevalent symptoms ranked higher

### 5. Confidence Scoring

Confidence = (Number of Matched Symptoms / Total Available Symptom Keywords) × 100

- Higher confidence = Better symptom coverage
- Range: 0% to 100%

## Recognizable Symptoms

### Cold & Flu
- `cold` → Cough Syrup, Decongestant, Vitamin C
- `cough` → Cough Syrup, Paracetamol
- `fever` → Paracetamol, Ibuprofen, Aspirin
- `congestion` → Decongestant
- `flu` → Cough Syrup, Vitamin C

### Pain-Related
- `headache` → Aspirin, Paracetamol, Ibuprofen
- `migraine` → Ibuprofen, Aspirin
- `muscle pain` → Ibuprofen, Paracetamol
- `body pain` → Aspirin, Ibuprofen
- `back pain` → Ibuprofen, Paracetamol

### Stomach Issues
- `heartburn` → Omeprazole, Ranitidine
- `acid reflux` → Omeprazole, Ranitidine
- `indigestion` → Omeprazole, Ranitidine
- `stomach pain` → Paracetamol, Omeprazole

### Allergies
- `allergy` → Cetirizine, Loratadine
- `itching` → Cetirizine, Loratadine
- `rash` → Cetirizine
- `hay fever` → Loratadine, Cetirizine

### Vitamins & Supplements
- `weakness` → Vitamin B Complex, Vitamin C
- `fatigue` → Vitamin B Complex
- `low energy` → Vitamin B Complex

## Code Implementation

### Main Class: MedicineRecommendationEngine

Located in: `app/ai_recommendation.py`

```python
class MedicineRecommendationEngine:
    """
    Rule-based recommendation engine for medicine suggestions
    """
    
    SYMPTOM_MEDICINE_MAP = {
        # Symptom keyword maps to list of medicines
    }
    
    @staticmethod
    def get_recommendations(symptoms_text):
        """
        Get medicine recommendations based on symptoms
        
        Returns:
        {
            'recommendations': [
                {
                    'name': 'Medicine Name',
                    'category': 'Category',
                    'reasons': ['Reason 1', 'Reason 2'],
                    'match_count': 2
                }
            ],
            'symptoms_matched': ['symptom1', 'symptom2'],
            'confidence': 25.5,
            'message': 'Found X medicine(s) matching your symptoms'
        }
        """
```

### Usage Example

```python
from app.ai_recommendation import recommend_medicines_for_symptoms

# Get recommendations
result = recommend_medicines_for_symptoms("I have a bad cold and fever")

print(result['message'])  # "Found 5 medicine(s) matching your symptoms"
print(result['confidence'])  # 22.2 (2 matched symptoms out of 9 total)
print(result['symptoms_matched'])  # ['cold', 'fever']

for med in result['recommendations']:
    print(f"{med['name']}: {med['reasons']}")
```

## Extending the System

### Adding New Symptoms

1. Open `app/ai_recommendation.py`
2. Find `SYMPTOM_MEDICINE_MAP` dictionary
3. Add new symptom:

```python
'new_symptom': [
    {
        'name': 'Medicine Name',
        'category': 'Existing Category',
        'reason': 'Why this medicine helps'
    },
    {
        'name': 'Another Medicine',
        'category': 'Category',
        'reason': 'Another reason'
    }
]
```

### Adding New Medicine

1. Add the medicine in the Medicines management (Admin Panel)
2. Add symptom mappings in `SYMPTOM_MEDICINE_MAP`

## Integration with Flask Routes

### In `app/routes.py`:

```python
@recommendation_bp.route('/get-recommendation', methods=['POST'])
@login_required
def get_recommendation():
    symptoms = request.form.get('symptoms', '')
    
    # Call AI engine
    result = recommend_medicines_for_symptoms(symptoms)
    
    # Save recommendation to database
    recommendation = Recommendation(
        user_id=current_user.id,
        symptoms=symptoms,
        recommended_medicines=json.dumps(result['recommendations'])
    )
    db.session.add(recommendation)
    db.session.commit()
    
    return render_template('recommendation/results.html', 
                         symptoms=symptoms,
                         result=result,
                         medicines=medicines)
```

## Limitations & Disclaimers

### Current Limitations
1. **Keyword-Based**: Only matches exact symptom keywords
2. **Limited Scope**: Supports ~40 common symptoms
3. **No Medical Validation**: Recommendations aren't validated by doctors
4. **Case Sensitive Keywords**: "Fever" vs "fever" (handled by lowercasing)
5. **No Temporal Analysis**: Doesn't consider symptom duration

### Important Disclaimers
- ⚠️ **NOT a substitute for medical advice**
- ⚠️ Always consult healthcare professionals
- ⚠️ For emergency symptoms, seek immediate medical help
- ⚠️ Recommendations are based on symptom keywords only
- ⚠️ Does not consider drug interactions or allergies

## Future Improvements

### Short Term
1. Add more symptom keywords
2. Implement synonym matching ("ache" = "pain")
3. Add drug interaction checking
4. Include severity levels (mild/moderate/severe)

### Medium Term
1. Machine Learning integration (TensorFlow)
2. Natural Language Processing with NLP libraries
3. Doctor validation of recommendations
4. User feedback loop for learning
5. Pharmaceutical database integration

### Long Term
1. Deep learning models (LSTM, BERT)
2. Multi-language support
3. Integration with medical APIs
4. Prescription drug interaction database
5. Real-time symptom tracking

## Testing the AI System

### Manual Testing

1. Go to `/recommendations/`
2. Enter symptoms like:
   - "I have a fever"
   - "Bad headache and cold"
   - "Stomach pain and heartburn"
3. View recommendations

### Expected Output

For "I have a high fever and cough":
```
Matched Symptoms: ['fever', 'cough']
Confidence: 22.2%
Recommendations:
- Paracetamol (fever reducer)
- Ibuprofen (anti-inflammatory)
- Cough Syrup (cough suppressant)
```

## Performance Considerations

### Complexity Analysis
- **Time Complexity**: O(n × m)
  - n = number of symptom keywords in user input
  - m = average medicines per symptom
- **Space Complexity**: O(k)
  - k = total number of medicines in recommendations

### Optimization Tips
1. Cache frequently searched symptoms
2. Precompile symptom keywords as regex
3. Use trie data structure for faster keyword matching
4. Implement Redis for caching recommendations

## Configuration

### Adjusting Confidence Calculation

Current formula:
```python
confidence = (len(symptoms_found) / total_symptoms_in_map) * 100
```

To modify, edit in `get_recommendations()` method.

### Changing Symptom Keywords

Edit the `SYMPTOM_MEDICINE_MAP` dictionary key names to add aliases:
```python
'symptom_keyword|symptom_alias': [...]
```

Then update keyword matching to handle pipes.

## References

- Symptom database based on common medical conditions
- Medicine information from pharmaceutical databases
- NLP concepts from natural language processing principles

---

**Last Updated**: 2024  
**Version**: 1.0  
**Maintained By**: AcuMeds Development Team
