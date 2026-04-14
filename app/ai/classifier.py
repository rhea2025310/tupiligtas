import re
from typing import Dict, Tuple, List
import math

# AI Classification Categories and Departments (Primary and Secondary for load balancing)
CATEGORY_DEPT_ROUTING = {
    "Flood": ["MDRRMO", "Engineering"],
    "Accident": ["PNP", "MDRRMO"], 
    "Fire": ["BFP", "MDRRMO"],
    "Medical": ["Health Office", "MDRRMO"],
    "Crime": ["PNP", "MDRRMO"],
    "Other": ["Engineering", "MDRRMO"]
}

# Keywords for classification
CLASSIFICATION_KEYWORDS = {
    "Flood": [
        "flood", "flooding", "baha", "overflow", "water", "rain", "bagyo", "storm",
        "landslide", "landsliding", "mudslide", "flash flood", "rising water",
        "submerged", "inundated", "deluge", "downpour", "heavy rain"
    ],
    "Accident": [
        "accident", "collision", "crash", "wreck", "incident", "mishap",
        "vehicle accident", "car crash", "traffic accident", "road accident",
        "hit and run", "collision", "smashed", "damaged vehicle",
        "nabaril", "baril", "gunshot", "puksa", "aksidente", "sakuna",
        "bangga", "banggaan", "crash", "abot", "tinamaan", "tumama",
        "shot", "shooting", "sunog", "fire", "nasunog", "burned"
    ],
    "Fire": [
        "fire", "burning", "flames", "smoke", "blaze", "inferno", "arson",
        "sunog", "apoy", "burning building", "on fire", "caught fire",
        "explosion", "blast", "charred", "scorched"
    ],
    "Medical": [
        "medical", "emergency", "injury", "injured", "hurt", "sick", "illness",
        "hospital", "clinic", "ambulance", "doctor", "nurse", "first aid",
        "heart attack", "stroke", "fainting", "unconscious", "bleeding",
        "nabaril", "baril", "shot", "gunshot", "puksa", "saksak", "stab",
        "stabbed", "nasaksak", "tumama", "tinamaan", "biktima", "victim",
        "blood", "dugo", "nagdudugo", "bleeding", "emergency", "emergency",
        "saklolo", "tulungan", "help", "rescue", "tabang", "hospital", "ospital"
    ],
    "Crime": [
        "crime", "criminal", "theft", "stealing", "robbery", "burglary", "holdup",
        "snatching", "murder", "killing", "violence", "assault", "threat",
        "suspicious", "illegal", "unlawful", "police", "arrest",
        "nabaril", "baril", "gunshot", "puksa", "patay", "killed", "murder",
        "nanlaban", "resisted", "holdapan", "snatch", "nakaw", "steal", "pagnanakaw",
        "magnanakaw", "thief", "carnapper", "carnapping", "kidnap", "kidnapping",
        "pulis", "police", "pnp", "report", "ulat", "rally", "protest", "gulo"
    ],
    "Other": [
        "road", "street", "infrastructure", "building", "construction", "repair",
        "maintenance", "pothole", "garbage", "waste", "cleanliness", "noise",
        "electricity", "power", "water pipe", "sewage", "drainage"
    ]
}

# Semantic word groups for better classification
SEMANTIC_GROUPS = {
    "violence": ["baril", "gun", "shot", "puksa", "saksak", "stab", "patay", "kill", "murder", "bomba", "explosion"],
    "injury": ["sakit", "pain", "hurt", "bleed", "dugo", "blood", "wound", "biktima", "victim", "emergency"],
    "crime": ["nakaw", "steal", "rob", "holdup", "snatch", "theft", "burglary", "pulis", "police", "report"],
    "emergency": ["saklolo", "help", "rescue", "tabang", "tulungan", "emergency", "urgent", "bilis", "fast"],
    "disaster": ["baha", "flood", "sunog", "fire", "bagyo", "storm", "lindol", "earthquake", "landslide"],
    "accident": ["aksidente", "crash", "bangga", "collision", "incident", "mishap", "damage", "broken"]
}

