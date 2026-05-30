"""
AI Recommendation Module
Simple rule-based symptom-medicine recommendation system

This module uses a symptom-to-medicine mapping to recommend suitable medications
based on user-entered symptoms. It implements a keyword-matching algorithm.
"""

import re

class MedicineRecommendationEngine:
    """
    Rule-based recommendation engine for medicine suggestions
    
    The system works by:
    1. Taking user symptoms as input
    2. Categorizing symptoms into known conditions
    3. Recommending appropriate medicines from the database
    4. Filtering by prescription requirements
    """
    
    # Define symptom-medicine mappings (aligned with seeded DB names)
    SYMPTOM_MEDICINE_MAP = {
        # Cold/Flu symptoms
        'cold': [
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Relieves cold-related fever and body pain'},
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Helps with cold-related inflammation and aches'},
            {'name': 'Cough Syrup', 'category': 'Cold & Cough', 'reason': 'Helps suppress cough'},
            {'name': 'Decongestant', 'category': 'Cold & Cough', 'reason': 'Relieves nasal blockage'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Boosts immune system'},
        ],
        'cough': [
            {'name': 'Cough Syrup', 'category': 'Cold & Cough', 'reason': 'Effective cough suppressant'},
            {'name': 'Decongestant', 'category': 'Cold & Cough', 'reason': 'Helps when cough comes with congestion'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Relieves throat pain'},
        ],
        'fever': [
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Fever reducer'},
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Reduces fever and pain'},
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Pain and fever relief'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Supports recovery during fever'},
        ],
        'congestion': [
            {'name': 'Decongestant', 'category': 'Cold & Cough', 'reason': 'Helps with congestion'},
            {'name': 'Cough Syrup', 'category': 'Cold & Cough', 'reason': 'Soothing relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Helps with pressure-related discomfort'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Supports immune recovery'},
        ],
        'flu': [
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Flu symptom relief'},
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Helps with fever and body aches'},
            {'name': 'Cough Syrup', 'category': 'Cold & Cough', 'reason': 'Helps if flu includes cough'},
            {'name': 'Decongestant', 'category': 'Cold & Cough', 'reason': 'Helps if flu includes blocked nose'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Immune support'},
        ],
        'throat pain': [
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Throat pain relief'},
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Helps with throat inflammation'},
            {'name': 'Cough Syrup', 'category': 'Cold & Cough', 'reason': 'Soothing relief'},
        ],

        # Pain-related symptoms
        'headache': [
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Effective headache relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Gentle pain reliever'},
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Anti-inflammatory pain relief'},
        ],
        'migraine': [
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Migraine pain relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Gentle migraine relief'},
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Pain relief'},
        ],
        'muscle pain': [
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Anti-inflammatory pain relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Pain relief'},
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Additional pain relief option'},
        ],
        'body pain': [
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Body pain relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Pain relief'},
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Additional pain relief option'},
        ],
        'back pain': [
            {'name': 'Ibuprofen', 'category': 'Painkillers', 'reason': 'Anti-inflammatory relief'},
            {'name': 'Paracetamol', 'category': 'Painkillers', 'reason': 'Pain relief'},
            {'name': 'Aspirin', 'category': 'Painkillers', 'reason': 'Additional pain relief option'},
        ],

        # Stomach issues
        'stomach pain': [
            {'name': 'Omeprazole', 'category': 'Antacids', 'reason': 'Reduces stomach acid'},
            {'name': 'Ranitidine', 'category': 'Antacids', 'reason': 'Relieves stomach discomfort'},
        ],
        'indigestion': [
            {'name': 'Omeprazole', 'category': 'Antacids', 'reason': 'Relieves indigestion'},
            {'name': 'Ranitidine', 'category': 'Antacids', 'reason': 'Helps with acidity'},
        ],
        'heartburn': [
            {'name': 'Omeprazole', 'category': 'Antacids', 'reason': 'Reduces acid reflux'},
            {'name': 'Ranitidine', 'category': 'Antacids', 'reason': 'Heartburn relief'},
        ],

        # Allergy symptoms
        'allergy': [
            {'name': 'Cetirizine', 'category': 'Antihistamines', 'reason': 'Allergy and itch relief'},
            {'name': 'Loratadine', 'category': 'Antihistamines', 'reason': 'Non-drowsy allergy relief'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Supports immune recovery'},
        ],

        # General wellness
        'weakness': [
            {'name': 'Vitamin B Complex', 'category': 'Vitamins', 'reason': 'Energy support'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Immune boosting'},
        ],
        'fatigue': [
            {'name': 'Vitamin B Complex', 'category': 'Vitamins', 'reason': 'Energy support'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Vitality boost'},
        ],
        'tiredness': [
            {'name': 'Vitamin B Complex', 'category': 'Vitamins', 'reason': 'Energy support'},
            {'name': 'Vitamin C', 'category': 'Vitamins', 'reason': 'Vitality boost'},
        ],
    }

    # Aliases to improve matching for common wording
    SYMPTOM_ALIASES = {
        'sore throat': 'throat pain',
        'throat ache': 'throat pain',
        'throat infection': 'throat pain',
        'runny nose': 'cold',
        'blocked nose': 'congestion',
        'stuffy nose': 'congestion',
        'sinus': 'congestion',
        'nasal congestion': 'congestion',
        'stomach': 'stomach pain',
        'stomach ache': 'stomach pain',
        'stomachache': 'stomach pain',
        'abdominal pain': 'stomach pain',
        'belly pain': 'stomach pain',
        'tummy pain': 'stomach pain',
        'tummy ache': 'stomach pain',
        'gas': 'indigestion',
        'bloating': 'indigestion',
        'gastric pain': 'indigestion',
        'acidity': 'heartburn',
        'acid reflux': 'heartburn',
        'heart burn': 'heartburn',
        'itch': 'allergy',
        'itchy': 'allergy',
        'itching': 'allergy',
        'rash': 'allergy',
        'hives': 'allergy',
        'sneezing': 'allergy',
        'body ache': 'body pain',
        'body hurts': 'body pain',
        'muscle ache': 'muscle pain',
        'head pain': 'headache',
        'feverish': 'fever',
        'weak feeling': 'weakness',
        'low energy': 'fatigue',
    }

    # Fix common typos before matching
    COMMON_TYPO_FIXES = {
        'stomatch': 'stomach',
        'stomache': 'stomach',
        'alergy': 'allergy',
        'headeche': 'headache',
        'feveer': 'fever',
    }

    @staticmethod
    def _normalize_catalog_medicine(medicine):
        """Normalize ORM objects or dicts into a common catalog record."""
        if isinstance(medicine, dict):
            name = medicine.get('name') or ''
            category = medicine.get('category') or ''
            description = medicine.get('description') or ''
            usage_instructions = medicine.get('usage_instructions') or ''
            side_effects = medicine.get('side_effects') or ''
            price = medicine.get('price')
            stock_quantity = medicine.get('stock_quantity') or 0
            requires_prescription = bool(medicine.get('requires_prescription', False))
            verified = bool(medicine.get('verified') or medicine.get('shopkeeper_verified'))
            medicine_id = medicine.get('id')
            shopkeeper_id = medicine.get('shopkeeper_id')
        else:
            name = getattr(medicine, 'name', '') or ''
            category = getattr(medicine, 'category', '') or ''
            description = getattr(medicine, 'description', '') or ''
            usage_instructions = getattr(medicine, 'usage_instructions', '') or ''
            side_effects = getattr(medicine, 'side_effects', '') or ''
            price = getattr(medicine, 'price', None)
            stock_quantity = getattr(medicine, 'stock_quantity', 0) or 0
            requires_prescription = bool(getattr(medicine, 'requires_prescription', False))
            shopkeeper = getattr(medicine, 'shopkeeper', None)
            verified = bool(getattr(shopkeeper, 'verified', False))
            medicine_id = getattr(medicine, 'id', None)
            shopkeeper_id = getattr(medicine, 'shopkeeper_id', None)

        search_text = MedicineRecommendationEngine._normalize_text(
            ' '.join(part for part in [
                name,
                category,
                description,
                usage_instructions,
                side_effects,
            ] if part)
        )

        try:
            price_value = float(price) if price is not None else None
        except (TypeError, ValueError):
            price_value = None

        try:
            stock_value = int(stock_quantity or 0)
        except (TypeError, ValueError):
            stock_value = 0

        return {
            'id': medicine_id,
            'name': name,
            'category': category,
            'description': description,
            'usage_instructions': usage_instructions,
            'side_effects': side_effects,
            'price': price_value,
            'stock_quantity': stock_value,
            'requires_prescription': requires_prescription,
            'verified': verified,
            'shopkeeper_id': shopkeeper_id,
            'search_text': search_text,
        }

    @staticmethod
    def _get_symptom_hints(symptom_key):
        """Return preferred medicine names and categories for a symptom."""
        preferred_medicines = MedicineRecommendationEngine.SYMPTOM_MEDICINE_MAP.get(symptom_key, [])
        preferred_names = []
        preferred_categories = []

        for medicine in preferred_medicines:
            medicine_name = (medicine.get('name') or '').strip()
            medicine_category = (medicine.get('category') or '').strip()

            if medicine_name and medicine_name.lower() not in [name.lower() for name in preferred_names]:
                preferred_names.append(medicine_name)

            if medicine_category and medicine_category.lower() not in [category.lower() for category in preferred_categories]:
                preferred_categories.append(medicine_category)

        return preferred_names, preferred_categories

    @staticmethod
    def _score_catalog_medicine(medicine, symptom_key):
        """Score a catalog medicine against one symptom key."""
        preferred_names, preferred_categories = MedicineRecommendationEngine._get_symptom_hints(symptom_key)
        name_text = MedicineRecommendationEngine._normalize_text(medicine['name'] or '')
        category_text = MedicineRecommendationEngine._normalize_text(medicine['category'] or '')
        search_text = medicine['search_text']

        signal_score = 0
        reasons = []

        for preferred_name in preferred_names:
            preferred_text = MedicineRecommendationEngine._normalize_text(preferred_name)
            if preferred_text and (
                MedicineRecommendationEngine._has_phrase(name_text, preferred_text)
                or MedicineRecommendationEngine._has_phrase(search_text, preferred_text)
            ):
                signal_score += 8
                reasons.append(f'Matches {symptom_key} medicine: {medicine["name"]}')
                break

        for preferred_category in preferred_categories:
            preferred_text = MedicineRecommendationEngine._normalize_text(preferred_category)
            if preferred_text and (
                MedicineRecommendationEngine._has_phrase(category_text, preferred_text)
                or MedicineRecommendationEngine._has_phrase(search_text, preferred_text)
            ):
                signal_score += 4
                reasons.append(f'Fits {symptom_key} category: {medicine["category"]}')
                break

        if symptom_key in search_text:
            signal_score += 2
            reasons.append(f'Mentions {symptom_key} in medicine details')

        if signal_score <= 0:
            return 0, []

        score = signal_score

        if medicine['stock_quantity'] > 0:
            score += 2
            reasons.append('In stock')
        else:
            score -= 2
            reasons.append('Out of stock')

        if not medicine['requires_prescription']:
            score += 1
            reasons.append('No prescription required')

        if medicine['verified']:
            score += 1
            reasons.append('Verified shopkeeper stock')

        return score, reasons

    @staticmethod
    def _recommend_from_catalog(symptoms_found, medicine_catalog):
        """Build recommendations from the live medicine catalog."""
        matched_medicines = {}

        for symptom_key in symptoms_found:
            for medicine in medicine_catalog or []:
                catalog_medicine = MedicineRecommendationEngine._normalize_catalog_medicine(medicine)
                score, reasons = MedicineRecommendationEngine._score_catalog_medicine(catalog_medicine, symptom_key)
                if score <= 0:
                    continue

                medicine_key = catalog_medicine['id'] if catalog_medicine['id'] is not None else f"{catalog_medicine['name'].lower()}::{catalog_medicine['category'].lower()}"
                if medicine_key not in matched_medicines:
                    matched_medicines[medicine_key] = {
                        'medicine_id': catalog_medicine['id'],
                        'name': catalog_medicine['name'],
                        'category': catalog_medicine['category'],
                        'price': catalog_medicine['price'],
                        'stock_quantity': catalog_medicine['stock_quantity'],
                        'requires_prescription': catalog_medicine['requires_prescription'],
                        'reasons': [],
                        'match_count': 0,
                        'matched_symptoms': set(),
                        'score': 0,
                    }

                entry = matched_medicines[medicine_key]
                entry['score'] += score
                entry['matched_symptoms'].add(symptom_key)
                entry['match_count'] = len(entry['matched_symptoms'])
                entry['reasons'] = list(dict.fromkeys(entry['reasons'] + reasons))

        sorted_recommendations = sorted(
            matched_medicines.values(),
            key=lambda item: (
                -item['score'],
                -item['match_count'],
                -(item['stock_quantity'] or 0),
                item['price'] if item['price'] is not None else float('inf'),
                item['name'].lower(),
            )
        )

        recommendations = []
        for item in sorted_recommendations[:8]:
            item['symptoms_matched'] = sorted(item['matched_symptoms'])
            item.pop('matched_symptoms', None)
            item.pop('score', None)
            recommendations.append(item)

        return recommendations

    @staticmethod
    def _normalize_text(text):
        """Normalize input text for reliable matching"""
        normalized = (text or '').lower()
        for typo, correct in MedicineRecommendationEngine.COMMON_TYPO_FIXES.items():
            normalized = normalized.replace(typo, correct)
        normalized = re.sub(r'[^a-z0-9\s]', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized

    @staticmethod
    def _has_phrase(text, phrase):
        """Check if a keyword/phrase exists as a whole word match"""
        if not phrase:
            return False
        pattern = r'\b' + re.escape(phrase) + r'\b'
        return re.search(pattern, text) is not None
    
    @staticmethod
    def get_recommendations(symptoms_text, medicine_catalog=None):
        """
        Get medicine recommendations based on symptoms
        
        Args:
            symptoms_text (str): User-entered symptoms as text
            
        Returns:
            dict: Contains 'recommendations' list and 'confidence' score
        """
        
        if not symptoms_text or len(symptoms_text.strip()) == 0:
            return {
                'recommendations': [],
                'confidence': 0,
                'message': 'Please enter your symptoms'
            }
        
        # Normalize text for case-insensitive and typo-tolerant matching
        symptoms_lower = MedicineRecommendationEngine._normalize_text(symptoms_text)
        
        # Find matching symptoms
        matched_medicines = {}
        symptoms_found = set()
        
        all_keys = list(MedicineRecommendationEngine.SYMPTOM_MEDICINE_MAP.keys())
        all_keys += list(MedicineRecommendationEngine.SYMPTOM_ALIASES.keys())
        processed_keys = set()

        for symptom_key in all_keys:
            # Check if symptom keyword appears in user input
            if MedicineRecommendationEngine._has_phrase(symptoms_lower, symptom_key):
                canonical_key = MedicineRecommendationEngine.SYMPTOM_ALIASES.get(symptom_key, symptom_key)
                if canonical_key in processed_keys:
                    continue
                processed_keys.add(canonical_key)
                symptoms_found.add(canonical_key)

                medicine_list = MedicineRecommendationEngine.SYMPTOM_MEDICINE_MAP.get(canonical_key, [])
                # Add all recommended medicines for this symptom
                for medicine in medicine_list:
                    med_name = medicine['name']

                    # Avoid duplicates, keep track of matching symptoms
                    if med_name not in matched_medicines:
                        matched_medicines[med_name] = {
                            'name': medicine['name'],
                            'category': medicine['category'],
                            'reasons': [],
                            'match_count': 0
                        }

                    matched_medicines[med_name]['reasons'].append(medicine['reason'])
                    matched_medicines[med_name]['match_count'] += 1

        catalog_recommendations = []
        if medicine_catalog:
            catalog_recommendations = MedicineRecommendationEngine._recommend_from_catalog(
                symptoms_found,
                medicine_catalog
            )

        if catalog_recommendations:
            recommendations = catalog_recommendations
        else:
            # Sort by match count (more matching symptoms = higher priority)
            recommendations = sorted(
                matched_medicines.values(),
                key=lambda x: x['match_count'],
                reverse=True
            )
        
        # Calculate confidence based on number of matching symptoms
        total_symptoms_in_map = len(MedicineRecommendationEngine.SYMPTOM_MEDICINE_MAP)
        confidence = (len(symptoms_found) / total_symptoms_in_map) * 100 if symptoms_found else 0
        
        # Prepare response
        response = {
            'recommendations': recommendations,
            'symptoms_matched': sorted(symptoms_found),
            'confidence': round(confidence, 1),
            'message': f'Found {len(recommendations)} medicine(s) matching your symptoms' if recommendations else 'No matching medicines found'
        }
        
        return response
    
    @staticmethod
    def get_all_symptom_keywords():
        """Return list of all recognizable symptom keywords"""
        keywords = set(MedicineRecommendationEngine.SYMPTOM_MEDICINE_MAP.keys())
        keywords.update(MedicineRecommendationEngine.SYMPTOM_ALIASES.keys())
        return sorted(keywords)


def recommend_medicines_for_symptoms(symptoms, medicine_catalog=None):
    """
    Standalone function to get recommendations
    
    Args:
        symptoms (str): Symptoms described by user
        
    Returns:
        dict: Recommendation results
    """
    engine = MedicineRecommendationEngine()
    return engine.get_recommendations(symptoms, medicine_catalog=medicine_catalog)