def calculate_semantic_similarity(text: str, category_keywords: List[str]) -> float:
    """
    Calculate semantic similarity between text and category using word groups
    """
    text_words = text.lower().split()
    similarity_score = 0.0
    
    for word in text_words:
        # Direct keyword match
        if word in category_keywords:
            similarity_score += 1.0
            continue
            
        # Semantic similarity through word groups
        for group_name, group_words in SEMANTIC_GROUPS.items():
            if word in group_words:
                # Check if category is related to this semantic group
                if group_name == "violence":
                    if any(kw in category_keywords for kw in ["crime", "pnp"]):
                        similarity_score += 1.0  # Highest priority for crime
                    elif any(kw in category_keywords for kw in ["medical"]):
                        similarity_score += 0.5  # Lower priority for medical (injury treatment)
                    elif any(kw in category_keywords for kw in ["accident"]):
                        similarity_score += 0.3  # Lowest priority for accident
                elif group_name == "injury" and any(kw in category_keywords for kw in ["medical", "accident"]):
                    similarity_score += 0.7
                elif group_name == "crime" and any(kw in category_keywords for kw in ["crime", "pnp"]):
                    similarity_score += 0.7
                elif group_name == "emergency" and category_keywords:
                    similarity_score += 0.6
                elif group_name == "disaster" and any(kw in category_keywords for kw in ["flood", "fire", "accident"]):
                    similarity_score += 0.6
                elif group_name == "accident" and any(kw in category_keywords for kw in ["accident", "medical", "pnp"]):
                    similarity_score += 0.6
    
    return similarity_score

def analyze_context_patterns(text: str) -> Dict[str, float]:
    """
    Analyze context patterns to better understand the incident type
    """
    context_scores = {}
    
    # Urgency indicators
    urgency_words = ["bilis", "fast", "urgent", "dali", "quick", "asap", "immediate", "saklolo", "help"]
    urgency_count = sum(1 for word in urgency_words if word in text.lower())
    context_scores['urgency'] = min(1.0, urgency_count / 3.0)
    
    # Location indicators
    location_words = ["dito", "here", "doon", "there", "sa", "at", "near", "malapit"]
    location_count = sum(1 for word in location_words if word in text.lower())
    context_scores['location_specific'] = min(1.0, location_count / 2.0)
    
    # Action indicators
    action_words = ["nangyari", "happened", "naganap", "occurred", "may", "there is", "mayroon"]
    action_count = sum(1 for word in action_words if word in text.lower())
    context_scores['action_occurred'] = min(1.0, action_count / 2.0)
    
    return context_scores

def classify_incident(description: str, department_workloads: Dict[str, int] = None) -> Tuple[str, str, float]:
    """
    Classify incident and intelligently route to department based on workload.
    
    Returns:
        tuple: (category, department, confidence_score)
    """
    if not description:
        return "Other", "Engineering", 0.0
    
    # Clean and normalize text
    text = description.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Analyze context patterns
    context_scores = analyze_context_patterns(text)
    
    # Score each category using both keyword matching and semantic similarity
    category_scores = {}
    
    for category, keywords in CLASSIFICATION_KEYWORDS.items():
        # Traditional keyword matching
        keyword_score = 0
        matched_keywords = []
        
        for keyword in keywords:
            if keyword in text:
                occurrences = text.count(keyword)
                keyword_score += occurrences * (2.0 if len(keyword.split()) == 1 else 3.0)
                matched_keywords.append(keyword)
        
        # Semantic similarity analysis
        semantic_score = calculate_semantic_similarity(text, keywords)
        
        # Context-based scoring
        context_boost = 0
        if category in ["Medical", "Crime", "Accident", "Fire"]:
            context_boost += context_scores['urgency'] * 2.0
        if category in ["Other", "Flood", "Accident"]:
            context_boost += context_scores['location_specific'] * 1.0
        if category in ["Crime", "Medical", "Accident"]:
            context_boost += context_scores['action_occurred'] * 1.5
        
        # Additional boost for Crime category with violence indicators
        violence_words = ["baril", "gun", "shot", "puksa", "saksak", "stab", "patay", "kill", "murder", "bomba"]
        if category == "Crime" and any(word in text for word in violence_words):
            context_boost += 3.0  # Strong boost for crime with violence
        elif category == "Medical" and any(word in text for word in violence_words):
            context_boost += 1.0  # Moderate boost for medical (injury treatment)
        elif category == "Accident" and any(word in text for word in violence_words):
            context_boost += 0.5  # Minimal boost for accident
        
        # Combined score
        total_score = keyword_score + semantic_score + context_boost
        
        category_scores[category] = {
            'score': total_score,
            'keyword_score': keyword_score,
            'semantic_score': semantic_score,
            'context_boost': context_boost,
            'keywords': matched_keywords
        }
    
    # Find best category
    if not any(scores['score'] > 0 for scores in category_scores.values()):
        return "Other", "Engineering", 0.0
    
    best_category = max(category_scores.items(), key=lambda x: x[1]['score'])
    category_name = best_category[0]
    score_data = best_category[1]
    matched_keywords = score_data['keywords']
    
    # Priority boosting for emergency keywords
    emergency_keywords = ["nabaril", "baril", "gunshot", "puksa", "patay", "killed", "murder", "emergency", "saklolo", "tulungan", "tabang"]
    has_emergency = any(keyword in text for keyword in emergency_keywords)
    
    # Boost medical and crime scores for emergency keywords
    if has_emergency:
        if category_name == "Medical":
            score_data['score'] *= 1.5
        elif category_name == "Crime":
            score_data['score'] *= 1.3
        elif category_name == "Accident":
            score_data['score'] *= 1.2
    
    # Calculate confidence based on multiple factors
    keyword_confidence = (score_data['keyword_score'] / max(1, len(text.split()) * 3)) * 100
    semantic_confidence = (score_data['semantic_score'] / max(1, len(text.split()))) * 100
    context_confidence = score_data['context_boost'] * 20  # Scale context boost
    
    confidence = min(95.0, (keyword_confidence * 0.5 + semantic_confidence * 0.3 + context_confidence * 0.2))
    
    # Boost confidence for multiple keyword matches
    if len(matched_keywords) >= 2:
        confidence = min(95.0, confidence + 15)
    elif len(matched_keywords) >= 3:
        confidence = min(95.0, confidence + 25)
    
    # AI Feature 2: Workload Balancing for Task Assignment
    primary_dept = CATEGORY_DEPT_ROUTING.get(category_name, ["Engineering"])[0]
    secondary_dept = CATEGORY_DEPT_ROUTING.get(category_name, ["Engineering", "MDRRMO"])[1]
    
    department = primary_dept
    
    if department_workloads:
        primary_load = department_workloads.get(primary_dept, 0)
        secondary_load = department_workloads.get(secondary_dept, 0)
        
        # If primary department is highly overloaded (e.g. 5+ more open reports than secondary)
        # route to the secondary department to balance workloads and improve response times.
        if primary_load > (secondary_load + 5) and primary_load > 3:
            department = secondary_dept
    
    return category_name, department, confidence

def get_resolution_timeframe(category: str, priority: str) -> int:
    """
    Get expected resolution time in hours based on category and priority
    
    Returns:
        int: Hours until expected resolution
    """
    base_timeframes = {
        "Fire": 2,      # 2 hours for fire
        "Medical": 4,   # 4 hours for medical
        "Crime": 6,     # 6 hours for crime
        "Accident": 8,  # 8 hours for accidents
        "Flood": 12,    # 12 hours for flood
        "Other": 24     # 24 hours for other issues
    }
    
    priority_multipliers = {
        "Urgent": 0.5,  # Half the time for urgent
        "High": 0.75,   # 75% of time for high
        "Medium": 1.0,  # Normal time
        "Low": 1.5      # 50% more time for low priority
    }
    
    base_hours = base_timeframes.get(category, 24)
    multiplier = priority_multipliers.get(priority, 1.0)
    
    return int(base_hours * multiplier)

def determine_priority(description: str, category: str, location_risk_score: float = 0.0) -> str:
    """
    Determine priority based on description keywords, category, and historical locational risk
    """
    urgent_keywords = [
        "emergency", "urgent", "immediate", "critical", "life-threatening",
        "dangerous", "hazard", "accident", "injury", "fire", "explosion",
        "bleeding", "unconscious", "heart attack", "stroke"
    ]
    
    high_keywords = [
        "serious", "severe", "major", "significant", "important",
        "flooding", "theft", "robbery", "assault", "vandalism"
    ]
    
    text = description.lower()
    
    base_priority = "Low"
    
    # Check for urgent keywords
    for keyword in urgent_keywords:
        if keyword in text:
            base_priority = "Urgent"
            break
    
    # Check for high priority keywords
    if base_priority == "Low":
        for keyword in high_keywords:
            if keyword in text:
                base_priority = "High"
                break
    
    # Category-based priority if not bumped by keywords
    if base_priority == "Low":
        if category in ["Fire", "Medical", "Crime"]:
            base_priority = "High"
        elif category in ["Flood", "Accident"]:
            base_priority = "Medium"
    
    # AI Feature 2: Locational Risk Priority Escalation
    # If the incident occurs in a historically high-risk area, bump the priority up by one level.
    priority_levels = ["Low", "Medium", "High", "Urgent"]
    current_idx = priority_levels.index(base_priority)
    
    if location_risk_score >= 0.75 and current_idx < 3:
        base_priority = priority_levels[current_idx + 1]
        
    return base_priority
